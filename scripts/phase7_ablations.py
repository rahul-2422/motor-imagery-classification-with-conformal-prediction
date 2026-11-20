"""Phase 7: four ablations, all built entirely on the cached per-trial
calibration/test probabilities from Phase 4 (results/phase4/probs/, EEGNet_EA
and DBConformer) and Phase 6 (results/phase6/probs/, LaBraM_probe) -- no
retraining, same as Phase 5. All three model families are covered throughout
(Phase 5's own abstain-to-command work predates Phase 6 and only had two;
ablation 4 here redoes that specific analysis at three discrete target levels
across all three, as its own Phase 7 deliverable rather than editing Phase 5's
already-logged output).

1. Calibration set size sensitivity: for each (dataset, model), subsample each
   subject/fold's own calibration (val) set down to a fraction of its actual
   size, recompute the conformal quantile, and measure coverage/set-size on
   that subject/fold's (untouched) test set. Fractions swept: 0.1-1.0.
2. Per-subject vs. pooled calibration: compare each subject's own quantile
   (what Phases 4-6 actually used) against a single quantile computed by
   pooling every subject's (and, for within-session datasets, every fold's)
   calibration scores together. Both give similar marginal coverage; the
   comparison is in the spread of *per-subject* coverage. Caveat: for
   EEGNet_EA and DBConformer (one model per subject) the pooled baseline mixes
   scores from different per-subject models, and the per-subject arm is plain
   per-subject split conformal; only for the shared LaBraM probe is it
   subject-conditional (Mondrian) calibration against pooling within one
   model. The "mondrian_*" column and file names are kept for compatibility.
3. Class imbalance sensitivity: per-class calibration support vs. per-class
   empirical coverage, pooled across subjects/folds. Directly motivated by
   PROGRESS.md, Blocker B2's finding that PhysionetMI's classes are naturally
   imbalanced (native MOABB pull, not a project choice).
4. Target coverage sweep (80/90/95%, i.e. alpha=0.20/0.10/0.05) and its effect
   on the abstain-to-command throughput/safety tradeoff, across all three
   model families and all four datasets.
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from common import conformal_quantile, RESULTS_SUFFIX

PHASE4_PROBS_DIR = Path(__file__).resolve().parent.parent / "results" / f"phase4{RESULTS_SUFFIX}" / "probs"
PHASE6_PROBS_DIR = Path(__file__).resolve().parent.parent / "results" / f"phase6{RESULTS_SUFFIX}" / "probs"
RESULTS_DIR = Path(__file__).resolve().parent.parent / "results" / f"phase7{RESULTS_SUFFIX}"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

MODELS = ("EEGNet_EA", "DBConformer", "LaBraM_probe")
ALL_DATASETS = {
    "BNCI2014_001": {"subjects": list(range(1, 10)), "n_folds": 1},
    "Zhou2016": {"subjects": [1, 2, 3, 4], "n_folds": 1},
    "Weibo2014": {"subjects": list(range(1, 11)), "n_folds": 5},
    "PhysionetMI": {"subjects": list(range(1, 110)), "n_folds": 5},
}
ALPHA = 0.10
RNG_SEED = 42


def npz_path(dataset, model, subject, fold):
    d = PHASE6_PROBS_DIR if model == "LaBraM_probe" else PHASE4_PROBS_DIR
    return d / f"{dataset}_{model}_subj{subject}_fold{fold}.npz"


def load_npz(dataset, model, subject, fold):
    return np.load(npz_path(dataset, model, subject, fold))


def all_units(dataset):
    """Yields (subject, fold) pairs for a dataset."""
    cfg = ALL_DATASETS[dataset]
    for subject in cfg["subjects"]:
        for fold in range(cfg["n_folds"]):
            yield subject, fold


# ---------------------------------------------------------------------------
# Ablation 1: calibration set size sensitivity
# ---------------------------------------------------------------------------

CAL_FRACTIONS = [0.1, 0.2, 0.4, 0.6, 0.8, 1.0]


def ablation1():
    rng = np.random.default_rng(RNG_SEED)
    rows = []
    for dataset in ALL_DATASETS:
        for model in MODELS:
            for frac in CAL_FRACTIONS:
                covered, set_sizes, cal_sizes = [], [], []
                for subject, fold in all_units(dataset):
                    d = load_npz(dataset, model, subject, fold)
                    val_probs, y_val = d["val_probs"], d["y_val"]
                    test_probs, y_test = d["test_probs"], d["y_test"]
                    n_val = len(y_val)
                    n_sub = max(5, int(round(frac * n_val)))
                    n_sub = min(n_sub, n_val)
                    idx = rng.choice(n_val, size=n_sub, replace=False)
                    cal_scores = 1 - val_probs[idx, y_val[idx]]
                    q_hat = conformal_quantile(cal_scores, ALPHA)
                    mask = test_probs >= (1 - q_hat)
                    covered.extend(mask[np.arange(len(y_test)), y_test].tolist())
                    set_sizes.extend(mask.sum(axis=1).tolist())
                    cal_sizes.append(n_sub)
                rows.append({"dataset": dataset, "model": model, "cal_fraction": frac,
                             "mean_cal_size": float(np.mean(cal_sizes)),
                             "empirical_coverage": float(np.mean(covered)),
                             "avg_set_size": float(np.mean(set_sizes))})
    df = pd.DataFrame(rows)
    df.to_csv(RESULTS_DIR / "ablation1_calibration_size.csv", index=False)

    fig, axes = plt.subplots(1, 2, figsize=(14, 5.5))
    for dataset in ALL_DATASETS:
        for model in MODELS:
            sub = df[(df["dataset"] == dataset) & (df["model"] == model)].sort_values("cal_fraction")
            label = f"{dataset}/{model}"
            axes[0].plot(sub["cal_fraction"], sub["empirical_coverage"], marker="o", markersize=3,
                         label=label, alpha=0.7)
            axes[1].plot(sub["cal_fraction"], sub["avg_set_size"], marker="o", markersize=3,
                         label=label, alpha=0.7)
    axes[0].axhline(1 - ALPHA, linestyle="--", color="gray", label="target")
    axes[0].set_xlabel("calibration set fraction")
    axes[0].set_ylabel("empirical coverage")
    axes[0].set_title("Coverage vs. calibration set size")
    axes[1].set_xlabel("calibration set fraction")
    axes[1].set_ylabel("avg prediction set size")
    axes[1].set_title("Set size vs. calibration set size")
    fig.tight_layout()
    fig.savefig(RESULTS_DIR / "ablation1_calibration_size.png", dpi=150)
    plt.close(fig)
    print("ablation1 saved", flush=True)
    return df


# ---------------------------------------------------------------------------
# Ablation 2: per-subject vs. pooled calibration (see module docstring caveat)
# ---------------------------------------------------------------------------

def ablation2():
    rows = []
    for dataset in ALL_DATASETS:
        for model in MODELS:
            # Pooled: one quantile from every subject/fold's calibration scores together.
            pooled_cal_scores = []
            per_unit = {}
            for subject, fold in all_units(dataset):
                d = load_npz(dataset, model, subject, fold)
                val_probs, y_val = d["val_probs"], d["y_val"]
                test_probs, y_test = d["test_probs"], d["y_test"]
                cal_scores = 1 - val_probs[np.arange(len(y_val)), y_val]
                pooled_cal_scores.append(cal_scores)
                per_unit.setdefault(subject, []).append((cal_scores, test_probs, y_test))
            pooled_cal_scores = np.concatenate(pooled_cal_scores)
            q_hat_pooled = conformal_quantile(pooled_cal_scores, ALPHA)

            for subject, folds in per_unit.items():
                mondrian_covered, pooled_covered = [], []
                for cal_scores, test_probs, y_test in folds:
                    q_hat_mondrian = conformal_quantile(cal_scores, ALPHA)
                    mask_m = test_probs >= (1 - q_hat_mondrian)
                    mask_p = test_probs >= (1 - q_hat_pooled)
                    mondrian_covered.extend(mask_m[np.arange(len(y_test)), y_test].tolist())
                    pooled_covered.extend(mask_p[np.arange(len(y_test)), y_test].tolist())
                rows.append({"dataset": dataset, "model": model, "subject": subject,
                             "mondrian_coverage": float(np.mean(mondrian_covered)),
                             "pooled_coverage": float(np.mean(pooled_covered))})
    df = pd.DataFrame(rows)
    df.to_csv(RESULTS_DIR / "ablation2_mondrian_vs_pooled.csv", index=False)

    summary = df.groupby(["dataset", "model"]).agg(
        mondrian_mean=("mondrian_coverage", "mean"), mondrian_std=("mondrian_coverage", "std"),
        pooled_mean=("pooled_coverage", "mean"), pooled_std=("pooled_coverage", "std"),
    ).reset_index()
    summary.to_csv(RESULTS_DIR / "ablation2_summary.csv", index=False)

    fig, axes = plt.subplots(2, 2, figsize=(12, 10), sharex=True, sharey=True)
    for ax, dataset in zip(axes.flat, ALL_DATASETS):
        sub = df[df["dataset"] == dataset]
        positions, labels, data = [], [], []
        for i, model in enumerate(MODELS):
            m = sub[sub["model"] == model]
            data.append(m["mondrian_coverage"].values)
            data.append(m["pooled_coverage"].values)
            labels += [f"{model}\nper-subject", f"{model}\npooled"]
            positions += [i * 2 + 1, i * 2 + 2]
        ax.boxplot(data, positions=positions, widths=0.7)
        ax.set_xticks(positions)
        ax.set_xticklabels(labels, fontsize=7, rotation=45, ha="right")
        ax.axhline(1 - ALPHA, linestyle="--", color="gray")
        ax.set_title(dataset)
        ax.set_ylabel("per-subject coverage")
    fig.suptitle("Per-subject coverage spread: per-subject vs. pooled calibration")
    fig.tight_layout()
    fig.savefig(RESULTS_DIR / "ablation2_mondrian_vs_pooled.png", dpi=150)
    plt.close(fig)
    print("ablation2 saved", flush=True)
    return df, summary


# ---------------------------------------------------------------------------
# Ablation 3: class imbalance sensitivity
# ---------------------------------------------------------------------------

def ablation3():
    rows = []
    for dataset in ALL_DATASETS:
        for model in MODELS:
            cal_class_counts = {}
            test_class_covered = {}
            test_class_setsize = {}
            for subject, fold in all_units(dataset):
                d = load_npz(dataset, model, subject, fold)
                val_probs, y_val = d["val_probs"], d["y_val"]
                test_probs, y_test = d["test_probs"], d["y_test"]
                cal_scores = 1 - val_probs[np.arange(len(y_val)), y_val]
                q_hat = conformal_quantile(cal_scores, ALPHA)
                mask = test_probs >= (1 - q_hat)
                covered = mask[np.arange(len(y_test)), y_test]
                set_sizes = mask.sum(axis=1)

                for c in y_val:
                    cal_class_counts[int(c)] = cal_class_counts.get(int(c), 0) + 1
                for c, cov, sz in zip(y_test, covered, set_sizes):
                    c = int(c)
                    test_class_covered.setdefault(c, []).append(bool(cov))
                    test_class_setsize.setdefault(c, []).append(int(sz))

            total_cal = sum(cal_class_counts.values())
            for c in sorted(test_class_covered):
                rows.append({
                    "dataset": dataset, "model": model, "class": c,
                    "cal_support": cal_class_counts.get(c, 0),
                    "cal_frequency": cal_class_counts.get(c, 0) / total_cal if total_cal else float("nan"),
                    "test_n": len(test_class_covered[c]),
                    "empirical_coverage": float(np.mean(test_class_covered[c])),
                    "avg_set_size": float(np.mean(test_class_setsize[c])),
                })
    df = pd.DataFrame(rows)
    df.to_csv(RESULTS_DIR / "ablation3_class_imbalance.csv", index=False)

    fig, axes = plt.subplots(2, 2, figsize=(12, 10))
    for ax, dataset in zip(axes.flat, ALL_DATASETS):
        sub = df[df["dataset"] == dataset]
        for model in MODELS:
            m = sub[sub["model"] == model]
            ax.scatter(m["cal_frequency"], m["empirical_coverage"], label=model, alpha=0.7)
        ax.axhline(1 - ALPHA, linestyle="--", color="gray")
        ax.set_title(dataset)
        ax.set_xlabel("class frequency in calibration set")
        ax.set_ylabel("per-class empirical coverage")
        ax.legend(fontsize=7)
    fig.suptitle("Class imbalance vs. per-class conformal coverage")
    fig.tight_layout()
    fig.savefig(RESULTS_DIR / "ablation3_class_imbalance.png", dpi=150)
    plt.close(fig)
    print("ablation3 saved", flush=True)
    return df


# ---------------------------------------------------------------------------
# Ablation 4: target coverage sweep (80/90/95%) and abstain-to-command effect
# ---------------------------------------------------------------------------

COVERAGE_LEVELS = {0.80: 0.20, 0.90: 0.10, 0.95: 0.05}  # target_coverage -> alpha


def curve_point(dataset, model, alpha):
    fired, correct_given_fired, covered_all = [], [], []
    for subject, fold in all_units(dataset):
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
    return throughput, safety, overall_coverage, int(np.sum(fired))


def ablation4():
    rows = []
    for dataset in ALL_DATASETS:
        for model in MODELS:
            for target_cov, alpha in COVERAGE_LEVELS.items():
                throughput, safety, overall_coverage, n_fired = curve_point(dataset, model, alpha)
                rows.append({"dataset": dataset, "model": model, "target_coverage": target_cov,
                             "alpha": alpha, "throughput": throughput, "n_fired": n_fired, "safety": safety,
                             "overall_coverage": overall_coverage})
    df = pd.DataFrame(rows)
    df.to_csv(RESULTS_DIR / "ablation4_coverage_sweep.csv", index=False)

    fig, axes = plt.subplots(2, 2, figsize=(12, 10))
    for ax, dataset in zip(axes.flat, ALL_DATASETS):
        sub = df[df["dataset"] == dataset]
        width = 0.25
        levels = sorted(COVERAGE_LEVELS)
        x = np.arange(len(levels))
        for i, model in enumerate(MODELS):
            m = sub[sub["model"] == model].set_index("target_coverage").loc[levels]
            ax.bar(x + (i - 1) * width, m["throughput"], width=width, label=model)
        ax.set_xticks(x)
        ax.set_xticklabels([f"{int(l * 100)}%" for l in levels])
        ax.set_xlabel("target coverage")
        ax.set_ylabel("throughput (fraction firing a command)")
        ax.set_title(dataset)
        ax.legend(fontsize=7)
    fig.suptitle("Throughput at 80/90/95% target coverage, by architecture")
    fig.tight_layout()
    fig.savefig(RESULTS_DIR / "ablation4_coverage_sweep.png", dpi=150)
    plt.close(fig)
    print("ablation4 saved", flush=True)
    return df


if __name__ == "__main__":
    ablation1()
    ablation2()
    ablation3()
    ablation4()
    print("Phase 7 ablations complete.", flush=True)
