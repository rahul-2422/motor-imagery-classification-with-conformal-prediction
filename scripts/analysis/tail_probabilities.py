"""R3 tail probabilities (paper Results R3).

Simulates exchangeable subjects with each subject's own calibration and test sizes: per subject-fold,
U ~ Beta(k, n_cal + 1 - k) with k = ceil((n_cal + 1)(1 - alpha)), covered ~ Binomial(n_test, U),
folds pooled per subject, subject coverages averaged over subjects. Reports
P(simulated mean coverage <= observed mean coverage) for each dataset x model (native classes, alpha = 0.10).

Recovered unchanged in logic from the 2026-12-11 verification (reports/verification_2026-12/v3_simulation_settings.md);
the helper functions (load, kk, qhat, unit_stats) are the ones that run used from its temporary helper file.
Seed 0, 20,000 draws, one generator shared across all cells (order: datasets, then models).
Reads results/phase4/probs (EEGNet_EA, DBConformer) and results/phase6/probs (LaBraM_probe).
Writes results/derived/r3_tail_probabilities.csv.
"""
import glob, re, math
from pathlib import Path
import numpy as np, pandas as pd

R = Path(__file__).resolve().parents[2]
NAME = re.compile(r"(.+?)_(EEGNet_EA|DBConformer|LaBraM_probe)_subj(\d+)_fold(\d+)\.npz")
DS = ["BNCI2014_001", "Zhou2016", "Weibo2014", "PhysionetMI"]
MODELS = ["EEGNet_EA", "DBConformer", "LaBraM_probe"]
ALPHA = 0.10


def load(d):
    out = {}
    for p in sorted(glob.glob(str(R / d / "probs" / "*.npz"))):
        ds, m, s, f = NAME.fullmatch(Path(p).name).groups()
        z = np.load(p)
        out[(ds, m, int(s), int(f))] = {k: z[k] for k in ("val_probs", "y_val", "test_probs", "y_test", "T")}
    return out


def kk(n, alpha=ALPHA): return int(math.ceil(round((n + 1) * (1 - alpha), 9)))


def qhat(scores, alpha=ALPHA):
    n = len(scores); k = kk(n, alpha)
    if k > n: return np.inf
    return float(np.sort(scores)[k - 1])


def cal_scores(u): return 1 - u["val_probs"][np.arange(len(u["y_val"])), u["y_val"]]


def covered(u, alpha=ALPHA):
    q = qhat(cal_scores(u), alpha); P, y = u["test_probs"], u["y_test"]
    return int(((P >= 1 - q)[np.arange(len(y)), y]).sum())


def main():
    rng = np.random.default_rng(0); S = 20000
    units = {**load("results/phase4"), **load("results/phase6")}
    rows = []
    for d in DS:
        for m in MODELS:
            by = {}
            for k in [k for k in units if k[:2] == (d, m)]: by.setdefault(k[2], []).append(k)
            sub_cov, obs_cov, e_mean = [], [], []
            for s, kl in sorted(by.items()):
                cs = np.zeros(S); tot = 0; ec = 0.0; oc = 0
                for k in sorted(kl):
                    u = units[k]; nc, nt = len(u["y_val"]), len(u["y_test"]); kq = kk(nc)
                    if kq > nc: U = np.ones(S); eu = 1.0
                    else: U = rng.beta(kq, nc + 1 - kq, S); eu = kq / (nc + 1)
                    cs += rng.binomial(nt, U); tot += nt; ec += nt * eu; oc += covered(u)
                sub_cov.append(cs / tot); obs_cov.append(oc / tot); e_mean.append(ec / tot)
            mean_sim = np.mean(sub_cov, axis=0); obs = np.mean(obs_cov)
            rows.append(dict(dataset=d, model=m, n_subjects=len(by), expected_mean_coverage=np.mean(e_mean),
                             observed_mean_coverage=obs, p_sim_mean_le_observed=(mean_sim <= obs).mean(),
                             n_draws=S, seed=0))
    out = pd.DataFrame(rows)
    dst = R / "results" / "derived" / "r3_tail_probabilities.csv"
    out.to_csv(dst, index=False)
    print(out.round(4).to_string(index=False))


if __name__ == "__main__":
    main()
