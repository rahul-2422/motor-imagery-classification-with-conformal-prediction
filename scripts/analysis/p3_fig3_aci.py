"""P3 / Fig. 3 + Table S4b: ACI replay from phase4 npz (as scripts/phase5_drift_and_abstain.py), gamma sweep."""
from pcommon import *
GAMMAS = [0.005, 0.01, 0.02, 0.05, 0.1]
A0, CL = 0.10, (1e-3, 1-1e-3)

def replay(r, gamma):
    sc = 1 - r["vp"][np.arange(len(r["yv"])), r["yv"]]
    a, cov, sz, fire, corr, al, au = A0, [], [], [], [], [], []
    for p, y in zip(r["tp"], r["yt"]):
        a_c = min(max(a, CL[0]), CL[1]); au.append(a_c); q = quantile(sc, a_c)
        mk = p >= 1 - q; c = bool(mk[y])
        cov.append(c); sz.append(int(mk.sum())); fire.append(mk.sum() == 1); corr.append(bool(mk.sum() == 1 and mk.argmax() == y))
        a = a + gamma*(A0 - (0 if c else 1)); al.append(a)
    return dict(cov=np.array(cov), sz=np.array(sz), fire=np.array(fire), corr=np.array(corr), alpha=np.array(al), a_used=np.array(au))

rows, traj = [], {}
for d in ["BNCI2014_001", "Zhou2016"]:
    for m in MODELS[:2]:
        rs = [r for r in load_all(m) if r["dataset"] == d]
        for g in GAMMAS:
            R = {r["subject"]: replay(r, g) for r in rs}
            traj.update({(d, m, g, s): v for s, v in R.items()})
            sc_ = [v["cov"].mean() for v in R.values()]
            nf = sum(v["fire"].sum() for v in R.values())
            rows.append(dict(dataset=d, model=m, gamma=g, mean_coverage=np.mean(sc_), lowest_subject_coverage=np.min(sc_),
                             mean_set_size=np.mean([v["sz"].mean() for v in R.values()]),
                             firing=nf/sum(len(v["cov"]) for v in R.values()),
                             fired_accuracy=sum(v["corr"].sum() for v in R.values())/nf,
                             max_alpha_t=max(v["alpha"].max() for v in R.values())))
S = pd.DataFrame(rows); S.to_csv(DER/"aci_gamma_sweep.csv", index=False)
print(S.round(3).to_string())
z = S[S.dataset == "Zhou2016"]; z5 = z[z.gamma == .05]
print("Zhou g=.05 cov", z5.mean_coverage.round(3).tolist(), "S3", [round(traj[("Zhou2016", m, .05, 3)]["cov"].mean(), 3) for m in MODELS[:2]], "max a", S[S.gamma == .05].max_alpha_t.max())
print("range cov", S.mean_coverage.min().round(3), S.mean_coverage.max().round(3), "lowest", S.lowest_subject_coverage.min().round(3), S.lowest_subject_coverage.max().round(3),
      "DBC Zhou size", z[z.model == "DBConformer"].mean_set_size.min().round(2), z[z.model == "DBConformer"].mean_set_size.max().round(2))

# Table S4b
L = ["| Dataset | Model | gamma | Mean coverage | Lowest subject | Mean set size | Firing | Fired accuracy | Max alpha_t |", "|---|---|---|---|---|---|---|---|---|"]
for _, s in S.iterrows():
    L.append(f"| {s.dataset} | {MLABEL[s.model]} | {s.gamma} | {s.mean_coverage:.3f} | {s.lowest_subject_coverage:.3f} | {s.mean_set_size:.2f} | {s.firing:.3f} | {s.fired_accuracy:.3f} | {s.max_alpha_t:.3f} |")
