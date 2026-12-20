"""P12(b): harmonized DBConformer PhysionetMI, T refit on log T (positive) from cached probs.
Cached probs = softmax(z/T0), so z = T0*log(p) up to a per-row constant; refit T' = exp(l) by NLL on val."""
from pcommon import *
from scipy.optimize import minimize_scalar
from scipy.special import log_softmax

def refit(r):
    uv, ut = np.log(np.clip(r["vp"].astype(np.float64), 1e-30, None)), np.log(np.clip(r["tp"].astype(np.float64), 1e-30, None))
    zv, zt = r["T"]*uv, r["T"]*ut
    nll = lambda l: -log_softmax(zv/np.exp(l), axis=1)[np.arange(len(r["yv"])), r["yv"]].mean()
    l = minimize_scalar(nll, bounds=(-3, 4), method="bounded").x
    sm = lambda z: np.exp(log_softmax(z/np.exp(l), axis=1))
    return sm(zv), sm(zt), float(np.exp(l))

rows = []
for r in load_all("DBConformer", harmonized=True):
    if r["dataset"] != "PhysionetMI": continue
    vp, tp, T2 = refit(r)
    r2 = dict(r, vp=vp, tp=tp)
    s_old, s_new = fold_stats(r), fold_stats(r2)
    sc_new = 1 - vp[np.arange(len(vp)), r["yv"]]
    sc_old = 1 - r["vp"][np.arange(len(vp)), r["yv"]]
    rows.append(dict(subject=r["subject"], fold=r["fold"], T_stored=r["T"], T_refit=T2,
                     sc_old=sc_old, sc_new=sc_new, r_old=r, r_new=r2))
df = pd.DataFrame(rows)

def summarize(tag, key_sc, key_r):
    pooled_q = quantile(np.concatenate(df[key_sc].tolist()), 0.10)
    per = {}
    for _, x in df.iterrows():
        r = x[key_r]; s = fold_stats(r)
        mask = r["tp"] >= 1 - pooled_q
        pc = mask[np.arange(len(r["yt"])), r["yt"]].sum()
        a = per.setdefault(x.subject, np.zeros(5)); a += [s["covered"], s["size_sum"], s["n_test"], pc, 0]
    P = pd.DataFrame(per, index=["cov", "size", "n", "pcov", "_"]).T
    c = P["cov"]/P["n"]; pc = P["pcov"]/P["n"]
    return dict(variant=tag, mean_coverage=c.mean(), mean_set_size=(P["size"]/P["n"]).mean(), misses=int((c < .9).sum()),
                pooled_threshold_mean=pc.mean(), pooled_threshold_sd=pc.std(), worst_pooled=pc.min())
out = pd.DataFrame([summarize("stored (cached probs)", "sc_old", "r_old"),
                    summarize("refit log T, all folds", "sc_new", "r_new")])
out["note"] = "stored column recomputed from cached probs; paper stored 0.934/2.41/26, A1 0.933/2.40/27, pooled 0.906/0.044"
out.to_csv(DER/"harmonized_dbconformer_fixedT.csv", index=False)
df[["subject","fold","T_stored","T_refit"]].to_csv(DER/"harmonized_dbconformer_fixedT_temperatures.csv", index=False)
print(out.round(4).T)
print(df[df.subject==33][["fold","T_stored","T_refit"]])
print("T_refit vs |T_stored| median ratio", (df.T_refit/df.T_stored.abs()).median())
