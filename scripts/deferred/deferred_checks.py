"""Deferred checks A1 to A8 (2026-12-07). Cache only, no training.
Run from the project root: .venv/bin/python -B scripts/deferred/deferred_checks.py
Writes only to results/deferred_2026-12-07/. Stored q_hat is never read."""
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from scipy.optimize import minimize_scalar
from scipy.special import log_softmax, softmax
from scipy.stats import ks_2samp

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from common import compute_ece, conformal_quantile  # noqa: E402

RES = ROOT / "results"
OUT = RES / "deferred_2026-12-07"
OUT.mkdir(exist_ok=True)
ALPHA = 0.10
NAME = re.compile(r"(.+?)_(EEGNet_EA|DBConformer|LaBraM_probe)_subj(\d+)_fold(\d+)\.npz")


def load(suffix, phase):
    units = {}
    for p in sorted((RES / f"phase{phase}{suffix}" / "probs").glob("*.npz")):
        d, m, s, f = NAME.fullmatch(p.name).groups()
        z = np.load(p)
        units[(d, m, int(s), int(f))] = {k: z[k] for k in ("val_probs", "y_val", "test_probs", "y_test", "T")}
    return units


def scores(probs, y):
    return 1 - probs[np.arange(len(y)), y]


def fit_T(probs_old, y, T_old):
    """T > 0 refit by NLL over log T. Logits are recovered up to a per-trial constant."""
    logits = float(T_old) * np.log(probs_old.astype(np.float64))
    assert np.isfinite(logits).all()
    nll = lambda lt: -log_softmax(logits / np.exp(lt), axis=1)[np.arange(len(y)), y].mean()
    r = minimize_scalar(nll, bounds=(np.log(1e-3), np.log(1e3)), method="bounded", options={"xatol": 1e-8})
    return float(np.exp(r.x))


def retemper(u, T_new):
    old = float(u["T"])
    out = dict(u, T=T_new)
    for k in ("val_probs", "test_probs"):
        out[k] = softmax(old * np.log(u[k].astype(np.float64)) / T_new, axis=1).astype(np.float32)
    return out


def evaluate(units, dataset, model):
    keys = [k for k in units if k[:2] == (dataset, model)]
    pooled_q = conformal_quantile(np.concatenate([scores(units[k]["val_probs"], units[k]["y_val"]) for k in keys]), ALPHA)
    rows, per_class, fired_n, fired_ok, ntest = [], {}, 0, 0, 0
    for k in keys:
        u = units[k]
        P, y = u["test_probs"], u["y_test"]
        q = conformal_quantile(scores(u["val_probs"], u["y_val"]), ALPHA)
        mask = P >= 1 - q
        cov = mask[np.arange(len(y)), y]
        one = mask.sum(1) == 1
        fired_n += int(one.sum())
        fired_ok += int((mask.argmax(1)[one] == y[one]).sum())
        ntest += len(y)
        for c, v in zip(y, cov):
            per_class.setdefault(int(c), []).append(v)
        rows.append({"subject": k[2], "n": len(y), "correct": int((P.argmax(1) == y).sum()),
                     "cov": int(cov.sum()), "size": int(mask.sum()),
                     "pooled": int((P >= 1 - pooled_q)[np.arange(len(y)), y].sum()),
                     "ece": compute_ece(torch.from_numpy(P), torch.from_numpy(y))[0]})
    df = pd.DataFrame(rows)
    g = df.groupby("subject")[["n", "correct", "cov", "size", "pooled"]].sum()
    sub = g.div(g.n, axis=0)
    out = {"accuracy": sub.correct.mean(), "coverage": sub["cov"].mean(), "set_size": sub["size"].mean(),
           "ece_fold_mean": df.ece.mean(), "firing": fired_n / ntest, "n_fired": fired_n, "n_fired_correct": fired_ok,
           "misses": int((sub["cov"] < 0.90).sum()), "n_subjects": len(sub), "sub_sd": sub["cov"].std(),
           "pooled_mean": sub.pooled.mean(), "pooled_sd": sub.pooled.std()}
    out.update({f"class{c}_cov": float(np.mean(v)) for c, v in sorted(per_class.items())})
    return out