(TAB/"tableS4b_gamma_sweep.md").write_text("\n".join(L) + "\n\nACI replayed from cached phase4 probabilities, alpha_1 = 0.10, alpha_t clamped to [0.001, 0.999], test trials in stored recording order. Coverage and set size are means over subjects; firing and fired accuracy are pooled over trials.\n")

# Fig 3
SC = pd.read_csv(DER/"zhou_session_counts.csv").set_index("subject")     # from p3a_zhou_sessions.py (MOABB metadata, no training)
n1 = int(SC.loc[3, "n_session1"])                                       # session 1 trials of subject 3 come first in the test sequence
fig, ax = plt.subplots(1, 4, figsize=(W2, 76*MM), layout="constrained")
fig.get_layout_engine().set(w_pad=0.04, wspace=0.05)
n = len(traj[("Zhou2016", "EEGNet_EA", .05, 3)]["cov"]); t = np.arange(1, n+1)
assert n == int(SC.loc[3, "n_test"])
for m in MODELS[:2]:
    v = traj[("Zhou2016", m, .05, 3)]
    r = [r for r in load_all(m) if r["dataset"] == "Zhou2016" and r["subject"] == 3][0]
    st = replay(r, 0.0)
    ax[0].plot(t, np.cumsum(st["cov"])/t, color=MCOL[m], ls="--", lw=1)
    ax[0].plot(t, np.cumsum(v["cov"])/t, color=MCOL[m], lw=1.2)
    ax[1].plot(t, v["a_used"], color=MCOL[m], lw=1)          # alpha_t used to form the set at trial t (alpha_1 = 0.10), after the clamp
    print(m, "subject 3: alpha_t at trial 1 =", v["a_used"][0], "; steps at the lower clamp (0.001):", int((v["a_used"] <= CL[0] + 1e-12).sum()), "; max alpha_t used", round(v["a_used"].max(), 3))
for a_ in ax[:2]:
    a_.axvline(n1 + .5, color="gray", lw=.8, ls=":"); a_.set_xlabel("test trial")
ax[0].axhline(.9, color="gray", lw=.6); ax[0].set_ylabel("running coverage"); ax[0].set_ylim(.55, 1.0)
ax[0].text(n1 + 8, .995, "session 1 | 2", fontsize=8, va="top")
ax[1].axhline(.1, color="gray", lw=.6); ax[1].set_ylabel(r"$\alpha_t$ (after clamp)")
for m in MODELS[:2]:
    q = z[z.model == m]
    ax[2].plot(q.gamma, q.mean_coverage, color=MCOL[m], marker="o", ms=3)
    ax[2].plot(q.gamma, q.lowest_subject_coverage, color=MCOL[m], marker="s", ms=3, ls="--")
    ax[3].plot(q.gamma, q.mean_set_size, color=MCOL[m], marker="o", ms=3)
ax[2].axhline(.9, color="gray", lw=.6)
for a_ in ax[2:]: a_.set_xscale("log"); a_.set_xlabel(r"$\gamma$")
ax[2].set_ylabel("coverage (Zhou2016)"); ax[3].set_ylabel("mean set size (Zhou2016)")
for a_, l in zip(ax, "abcd"): a_.text(-.02, 1.02, l, transform=a_.transAxes, fontweight="bold", fontsize=8, va="bottom")
H_ = [plt.Line2D([], [], color=MCOL[m], lw=1.5) for m in MODELS[:2]] + [plt.Line2D([], [], color="k", ls="--", lw=1), plt.Line2D([], [], color="k", lw=1.2),
      plt.Line2D([], [], color="k", marker="o", ms=3, lw=1), plt.Line2D([], [], color="k", marker="s", ms=3, ls="--", lw=1)]
fig.legend(H_, ["EEGNet", "DBConformer", "static threshold (a)", "ACI (a, b)", "mean subject coverage (c)", "lowest subject (c)"], loc="outside lower center", ncol=3, frameon=False, fontsize=8, columnspacing=2.0, handlelength=2.0)
save(fig, "fig3_aci")
