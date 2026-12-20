"""P12(c): harmonized DBConformer PhysionetMI, one-fold variant: only subject 33 fold 1 (stored T negative) is refitted with a positive T."""
from pcommon import *
rs = [r for r in load_all("DBConformer", True, onefold=True) if r["dataset"] == "PhysionetMI"]
pq = quantile(np.concatenate([1 - r["vp"][np.arange(len(r["yv"])), r["yv"]] for r in rs]), 0.10)      # one threshold from all calibration scores
per = {}
for r in rs:
    s = fold_stats(r); mask = r["tp"] >= 1 - pq
    a = per.setdefault(r["subject"], np.zeros(8))
    a += [s["covered"], s["size_sum"], s["n_test"], mask[np.arange(len(r["yt"])), r["yt"]].sum(), s["fired"], s["fired_correct"], 0, 0]
P = pd.DataFrame(per, index=["cov", "size", "n", "pcov", "fired", "fc", "_", "__"]).T
c, pc = P["cov"]/P["n"], P["pcov"]/P["n"]
out = pd.DataFrame([dict(variant="one-fold refit (subject 33 fold 1 positive T, others stored)", mean_coverage=round(c.mean(), 4), mean_set_size=(P["size"]/P["n"]).mean(), misses=int((c < .9).sum()), n_subjects=len(c),
    firing=P.fired.sum()/P.n.sum(), fired_accuracy=P.fc.sum()/P.fired.sum(), persubject_mean=c.mean(), persubject_sd=c.std(), persubject_min=c.min(),
    pooled_mean=pc.mean(), pooled_sd=pc.std(), pooled_min=pc.min(), T_subject33_fold1=onefold_T(), subject33_coverage=c.loc[33])])
out.to_csv(DER/"harmonized_dbconformer_onefold.csv", index=False)
print(out.T.to_string())
d = dict(coverage=(0.933, c.mean()), set_size=(2.40, (P["size"]/P["n"]).mean()), misses=(27, int((c < .9).sum())), pooled_mean=(0.905, pc.mean()), persubject_sd=(0.043, c.std()), pooled_sd=(0.045, pc.std()))
for k, (dr, v) in d.items(): print(f"draft {k} {dr} vs computed {v:.4f}  diff {v-dr:+.4f}")
