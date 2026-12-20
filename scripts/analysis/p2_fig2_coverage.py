"""P2 / Fig. 2: per-subject coverage vs simulated exchangeable expectation; writes expected_miss_prob.csv."""
from pcommon import *
rng = np.random.default_rng(0)
NS = 20000
rows, sims = [], {}
for m in MODELS:
    _, g = subject_table(m)
    for _, s in g.iterrows():
        cov_sum = np.zeros(NS)
        for n, k, nt in zip(s.n_cal_list, s.k_list, s.nt_list):
            C = np.ones(NS) if k > n else rng.beta(k, n+1-k, NS)
            cov_sum += rng.binomial(nt, C)
        sim = cov_sum/s.n_test
        sims[(m, s.dataset, s.subject)] = sim
        rows.append(dict(dataset=s.dataset, model=m, subject=s.subject, coverage=s.coverage,
                         expected_coverage=sim.mean(), p5=np.percentile(sim, 5), p95=np.percentile(sim, 95),
                         expected_miss_prob=float((sim < 0.9).mean()), observed_miss=int(s.coverage < 0.9)))
E = pd.DataFrame(rows); E.to_csv(DER/"expected_miss_prob.csv", index=False)
summ = E.groupby(["dataset", "model"]).agg(mean_cov=("coverage", "mean"), exp_cov=("expected_coverage", "mean"),
        obs_miss=("observed_miss", "sum"), exp_miss=("expected_miss_prob", "sum")).round(3)
print(summ); print("total obs", E.observed_miss.sum(), "exp", E.expected_miss_prob.sum().round(1))

fig, axes = plt.subplots(1, 4, figsize=(W2, 68*MM), sharey=True, layout="constrained")
fig.get_layout_engine().set(wspace=0.02, w_pad=0.03)
jit = np.random.default_rng(1)
for ax, d in zip(axes, DATASETS):
    for i, m in enumerate(MODELS):
        e = E[(E.dataset == d) & (E.model == m)]
        xj = i + jit.uniform(-.18, .18, len(e))
        ax.scatter(xj, e.coverage, s=7, color=MCOL[m], alpha=.7, lw=0, zorder=3)
        allsim = np.concatenate([sims[(m, d, s)] for s in e.subject])
        lo, hi = np.percentile(allsim, [5, 95])
        ax.plot([i-.3, i+.3], [e.expected_coverage.mean()]*2, color="k", lw=1.5, zorder=4)
        ax.add_patch(plt.Rectangle((i-.3, lo), .6, hi-lo, color=MCOL[m], alpha=.15, lw=0, zorder=1))
        if d == "Zhou2016":      # label subject 3 to the right of its own dot
            k = list(e.subject).index(3); ax.annotate("S3", (xj[k], e.coverage.iloc[k]), xytext=(4, 0), textcoords="offset points", fontsize=8, va="center", ha="left", zorder=5)
    ax.axhline(.9, ls="--", color="gray", lw=.8)
    ax.set_xticks(range(3)); ax.set_xticklabels(["EEGNet", "DBConf.", "LaBraM"], rotation=45, ha="right")
    ax.set_xlim(-.55, 2.75); ax.set_xlabel(d)
axes[0].set_ylim(0.58, 1.01); axes[0].set_ylabel("subject coverage")
h1 = plt.Line2D([], [], color="k", lw=1.5); h2 = plt.Rectangle((0, 0), 1, 1, color="gray", alpha=.3, lw=0)
h3 = plt.Line2D([], [], color="gray", ls="--", lw=.8)
fig.legend([h1, h2, h3], ["expected mean", "5th to 95th percentile, exchangeable", "0.90 target"], loc="outside lower center", ncol=3, frameon=False, fontsize=8)
save(fig, "fig2_subject_coverage")