# ---------------- A1
print("=== A1: T <= 0 counts ===")
for f in ["phase2/phase2_results.csv", "phase3/phase3_results.csv", "phase6/phase6_results.csv",
          "phase6_harmonized/phase6_results.csv"]:
    d = pd.read_csv(RES / f)
    d = d[d.method == "temperature_scaling"]
    bad = d[d.temperature <= 0]
    print(f, "rows", len(d), "T<=0:", len(bad), "min T", round(d.temperature.min(), 4))
    if len(bad):
        print(bad[[c for c in ["dataset", "model", "subject", "fold", "temperature"] if c in bad]].to_string(index=False))

cache = {s: {**load(s, 4), **load(s, 6)} for s in ("", "_harmonized")}
fixed, a1_rows, t_rows = {}, [], []
for s, units in cache.items():
    bad = [k for k, u in units.items() if float(u["T"]) <= 0]
    print(f"npz{s or ' native'}: {len(units)} units, T<=0: {len(bad)}",
          pd.Series([f"{k[0]}/{k[1]}" for k in bad]).value_counts().to_dict(),
          "positive T below 0.001:", sum(0 < float(u["T"]) < 1e-3 for u in units.values()))
    fixed[s] = dict(units)
    for k in bad:
        u = units[k]
        T_new = fit_T(u["val_probs"], u["y_val"], u["T"])
        fixed[s][k] = retemper(u, T_new)
        t_rows.append({"setting": s or "native", "dataset": k[0], "model": k[1], "subject": k[2], "fold": k[3],
                       "T_old": float(u["T"]), "T_new": T_new})
    for ds, m in sorted({(k[0], k[1]) for k in bad}):
        for tag, src in (("old", units), ("fixed", fixed[s])):
            a1_rows.append({"setting": s or "native", "dataset": ds, "model": m, "version": tag, **evaluate(src, ds, m)})
        for tag, src in (("old", units), ("fixed", fixed[s])):
            n = np.zeros(2)
            for k in [k for k in src if k[:2] == (ds, m)]:
                u = src[k]
                n += [(u["test_probs"].argmax(1) == u["y_test"]).sum(), len(u["y_test"])]
            print(s or "native", ds, m, tag, "trial-pooled accuracy", round(n[0] / n[1], 4))
pd.DataFrame(t_rows).to_csv(OUT / "a1_refit_temperatures.csv", index=False)
a1 = pd.DataFrame(a1_rows)
a1.to_csv(OUT / "a1_old_vs_fixed.csv", index=False)
print(pd.DataFrame(t_rows).to_string(index=False))
print(a1.set_index(["setting", "dataset", "model", "version"]).T.to_string())
# uncalibrated ECE, same fold-mean aggregation
for s in ("phase6", "phase6_harmonized"):
    d = pd.read_csv(RES / s / "phase6_results.csv")
    d = d[d.dataset == "PhysionetMI"]
    print(s, d.groupby("method")[["accuracy", "ece"]].mean().round(4).to_dict("index"))

# ---------------- A2
print("=== A2 ===")
a2 = []
for setting, src in (("stored", cache[""]), ("T_fixed", fixed[""])):
    for (ds, m, s, f), u in src.items():
        if ds != "PhysionetMI" or m not in ("LaBraM_probe", "EEGNet_EA"):
            continue
        c, t = scores(u["val_probs"], u["y_val"]), scores(u["test_probs"], u["y_test"])
        ks = ks_2samp(c, t)
        q = conformal_quantile(c, ALPHA)
        n = len(c)
        k = int(np.ceil(round((n + 1) * 0.9, 9)))
        a2.append({"setting": setting, "model": m, "subject": s, "fold": f, "n_cal": n, "n_test": len(t),
                   "mean_diff": t.mean() - c.mean(), "ks": ks.statistic, "ks_p": ks.pvalue,
                   "above90": (t > np.quantile(c, 0.90)).mean(), "above95": (t > np.quantile(c, 0.95)).mean(),
                   "coverage": (u["test_probs"][np.arange(len(t)), u["y_test"]] >= 1 - q).mean(),
                   "expected": min(k / (n + 1), 1.0)})
