"""P7: Table 1 (datasets) and Table 2 (main results, native)."""
from pcommon import *
from collections import Counter
from moabb.datasets import BNCI2014_001, Zhou2016, Weibo2014, PhysionetMI
# class index in the cache = position of the label in the sorted MOABB event_id keys (phase2: classes = sorted(np.unique(y)))
CLS = {d: sorted(C().event_id) for d, C in zip(["BNCI2014_001", "Zhou2016", "Weibo2014", "PhysionetMI"], [BNCI2014_001, Zhou2016, Weibo2014, PhysionetMI])}
INFO = {"BNCI2014_001": ("9", "", "train session 1, test session 2 (MOABB 0train and 1test)", "cross-session"),
        "Zhou2016": ("4", "", "train session 1, test sessions 2 and 3 pooled (MOABB 0, 1 and 2)", "cross-session"),
        "Weibo2014": ("10", "", "single session, stratified 5-fold CV", "within-session"),
        "PhysionetMI": ("109", "", "single session, stratified 5-fold CV", "within-session")}
L1 = ["| Dataset | Subjects | Classes (cache index order) | Sessions used | Protocol | Cal. trials per subject-fold (range) | Modal n (folds) | Test trials per subject (range) | Majority-class share (test) | Expected coverage k/(n+1) at modal n |", "|" + "---|"*10]
rs = {d: [r for r in load_all("EEGNet_EA") if r["dataset"] == d] for d in DATASETS}
for d in DATASETS:
    n = [len(r["yv"]) for r in rs[d]]; c = Counter(n); mode, mc = c.most_common(1)[0]
    tt = {}; 
    for r in rs[d]: tt[r["subject"]] = tt.get(r["subject"], 0) + len(r["yt"])
    ys = np.concatenate([r["yt"] for r in rs[d]]); ncls = rs[d][0]["tp"].shape[1]
    maj = np.bincount(ys).max()/len(ys); k = int(np.ceil(round((mode+1)*.9, 9)))
    s = INFO[d]; assert len(CLS[d]) == ncls, (d, ncls, CLS[d])
    L1.append(f"| {d} | {s[0]} | {ncls}: {", ".join(CLS[d])} | {s[2]} | {s[3]} | {min(n)} to {max(n)} | {mode} ({mc} of {len(n)}) | {min(tt.values())} to {max(tt.values())} | {maj:.3f} | {k/(mode+1):.3f} |")
(TAB/"table1_datasets.md").write_text("\n".join(L1) + "\n\nClasses, sessions and protocol are taken from the loader docstrings in scripts/phase2_baseline_suite.py; class names are the MOABB event_id keys (no data loaded), listed in the cached class-index order, which is their alphabetical order (rest is index 3 on PhysionetMI and 4 on Weibo2014). Expected coverage in this table is k/(n+1) at the modal n only, whereas the expected coverage in Table 2 is the simulated mean over each subject's own n (hence Zhou2016 0.903 here against 0.913 in Table 2). Majority-class share is over the cached test labels (folds pooled). Calibration trials are the stored val_probs per subject-fold.\n")
print("\n".join(L1))

summ = pd.read_csv(ROOT/"results/native_vs_harmonized_summary.csv", header=[0, 1], index_col=[0, 1], skiprows=[2]) if False else None
raw = pd.read_csv(ROOT/"results/native_vs_harmonized_summary.csv", skiprows=3, header=None, names=["dataset", "model", "acc_h", "acc_n", "cov_h", "cov_n", "size_h", "size_n"])
E = pd.read_csv(DER/"expected_miss_prob.csv")
L2 = ["| Dataset | Model | Accuracy | Coverage (mean) | Expected coverage | Set size | Misses (< 0.90) | Expected misses | Firing | Fired accuracy |", "|" + "---|"*10]
for d in DATASETS:
    for m in MODELS:
        _, g = subject_table(m); g = g[g.dataset == d]; e = E[(E.dataset == d) & (E.model == m)]
        acc = raw[(raw.dataset == d) & (raw.model == m)].acc_n.iloc[0]
        fire = g.fired.sum()/g.n_test.sum(); fa = g.fired_correct.sum()/g.fired.sum() if g.fired.sum() else np.nan
        fa_s = f"{fa:.3f}" if fa == fa else "no commands fired"
        L2.append(f"| {d} | {MLABEL[m]} | {acc:.3f} | {g.coverage.mean():.3f} | {e.expected_coverage.mean():.3f} | {g.set_size.mean():.2f} | {int((g.coverage < .9).sum())} of {len(g)} | {e.expected_miss_prob.sum():.1f} | {(f"{fire*100:.2f}%" if fire < .01 else f"{fire*100:.1f}%")} | {fa_s} |")
tot = sum(int((subject_table(m)[1].query("dataset == @d").coverage < .9).sum()) for d in DATASETS for m in MODELS)
L2.append(f"| Total | all 12 cells | | | | | {tot} of {sum(len(subject_table(m)[1].query('dataset == @d')) for d in DATASETS for m in MODELS)} | {E.expected_miss_prob.sum():.1f} | | |")
(TAB/"table2_main.md").write_text("\n".join(L2) + "\n\nNative classes, alpha = 0.10. Accuracy from results/native_vs_harmonized_summary.csv. Coverage and set size are means over subjects (folds pooled); expected coverage and misses are from the Beta-Binomial simulation in P2 (20,000 draws, seed 0). Firing and fired accuracy are pooled over trials. ECE is in Table S6.\n")
print("\n".join(L2))
