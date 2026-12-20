"""P15: are the stored temperatures at their NLL minimum? Cache-only. Recovers z = T_stored*log(val_probs), refits log T in [-7, 7]."""
from pcommon import *
from scipy.special import logsumexp
GRID = np.linspace(-7, 7, 561)          # log T grid, step 0.025
BOUND = 1e-3

def nll(z, y, logT):
    s = z/np.exp(logT); return float(np.mean(logsumexp(s, axis=1) - s[np.arange(len(y)), y]))

def refit(z, y):
    v = np.array([nll(z, y, g) for g in GRID]); i = int(v.argmin())
    lo, hi = GRID[max(i-1, 0)], GRID[min(i+1, len(GRID)-1)]
    from scipy.optimize import minimize_scalar
    r = minimize_scalar(lambda g: nll(z, y, g), bounds=(lo, hi), method="bounded", options=dict(xatol=1e-6))
    g = r.x if r.fun <= v[i] else GRID[i]
    return float(g), nll(z, y, g)

def logz(p): return np.log(np.maximum(p.astype(np.float64), 1e-38))

rows, skipped, clip = [], [], 0
cells = [(m, h) for m in MODELS for h in (False, True)]
RR = {}
for m, h in cells:
    for r in load_all(m, h, onefold=True):   # ruling: subject 33 fold 1 of harmonized DBConformer PhysionetMI enters with its refitted positive T (0.417) as the stored T
        if not r["T"] > 0: skipped.append((m, h, r["dataset"], r["subject"], r["fold"], r["T"])); continue
        clip += int((r["vp"] < 1e-38).sum())
        z = r["T"]*logz(r["vp"]); g, nl = refit(z, r["yv"])
        T_ref = float(np.exp(g)); nl_s = nll(z, r["yv"], np.log(r["T"]))
        rows.append(dict(model=m, harmonized=h, dataset=r["dataset"], subject=r["subject"], fold=r["fold"], n_cal=len(r["yv"]), T_stored=r["T"], T_refit=T_ref,
                         ratio=T_ref/r["T"], nll_stored=nl_s, nll_refit=nl, at_bound=bool(min(abs(g+7), abs(g-7)) < BOUND)))
        RR[(m, h, r["dataset"], r["subject"], r["fold"])] = (r, z, T_ref)
D = pd.DataFrame(rows); D.to_csv(DER/"temperature_check.csv", index=False)
print("folds", len(D), "skipped T<=0:", len(skipped), "clipped log entries:", clip)

def cellsum(g):
    return pd.Series(dict(folds=len(g), ratio_median=g.ratio.median(), ratio_min=g.ratio.min(), ratio_max=g.ratio.max(),
                          within5=(abs(g.ratio-1) <= .05).mean(), nll_gap_median=(g.nll_stored-g.nll_refit).median(), at_bound=int(g.at_bound.sum()),
                          T_stored_median=g.T_stored.median(), T_refit_median=g.T_refit.median()))
S = D.groupby(["harmonized", "dataset", "model"]).apply(cellsum, include_groups=False).reset_index()
S.to_csv(DER/"temperature_check_cells.csv", index=False)
print(S.round(3).to_string())

# effect of the refit T on conformal outputs (per-subject thresholds, alpha 0.10)
def agg(frows):
    f = pd.DataFrame(frows); g = f.groupby("subject").agg(nt=("n_test", "sum"), cv=("covered", "sum"), sz=("size_sum", "sum"), fi=("fired", "sum"), fc=("fired_correct", "sum"))
    return dict(coverage=(g.cv/g.nt).mean(), set_size=(g.sz/g.nt).mean(), firing=g.fi.sum()/g.nt.sum(), fired_acc=(g.fc.sum()/g.fi.sum()) if g.fi.sum() else np.nan)
E = []
for (h, d, m), _ in S.set_index(["harmonized", "dataset", "model"]).iterrows():
    st, rf = [], []
    for k, (r, z, T_ref) in RR.items():
        if k[:3] != (m, h, d): continue
        a = fold_stats(r); a["subject"] = r["subject"]; st.append(a)
        sm = lambda zz, T: np.exp(zz/T - logsumexp(zz/T, axis=1, keepdims=True))
        r2 = dict(r); r2["vp"] = sm(z, T_ref); r2["tp"] = sm(r["T"]*logz(r["tp"]), T_ref)
        b = fold_stats(r2); b["subject"] = r["subject"]; rf.append(b)
    s_, r_ = agg(st), agg(rf)
    E.append(dict(harmonized=h, dataset=d, model=m, **{f"{k}_stored": v for k, v in s_.items()}, **{f"{k}_refit": v for k, v in r_.items()}))
E = pd.DataFrame(E); E.to_csv(DER/"temperature_check_effect.csv", index=False)
print(E.round(3).to_string())

# sanity: 5 LaBraM folds (fitted with strong-Wolfe over log T) should give ratio about 1
san = D[(D.model == "LaBraM_probe") & (~D.harmonized)].head(5)
print("sanity LaBraM first 5 folds ratio:", san.ratio.round(4).tolist())

# ---- cause check: rerun the repo's common.fit_temperature on the recovered logits (60 random folds per EEGNet/DBConformer x native/harmonized)
import sys, torch; sys.path.insert(0, str(ROOT/"scripts"))
from common import fit_temperature as ft_common
rng = np.random.default_rng(0); out = []
for m in ("EEGNet_EA", "DBConformer"):
    for h in (False, True):
        rs = load_all(m, h, onefold=True)
        for i in rng.choice(len(rs), 60, replace=False):
            r = rs[i]
            if "T_negative" in r: continue      # that fold is not an output of common.fit_temperature
            z = torch.tensor(r["T"]*logz(r["vp"]), dtype=torch.float32)
            out.append(dict(model=m, harmonized=h, T_stored=r["T"], T_rerun=ft_common(z, torch.tensor(r["yv"]))))
O = pd.DataFrame(out); O["rel_err"] = (O.T_rerun/O.T_stored - 1).abs()
print("rerun common.fit_temperature vs stored: n", len(O), "max |rel err|", O.rel_err.max())
b = D[D.at_bound]; print("bound folds: lower", int((b.T_refit < 1).sum()), "upper", int((b.T_refit > 1).sum()))
lowfar = D[(D.ratio < .05)]; print("folds with T_refit < 0.05 T_stored (not at bound):", len(lowfar), lowfar.groupby(["model", "harmonized"]).size().to_dict())
print("T_stored histogram (native phase4 EEGNet/DBConformer):", D[(D.model != "LaBraM_probe")].T_stored.describe().round(3).to_dict())
pd.Series(dict(max_rel_err=O.rel_err.max(), n=len(O), skipped=str(skipped), n_bound_upper=int((b.T_refit > 1).sum()), n_bound_lower=int((b.T_refit < 1).sum()))).to_json(DER/"temperature_check_meta.json")
