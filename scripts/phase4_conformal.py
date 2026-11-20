"""Phase 4: per-subject split conformal prediction on top of EEGNet and the
transformer, across all four datasets. (EEGNet_EA and DBConformer are one model
per subject, so this is plain per-subject split conformal, not Mondrian
calibration, which needs one shared model calibrated per group.)

Design decisions (no blocker needed -- these don't affect the
validity of split CP's coverage guarantee, only implementation detail):

- "EEGNet" here means Phase 3's EEGNet_EA, not Phase 2's original (non-EA)
  EEGNet. Reusing Phase 2's non-EA numbers would reintroduce exactly the
  preprocessing confound PROGRESS.md, Blocker B3 flagged -- both architectures
  need matched preprocessing for a fair conformal comparison too.
- Nonconformity score: the standard LAC score s(x,y) = 1 - p_hat(y|x), the
  textbook split conformal classification baseline (Vovk/Gammerman/Shafer;
  Sadinle et al. 2019). PLAN.md names the method ("split conformal
  prediction with Mondrian calibration") without pointing to a specific paper
  requiring exact reproduction, unlike DBConformer -- so this is a standard
  implementation choice, not a guessed methodological one.
- p_hat = temperature-scaled softmax (the best-calibrated baseline already
  established in Phase 2/3). This only affects prediction-set efficiency, not
  coverage validity, which holds for split CP regardless of the underlying
  score function.
- Calibration set = the same held-out val split already carved out for
  temperature scaling in Phase 2/3 (20% of the training partition). The
  temperature is fitted on the same split used for conformal calibration, so
  calibration and test scores are not strictly exchangeable; the effect is
  expected to be small (one parameter) but is not quantified.
- Per-subject split conformal (PLAN.md's "Mondrian calibration, stratified
  by subject"; for these two model families it is per-subject split conformal,
  since there is one model per subject): since every subject (and,
  for within-session datasets, every fold) already gets its own independently
  trained model, per-subject/per-fold calibration is the natural granularity
  here -- each fold computes its own quantile from its own val split, applied
  only to its own test portion; folds' resulting coverage/set-size arrays are
  then pooled for the subject-level number (matching Phase 2/3's OOF pooling).
- Target coverage: 90% (alpha=0.10), the standard default and the one number
  Phase 4's done-when criterion needs. The 80/90/95% sweep is explicitly
  Phase 7's ablation, not required here.

Retrains EEGNet_EA and DBConformer from scratch (Phase 3 didn't persist raw
per-trial probabilities, only aggregated calibration bins, so there's nothing
to reuse) -- but this time saves raw val/test probabilities per
(dataset, model, subject, fold) to results/phase4/probs/, so Phase 7's
ablations (which need to recompute quantiles under different settings) won't
require training a third time.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from sklearn.model_selection import train_test_split

from common import (
    set_seed, train_eegnet, get_logits, fit_temperature, conformal_quantile, conformal_set_mask,
    RESULTS_SUFFIX, ONLY_DATASET, SHARD_I, SHARD_N, RUN_TAG,
)
from phase3_transformer_baseline import get_raw_splits, train_dbconformer, MODEL_NAMES
from phase2_baseline_suite import DATASETS
from vendor.dbconformer.ea import EA

RESULTS_DIR = Path(__file__).resolve().parent.parent / "results" / f"phase4{RESULTS_SUFFIX}"
PROBS_DIR = RESULTS_DIR / "probs"
PROBS_DIR.mkdir(parents=True, exist_ok=True)

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print("device:", device, flush=True)

ALPHA = 0.10  # 90% target coverage


def run_subject(dataset_name, subject, cfg):
    set_seed()
    splits, n_classes = get_raw_splits(dataset_name, subject, cfg)

    per_model = {name: {"covered": [], "set_size": []} for name in MODEL_NAMES}

    for fold_idx, (X_train_full, y_train_full, X_test, y_test) in enumerate(splits):
        X_train_full_ea = EA(X_train_full.astype(np.float64)).astype(np.float32)
        X_test_ea = EA(X_test.astype(np.float64)).astype(np.float32)

        X_train, X_val, y_train, y_val = train_test_split(
            X_train_full_ea, y_train_full, test_size=0.2, stratify=y_train_full, random_state=42
        )
        n_channels, n_times = X_train.shape[1], X_train.shape[2]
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
            val_logits = get_logits(model, X_val, device)
            T = fit_temperature(val_logits, y_val_t)
            probs_val = torch.softmax(val_logits / T, dim=1)
            probs_test = torch.softmax(test_logits / T, dim=1)

            cal_scores = 1 - probs_val[torch.arange(len(y_val_t)), y_val_t].numpy()
            q_hat = conformal_quantile(cal_scores, ALPHA)
            set_mask = conformal_set_mask(probs_test, q_hat)
            covered = set_mask[torch.arange(len(y_test_t)), y_test_t]
            set_sizes = set_mask.sum(dim=1)

            per_model[model_name]["covered"].append(covered)
            per_model[model_name]["set_size"].append(set_sizes)

            np.savez(PROBS_DIR / f"{dataset_name}_{model_name}_subj{subject}_fold{fold_idx}.npz",
                     val_probs=probs_val.numpy(), y_val=y_val,
                     test_probs=probs_test.numpy(), y_test=y_test,
                     T=T, q_hat=q_hat, alpha=ALPHA)

    rows = []
    for model_name, res in per_model.items():
        covered = torch.cat(res["covered"]).float()
        set_size = torch.cat(res["set_size"]).float()
        empirical_coverage = covered.mean().item()
        avg_set_size = set_size.mean().item()
        n_test_total = len(covered)

        print(f"  [{dataset_name}] subject {subject} [{model_name}]: target_coverage={1 - ALPHA:.2f} "
              f"empirical_coverage={empirical_coverage:.3f} avg_set_size={avg_set_size:.2f} "
              f"n_test={n_test_total}", flush=True)

        rows.append({
            "dataset": dataset_name, "model": model_name, "subject": subject,
            "target_coverage": 1 - ALPHA, "n_test": n_test_total, "n_classes": n_classes,
            "empirical_coverage": empirical_coverage, "avg_set_size": avg_set_size,
        })
    return rows


if __name__ == "__main__":
    CSV_PATH = RESULTS_DIR / f"phase4_results{RUN_TAG}.csv"
    existing_df = pd.read_csv(CSV_PATH) if CSV_PATH.exists() else pd.DataFrame()
    done_pairs = set(zip(existing_df["dataset"], existing_df["subject"])) if not existing_df.empty else set()
    all_rows = existing_df.to_dict("records") if not existing_df.empty else []

    for dataset_name, cfg in DATASETS.items():
        if ONLY_DATASET and dataset_name != ONLY_DATASET:
            continue
        print(f"=== {dataset_name}: {len(cfg['subjects'])} subjects ({cfg['kind']}) ===", flush=True)
        for i, subject in enumerate(cfg["subjects"]):
            if i % SHARD_N != SHARD_I or (dataset_name, subject) in done_pairs:
                continue
            subject_rows = run_subject(dataset_name, subject, cfg)
            all_rows.extend(subject_rows)
            pd.DataFrame(all_rows).to_csv(CSV_PATH, index=False)

    df = pd.DataFrame(all_rows)
    print(df.groupby(["dataset", "model"])[["empirical_coverage", "avg_set_size"]].mean())
    print("saved to", CSV_PATH, flush=True)
