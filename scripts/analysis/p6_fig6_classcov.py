"""P6 / Fig. 6: per-class coverage vs calibration class share."""
from pcommon import *
df = pd.read_csv(ROOT/"results/phase7/ablation3_class_imbalance.csv")
df["rest"] = False
for d in ["PhysionetMI", "Weibo2014"]:      # rest = largest-share class (balanced sets have none)
    for m in MODELS:
        s = df[(df.dataset == d) & (df.model == m)]; df.loc[s.cal_frequency.idxmax(), "rest"] = True
fig, ax = plt.subplots(figsize=(W1, 100*MM), layout="constrained")
OFFX = {m: (i-1)*0.006 for i, m in enumerate(MODELS)}      # per-model x offset so overlapping shares separate
for (d, m), s in df.groupby(["dataset", "model"]):
    ax.scatter(s.cal_frequency + OFFX[m], s.empirical_coverage, marker=MMARK[d], color=MCOL[m], s=18, alpha=.8, lw=0)
r = df[df.rest]; ax.scatter(r.cal_frequency + r.model.map(OFFX), r.empirical_coverage, marker="o", s=70, facecolor="none", edgecolor="k", lw=1)
ax.axhline(.9, color="gray", ls="--", lw=.8)
ax.set_xlabel("class share of calibration trials"); ax.set_ylabel("per-class coverage")
for m in MODELS: ax.scatter([], [], color=MCOL[m], label=MLABEL[m], s=18)
for d in DATASETS: ax.scatter([], [], marker=MMARK[d], color="gray", label=d, s=18)
ax.scatter([], [], s=70, facecolor="none", edgecolor="k", label="rest class"); fig.legend(*ax.get_legend_handles_labels(), loc="outside lower center", ncol=2, frameon=False, fontsize=8, columnspacing=1.0, handletextpad=0.3)
save(fig, "fig6_class_coverage")
for d in ["PhysionetMI", "Weibo2014"]: print(d, "rest", r[r.dataset == d][["model", "cal_frequency", "empirical_coverage"]].round(3).values.tolist())
