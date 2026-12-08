"""Extras: A1 LaBraM PhysionetMI set sizes and 80/95% sweeps with fixed T; A2 re-split and tie checks."""
import contextlib, io, sys
from pathlib import Path
import numpy as np, pandas as pd
here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
with contextlib.redirect_stdout(io.StringIO()):
    from deferred_checks import cache, fixed, scores, conformal_quantile, OUT

rows = []
for s, ds, m in (("", "PhysionetMI", "LaBraM_probe"), ("_harmonized", "PhysionetMI", "DBConformer")):
    for tag, src in (("old", cache[s]), ("fixed", fixed[s])):
        for alpha in (0.20, 0.10, 0.05):
            cov, size, y_all, one, ok = [], [], [], [], []
            for k, u in src.items():
                if k[:2] != (ds, m):
                    continue
                mask = u["test_probs"] >= 1 - conformal_quantile(scores(u["val_probs"], u["y_val"]), alpha)
                y = u["y_test"]
                cov += list(mask[np.arange(len(y)), y]); size += list(mask.sum(1)); y_all += list(y)
                one += list(mask.sum(1) == 1); ok += list(mask.argmax(1) == y)
            size, y_all, one, ok = map(np.array, (size, y_all, one, ok))
            r = {"setting": s or "native", "model": m, "version": tag, "target": 1 - alpha,
                 "coverage_trials": np.mean(cov), "n_fired": int(one.sum()), "fired_ok": int(ok[one].sum())}
            r.update({f"class{c}_size": size[y_all == c].mean() for c in np.unique(y_all)})
            rows.append(r)
df = pd.DataFrame(rows)
df.to_csv(OUT / "a1_sweep_and_class_sizes.csv", index=False)
print(df.round(4).T.to_string())

# A2: random re-split of each subject-fold's pooled cal+test scores keeps them exchangeable by construction
rng = np.random.default_rng(0)
out = []
for m in ("LaBraM_probe", "EEGNet_EA"):
    units = [(scores(u["val_probs"], u["y_val"]), scores(u["test_probs"], u["y_test"]))
             for k, u in fixed[""].items() if k[:2] == ("PhysionetMI", m)]
    obs = np.mean([(t <= conformal_quantile(c, 0.1)).mean() for c, t in units])
    reps = []
    for _ in range(200):
        v = []
        for c, t in units:
            z = rng.permutation(np.concatenate([c, t]))
            v.append((z[len(c):] <= conformal_quantile(z[:len(c)], 0.1)).mean())
        reps.append(np.mean(v))
    ties = np.mean([np.mean(np.concatenate([c, t]) == conformal_quantile(c, 0.1)) - 1 / (len(c) + len(t)) for c, t in units])
    sd = np.mean([np.concatenate([c, t]).std() for c, t in units])
    diff = np.mean([t.mean() - c.mean() for c, t in units])
    out.append({"model": m, "observed_cov_unit_mean": obs, "resplit_mean": np.mean(reps),
                "resplit_q025": np.quantile(reps, .025), "resplit_q975": np.quantile(reps, .975),
                "excess_ties_at_threshold": ties, "score_sd": sd, "mean_diff": diff})
out = pd.DataFrame(out)
out.to_csv(OUT / "a2_resplit.csv", index=False)
print(out.round(5).T.to_string())

# A2: same re-split, but keeping each class's calibration and test counts, as the stratified protocol does
rng = np.random.default_rng(0)
out = []
for m in ("LaBraM_probe", "EEGNet_EA"):
    units = []
    for k, u in fixed[""].items():
        if k[:2] == ("PhysionetMI", m):
            z = np.concatenate([scores(u["val_probs"], u["y_val"]), scores(u["test_probs"], u["y_test"])])
            y = np.concatenate([u["y_val"], u["y_test"]])
            units.append((z, [np.flatnonzero(y == c) for c in np.unique(y)],
                          [int((u["y_val"] == c).sum()) for c in np.unique(y)]))
    reps = []
    for _ in range(200):
        v = []
        for z, idx, ncal in units:
            perm = [rng.permutation(i) for i in idx]
            cal = z[np.concatenate([p[:n] for p, n in zip(perm, ncal)])]
            test = z[np.concatenate([p[n:] for p, n in zip(perm, ncal)])]
            v.append((test <= conformal_quantile(cal, 0.1)).mean())
        reps.append(np.mean(v))
    out.append({"model": m, "stratified_resplit_mean": np.mean(reps),
                "q025": np.quantile(reps, .025), "q975": np.quantile(reps, .975)})
out = pd.DataFrame(out)
out.to_csv(OUT / "a2_resplit_stratified.csv", index=False)
print(out.round(5).to_string(index=False))
