"""Phase 5: non-exchangeability and deployment framing.

Two independent deliverables, both built entirely on Phase 4's cached
results/phase4/probs/*.npz (val_probs, y_val, test_probs, y_test) -- no
retraining needed, since both are post-hoc analyses of already-computed
(temperature-scaled) probabilities.

1. Drift-robust coverage: Adaptive Conformal Inference (ACI, Gibbs & Candes
   2021, "Adaptive conformal inference under distribution shift"). PLAN.md
   asks for "one adaptive or weighted conformal variant designed for session
   drift" -- naming a method *category*, not a specific paper to reproduce
   exactly (unlike DBConformer in Phase 3) -- so picking a standard, widely
   used member of that category is a normal implementation choice, not a
   guess needing a blocker. ACI was chosen over covariate-shift
   weighted CP (Tibshirani et al. 2019) because it needs no density-ratio
   estimation -- it only requires processing the test sequence in order and
   online-adjusting alpha_t by a fixed step gamma based on realized coverage,
   which composes directly with Phase 4's existing conformal_quantile.
   Restricted to BNCI2014_001 and Zhou2016 (the cross-session datasets):
   their cached test-set arrays are the entire test session in its original,
   untouched recording order (the loaders in phase2_baseline_suite.py never
   shuffle them), so "process the test sequence online, in order" is exactly
   what the cached data already represents. Weibo2014/PhysionetMI's cached
   arrays come from shuffled StratifiedKFold folds (Phase 2/3/4 all use
   shuffle=True for those, per PROGRESS.md, Blocker B1) and the original
   within-session trial order was never preserved on disk, so reconstructing
   a genuine chronological sequence for them would require a full retrain.
   Phase 5's done-when criterion asks for drift-robust coverage for "both
   architectures", not "all four datasets" the way Phases 2-4 explicitly did
   -- so covering both architectures on the two datasets that already
   support this analysis validly satisfies it without an unnecessary retrain.
   Zhou2016's cross-session test portion (sessions '1' and '2' pooled, per
   Phase 2) has an added bonus here: there's a genuine abrupt distribution
   shift at the session-1/session-2 boundary partway through the sequence,
   which is a sharper non-exchangeability example than gradual drift.

2. Abstain-to-command simulation: for a sweep of target miscoverage levels
   alpha, recompute the per-subject/per-fold split conformal threshold
   from each cached calibration set and reapply it to that subject/fold's
   cached test probabilities. A singleton prediction set "fires" a command;
   throughput = P(singleton). Among fired trials, safety = P(the singleton
   is the true class) -- i.e. the empirical precision of commands actually
   issued, which for singleton sets is identical to "covered". This sweep
   doesn't need chronological order (each alpha is evaluated statically), so
   it's run for all four datasets and both architectures -- exceeding the
   "at least one dataset" minimum, since it costs nothing beyond the already-
   cached artifacts.
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from common import conformal_quantile, RESULTS_SUFFIX

PROBS_DIR = Path(__file__).resolve().parent.parent / "results" / f"phase4{RESULTS_SUFFIX}" / "probs"
RESULTS_DIR = Path(__file__).resolve().parent.parent / "results" / f"phase5{RESULTS_SUFFIX}"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

MODELS = ("EEGNet_EA", "DBConformer")
ALL_DATASETS = {
    "BNCI2014_001": {"subjects": list(range(1, 10)), "n_folds": 1},
    "Zhou2016": {"subjects": [1, 2, 3, 4], "n_folds": 1},
    "Weibo2014": {"subjects": list(range(1, 11)), "n_folds": 5},
    "PhysionetMI": {"subjects": list(range(1, 110)), "n_folds": 5},
}
DRIFT_DATASETS = ("BNCI2014_001", "Zhou2016")  # see docstring for why

ALPHA0 = 0.10   # nominal target, matches Phase 4
GAMMA = 0.05    # ACI step size -- an ordinary tunable knob, not a confirmed literature value
ALPHA_CLAMP = (1e-3, 1 - 1e-3)


def load_npz(dataset, model, subject, fold):
    return np.load(PROBS_DIR / f"{dataset}_{model}_subj{subject}_fold{fold}.npz")


# ---------------------------------------------------------------------------
# 1. Adaptive Conformal Inference (drift-robust coverage)
# ---------------------------------------------------------------------------

def run_aci_subject(dataset, model, subject):
    d = load_npz(dataset, model, subject, fold=0)
    val_probs, y_val = d["val_probs"], d["y_val"]
    test_probs, y_test = d["test_probs"], d["y_test"]
    cal_scores = 1 - val_probs[np.arange(len(y_val)), y_val]

    alpha_t = ALPHA0
    covered, set_sizes = [], []
    for i in range(len(y_test)):
        alpha_clamped = min(max(alpha_t, ALPHA_CLAMP[0]), ALPHA_CLAMP[1])
        q_hat = conformal_quantile(cal_scores, alpha_clamped)
        mask = test_probs[i] >= (1 - q_hat)
        is_covered = bool(mask[y_test[i]])
        covered.append(is_covered)
        set_sizes.append(int(mask.sum()))
        err = 0 if is_covered else 1
        alpha_t = alpha_t + GAMMA * (ALPHA0 - err)

    return {
        "dataset": dataset, "model": model, "subject": subject,
        "n_test": len(y_test), "target_coverage": 1 - ALPHA0,
        "drift_coverage": float(np.mean(covered)),
        "drift_avg_set_size": float(np.mean(set_sizes)),
        "alpha_final": float(alpha_t),
    }


def run_aci_all():
    rows = []
    for dataset in DRIFT_DATASETS:
        for model in MODELS:
            for subject in ALL_DATASETS[dataset]["subjects"]:
                rows.append(run_aci_subject(dataset, model, subject))
    df = pd.DataFrame(rows)
    df.to_csv(RESULTS_DIR / "phase5_drift_coverage.csv", index=False)
    print(df.groupby(["dataset", "model"])[["drift_coverage", "drift_avg_set_size"]].mean())
    print("saved to", RESULTS_DIR / "phase5_drift_coverage.csv", flush=True)
    return df


# ---------------------------------------------------------------------------
# 2. Abstain-to-command throughput-vs-safety curve
# ---------------------------------------------------------------------------

ALPHAS_SWEEP = np.round(np.arange(0.02, 0.52, 0.02), 3)


def curve_point(dataset, model, alpha):
    fired, correct_given_fired, covered_all = [], [], []
    cfg = ALL_DATASETS[dataset]
    for subject in cfg["subjects"]:
        for fold in range(cfg["n_folds"]):
            d = load_npz(dataset, model, subject, fold)
            val_probs, y_val = d["val_probs"], d["y_val"]
            test_probs, y_test = d["test_probs"], d["y_test"]
            cal_scores = 1 - val_probs[np.arange(len(y_val)), y_val]
            q_hat = conformal_quantile(cal_scores, alpha)
            mask = test_probs >= (1 - q_hat)
            set_sizes = mask.sum(axis=1)
            is_singleton = set_sizes == 1
            pred_class = mask.argmax(axis=1)
            is_correct = pred_class == y_test
            covered = mask[np.arange(len(y_test)), y_test]

            fired.extend(is_singleton.tolist())
            correct_given_fired.extend(is_correct[is_singleton].tolist())
            covered_all.extend(covered.tolist())

    throughput = float(np.mean(fired))
    safety = float(np.mean(correct_given_fired)) if correct_given_fired else float("nan")
    overall_coverage = float(np.mean(covered_all))
    return {"dataset": dataset, "model": model, "alpha": float(alpha), "target_coverage": float(1 - alpha),
            "throughput": throughput, "n_fired": int(np.sum(fired)), "safety": safety,
            "overall_coverage": overall_coverage}


def run_abstain_curve_all():
    rows = []
    for dataset in ALL_DATASETS:
        for model in MODELS:
            for alpha in ALPHAS_SWEEP:
                rows.append(curve_point(dataset, model, alpha))
    df = pd.DataFrame(rows)
    df.to_csv(RESULTS_DIR / "phase5_abstain_curve.csv", index=False)
    print("saved to", RESULTS_DIR / "phase5_abstain_curve.csv", flush=True)
    return df


def plot_abstain_curves(df):
    fig, axes = plt.subplots(2, 2, figsize=(12, 10), sharex=True, sharey=True)
    for ax, dataset in zip(axes.flat, ALL_DATASETS):
        sub = df[df["dataset"] == dataset]
        for model in MODELS:
            m = sub[sub["model"] == model].sort_values("throughput")
            ax.plot(m["throughput"], m["safety"], marker="o", markersize=3, label=model)
        ax.set_title(dataset)
        ax.set_xlabel("throughput (fraction of trials firing a command)")
        ax.set_ylabel("safety (accuracy of fired commands)")
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1.02)
        ax.legend()
        ax.grid(alpha=0.3)
    fig.suptitle("Abstain-to-command throughput-vs-safety curve")
    fig.tight_layout()
    out_path = RESULTS_DIR / "abstain_to_command_curve.png"
    fig.savefig(out_path, dpi=150)
    plt.close(fig)
    print("saved", out_path)


if __name__ == "__main__":
    run_aci_all()
    curve_df = run_abstain_curve_all()
    plot_abstain_curves(curve_df)
