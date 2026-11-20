"""Phase 3: DBConformer (transformer) baseline, matched against a freshly-run
EEGNet baseline, both under Euclidean Alignment (EA) preprocessing.

Per PROGRESS.md, Blocker B3 (resolved): DBConformer's own reported numbers depend on
EA preprocessing, so for the "matched, directly comparable" table this phase's
done-when criterion requires, EA needs to be applied consistently to *both*
architectures -- not just the transformer. Phase 2's original (non-EA, z-scored)
EEGNet table is left untouched as the historical baseline record; this script
produces a new side-by-side EEGNet_EA vs. DBConformer comparison under identical
preprocessing and identical train/test splits (same loaders, same fold seeds as
Phase 2) for a fair comparison.

Model: the actual released code from https://github.com/wzwvv/DBConformer
(commit 02cf632, vendored unmodified in scripts/vendor/dbconformer/), not a
hand reimplementation -- see B3's resolution for why. One confirmed discrepancy
worth flagging: the paper's own sensitivity analysis reports num_heads=2 as best,
but the released TransformerEncoder class does not expose num_heads as a
configurable parameter at all -- it always uses the hardcoded default (10, i.e.
head_dim=4 at emb_size=40). Since B3's resolution explicitly favors using the
released code as-is over hand-patching it, this script does exactly that; the
depth (tem_depth=chn_depth=2), embedding dim (40), spatial branch width (16),
and training recipe (Adam, lr=1e-3, batch=32, 100 epochs) all ARE confirmed and
wired through args, so those match the paper's stated setup.

Note: importing the vendored model sets cudnn.deterministic=True/benchmark=False
process-wide (their file, unmodified) -- this also affects EEGNet_EA training in
this same process, which is a fidelity-preserving side effect, not a bug.
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from moabb.paradigms import MotorImagery
from sklearn.model_selection import StratifiedKFold, train_test_split

from common import (
    set_seed, train_eegnet, train_torch_model, get_logits, fit_temperature,
    mc_dropout_predict, compute_ece, accuracy, with_download_retries, N_EPOCHS,
    harmonize_mask,
)
from vendor.dbconformer.model import DBConformer
from vendor.dbconformer.ea import EA
from phase2_baseline_suite import DATASETS, N_FOLDS

RESULTS_DIR = Path(__file__).resolve().parent.parent / "results" / "phase3"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print("device:", device, flush=True)

DB_LR = 1e-3
DB_BATCH_SIZE = 32
MODEL_NAMES = ("EEGNet_EA", "DBConformer")


class DBConformerWrapper(nn.Module):
    """Adapts the vendored DBConformer (expects (B,1,C,T), returns (feat, logits))
    to the (B,C,T) in / logits-only out convention common.py's generic helpers
    (get_logits, mc_dropout_predict, ...) already use for EEGNet."""

    def __init__(self, args):
        super().__init__()
        self.net = DBConformer(args, emb_size=args.emb_size, tem_depth=args.transformer_depth_tem,
                                chn_depth=args.transformer_depth_chn, chn=args.chn, n_classes=args.class_num)

    def forward(self, x):
        _, out = self.net(x.unsqueeze(1))
        return out


def build_dbconformer_args(dataset_name, n_channels, n_times, n_classes):
    return argparse.Namespace(
        data_name=dataset_name, chn=n_channels, time_sample_num=n_times, class_num=n_classes,
        patch_size=125, spa_dim=16, emb_size=40,
        transformer_depth_tem=2, transformer_depth_chn=2,
        gate_flag=False, posemb_flag=True, branch="all", chn_atten_flag=True,
    )


def train_dbconformer(X_train, y_train, n_channels, n_times, n_classes, dataset_name, device_, n_epochs=N_EPOCHS):
    args = build_dbconformer_args(dataset_name, n_channels, n_times, n_classes)
    model = DBConformerWrapper(args).to(device_)
    optimizer = torch.optim.Adam(model.parameters(), lr=DB_LR)
    return train_torch_model(model, optimizer, X_train, y_train, device_,
                              n_epochs=n_epochs, batch_size=DB_BATCH_SIZE)


def get_raw_splits(dataset_name, subject, cfg):
    """Same loaders/fold seeds as Phase 2 (phase2_baseline_suite.py), returned
    as a list of raw (X_train_full, y_train_full, X_test, y_test) tuples with
    integer-remapped labels -- one element for cross-session datasets, N_FOLDS
    for within-session (stratified 5-fold) datasets."""
    if cfg["kind"] == "cross_session":
        X_train_full, y_train_full, X_test, y_test = cfg["loader"](subject)
        m_tr, m_te = harmonize_mask(y_train_full), harmonize_mask(y_test)
        X_train_full, y_train_full, X_test, y_test = X_train_full[m_tr], y_train_full[m_tr], X_test[m_te], y_test[m_te]
        classes = sorted(np.unique(y_train_full))
        class_to_idx = {c: i for i, c in enumerate(classes)}
        y_train_full = np.array([class_to_idx[c] for c in y_train_full])
        y_test = np.array([class_to_idx[c] for c in y_test])
        splits = [(X_train_full.astype(np.float32), y_train_full, X_test.astype(np.float32), y_test)]
        return splits, len(classes)

    X_full, y_full, _ = with_download_retries(
        lambda: MotorImagery().get_data(dataset=cfg["dataset_cls"](), subjects=[subject])
    )
    m = harmonize_mask(y_full)
    X_full, y_full = X_full[m].astype(np.float32), y_full[m]
    classes = sorted(np.unique(y_full))
    class_to_idx = {c: i for i, c in enumerate(classes)}
    y_idx = np.array([class_to_idx[c] for c in y_full])
    skf = StratifiedKFold(n_splits=N_FOLDS, shuffle=True, random_state=42)
    splits = [(X_full[tr], y_idx[tr], X_full[te], y_idx[te]) for tr, te in skf.split(X_full, y_idx)]
    return splits, len(classes)


def run_subject(dataset_name, subject, cfg):
    set_seed()
    splits, n_classes = get_raw_splits(dataset_name, subject, cfg)

    per_model = {name: {"uncal": [], "temp": [], "mc": [], "y": [], "T": []} for name in MODEL_NAMES}
    fold_n_train = []

    for X_train_full, y_train_full, X_test, y_test in splits:
        # Euclidean Alignment, fit independently per domain (source vs. target),
        # exactly matching DBConformer_CV.py's `EA(X_src); EA(X_tar)` convention.
        X_train_full_ea = EA(X_train_full.astype(np.float64)).astype(np.float32)
        X_test_ea = EA(X_test.astype(np.float64)).astype(np.float32)

        X_train, X_val, y_train, y_val = train_test_split(
            X_train_full_ea, y_train_full, test_size=0.2, stratify=y_train_full, random_state=42
        )
        n_channels, n_times = X_train.shape[1], X_train.shape[2]
        fold_n_train.append(len(X_train))
        y_val_t = torch.from_numpy(y_val).long()
        y_test_t = torch.from_numpy(y_test).long()

        builders = {
            "EEGNet_EA": lambda Xtr, ytr: train_eegnet(Xtr, ytr, n_channels, n_times, n_classes, device),
            "DBConformer": lambda Xtr, ytr: train_dbconformer(
                Xtr, ytr, n_channels, n_times, n_classes, dataset_name, device),
        }

        for model_name, build_fn in builders.items():
            model = build_fn(X_train, y_train)

            test_logits = get_logits(model, X_test_ea, device)
            probs_uncal = torch.softmax(test_logits, dim=1)

            val_logits = get_logits(model, X_val, device)
            T = fit_temperature(val_logits, y_val_t)
            probs_temp = torch.softmax(test_logits / T, dim=1)

            probs_mc = mc_dropout_predict(model, X_test_ea, device)

            per_model[model_name]["uncal"].append(probs_uncal)
            per_model[model_name]["temp"].append(probs_temp)
            per_model[model_name]["mc"].append(probs_mc)
            per_model[model_name]["y"].append(y_test_t)
            per_model[model_name]["T"].append(T)

    n_train_mean = int(round(np.mean(fold_n_train)))
    rows = []
    for model_name, res in per_model.items():
        probs_uncal, probs_temp, probs_mc = torch.cat(res["uncal"]), torch.cat(res["temp"]), torch.cat(res["mc"])
        y_all = torch.cat(res["y"])

        ece_uncal, bins_uncal = compute_ece(probs_uncal, y_all)
        acc_uncal = accuracy(probs_uncal, y_all)
        ece_temp, bins_temp = compute_ece(probs_temp, y_all)
        acc_temp = accuracy(probs_temp, y_all)
        ece_mc, bins_mc = compute_ece(probs_mc, y_all)
        acc_mc = accuracy(probs_mc, y_all)
        T_mean = float(np.mean(res["T"]))
        n_test_total = len(y_all)

        print(f"  [{dataset_name}] subject {subject} [{model_name}]: n_train~={n_train_mean} "
              f"n_test={n_test_total} classes={n_classes} | uncal acc={acc_uncal:.3f} ece={ece_uncal:.3f} | "
              f"temp(T~{T_mean:.2f}) acc={acc_temp:.3f} ece={ece_temp:.3f} | "
              f"mc acc={acc_mc:.3f} ece={ece_mc:.3f}", flush=True)

        with open(RESULTS_DIR / f"{dataset_name}_{model_name}_subj{subject}_reliability.json", "w") as f:
            json.dump({"uncalibrated": bins_uncal, "temperature_scaling": bins_temp,
                       "mc_dropout": bins_mc, "temperature": T_mean}, f, indent=2)

        rows.extend([
            {"dataset": dataset_name, "model": model_name, "subject": subject, "method": "uncalibrated_softmax",
             "n_train": n_train_mean, "n_test": n_test_total, "n_classes": n_classes,
             "accuracy": acc_uncal, "ece": ece_uncal},
            {"dataset": dataset_name, "model": model_name, "subject": subject, "method": "temperature_scaling",
             "n_train": n_train_mean, "n_test": n_test_total, "n_classes": n_classes,
             "accuracy": acc_temp, "ece": ece_temp, "temperature": T_mean},
            {"dataset": dataset_name, "model": model_name, "subject": subject, "method": "mc_dropout",
             "n_train": n_train_mean, "n_test": n_test_total, "n_classes": n_classes,
             "accuracy": acc_mc, "ece": ece_mc},
        ])
    return rows


if __name__ == "__main__":
    # Resumable at (dataset, subject) granularity, saved incrementally after
    # every subject -- same lesson learned from Phase 2's mid-run crash.
    CSV_PATH = RESULTS_DIR / "phase3_results.csv"
    existing_df = pd.read_csv(CSV_PATH) if CSV_PATH.exists() else pd.DataFrame()
    done_pairs = set(zip(existing_df["dataset"], existing_df["subject"])) if not existing_df.empty else set()
    all_rows = existing_df.to_dict("records") if not existing_df.empty else []

    for dataset_name, cfg in DATASETS.items():
        print(f"=== {dataset_name}: {len(cfg['subjects'])} subjects ({cfg['kind']}) ===", flush=True)
        for subject in cfg["subjects"]:
            if (dataset_name, subject) in done_pairs:
                continue
            subject_rows = run_subject(dataset_name, subject, cfg)
            all_rows.extend(subject_rows)
            pd.DataFrame(all_rows).to_csv(CSV_PATH, index=False)

    df = pd.DataFrame(all_rows)
    print(df.groupby(["dataset", "model", "method"])[["accuracy", "ece"]].mean())
    print("saved to", CSV_PATH, flush=True)
