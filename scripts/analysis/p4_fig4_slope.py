"""P4 / Fig. 4: per-subject vs pooled threshold coverage, from results/phase7/ablation2_mondrian_vs_pooled.csv."""
from pcommon import *
df = pd.read_csv(ROOT/"results/phase7/ablation2_mondrian_vs_pooled.csv")
fig, axes = plt.subplots(4, 3, figsize=(W2, 170*MM), sharey=True, layout="constrained")
fig.get_layout_engine().set(wspace=0.02, hspace=0.03)
pooled_below = sd_smaller = 0; worst = {}
for i, d in enumerate(DATASETS):
    for j, m in enumerate(MODELS):
        ax = axes[i, j]; s = df[(df.dataset == d) & (df.model == m)]
        for _, r in s.iterrows():
            ax.plot([0, 1], [r.mondrian_coverage, r.pooled_coverage], color=MCOL[m], alpha=.35, lw=.7)
        ax.axhline(.9, color="gray", ls="--", lw=.8)
        mm, ms, pm, ps = s.mondrian_coverage.mean(), s.mondrian_coverage.std(), s.pooled_coverage.mean(), s.pooled_coverage.std()
        pooled_below += pm < .9; sd_smaller += ms < ps
        worst[(d, m)] = (s.pooled_coverage.min(), s.mondrian_coverage.min())
        ax.text(.5, .985, f"per-subject {mm:.3f} (SD {ms:.3f})\npooled {pm:.3f} (SD {ps:.3f})", transform=ax.transAxes, ha="center", va="top", fontsize=8, linespacing=1.1)
        ax.set_xticks([0, 1]); ax.set_xticklabels(["per-subject", "pooled"]); ax.set_xlim(-.2, 1.2)
        ax.set_ylim(.55, 1.2); ax.set_yticks([.6, .7, .8, .9, 1.0])
        if j == 0: ax.set_ylabel(d + "\ncoverage")
        if i == 0: ax.set_title("")  # no in-plot titles; model named in column label below
    for j, m in enumerate(MODELS):
        if i == 3: axes[i, j].set_xlabel(MLABEL[m], color=MCOL[m])
fig.tight_layout(); save(fig, "fig4_perSubject_vs_pooled")
print("pooled mean <0.90 in", pooled_below, "of 12; per-subject mean <0.90 in",
      sum(1 for (d, m) in worst if df[(df.dataset == d) & (df.model == m)].mondrian_coverage.mean() < .9), "; SD smaller per-subject in", sd_smaller)
print("DBConformer PhysionetMI worst pooled/per-subject", worst[("PhysionetMI", "DBConformer")])