a2 = pd.DataFrame(a2)
a2.to_csv(OUT / "a2_cal_vs_test_scores.csv", index=False)
cols = ["mean_diff", "ks", "above90", "above95", "coverage", "expected"]
for key, g in a2.groupby(["setting", "model"]):
    by_sub = g.groupby("subject")[cols].mean()
    se = by_sub.std() / np.sqrt(len(by_sub))
    print(key, "units", len(g), "share ks p<0.05:", round((g.ks_p < 0.05).mean(), 4))
    print(pd.DataFrame({"mean": by_sub.mean(), "se_by_subject": se, "median_unit": g[cols].median()}).round(4).to_string())

# ---------------- A3
print("=== A3 ===")
from moabb.datasets import BNCI2014_001, PhysionetMI, Weibo2014, Zhou2016  # noqa: E402
for cls in (BNCI2014_001, Zhou2016, Weibo2014, PhysionetMI):
    names = sorted(cls().event_id)
    print(cls.__name__, "native", dict(enumerate(names)),
          "harmonized", dict(enumerate(sorted(set(names) & {"left_hand", "right_hand", "feet"}))))

# ---------------- A4
print("=== A4 ===")
rest = {"PhysionetMI": 3, "Weibo2014": 4}
a4 = []
for ds, r in rest.items():
    for m in ("EEGNet_EA", "DBConformer"):
        for scope in ("fold0", "all_folds"):
            ys, preds, ones = [], [], []
            for (d, mm, s, f), u in cache[""].items():
                if (d, mm) != (ds, m) or (scope == "fold0" and f):
                    continue
                mask = u["test_probs"] >= 1 - conformal_quantile(scores(u["val_probs"], u["y_val"]), ALPHA)
                ys.append(u["y_test"]); preds.append(mask.argmax(1)); ones.append(mask.sum(1) == 1)
            y, p, one = map(np.concatenate, (ys, preds, ones))
            mv, rs = one & (p != r), one & (p == r)
            a4.append({"dataset": ds, "model": m, "scope": scope, "n_trials": len(y), "n_fired": int(one.sum()),
                       "rest_share_of_fired": rs.sum() / one.sum(), "movement_firing": mv.mean(),
                       "movement_n": int(mv.sum()), "movement_correct": int((p == y)[mv].sum()),
                       "movement_accuracy": (p == y)[mv].mean(), "rest_n": int(rs.sum()),
                       "rest_accuracy": (p == y)[rs].mean()})
a4 = pd.DataFrame(a4)
a4.to_csv(OUT / "a4_fired_class.csv", index=False)
print(a4.round(4).to_string(index=False))

# ---------------- A5
print("=== A5 ===")
a5 = []
for s, r in (("", 3),):
    for tag, src in (("stored_T", cache[s]), ("fixed_T", fixed[s]), ("uncalibrated", None)):
        hit, tot = {}, {}
        for (d, m, sub, f), u in cache[s].items():
            if (d, m) != ("PhysionetMI", "LaBraM_probe"):
                continue
            if src is None:  # logits / 1: softmax(T_old * log p)
                P = softmax(float(u["T"]) * np.log(u["test_probs"].astype(np.float64)), axis=1)
            else:
                P = src[(d, m, sub, f)]["test_probs"]
            hit[f] = hit.get(f, 0) + int((P.argmax(1) == r).sum()); tot[f] = tot.get(f, 0) + len(P)
        row = {"version": tag, **{f"fold{f}": hit[f] / tot[f] for f in sorted(hit)},
               "overall": sum(hit.values()) / sum(tot.values())}
        a5.append(row)
