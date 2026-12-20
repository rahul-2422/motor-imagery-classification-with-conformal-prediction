"""P8 / Table 3: what fires. Extends deferred a4_fired_class.csv with LaBraM probe rows (all folds)."""
from pcommon import *
REST = {"PhysionetMI": 3, "Weibo2014": 4}   # rest index, as in scripts/deferred/deferred_checks.py
rows = []
for d, r in REST.items():
    for m in MODELS:
        ys, ps, os_ = [], [], []
        for u in load_all(m):
            if u["dataset"] != d: continue
            sc = 1 - u["vp"][np.arange(len(u["yv"])), u["yv"]]
            mk = u["tp"] >= 1 - quantile(sc, .10)
            ys.append(u["yt"]); ps.append(mk.argmax(1)); os_.append(mk.sum(1) == 1)
        y, p, one = map(np.concatenate, (ys, ps, os_))
        mv, rs = one & (p != r), one & (p == r); nf = int(one.sum())
        rows.append(dict(dataset=d, model=m, scope="all_folds", n_trials=len(y), n_fired=nf,
                         rest_share_of_fired=rs.sum()/nf if nf else np.nan, movement_firing=mv.mean(),
                         movement_n=int(mv.sum()), movement_correct=int((p == y)[mv].sum()),
                         movement_accuracy=(p == y)[mv].mean() if mv.sum() else np.nan,
                         rest_n=int(rs.sum()), rest_accuracy=(p == y)[rs].mean() if rs.sum() else np.nan))
N = pd.DataFrame(rows)
old = pd.read_csv(ROOT/"results/deferred_2026-12-07/a4_fired_class.csv"); old = old[old.scope == "all_folds"]
chk = N[N.model != "LaBraM_probe"].merge(old, on=["dataset", "model", "scope"], suffixes=("", "_old"))
print("max abs diff vs a4 (EEGNet/DBConformer):", max((chk[c]-chk[c+"_old"]).abs().max() for c in ["n_fired", "rest_share_of_fired", "movement_n", "movement_correct", "rest_accuracy"]))
allr = pd.concat([old, N[N.model == "LaBraM_probe"]]); allr.to_csv(DER/"fired_class_all_models.csv", index=False)
L = ["| Dataset | Model | Fired | Rest share of fired | Movement firing | Movement fired correct | Rest fired correct (accuracy) |", "|" + "---|"*7]
f = lambda x, fmt: "n/a" if x != x else format(x, fmt)
for _, s in N.iterrows():
    L.append(f"| {s.dataset} | {MLABEL[s.model]} | {s.n_fired} | {f(s.rest_share_of_fired, '.1%')} | {s.movement_firing:.2%} | {s.movement_correct} of {s.movement_n} ({f(s.movement_accuracy, '.1%')}) | {round(s.rest_accuracy*s.rest_n) if s.rest_n else 0} of {s.rest_n} ({f(s.rest_accuracy, '.3f')}) |")
(TAB/"table3_what_fires.md").write_text("Table 3. What fires: rest and movement commands on PhysionetMI and Weibo2014 (alpha = 0.10, all folds)\n\n" + "\n".join(L) + "\n\nNative classes, alpha = 0.10, all folds pooled over trials. Rest is class index 3 on PhysionetMI and 4 on Weibo2014 (as in scripts/deferred/deferred_checks.py). Movement firing is the fraction of all trials where a non-rest singleton fires. n/a means no command fired.\n")
print("\n".join(L))
