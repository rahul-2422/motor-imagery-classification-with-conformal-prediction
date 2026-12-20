"""P12(a): re-split current LaBraM probe scores on PhysionetMI (2,000 resplits per subject-fold), stratified vs random."""
from pcommon import *
R_, rng = 2000, np.random.default_rng(0)
acc = {"observed": {}, "stratified": {}, "random": {}}
for r in load_all("LaBraM_probe"):
    if r["dataset"] != "PhysionetMI": continue
    y = np.concatenate([r["yv"], r["yt"]]); P = np.concatenate([r["vp"], r["tp"]])
    pt = P[np.arange(len(y)), y]; n, N = len(r["yv"]), len(y); nt = N - n
    k = int(np.ceil(round((n+1)*.9, 9)))
    def cover(calmask):
        S = np.where(calmask, 1 - pt, np.inf); q = np.sort(S, axis=1)[:, k-1] if k <= n else np.full(len(S), np.inf)
        return ((pt[None, :] >= 1 - q[:, None]) & ~calmask).sum(1)
    mk = np.zeros((1, N), bool); mk[0, :n] = True
    obs = cover(mk)[0]
    rand = np.argsort(rng.random((R_, N)), axis=1) ; cm = np.zeros((R_, N), bool); np.put_along_axis(cm, rand[:, :n], True, axis=1)
    cm_s = np.zeros((R_, N), bool)
    for c in np.unique(y):
        ic = np.where(y == c)[0]; mc = int((r["yv"] == c).sum())
        o = np.argsort(rng.random((R_, len(ic))), axis=1)[:, :mc]
        tmp = np.zeros((R_, len(ic)), bool); np.put_along_axis(tmp, o, True, axis=1); cm_s[:, ic] = tmp
    for name, v in (("observed", np.array([obs])), ("stratified", cover(cm_s)), ("random", cover(cm))):
        a = acc[name].setdefault(r["subject"], [0, 0]); a[0] = a[0] + v; a[1] += nt
out = []
for name, d in acc.items():
    per = np.array([np.mean(v[0]/v[1]) for v in d.values()]); out.append(dict(scheme=name, mean_coverage=per.mean(), sd_over_subjects=per.std(ddof=1), n_resplits=1 if name == "observed" else R_, seed=0))
O = pd.DataFrame(out); O.to_csv(DER/"a2_resplit_current.csv", index=False); print(O.round(4))
