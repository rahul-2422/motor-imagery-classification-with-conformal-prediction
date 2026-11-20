"""Writes reports/post_fix_checks.md.
Report only: reads cached probabilities and the recomputed CSVs; changes nothing.
Run after recompute_conformal_from_cache.py and the phase 5 / 7 reruns. Needs `tabulate` (pandas to_markdown)."""
from pathlib import Path

import numpy as np
import pandas as pd

import phase5_drift_and_abstain as p5
from common import conformal_quantile
from recompute_conformal_from_cache import collect

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "results"
OUT = ROOT / "reports" / "post_fix_checks.md"
ALPHA = 0.10
SETTINGS = (("native", ""), ("harmonized", "_harmonized"))
DATASETS = ["BNCI2014_001", "Zhou2016", "Weibo2014", "PhysionetMI"]
MODELS = ["EEGNet_EA", "DBConformer", "LaBraM_probe"]
rng = np.random.default_rng(0)
out = []


def section(title):
    out.append(f"\n## {title}\n")


def table(df, **kw):
    out.append(df.to_markdown(**kw) + "\n")


units = {tag: collect(suf, conformal_quantile) for tag, suf in SETTINGS}
subj = {}
for tag, u in units.items():
    g = u.groupby(["dataset", "model", "subject"])[["n_test", "covered", "size_sum"]].sum().reset_index()
    g["cov"] = g.covered / g.n_test
    subj[tag] = g

out.append("# Post-fix checks (conformal threshold fix, recomputed from cache)\n\nNumbers only. alpha = 0.10, target coverage 0.90.")

# 1 ---------------------------------------------------------------------------
section("1. Subject-level coverage below 0.90 (C1)")
rows, lists = [], []
for tag, g in subj.items():
    for (d, m), s in g.groupby(["dataset", "model"]):
        low = s[s["cov"] < 0.90]
        rows.append({"setting": tag, "dataset": d, "model": m, "n_subjects": len(s), "n_below_0.90": len(low),
                     "min_cov": round(s["cov"].min(), 3)})
        lists += [f"- {tag} {d} {m} subject {int(r.subject)}: {r['cov']:.3f}" for _, r in low.iterrows()]
table(pd.DataFrame(rows), index=False)
out.append("Subjects below 0.90:\n\n" + "\n".join(lists) + "\n")

# 2 ---------------------------------------------------------------------------
section("2. Theory vs observed under exchangeability (Beta-binomial)")
out.append("Per fold: coverage prob U ~ Beta(k, n_cal + 1 - k), k = ceil((n_cal+1)(1-alpha)); U = 1 if k > n_cal. "
           "Covered count ~ Binomial(n_test, U). Subject coverage pools folds. 20,000 draws, actual per-fold "
           "n_cal and n_test from the npz files. Expected mean = mean over subjects.\n")
S = 20_000
rows = []
for tag, u in units.items():
    for (d, m), um in u.groupby(["dataset", "model"]):
        exp_mean, exp_low, obs = [], 0.0, subj[tag].query("dataset == @d and model == @m")
        for s, us in um.groupby("subject"):
            tot = us.n_test.sum()
            cov_sum = np.zeros(S)
            exp_cov = 0.0
            for _, r in us.iterrows():
                k = int(np.ceil(round((r.n_cal + 1) * (1 - ALPHA), 9)))
                if k > r.n_cal:
                    U, eu = np.ones(S), 1.0
                else:
                    U, eu = rng.beta(k, r.n_cal + 1 - k, S), k / (r.n_cal + 1)
                cov_sum += rng.binomial(int(r.n_test), U)
                exp_cov += r.n_test * eu
            exp_mean.append(exp_cov / tot)
            exp_low += float(np.mean(cov_sum / tot < 0.90))
        rows.append({"setting": tag, "dataset": d, "model": m, "mean_n_cal": round(um.n_cal.mean(), 1),
                     "expected_mean_cov": round(float(np.mean(exp_mean)), 3),
                     "observed_mean_cov": round(obs["cov"].mean(), 3),
                     "expected_n_below_0.90": round(exp_low, 1),
                     "observed_n_below_0.90": int((obs["cov"] < 0.90).sum()), "n_subjects": len(obs)})
table(pd.DataFrame(rows), index=False)

# 3 ---------------------------------------------------------------------------
section("3. Ablation 2 after the fix, per cell (C2)")
for tag, suf in SETTINGS:
    a2 = pd.read_csv(RES / f"phase7{suf}" / "ablation2_mondrian_vs_pooled.csv")
    r = a2.groupby(["dataset", "model"]).agg(
        sub_mean=("mondrian_coverage", "mean"), sub_sd=("mondrian_coverage", "std"),
        sub_min=("mondrian_coverage", "min"), sub_max=("mondrian_coverage", "max"),
        pool_mean=("pooled_coverage", "mean"), pool_sd=("pooled_coverage", "std"),
        pool_min=("pooled_coverage", "min"), pool_max=("pooled_coverage", "max")).reset_index()
    out.append(f"**{tag}** (sub = per-subject calibration, pool = pooled calibration)\n")
    table(r.round(3), index=False)
    closer_sub = int((abs(r.sub_mean - 0.9) < abs(r.pool_mean - 0.9)).sum())
    out.append(f"- (a) mean closer to 0.90: per-subject {closer_sub}, pooled {len(r) - closer_sub} of {len(r)}\n"
               f"- (b) smaller SD: per-subject {int((r.sub_sd < r.pool_sd).sum())}, pooled {int((r.pool_sd < r.sub_sd).sum())} of {len(r)}\n"
               f"- (c) mean below 0.90: per-subject {int((r.sub_mean < 0.9).sum())}, pooled {int((r.pool_mean < 0.9).sum())} of {len(r)}\n")

