"""Recompute every conformal coverage / set-size number from the cached
per-trial probabilities (results/phase{4,6}[_harmonized]/probs/*.npz), with no
retraining. q_hat is always recomputed from val_probs / y_val; the q_hat stored
in the npz files came from the pre-fix quantile function and is never read.

Default: write the new numbers in place into phase4_results.csv, the conformal
rows of phase6_results.csv (accuracy / ECE rows untouched) and
results/native_vs_harmonized_summary.csv.

--legacy --out DIR: use the OLD (buggy) quantile instead and write to DIR, to
verify that the aggregation here reproduces the original CSVs. Nothing under results/ is touched.
"""
import argparse
import re
from pathlib import Path

import numpy as np
import pandas as pd

from common import conformal_quantile

ROOT = Path(__file__).resolve().parent.parent / "results"
ALPHA = 0.10
NAME_RE = re.compile(r"(.+?)_(EEGNet_EA|DBConformer|LaBraM_probe)_subj(\d+)_fold(\d+)\.npz")


def legacy_quantile(cal_scores, alpha):
    """The pre-fix function, kept only to validate the aggregation."""
    scores = np.asarray(cal_scores)
    n = len(scores)
    level = min(1.0, np.ceil((n + 1) * (1 - alpha)) / n)
    return float(np.quantile(scores, level, method="higher"))


def unit_stats(path, qfn):
    """Per (dataset, model, subject, fold) counts from one cached npz."""
    z = np.load(path)
    val_probs, y_val, test_probs, y_test = z["val_probs"], z["y_val"], z["test_probs"], z["y_test"]
    cal_scores = 1 - val_probs[np.arange(len(y_val)), y_val]
    q_hat = qfn(cal_scores, ALPHA)
    mask = test_probs >= (1 - q_hat)
    return {"n_test": len(y_test), "n_classes": test_probs.shape[1],
            "n_cal": len(y_val),
            "correct": int((test_probs.argmax(1) == y_test).sum()),
            "covered": int(mask[np.arange(len(y_test)), y_test].sum()),
            "size_sum": int(mask.sum())}


def collect(suffix, qfn):
    """All units for one setting ('' native, '_harmonized'). Returns a DataFrame."""
    rows = []
    for phase, models in ((4, ("EEGNet_EA", "DBConformer")), (6, ("LaBraM_probe",))):
        for p in sorted((ROOT / f"phase{phase}{suffix}" / "probs").glob("*.npz")):
            dataset, model, subj, fold = NAME_RE.fullmatch(p.name).groups()
            rows.append({"phase": phase, "dataset": dataset, "model": model,
                         "subject": int(subj), "fold": int(fold), **unit_stats(p, qfn)})
    return pd.DataFrame(rows)


def update_phase4_csv(units, csv_in):
    df = pd.read_csv(csv_in)
    u = units[units.phase == 4].groupby(["dataset", "model", "subject"]).agg(
        n_test=("n_test", "sum"), covered=("covered", "sum"), size_sum=("size_sum", "sum")).reset_index()
    m = df.merge(u, on=["dataset", "model", "subject"], how="left", suffixes=("", "_new"), validate="1:1")
    assert (m["n_test"] == m["n_test_new"]).all(), "n_test mismatch vs cache"
    df["empirical_coverage"] = (m["covered"] / m["n_test_new"]).to_numpy()
    df["avg_set_size"] = (m["size_sum"] / m["n_test_new"]).to_numpy()
    return df


def update_phase6_csv(units, csv_in):
    df = pd.read_csv(csv_in)
    u = units[units.phase == 6].set_index(["dataset", "subject", "fold"])
    is_conf = df["method"] == "conformal"
    keys = list(zip(df.loc[is_conf, "dataset"], df.loc[is_conf, "subject"], df.loc[is_conf, "fold"]))
    sel = u.loc[keys]
    assert (sel["n_test"].to_numpy() == df.loc[is_conf, "n_test"].to_numpy()).all(), "n_test mismatch vs cache"
    df.loc[is_conf, "empirical_coverage"] = (sel["covered"] / sel["n_test"]).to_numpy()
    df.loc[is_conf, "avg_set_size"] = (sel["size_sum"] / sel["n_test"]).to_numpy()
    return df


def summary_table(native, harm):
    """Same construction as the original native_vs_harmonized_summary.csv:
    per-subject (trial-pooled over folds) acc / cov / set size, then mean over subjects."""
    parts = []
    for tag, u in (("native", native), ("harmonized", harm)):
        g = u.groupby(["dataset", "model", "subject"])[["n_test", "correct", "covered", "size_sum"]].sum().reset_index()
        g["acc"], g["cov"], g["size"] = g.correct / g.n_test, g.covered / g.n_test, g.size_sum / g.n_test
        g["setting"] = tag
        parts.append(g)
    g = pd.concat(parts)
    return g.groupby(["dataset", "model", "setting"])[["acc", "cov", "size"]].mean().round(3).unstack("setting")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--legacy", action="store_true", help="use the old quantile (validation only; needs --out)")
    ap.add_argument("--out", type=Path, help="write outputs here instead of in place")
    args = ap.parse_args()
    assert not args.legacy or args.out, "--legacy must be combined with --out so results/ is never overwritten"
    qfn = legacy_quantile if args.legacy else conformal_quantile

    units = {s: collect(s, qfn) for s in ("", "_harmonized")}
    outputs = {}
    for suffix, u in units.items():
        outputs[ROOT / f"phase4{suffix}" / "phase4_results.csv"] = update_phase4_csv(u, ROOT / f"phase4{suffix}" / "phase4_results.csv")
        outputs[ROOT / f"phase6{suffix}" / "phase6_results.csv"] = update_phase6_csv(u, ROOT / f"phase6{suffix}" / "phase6_results.csv")
    summary = summary_table(units[""], units["_harmonized"])

    for path, df in outputs.items():
        dest = args.out / path.relative_to(ROOT) if args.out else path
        dest.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(dest, index=False)
        print("wrote", dest)
    dest = args.out / "native_vs_harmonized_summary.csv" if args.out else ROOT / "native_vs_harmonized_summary.csv"
    dest.parent.mkdir(parents=True, exist_ok=True)
    summary.to_csv(dest)
    print("wrote", dest)