a5 = pd.DataFrame(a5)
a5.to_csv(OUT / "a5_argmax_rest_share.csv", index=False)
print(a5.round(4).to_string(index=False))
y = np.concatenate([u["y_test"] for k, u in cache[""].items() if k[:2] == ("PhysionetMI", "LaBraM_probe")])
print("true rest share", round((y == 3).mean(), 4))

# ---------------- A6
print("=== A6 ===")
a6 = []
for ds in ("BNCI2014_001", "Zhou2016"):
    for m in ("EEGNet_EA", "DBConformer"):
        for mode, gamma in (("static", 0.0), ("aci", 0.05)):
            per, amax, fired, ok, ntot = [], 0.0, 0, 0, 0
            for (d, mm, s, f), u in cache[""].items():
                if (d, mm) != (ds, m):
                    continue
                c, P, y = scores(u["val_probs"], u["y_val"]), u["test_probs"], u["y_test"]
                a, cov, size = ALPHA, [], []
                for i in range(len(y)):
                    amax = max(amax, a)
                    mask = P[i] >= 1 - conformal_quantile(c, min(max(a, 1e-3), 1 - 1e-3))
                    hit = bool(mask[y[i]])
                    cov.append(hit); size.append(mask.sum())
                    if mask.sum() == 1:
                        fired += 1; ok += hit
                    a += gamma * (ALPHA - (not hit))
                ntot += len(y)
                per.append((s, np.mean(cov), np.mean(size)))
            a6.append({"dataset": ds, "model": m, "mode": mode, "coverage": np.mean([p[1] for p in per]),
                       "set_size": np.mean([p[2] for p in per]), "firing": fired / ntot, "fired_accuracy": ok / fired,
                       "max_alpha_t": amax, **{f"subj{p[0]}_cov": p[1] for p in per if ds == "Zhou2016"}})
a6 = pd.DataFrame(a6)
a6.to_csv(OUT / "a6_aci_replay.csv", index=False)
print(a6.round(4).T.to_string())

# ---------------- A7
print("=== A7 ===")
a7 = []
for m in ("EEGNet_EA", "DBConformer"):
    u = cache[""][("Zhou2016", m, 3, 0)]
    q = conformal_quantile(scores(u["val_probs"], u["y_val"]), ALPHA)
    size = (u["test_probs"] >= 1 - q).sum(1)
    cov = (u["test_probs"][np.arange(len(u["y_test"])), u["y_test"]] >= 1 - q).mean()
    a7.append({"model": m, "n_test": len(size), "empty": (size == 0).mean(), "singleton": (size == 1).mean(),
               "multi": (size > 1).mean(), "coverage": cov, "threshold_prob": 1 - q})
a7 = pd.DataFrame(a7)
a7.to_csv(OUT / "a7_zhou_subject3.csv", index=False)
print(a7.round(4).to_string(index=False))

# ---------------- A8
print("=== A8 ===")
c = pd.read_csv(RES / "phase5" / "phase5_abstain_curve.csv")
a8 = []
for ds, g in c.groupby("dataset"):
    curves = {m: x.dropna(subset=["safety"]).sort_values("throughput").drop_duplicates("throughput")
              for m, x in g.groupby("model")}
    e, d = curves["EEGNet_EA"], curves["DBConformer"]
    t = np.linspace(max(e.throughput.min(), d.throughput.min()), min(e.throughput.max(), d.throughput.max()), 100001)
    diff = np.interp(t, d.throughput, d.safety) - np.interp(t, e.throughput, e.safety)
    a8.append({"dataset": ds, "range_lo": t[0], "range_hi": t[-1], "share_db_higher": (diff > 0).mean(),
               "max_eegnet_advantage": max(-diff.min(), 0)})
a8 = pd.DataFrame(a8)
a8.to_csv(OUT / "a8_matched_throughput.csv", index=False)
print(a8.round(4).to_string(index=False))
