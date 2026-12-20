"""P9 / Fig. S1: reliability diagrams, 15 bins, pooled over subjects weighted by count."""
import json, re
from pcommon import *
R = ROOT/"results"
p3 = pd.read_csv(R/"phase3/phase3_results.csv"); p6 = pd.read_csv(R/"phase6/phase6_results.csv")
METH = [("uncalibrated", "uncalibrated_softmax", "#999999", "uncalibrated"), ("temperature_scaling", "temperature_scaling", "#CC79A7", "temperature scaling"),
        ("mc_dropout", "mc_dropout", "#E69F00", "MC dropout")]
fig, axes = plt.subplots(4, 3, figsize=(W2, 175*MM), sharex=True, sharey=True, layout="constrained")
for i, d in enumerate(DATASETS):
    for j, m in enumerate(MODELS):
        ax = axes[i, j]; ph = "phase6" if m == "LaBraM_probe" else "phase3"
        res = p6 if m == "LaBraM_probe" else p3
        res = res[(res.dataset == d) & (res.model == m)]
        files = sorted((R/ph).glob(f"{d}_{m}_subj*_reliability.json"))
        ece = {}
        for key, rk, col, lab in METH:
            acc = np.zeros(15); conf = np.zeros(15); cnt = np.zeros(15)
            for f in files:
                mt = re.search(r"subj(\d+)(?:_fold(\d+))?_reliability", f.name); s = int(mt.group(1))
                q = res[(res.subject == s) & (res.method == rk)]
                if m == "LaBraM_probe": q = q[q.fold == int(mt.group(2))]
                n = q.n_test.iloc[0]
                for b, e in enumerate(json.load(open(f))[key]):
                    if e["prop"] and e["acc"] is not None:
                        c = e["prop"]*n; cnt[b] += c; acc[b] += c*e["acc"]; conf[b] += c*e["conf"]
            ok = cnt >= 10          # hide bins with fewer than 10 trials
            ax.plot(conf[ok]/cnt[ok], acc[ok]/cnt[ok], color=col, marker="o", ms=2.5, lw=1, label=lab)
            ece[key] = res[res.method == rk].ece.mean()
        ax.plot([0, 1], [0, 1], color="k", lw=.6, ls=":")
        ax.text(.03, .97, "ECE " + " / ".join(f"{ece[k[0]]:.3f}" for k in METH), transform=ax.transAxes, va="top", fontsize=8)
        if j == 0: ax.set_ylabel(d + "\naccuracy")
        if i == 0: ax.set_title("")
        if i == 3: ax.set_xlabel("confidence\n" + MLABEL[m] + ("*" if m != "LaBraM_probe" else ""), color=MCOL[m])
        if i == 0 and j == 0: print(d, m, {k: round(v, 3) for k, v in ece.items()})
h, l = axes[0, 0].get_legend_handles_labels()
fig.legend(h, l, loc="outside lower center", ncol=3, frameon=False, fontsize=8)
save(fig, "figS1_reliability")
