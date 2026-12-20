"""P5 / Fig. 5: firing rate vs fired accuracy."""
from pcommon import *
a = pd.read_csv(ROOT/"results/phase5/phase5_abstain_curve.csv"); b = pd.read_csv(ROOT/"results/phase7/ablation4_coverage_sweep.csv")
fig, axes = plt.subplots(1, 4, figsize=(W2, 70*MM), sharey=True, layout="constrained")
fig.get_layout_engine().set(wspace=0.02, w_pad=0.03)
# label offsets in points (dx, dy, ha) from the ring, chosen per panel to sit in empty regions of the plot
OFF = {("BNCI2014_001", "EEGNet_EA"): (-30, -24, "left"), ("BNCI2014_001", "DBConformer"): (10, 10, "left"), ("BNCI2014_001", "LaBraM_probe"): (8, 6, "left"),
       ("Zhou2016", "EEGNet_EA"): (-10, -20, "right"), ("Zhou2016", "DBConformer"): (4, -45, "right"), ("Zhou2016", "LaBraM_probe"): (8, -10, "left"),
       ("Weibo2014", "EEGNet_EA"): (-14, -75, "left"), ("Weibo2014", "DBConformer"): (10, 10, "left"),
       ("PhysionetMI", "EEGNet_EA"): (10, -71, "left"), ("PhysionetMI", "DBConformer"): (10, 10, "left"), ("PhysionetMI", "LaBraM_probe"): (4, -56, "left")}
BOX = dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=.95)
for ax, d in zip(axes, DATASETS):
    for m in MODELS:
        s = (a if m != "LaBraM_probe" else b); s = s[(s.dataset == d) & (s.model == m)].sort_values("throughput")
        s = s[s.n_fired > 0]                      # no accuracy where nothing fires
        ax.plot(s.throughput, s.safety, color=MCOL[m], marker="o", ms=2.5, lw=1)
        k = s[np.isclose(s.alpha, .1)]
        if len(k):
            x0, y0 = k.throughput.iloc[0], k.safety.iloc[0]
            ax.scatter([x0], [y0], s=40, facecolor="none", edgecolor="k", lw=1, zorder=5)
            ax.annotate(f"n = {int(k.n_fired.iloc[0])}", (x0, y0), xytext=OFF[(d, m)][:2], textcoords="offset points", ha=OFF[(d, m)][2], va="center", fontsize=8,
                        color=MCOL[m], bbox=BOX, arrowprops=dict(arrowstyle="-", lw=.5, color=MCOL[m], shrinkA=0, shrinkB=3), zorder=6)
        elif m == "LaBraM_probe" and len(s):      # no command fires at alpha 0.10: label the one point that does fire
            x0, y0 = s.throughput.iloc[0], s.safety.iloc[0]
            ax.annotate(f"alpha = {s.alpha.iloc[0]:.2f}, n = {int(s.n_fired.iloc[0])}", (x0, y0), xytext=OFF[(d, m)][:2], textcoords="offset points", ha=OFF[(d, m)][2], va="center",
                        fontsize=8, color=MCOL[m], bbox=BOX, arrowprops=dict(arrowstyle="-", lw=.5, color=MCOL[m], shrinkA=0, shrinkB=3), zorder=6)
    ax.set_xlabel("firing rate\n" + d); ax.set_xlim(-0.02, 1.0)
axes[0].set_ylabel("fired accuracy"); axes[0].set_ylim(.3, 1.02)
H_ = [plt.Line2D([], [], color=MCOL[m], marker="o", ms=3, lw=1) for m in MODELS] + [plt.Line2D([], [], color="k", marker="o", ms=6, mfc="none", lw=0)]
fig.legend(H_, [MLABEL[m] for m in MODELS] + [r"$\alpha$ = 0.10 (with number of fired commands)"], loc="outside lower center", ncol=4, frameon=False, fontsize=8)
save(fig, "fig5_firing_vs_accuracy")
k = pd.concat([a[np.isclose(a.alpha, .1)], b[(b.model == "LaBraM_probe") & np.isclose(b.alpha, .1)]])
print(k[["dataset", "model", "throughput", "safety", "n_fired"]].round(4).to_string())