# 4 ---------------------------------------------------------------------------
section("4. Ablation 1: minimum calibration size per fraction (validity minimum n >= 9 at alpha 0.10)")
rows = []
for tag, u in units.items():
    for d in DATASETS:
        nv = u[u.dataset == d].n_cal
        for f in (0.1, 0.2, 0.4, 0.6, 0.8, 1.0):
            n_sub = np.minimum(np.maximum(5, np.round(f * nv).astype(int)), nv)
            rows.append({"setting": tag, "dataset": d, "fraction": f, "min_n_cal": int(n_sub.min()),
                         "frac_units_n<9": round(float((n_sub < 9).mean()), 3),
                         "below_validity_min": bool(n_sub.min() < 9)})
table(pd.DataFrame(rows), index=False)

# 5 ---------------------------------------------------------------------------
section("5. ACI step-size sensitivity (C5), drift datasets")
rows = []
for tag, suf in SETTINGS:
    p5.PROBS_DIR = RES / f"phase4{suf}" / "probs"
    for g in (0.005, 0.01, 0.02, 0.05, 0.1):
        p5.GAMMA = g
        for d in p5.DRIFT_DATASETS:
            for m in p5.MODELS:
                r = pd.DataFrame([p5.run_aci_subject(d, m, s) for s in p5.ALL_DATASETS[d]["subjects"]])
                rows.append({"setting": tag, "dataset": d, "model": m, "gamma": g,
                             "mean_cov": round(r.drift_coverage.mean(), 3), "min_cov": round(r.drift_coverage.min(), 3),
                             "mean_set_size": round(r.drift_avg_set_size.mean(), 3)})
table(pd.DataFrame(rows), index=False)
p5.GAMMA = 0.05

# 6 ---------------------------------------------------------------------------
section("6. ECE: cells where temperature scaling lowers mean ECE vs uncalibrated softmax (C12)")
rows = []
srcs = [("phase2", RES / "phase2" / "phase2_results.csv"), ("phase3", RES / "phase3" / "phase3_results.csv"),
        ("phase6 native", RES / "phase6" / "phase6_results.csv"),
        ("phase6 harmonized", RES / "phase6_harmonized" / "phase6_results.csv")]
for name, p in srcs:
    d = pd.read_csv(p)
    if "model" not in d:
        d["model"] = "EEGNet"
    d = d[d.method.isin(["uncalibrated_softmax", "temperature_scaling", "mc_dropout"])]
    m = d.pivot_table(index=["dataset", "model"], columns="method", values="ece", aggfunc="mean")
    lowered = m["temperature_scaling"] < m["uncalibrated_softmax"]
    rows.append({"source": name, "cells": len(m), "TS_lowers_ECE": int(lowered.sum()),
                 "TS_lowers_ECE_cells_list": ", ".join(f"{a}/{b}" for (a, b), v in lowered.items() if v) or "none",
                 "TS_does_not_lower": ", ".join(f"{a}/{b}" for (a, b), v in lowered.items() if not v) or "none"})
table(pd.DataFrame(rows), index=False)

# 7 ---------------------------------------------------------------------------
section("7. Class index to label mapping (C6)")
from moabb.datasets import BNCI2014_001, PhysionetMI, Weibo2014, Zhou2016
from moabb.paradigms import MotorImagery
out.append("Training code uses `classes = sorted(np.unique(y))` over MOABB's string labels, index = position in the "
           "sorted list (`phase2_baseline_suite.py`, `get_raw_splits` in `phase3_transformer_baseline.py`). "
           "Labels below are MOABB's `MotorImagery().used_events(dataset)` keys, sorted.\n")
rows = []
for cls in (BNCI2014_001, Zhou2016, Weibo2014, PhysionetMI):
    ev = sorted(MotorImagery().used_events(cls()).keys())
    harm = [e for e in ev if e in ("left_hand", "right_hand", "feet")]
    rows.append({"dataset": cls.__name__, "native_index_to_label": ", ".join(f"{i}={e}" for i, e in enumerate(ev)),
                 "harmonized_index_to_label": ", ".join(f"{i}={e}" for i, e in enumerate(harm))})
table(pd.DataFrame(rows), index=False)

# 8 ---------------------------------------------------------------------------
section("8. Phase 3 vs Phase 4 DBConformer accuracy gap (G3): code-path differences (no retraining)")
out.append((ROOT / "reports" / "g3_findings.md").read_text() if (ROOT / "reports" / "g3_findings.md").exists() else "(g3_findings.md missing)")

OUT.parent.mkdir(exist_ok=True)
OUT.write_text("\n".join(out))
print("wrote", OUT)
