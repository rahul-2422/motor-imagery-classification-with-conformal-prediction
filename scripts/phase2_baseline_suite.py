"""Phase 2: EEGNet baseline suite (accuracy + calibration) across all four datasets.

BNCI2014_001: native cross-session split (0train -> 1test), all 9 subjects.
Zhou2016: 3 sessions per subject; trained on session '0', evaluated pooled on
    sessions '1' and '2' (same earliest-session-train convention as BNCI2014_001).
Weibo2014, PhysionetMI: single session per subject, so the cross-session split
    above isn't reproducible. Per PROGRESS.md, Blocker B1 (resolved), these use
    MOABB's WithinSessionEvaluation protocol instead: stratified 5-fold CV within
    the subject's one session, out-of-fold predictions pooled for accuracy/ECE.
    This is the within-subject counterpart to the cross-session split used above.

Per PROGRESS.md, Blocker B2 (resolved), each dataset reports its own native MOABB
class set with accuracy here (per-dataset internal validity); a common
left_hand/right_hand/feet subset is reserved for later cross-dataset
comparability claims, not needed for this per-dataset table.

The script skips any dataset already present in results/phase2/phase2_results.csv,
so it can be re-run to pick up remaining datasets without redoing finished ones.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from moabb.datasets import BNCI2014_001, PhysionetMI, Weibo2014, Zhou2016
from moabb.paradigms import MotorImagery
from sklearn.model_selection import StratifiedKFold, train_test_split

from common import (
    set_seed, train_eegnet, get_logits, fit_temperature, mc_dropout_predict,
    compute_ece, accuracy, with_download_retries,
)

N_FOLDS = 5

RESULTS_DIR = Path(__file__).resolve().parent.parent / "results" / "phase2"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print("device:", device, flush=True)


def load_bnci_subject(subject):
    X, y, metadata = MotorImagery().get_data(dataset=BNCI2014_001(), subjects=[subject])
    train_mask = metadata["session"] == "0train"
    test_mask = metadata["session"] == "1test"
    return X[train_mask], y[train_mask], X[test_mask], y[test_mask]


def load_zhou_subject(subject):
    X, y, metadata = MotorImagery().get_data(dataset=Zhou2016(), subjects=[subject])
    train_mask = metadata["session"] == "0"
    test_mask = metadata["session"].isin(["1", "2"])
    return X[train_mask], y[train_mask], X[test_mask], y[test_mask]


DATASETS = {
    "BNCI2014_001": {"subjects": list(range(1, 10)), "kind": "cross_session", "loader": load_bnci_subject},
    "Zhou2016": {"subjects": [1, 2, 3, 4], "kind": "cross_session", "loader": load_zhou_subject},
    "Weibo2014": {"subjects": list(range(1, 11)), "kind": "within_session", "dataset_cls": Weibo2014},
    "PhysionetMI": {"subjects": list(range(1, 110)), "kind": "within_session", "dataset_cls": PhysionetMI},
}


def run_subject(dataset_name, subject, loader):
    set_seed()
    X_train_full, y_train_full, X_test, y_test = loader(subject)

    classes = sorted(np.unique(y_train_full))
    class_to_idx = {c: i for i, c in enumerate(classes)}
    y_train_full = np.array([class_to_idx[c] for c in y_train_full])
    y_test = np.array([class_to_idx[c] for c in y_test])
    X_train_full = X_train_full.astype(np.float32)
    X_test = X_test.astype(np.float32)

    # held-out split off the training session for temperature scaling (Guo et al. 2017)
    X_train, X_val, y_train, y_val = train_test_split(
        X_train_full, y_train_full, test_size=0.2, stratify=y_train_full, random_state=42
    )

    mean, std = X_train.mean(), X_train.std()
    X_train = (X_train - mean) / std
    X_val = (X_val - mean) / std
    X_test_n = (X_test - mean) / std

    n_channels, n_times = X_train.shape[1], X_train.shape[2]
    model = train_eegnet(X_train, y_train, n_channels, n_times, len(classes), device)

    y_test_t = torch.from_numpy(y_test).long()

    # 1. uncalibrated softmax
    test_logits = get_logits(model, X_test_n, device)
    probs_uncal = torch.softmax(test_logits, dim=1)
    ece_uncal, bins_uncal = compute_ece(probs_uncal, y_test_t)
    acc_uncal = accuracy(probs_uncal, y_test_t)

    # 2. temperature scaling (T fit on held-out val split of the training session)
    val_logits = get_logits(model, X_val, device)
    y_val_t = torch.from_numpy(y_val).long()
    T = fit_temperature(val_logits, y_val_t)
    probs_temp = torch.softmax(test_logits / T, dim=1)
    ece_temp, bins_temp = compute_ece(probs_temp, y_test_t)
    acc_temp = accuracy(probs_temp, y_test_t)

    # 3. MC dropout
    probs_mc = mc_dropout_predict(model, X_test_n, device)
    ece_mc, bins_mc = compute_ece(probs_mc, y_test_t)
    acc_mc = accuracy(probs_mc, y_test_t)

    print(f"  [{dataset_name}] subject {subject}: n_train={len(X_train)} n_test={len(X_test)} "
          f"classes={classes} | uncal acc={acc_uncal:.3f} ece={ece_uncal:.3f} | "
          f"temp(T={T:.2f}) acc={acc_temp:.3f} ece={ece_temp:.3f} | "
          f"mc acc={acc_mc:.3f} ece={ece_mc:.3f}", flush=True)

    with open(RESULTS_DIR / f"{dataset_name}_subj{subject}_reliability.json", "w") as f:
        json.dump({"uncalibrated": bins_uncal, "temperature_scaling": bins_temp,
                    "mc_dropout": bins_mc, "temperature": T}, f, indent=2)

    return [
        {"dataset": dataset_name, "subject": subject, "method": "uncalibrated_softmax",
         "n_train": len(X_train), "n_test": len(X_test), "n_classes": len(classes),
         "accuracy": acc_uncal, "ece": ece_uncal},
        {"dataset": dataset_name, "subject": subject, "method": "temperature_scaling",
         "n_train": len(X_train), "n_test": len(X_test), "n_classes": len(classes),
         "accuracy": acc_temp, "ece": ece_temp, "temperature": T},
        {"dataset": dataset_name, "subject": subject, "method": "mc_dropout",
         "n_train": len(X_train), "n_test": len(X_test), "n_classes": len(classes),
         "accuracy": acc_mc, "ece": ece_mc},
    ]


def run_subject_within_session(dataset_name, subject, dataset_cls):
    """MOABB WithinSessionEvaluation: stratified 5-fold CV within the subject's
    single session, out-of-fold predictions pooled for accuracy/ECE/reliability.
    See PROGRESS.md, Blocker B1."""
    set_seed()
    X_full, y_full, _ = with_download_retries(
        lambda: MotorImagery().get_data(dataset=dataset_cls(), subjects=[subject])
    )
    X_full = X_full.astype(np.float32)

    classes = sorted(np.unique(y_full))
    class_to_idx = {c: i for i, c in enumerate(classes)}
    y_full = np.array([class_to_idx[c] for c in y_full])

    skf = StratifiedKFold(n_splits=N_FOLDS, shuffle=True, random_state=42)
    probs_uncal_folds, probs_temp_folds, probs_mc_folds, y_test_folds = [], [], [], []
    fold_n_train, temps = [], []

    for train_idx, test_idx in skf.split(X_full, y_full):
        X_train_full, y_train_full = X_full[train_idx], y_full[train_idx]
        X_test, y_test = X_full[test_idx], y_full[test_idx]

        X_train, X_val, y_train, y_val = train_test_split(
            X_train_full, y_train_full, test_size=0.2, stratify=y_train_full, random_state=42
        )

        mean, std = X_train.mean(), X_train.std()
        X_train_n = (X_train - mean) / std
        X_val_n = (X_val - mean) / std
        X_test_n = (X_test - mean) / std

        n_channels, n_times = X_train_n.shape[1], X_train_n.shape[2]
        model = train_eegnet(X_train_n, y_train, n_channels, n_times, len(classes), device)

        test_logits = get_logits(model, X_test_n, device)
        probs_uncal_folds.append(torch.softmax(test_logits, dim=1))

        val_logits = get_logits(model, X_val_n, device)
        T = fit_temperature(val_logits, torch.from_numpy(y_val).long())
        probs_temp_folds.append(torch.softmax(test_logits / T, dim=1))
        temps.append(T)

        probs_mc_folds.append(mc_dropout_predict(model, X_test_n, device))
        y_test_folds.append(torch.from_numpy(y_test).long())
        fold_n_train.append(len(X_train_n))

    probs_uncal = torch.cat(probs_uncal_folds)
    probs_temp = torch.cat(probs_temp_folds)
    probs_mc = torch.cat(probs_mc_folds)
    y_test_t = torch.cat(y_test_folds)

    ece_uncal, bins_uncal = compute_ece(probs_uncal, y_test_t)
    acc_uncal = accuracy(probs_uncal, y_test_t)
    ece_temp, bins_temp = compute_ece(probs_temp, y_test_t)
    acc_temp = accuracy(probs_temp, y_test_t)
    ece_mc, bins_mc = compute_ece(probs_mc, y_test_t)
    acc_mc = accuracy(probs_mc, y_test_t)
    T_mean = float(np.mean(temps))
    n_train_mean = int(round(np.mean(fold_n_train)))
    n_test_total = len(y_test_t)

    print(f"  [{dataset_name}] subject {subject}: within-session {N_FOLDS}-fold, "
          f"n_train~={n_train_mean} n_test(pooled OOF)={n_test_total} classes={classes} | "
          f"uncal acc={acc_uncal:.3f} ece={ece_uncal:.3f} | "
          f"temp(T~{T_mean:.2f}) acc={acc_temp:.3f} ece={ece_temp:.3f} | "
          f"mc acc={acc_mc:.3f} ece={ece_mc:.3f}", flush=True)

    with open(RESULTS_DIR / f"{dataset_name}_subj{subject}_reliability.json", "w") as f:
        json.dump({"uncalibrated": bins_uncal, "temperature_scaling": bins_temp,
                    "mc_dropout": bins_mc, "temperature": T_mean}, f, indent=2)

    return [
        {"dataset": dataset_name, "subject": subject, "method": "uncalibrated_softmax",
         "n_train": n_train_mean, "n_test": n_test_total, "n_classes": len(classes),
         "accuracy": acc_uncal, "ece": ece_uncal},
        {"dataset": dataset_name, "subject": subject, "method": "temperature_scaling",
         "n_train": n_train_mean, "n_test": n_test_total, "n_classes": len(classes),
         "accuracy": acc_temp, "ece": ece_temp, "temperature": T_mean},
        {"dataset": dataset_name, "subject": subject, "method": "mc_dropout",
         "n_train": n_train_mean, "n_test": n_test_total, "n_classes": len(classes),
         "accuracy": acc_mc, "ece": ece_mc},
    ]


if __name__ == "__main__":
    # Resumable at (dataset, subject) granularity and saved incrementally after
    # every subject, not just once at the end -- a mid-run crash (e.g. a
    # physionet.org timeout on some later subject) shouldn't lose already-
    # computed subjects' rows the way it did the first time this was run.
    CSV_PATH = RESULTS_DIR / "phase2_results.csv"
    existing_df = pd.read_csv(CSV_PATH) if CSV_PATH.exists() else pd.DataFrame()
    done_pairs = set(zip(existing_df["dataset"], existing_df["subject"])) if not existing_df.empty else set()
    all_rows = existing_df.to_dict("records") if not existing_df.empty else []

    for dataset_name, cfg in DATASETS.items():
        print(f"=== {dataset_name}: {len(cfg['subjects'])} subjects ({cfg['kind']}) ===", flush=True)
        for subject in cfg["subjects"]:
            if (dataset_name, subject) in done_pairs:
                continue
            if cfg["kind"] == "cross_session":
                subject_rows = run_subject(dataset_name, subject, cfg["loader"])
            else:
                subject_rows = run_subject_within_session(dataset_name, subject, cfg["dataset_cls"])
            all_rows.extend(subject_rows)
            pd.DataFrame(all_rows).to_csv(CSV_PATH, index=False)

    df = pd.DataFrame(all_rows)
    print(df.groupby(["dataset", "method"])[["accuracy", "ece"]].mean())
    print("saved to", CSV_PATH, flush=True)
