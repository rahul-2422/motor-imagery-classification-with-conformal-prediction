"""P10 / Fig. S2: coverage vs calibration size."""
from pcommon import *
df = pd.read_csv(ROOT/"results/phase7/ablation1_calibration_size.csv")
fig, axes = plt.subplots(1, 4, figsize=(W2, 66*MM), sharey=True, layout="constrained")
nn = np.arange(4, 130); saw = np.ceil(np.round((nn+1)*.9, 9))/(nn+1); saw = np.where(saw*(nn+1) > nn+1, 1, saw)
for ax, d in zip(axes, DATASETS):
    s0 = df[df.dataset == d]; lim = s0.mean_cal_size.max()*1.05
    ax.plot(nn[nn < lim], saw[nn < lim], color="#555555", lw=.8, drawstyle="steps-post", label="expected ceil((n+1)0.9)/(n+1)")
    for m in MODELS:
        s = s0[s0.model == m]; ax.plot(s.mean_cal_size, s.empirical_coverage, color=MCOL[m], marker="o", ms=3, lw=1)
    ax.axhline(.9, color="gray", ls="--", lw=.8); ax.set_xlabel("mean calibration size n\n" + d)
axes[0].set_ylabel("coverage (pooled over trials)")
for m in MODELS: axes[0].plot([], [], color=MCOL[m], label=MLABEL[m])
h, l = axes[0].get_legend_handles_labels()
fig.legend(h, l, loc="outside lower center", ncol=4, frameon=False, fontsize=8, columnspacing=1.0)
save(fig, "figS2_calibration_size")
print(df[(df.dataset == "Zhou2016") & df.cal_fraction.isin([.4, 1.0])][["model", "cal_fraction", "empirical_coverage"]].round(3).values.tolist())
