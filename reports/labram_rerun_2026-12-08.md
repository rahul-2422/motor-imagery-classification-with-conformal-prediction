# LaBraM Phase 6 rerun: 4 Hz (main) and 0.1 Hz (side check)

"Old" is git tag `results-v3-pre-labram-rerun` (8 to 32 Hz input, CLS token, temperature that could go negative). alpha = 0.10.

Accuracy, coverage and set size are means over subjects. Firing rate is pooled over test trials. All values are recomputed from the cached probabilities.

## Completion

Both runs finished without errors, native and harmonized (608 cached units each).

The 0.1 Hz check had not been run when this report was started. It was run on 2026-12-08 with `scripts/deferred/phase6_0p1hz.py`, which changes only the lower band edge. Outputs are in `results/phase6_0p1hz/` and `results/phase6_0p1hz_harmonized/`. No existing result was modified.

## Native class sets

| Dataset | Run | Accuracy | Coverage | Set size | Firing rate (fired, correct) |
|---|---|---|---|---|---|
| BNCI2014_001 | old | 29.0% | 89.7% | 3.43 | 0.00% (0) |
| | 4 Hz | 28.3% | 90.7% | 3.49 | 0.00% (0) |
| | 0.1 Hz | 29.7% | 90.7% | 3.47 | 0.12% (3, 1) |
| Zhou2016 | old | 42.5% | 87.0% | 2.38 | 6.32% (75, 40) |
| | 4 Hz | 43.7% | 89.0% | 2.54 | 4.64% (55, 26) |
| | 0.1 Hz | 41.1% | 91.6% | 2.65 | 1.69% (20, 14) |
| Weibo2014 | old | 17.7% | 91.1% | 6.07 | 0.00% (0) |
| | 4 Hz | 18.9% | 90.4% | 5.99 | 0.00% (0) |
| | 0.1 Hz | 20.7% | 90.8% | 5.86 | 0.04% (2, 1) |
| PhysionetMI | old | 47.6% | 94.0% | 4.51 | 0.02% (4, 2) |
| | 4 Hz | 48.3% | 93.6% | 4.44 | 0.30% (57, 39) |
| | 0.1 Hz | 48.3% | 93.7% | 4.31 | 2.07% (393, 302) |

## Harmonized (left hand, right hand, feet)

| Dataset | Run | Accuracy | Coverage | Set size | Firing rate (fired, correct) |
|---|---|---|---|---|---|
| BNCI2014_001 | old | 33.9% | 89.4% | 2.61 | 2.21% (43, 19) |
| | 4 Hz | 37.0% | 90.0% | 2.62 | 0.67% (13, 6) |
| | 0.1 Hz | 36.6% | 88.2% | 2.60 | 1.65% (32, 21) |
| Zhou2016 | old | 42.5% | 87.0% | 2.38 | 6.32% (75, 40) |
| | 4 Hz | 43.7% | 89.0% | 2.54 | 4.64% (55, 26) |
| | 0.1 Hz | 41.1% | 91.6% | 2.65 | 1.69% (20, 14) |
| Weibo2014 | old | 34.3% | 91.5% | 2.68 | 2.07% (49, 14) |
| | 4 Hz | 34.0% | 90.5% | 2.71 | 0.68% (16, 2) |
| | 0.1 Hz | 35.6% | 89.0% | 2.65 | 0.63% (15, 4) |
| PhysionetMI | old | 34.5% | 92.8% | 2.76 | 0.31% (23, 5) |
| | 4 Hz | 34.5% | 92.1% | 2.75 | 1.36% (100, 29) |
| | 0.1 Hz | 35.1% | 92.2% | 2.73 | 1.41% (104, 41) |

Chance is 33.3%.

## PhysionetMI "rest" (native, all 5 folds, 19,022 test trials)

| Model and run | Test trials predicted rest | Rest share of fired commands |
|---|---|---|
| LaBraM, old | 98.04% | 100% of 4 |
| LaBraM, 4 Hz | 99.99% | 100% of 57 |
| LaBraM, 0.1 Hz | 99.24% | 100% of 393 |
| EEGNet (unchanged) | 49.6% | 96.3% of 1860 |
| DBConformer (unchanged) | 58.1% | 98.0% of 3013 |

Every command LaBraM fires on PhysionetMI is "rest", in all three runs. No LaBraM run issues a movement command there.

## Pooled calibration cells with mean coverage below 90% (of 12)

| Setting | Old | 4 Hz | 0.1 Hz |
|---|---|---|---|
| Native | 9 | **11** | 10 |
| Harmonized | 7 | **8** | 8 |

Per-subject calibration, for comparison: native 5, 4, 3; harmonized 4, 4, 4.

The 8 EEGNet and DBConformer cells are fixed, so differences come from the 4 LaBraM cells. Several of those sit close to 90% (native pooled means run from 87.3% to 90.4% in the two new runs), so the count is sensitive to small changes.

## Temperature

No LaBraM temperature is negative in the 4 Hz or 0.1 Hz runs.

One negative temperature remains elsewhere: harmonized **DBConformer**, PhysionetMI subject 33, fold 1 (`results/phase4_harmonized`). That run was not repeated.

Positive does not mean well behaved. Many harmonized LaBraM fits are very large, which flattens the probabilities to almost uniform:

| Run | Median T | Units with T > 100 (of 608) |
|---|---|---|
| 4 Hz native | 1.03 | 3 |
| 4 Hz harmonized | 5.01 | 271 |
| 0.1 Hz native | 1.10 | 1 |
| 0.1 Hz harmonized | 2.87 | 213 |

A very large T means the calibration split gave no support for the probe's confidence. The class ranking, and so accuracy, is unaffected.

## Pipeline settings (`scripts/phase6_foundation_model.py`)

| Item | Value | Line |
|---|---|---|
| Resampling | 200 Hz | 94, 156 |
| Scaling | microvolts / 100 (0.1 mV units) | 96, 165 |
| Readout | **mean pool** of patch tokens, not the CLS token: all channels, first round(samples / 200) one-second patches | 184 to 192 |
| Band | 4 to 75 Hz (0.1 to 75 Hz in the side check); upper edge 63 Hz for PhysionetMI subjects 88, 92, 100 (128 Hz) | 87 to 91, 147 to 149 |
| Notch: BNCI2014_001 | 50 Hz | 89, 143 |
| Notch: Zhou2016 | 50 Hz | 89, 143 |
| Notch: Weibo2014 | 50 Hz | 89, 143 |
| Notch: PhysionetMI | 60 Hz | 89, 143 |

Filters are applied to the signal as MOABB provides it, before epoching. For Weibo2014 that signal is built by joining stored trials with a buffer, so a 0.1 Hz high-pass there is less trustworthy than on a true continuous recording.

## EEGNet and DBConformer

Unchanged. `results/phase2`, `phase3`, `phase4`, `phase5` (and harmonized) are identical to the tag, as are the EEGNet and DBConformer rows of every phase 7 table and of `native_vs_harmonized_summary.csv`.

## Reading

Neither band edge makes the frozen probe useful. Accuracy stays near chance, and the choice of 4 Hz or 0.1 Hz does not change any conclusion about gating. Why the probe is this weak is open (PROGRESS.md, Blocker B7).
