# V3. Simulation behind expected misses and tail probabilities

Read-only verification. Cached npz files only (results/phase4 for EEGNet and DBConformer, results/phase6 for LaBraM, native classes). Quantiles recomputed. Script in /tmp only.

## 1. Where the original numbers came from

| Quantity | File and lines | Draws | Seed |
|---|---|---|---|
| (a) expected number of subject misses | `scripts/post_fix_checks.py`, section 2 (starts line 54, loop to about line 85), output in `reports/post_fix_checks.md` section 2 (line 212 onward), column `expected_n_below_0.90` | 20,000 (line 58, `S = 20_000`) | 0 (line 20, `np.random.default_rng(0)`, one generator shared by the whole script) |
| (b) lower-tail probabilities of mean coverage | Not found. No script, notebook, report or PROGRESS.md entry computes a lower-tail probability. `post_fix_checks.py` section 2 stores only the expected mean coverage, the expected misses and the observed values. `notebooks/headline_result.ipynb` was not searched cell by cell; a grep for "tail" and "P(" found nothing. | not recorded | not recorded |

The original model in (a): per fold U ~ Beta(k, n_cal + 1 - k), covered ~ Binomial(n_test, U), folds pooled per subject, a miss when subject coverage is below 0.90. The original code was not rerun.

## 2. Independent recomputation

Seed 0 (`default_rng(0)`), 20,000 draws, same model as the check list, actual per-fold n_cal and n_test from the npz files. The lower-tail probability is P(simulated mean coverage over subjects <= observed mean coverage). The observed values were recomputed from the npz files.

| Dataset | Model | Subjects | Expected misses | Observed misses | Expected mean coverage | Observed mean coverage | P(sim <= observed) |
|---|---|---|---|---|---|---|---|
| BNCI2014_001 | EEGNet | 9 | 2.86 | 4 | 0.9153 | 0.9047 | 20.6% |
| BNCI2014_001 | DBConformer | 9 | 2.85 | 2 | 0.9153 | 0.9225 | 70.0% |
| BNCI2014_001 | LaBraM | 9 | 2.87 | 4 | 0.9153 | 0.9074 | 26.3% |
| Zhou2016 | EEGNet | 4 | 1.32 | 2 | 0.9135 | 0.8369 | 0.60% |
| Zhou2016 | DBConformer | 4 | 1.34 | 4 | 0.9135 | 0.8279 | 0.27% |
| Zhou2016 | LaBraM | 4 | 1.33 | 2 | 0.9135 | 0.8901 | 18.0% |
| Weibo2014 | EEGNet | 10 | 4.40 | 2 | 0.9011 | 0.9103 | 94.1% |
| Weibo2014 | DBConformer | 10 | 4.40 | 8 | 0.9011 | 0.8985 | 32.6% |
| Weibo2014 | LaBraM | 10 | 4.43 | 3 | 0.9011 | 0.9036 | 66.9% |
| PhysionetMI | EEGNet | 109 | 14.80 | 15 | 0.9307 | 0.9304 | 45.5% |
| PhysionetMI | DBConformer | 109 | 14.78 | 9 | 0.9307 | 0.9322 | 71.4% |
| PhysionetMI | LaBraM | 109 | 14.78 | 8 | 0.9307 | 0.9357 | 97.2% |

## 3. Checks

| Check | Paper | Found | Result | Source |
|---|---|---|---|---|
| Expected misses per model, PhysionetMI | 14.8 | 14.78 to 14.80 | PASS | table above; original `post_fix_checks.md` also 14.8 |
| Expected misses per model, Weibo2014 | 4.4 | 4.40 to 4.43 | PASS | |
| Expected misses per model, BNCI2014_001 | 2.87 | 2.85 to 2.87 | PASS | original table says 2.9 |
| Expected misses per model, Zhou2016 | 1.33 | 1.32 to 1.34 | PASS | |
| Expected misses, total over 12 cells | about 70 | 70.16 (per model 23.39, 23.37, 23.40) | PASS | |
| Observed misses, total | 63 of 396 | 63 of 396 | PASS | 396 = 9+4+10+109 subjects, times 3 models |
| Observed misses, EEGNet and DBConformer | 46 | 46 (23 each) | PASS | |
| Observed misses, LaBraM | 17 | 17 | PASS | |
| LaBraM by dataset: PhysionetMI, Weibo2014, BNCI2014_001, Zhou2016 | 8, 3, 4, 2 | 8, 3, 4, 2 | PASS | |
| Lower tail, BNCI2014_001 EEGNet | 21% | 20.6% | PASS (rounds to 21%) | |
| Lower tail, BNCI2014_001 LaBraM | 27% | 26.3% | MISMATCH (rounds to 26%) | 20,000 draws; Monte Carlo SE about 0.3 points |
| BNCI2014_001 DBConformer above expectation | yes | observed 0.9225 against expected 0.9153, tail 70.0% | PASS | |
| Lower tail, Zhou2016 EEGNet | 0.5% | 0.60% | MISMATCH (0.1 point; about 2 Monte Carlo SE at 20,000 draws) | |
| Lower tail, Zhou2016 DBConformer | 0.2% | 0.27% | MISMATCH (0.07 point; about 2 Monte Carlo SE) | |
| Lower tail, Zhou2016 LaBraM | 18% | 18.0% | PASS | |

The differences in the three MISMATCH rows are within what a different seed or draw count would produce; they are reported as found, not judged. No lower-tail code was located, so the original draw count and seed for these values are unknown.

## MISMATCH list

1. Lower tail, BNCI2014_001 LaBraM: paper 27%, found 26.3%.
2. Lower tail, Zhou2016 EEGNet: paper 0.5%, found 0.60%.
3. Lower tail, Zhou2016 DBConformer: paper 0.2%, found 0.27%.
4. No source file for the lower-tail values was found (see section 1).
