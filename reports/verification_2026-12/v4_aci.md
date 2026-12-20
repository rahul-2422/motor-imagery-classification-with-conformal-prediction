# V4. ACI replay and step-size sweep

Read-only verification. Source arrays: `results/phase4/probs/*.npz`, fold 0 (the same files `scripts/phase5_drift_and_abstain.py` reads, line 57). ACI reimplemented in /tmp from the logic at lines 83 to 107 of that script: alpha_1 = 0.10, alpha_{t+1} = alpha_t + gamma (0.10 - err_t), alpha clamped to [0.001, 0.999] only when the quantile is computed (alpha_t itself is not clamped), quantile recomputed per trial as the k-th smallest calibration score, set = classes with p >= 1 - q, test trials in stored order. EEGNet and DBConformer on BNCI2014_001 and Zhou2016, native classes.

Replay check: at gamma 0.05 the reimplementation reproduces `results/phase5/phase5_drift_coverage.csv`. Mean coverage and set size there: BNCI2014_001 EEGNet 0.8997 and 2.036, DBConformer 0.8997 and 1.787; Zhou2016 EEGNet 0.8997 and 1.476, DBConformer 0.8971 and 1.349.

## Is the stored test order the recording order?

Evidence, not proof:
- The docstring of `phase5_drift_and_abstain.py` (lines 19 to 23) states the cross-session loaders in `phase2_baseline_suite.py` never shuffle the test session (lines 46 to 54 select the test session by a metadata mask, no shuffle or split).
- BNCI2014_001: the stored `y_test` of subjects 1, 2 and 3 has exactly 12 trials of each of the 4 classes in every consecutive block of 48 (checked on the first 6 blocks of each). That is the session's run structure (6 runs of 48), which a shuffled order would not reproduce.
- Zhou2016: the first 40 labels are identical for subjects 1, 2 and 3 (0, 1, 1, 2, 0, 2, 1, 0, ...), so the order is a fixed per-session presentation sequence shared across subjects, not a random permutation per subject. Subject 2 has 285 and subject 3 has 301 test trials, so the test set is the pooled sessions 1 and 2 as stated at `phase2_baseline_suite.py` line 54.
- Not verified: that trials are in time order within a pooled pair of sessions. The Zhou test set concatenates sessions 1 and 2.

## Checks at gamma 0.05 (static to ACI)

| Check | Paper | Found | Result |
|---|---|---|---|
| Zhou2016 EEGNet coverage | 0.837 to 0.900 | 0.837 to 0.900 | PASS |
| Zhou2016 DBConformer coverage | 0.828 to 0.897 | 0.828 to 0.897 | PASS |
| BNCI2014_001 EEGNet coverage | 0.905 to 0.900 | 0.905 to 0.900 | PASS |
| BNCI2014_001 DBConformer coverage | 0.922 to 0.900 | 0.922 to 0.900 | PASS |
| Zhou2016 EEGNet set size | 1.13 to 1.48 | 1.13 to 1.48 | PASS |
| Zhou2016 DBConformer set size | 0.98 to 1.35 | 0.98 to 1.35 | PASS |
| BNCI2014_001 EEGNet set size | 1.92 to 2.04 | 1.92 to 2.04 | PASS |
| BNCI2014_001 DBConformer set size | 1.81 to 1.79 | 1.81 to 1.79 | PASS |
| Zhou2016 EEGNet firing | 75.3% to 65.3% | 75.3% to 65.3% | PASS |
| Zhou2016 DBConformer firing | 90.1% to 72.9% | 90.1% to 72.9% | PASS |
| BNCI2014_001 EEGNet firing | 42.6% to 41.9% | 42.6% to 41.9% | PASS |
| BNCI2014_001 DBConformer firing | 50.6% to 49.6% | 50.6% to 49.6% | PASS |
| Zhou2016 EEGNet fired accuracy | 0.878 to 0.866 | 0.878 to 0.866 | PASS |
| Zhou2016 DBConformer fired accuracy | 0.877 to 0.896 | 0.877 to 0.896 | PASS |
| BNCI2014_001 fired accuracy | not stated | EEGNet 0.872 to 0.868, DBConformer 0.900 to 0.892 | n/a |
| Zhou2016 subject 3 coverage, EEGNet | 0.615 to 0.894 | 0.615 to 0.894 | PASS |
| Zhou2016 subject 3 coverage, DBConformer | 0.714 to 0.897 | 0.714 to 0.897 | PASS |
| Every subject under ACI between 0.893 and 0.906 | 0.893 to 0.906 | lowest 0.893 (Zhou DBConformer), highest 0.906 (BNCI) | PASS |
| Max alpha_t: BNCI EEGNet, BNCI DBConformer, Zhou EEGNet, Zhou DBConformer | 0.315, 0.290, 0.285, 0.220 | 0.315, 0.290, 0.285, 0.220 | PASS |
| The clamp never binds | never | **binds at the lower end** (see below) | MISMATCH |

Firing and fired accuracy are pooled over trials; coverage and set size are means over subjects (each subject has one fold).

### The clamp

alpha_t is not bounded below by the update rule: each covered trial lowers it by 0.005 at gamma 0.05. It falls below 0.001 and is then clamped to 0.001 for the quantile, at which k > n and the set holds every class. The upper clamp (0.999) never binds.

| gamma | Subject runs touching the floor (of 26: BNCI 9 and Zhou 4, for each of two models) | Trial steps below the floor | Lowest unclamped alpha_t |
|---|---|---|---|
| 0.005, 0.01, 0.02 | 0 | 0 | 0.010 (gamma 0.02, BNCI DBConformer) |
| 0.05 | BNCI DBConformer 4, BNCI EEGNet 5, Zhou DBConformer 3, Zhou EEGNet 2 (14 subject runs) | 52, 13, 10, 18 (same order) of 2,592, 2,592, 1,186, 1,186 (93 of 7,556) | -0.025 |
| 0.10 | 9, 8, 4, 3 in the same order (24 subject runs) | 173, 97, 127, 101 (498 of 7,556) | -0.070 |

The "max alpha_t" values above refer to the upper side, which is unaffected.

## Gamma sweep, native

Coverage and lowest subject are over subjects; set size likewise; firing and fired accuracy pooled over trials.

| Dataset | Model | gamma | Coverage | Lowest subject | Set size | Firing | Fired accuracy | Max alpha_t |
|---|---|---|---|---|---|---|---|---|
| BNCI2014_001 | EEGNet | 0.005 | 0.9001 | 0.8819 | 1.921 | 43.6% | 0.869 | 0.154 |
| BNCI2014_001 | EEGNet | 0.01 | 0.9016 | 0.8889 | 1.935 | 43.3% | 0.869 | 0.208 |
| BNCI2014_001 | EEGNet | 0.02 | 0.9005 | 0.8924 | 1.949 | 43.4% | 0.868 | 0.266 |
| BNCI2014_001 | EEGNet | 0.05 | 0.8997 | 0.8958 | 2.036 | 41.9% | 0.868 | 0.315 |
| BNCI2014_001 | EEGNet | 0.1 | 0.8997 | 0.8958 | 2.099 | 41.1% | 0.869 | 0.430 |
| BNCI2014_001 | DBConformer | 0.005 | 0.9070 | 0.8715 | 1.705 | 52.5% | 0.899 | 0.157 |
| BNCI2014_001 | DBConformer | 0.01 | 0.9032 | 0.8785 | 1.676 | 53.9% | 0.896 | 0.195 |
| BNCI2014_001 | DBConformer | 0.02 | 0.9008 | 0.8889 | 1.686 | 53.2% | 0.896 | 0.230 |
| BNCI2014_001 | DBConformer | 0.05 | 0.8997 | 0.8958 | 1.787 | 49.6% | 0.892 | 0.290 |
| BNCI2014_001 | DBConformer | 0.1 | 0.9001 | 0.8993 | 1.902 | 46.8% | 0.897 | 0.380 |
| Zhou2016 | EEGNet | 0.005 | 0.8957 | 0.8538 | 1.335 | 70.4% | 0.877 | 0.140 |
| Zhou2016 | EEGNet | 0.01 | 0.8998 | 0.8771 | 1.376 | 68.0% | 0.874 | 0.169 |
| Zhou2016 | EEGNet | 0.02 | 0.9005 | 0.8870 | 1.421 | 67.1% | 0.873 | 0.238 |
| Zhou2016 | EEGNet | 0.05 | 0.8997 | 0.8937 | 1.476 | 65.3% | 0.866 | 0.285 |
| Zhou2016 | EEGNet | 0.1 | 0.9005 | 0.8970 | 1.605 | 58.7% | 0.862 | 0.430 |
| Zhou2016 | DBConformer | 0.005 | 0.8880 | 0.8738 | 1.131 | 86.8% | 0.881 | 0.108 |
| Zhou2016 | DBConformer | 0.01 | 0.8922 | 0.8837 | 1.159 | 84.8% | 0.881 | 0.116 |
| Zhou2016 | DBConformer | 0.02 | 0.8955 | 0.8904 | 1.227 | 80.3% | 0.888 | 0.164 |
| Zhou2016 | DBConformer | 0.05 | 0.8971 | 0.8933 | 1.349 | 72.9% | 0.896 | 0.220 |
| Zhou2016 | DBConformer | 0.1 | 0.8988 | 0.8967 | 1.581 | 60.6% | 0.897 | 0.310 |

## Sweep checks

| Check | Paper | Found | Result |
|---|---|---|---|
| Mean coverage across the sweep | 0.888 to 0.907 | 0.8880 to 0.9070 | PASS |
| Lowest subject rises from 0.854 to 0.896 | 0.854 to 0.896 | smallest over the four pairs at gamma 0.005 is 0.8538 (Zhou EEGNet); smallest at gamma 0.1 is 0.8958 (BNCI EEGNet) | PASS (reading: minimum over pairs at each end) |
| DBConformer Zhou2016 set size rises from 1.13 to 1.58 | 1.13 to 1.58 | 1.131 to 1.581 | PASS |
| Max alpha_t at most 0.43 across the sweep | 0.43 | 0.4300 (0.43000000000000155 in floating point, gamma 0.1, BNCI and Zhou EEGNet) | PASS (rounding) |

## MISMATCH list

1. "The clamp never binds": at gamma 0.05 it binds at the lower end (alpha_t below 0.001) on 14 subject runs and 93 of 7,556 trial steps, and at gamma 0.1 on 24 subject runs and 498 steps. It never binds at gamma 0.02 or below. On those steps the quantile uses alpha 0.001, so the set holds all classes.
