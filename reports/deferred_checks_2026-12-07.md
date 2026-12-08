# Deferred checks, 2026-12-07

Settings: alpha = 0.10, native class sets unless stated. No network was retrained. Stored q_hat was never read. Nothing existing under results/, reports/, the paper folder or scripts/ was changed.

Code: `scripts/deferred/deferred_checks.py` and `scripts/deferred/extras.py`. Outputs and logs: `results/deferred_2026-12-07/`.

"draft" means the paper draft (not published in this repository).

## Found outside the list: the LaBraM input band is 8 to 32 Hz, not 4 to 40 Hz

`phase6_foundation_model.py:132` calls `MotorImagery()` with default arguments. In moabb 1.7.2 the default filter is `[[8, 32]]` (`moabb/paradigms/motor_imagery.py:217-218`, also printed from `MotorImagery().filters`). The 4 to 40 Hz filter at `phase6_foundation_model.py:135` is applied after that, so it cannot restore the removed bands. The draft (lines 162 to 163) says 4 to 40 Hz. That statement is wrong for every LaBraM number, native and harmonized.

## A1. Temperature clamp bug

CHANGED: the bug is confirmed, and refitting changes LaBraM PhysionetMI numbers and one harmonized DBConformer cell.

Code: `scripts/common.py:104` clamps T inside the loss only, and line 109 returns the unclamped `T.item()`.

Counts of T <= 0 (source: the per-fold T in every phase4 and phase6 npz, 1824 units per setting):

| Setting | Count | Where |
|---|---|---|
| Native | 10 | LaBraM PhysionetMI: subjects 12, 14, 31, 34, 88, 90, 92 (twice), 100, 108. Matches the expected list. |
| Harmonized | 1 | **DBConformer** PhysionetMI, subject 33, fold 1, T = -4.09. No LaBraM unit. |

No positive T is below 0.001. `phase2_results.csv` and `phase3_results.csv` have no T <= 0, but they store the mean T over folds, and per-fold T was not saved for those phases. A negative fold could be hidden there and cannot be checked from the cache.

Refitted T (`a1_refit_temperatures.csv`): the 10 native units move to 0.98 to 1.00, the harmonized unit to 0.42.

Native LaBraM PhysionetMI (`a1_old_vs_fixed.csv`):

| Quantity | Old | Fixed | Preview |
|---|---|---|---|
| Accuracy | 0.476 | 0.483 | 0.483 |
| Coverage | 0.940 | 0.939 | 0.939 to 0.940 |
| Mean set size | 4.51 | 4.49 | |
| ECE, temperature scaled | 0.130 | 0.125 | about 0.126 |
| ECE, uncalibrated | 0.098 | 0.098 | 0.099 |
| Firing (trials, correct) | 0.02% (4, 2) | 0.02% (4, 2) | 0.02% (4, 2) |
| Subject misses | 3 of 109 | 3 of 109 | 3 of 109 |
| Rest class coverage | 0.998 | 1.000 | 0.998 |
| Pooled-threshold mean | 0.901 | **0.898** | 0.901 |
| Pooled-threshold SD | 0.046 | **0.037** | 0.046 |
| Per-subject SD | 0.022 | 0.022 | 0.022 |

The previews for rest coverage and the pooled threshold match the old values, not the fixed ones. The pooled mean crosses below 0.90, so the native Ablation 2 count of pooled cells below target goes from 9 to **10 of 12**. The other two Ablation 2 counts (closer to target 6 and 6, smaller spread 9 of 12) do not change.

Per-class coverage, classes 0, 1, 2, 4: old 0.894, 0.975, 0.850, 0.820; fixed 0.889, 0.975, 0.844, 0.820. Per-class set size, rest against the others: old 4.49 against 4.51 to 4.53; fixed 4.47 against 4.49 to 4.52 (`a1_sweep_and_class_sizes.csv`). Commands fired at targets 80, 90, 95: old 40, 4, 2; fixed 42, 4, 2.

Harmonized DBConformer PhysionetMI, old to fixed: accuracy 0.524 to 0.525, coverage 0.934 to 0.933, set size 2.41 to 2.40, firing 14.3% to 14.4% (1051 to 1065 trials), subject misses 26 to 27. Harmonized LaBraM PhysionetMI is unaffected (accuracy stays 0.345).

Changes to the draft: lines 211, 235, 269, 286 to 287, 294 to 296, 321 and 322 (see the closing table). The ECE count at lines 221 to 223 does not change. Ablation 1 was not recomputed for the fixed units; the draft quotes no number from it that depends on them.

## A2. LaBraM PhysionetMI over-coverage

DONE: the excess survives the temperature fix and is reproduced by the stratified split itself, with no calibration to test difference.

545 subject-folds per model (`a2_cal_vs_test_scores.csv`), means over subjects, temperature fixed. EEGNet_EA has no affected unit. LaBraM values before the fix are almost identical.

| Quantity | LaBraM probe | EEGNet_EA |
|---|---|---|
| Mean test minus mean calibration score | -0.0007 (SE 0.0002) | -0.0046 (SE 0.0028) |
| Pooled SD of scores within a unit | 0.122 | 0.295 |
| Two-sample KS statistic | 0.154 | 0.192 |
| Units with KS p < 0.05 | 0.0% | 1.8% |
| Test share above calibration 90th percentile | 11.2% | 12.6% |
| Test share above calibration 95th percentile | 7.0% | 8.1% |
| Coverage, observed | 0.939 | 0.930 |
| Coverage, expected k/(n+1) | 0.931 | 0.931 |

The per-unit KS test has little power at these sizes (about 28 against 35 trials).

Re-splitting each unit's pooled calibration and test scores 200 times (`a2_resplit.csv`, `a2_resplit_stratified.csv`):

| Re-split | LaBraM probe, mean (95% range) | EEGNet_EA |
|---|---|---|
| Random | 0.931 (0.925 to 0.937) | 0.931 (0.926 to 0.936) |
| Keeping each class's calibration and test counts | **0.940 (0.936 to 0.944)** | 0.932 (0.927 to 0.937) |
| Observed | 0.939 | 0.930 |

Answer: the excess is not evidence that calibration and test scores differ for the probe. It appears when the same scores are re-split with class counts held fixed, which is what the stratified protocol does. Ties at the threshold are not involved (excess tie share 0). The likely mechanism is that the probe's scores depend mostly on the true class (it almost always predicts rest, see A5), so fixing class counts shifts coverage; the mechanism was not tested separately. The bound of about 0.934 assumes exchangeable random splits, so it does not apply to a stratified split.

No subject's calibration trials enter the probe's training data: confirmed. `phase6_foundation_model.py:218-220` splits each subject's training fold into train and val, and only `emb_train` and `y_train` are appended to the pooled set (lines 226 to 227). This holds within a fold. A trial that is calibration data in one fold can be training data for another fold's probe, which is a separate model.

Draft: no number changes. Line 246 compares PhysionetMI coverage with 93.1%.

## A3. Label encoding

DONE: confirmed, and all maps match the expected ones.

Sorted string labels: `phase2_baseline_suite.py:70` and `:143`; `phase3_transformer_baseline.py` `get_raw_splits` (the two `sorted(np.unique(...))` lines); `phase4_conformal.py` has no encoding of its own and imports `get_raw_splits` (lines 59 and 75); `phase6_foundation_model.py:208-210`, over all subjects of the fold. `remap_labels` at `phase6_foundation_model.py:170` is not called.

| Dataset | Native | Harmonized |
|---|---|---|
| BNCI2014_001 | 0 feet, 1 left_hand, 2 right_hand, 3 tongue | 0 feet, 1 left_hand, 2 right_hand |
| Zhou2016 | 0 feet, 1 left_hand, 2 right_hand | same |
| Weibo2014 | 0 feet, 1 hands, 2 left_hand, 3 left_hand_right_foot, 4 rest, 5 right_hand, 6 right_hand_left_foot | 0 feet, 1 left_hand, 2 right_hand |
| PhysionetMI | 0 feet, 1 hands, 2 left_hand, 3 rest, 4 right_hand | 0 feet, 1 left_hand, 2 right_hand |

Draft: no change.

## A4. Fired-class count, all folds

DONE: fold-0 PhysionetMI and all-fold Weibo2014 previews match exactly.

Source: `results/phase4/probs`, output `a4_fired_class.csv`.

| Dataset, model, scope | Rest share of fired | Movement firing (share of trials) | Movement correct | Rest accuracy |
|---|---|---|---|---|
| PhysionetMI EEGNet_EA, fold 0 | 95.9% | 0.39% | 7 of 15 | 0.878 |
| PhysionetMI DBConformer, fold 0 | 96.8% | 0.44% | 12 of 17 | 0.898 |
| PhysionetMI EEGNet_EA, all folds | **96.3%** | **0.36%** | 40 of 69 (0.580) | 0.896 |
| PhysionetMI DBConformer, all folds | **98.0%** | **0.31%** | 40 of 59 (0.678) | 0.908 |
| Weibo2014 EEGNet_EA, all folds | 45.2% | 11.2% | 509 of 620 (0.821) | 0.988 |
| Weibo2014 DBConformer, all folds | 49.3% | 13.2% | 607 of 729 (0.833) | 0.993 |

Draft: it quotes none of these.

## A5. LaBraM PhysionetMI majority-class behaviour

DONE: with a positive temperature the probe predicts rest on 99.99% of test trials.

Source: `results/phase6/probs`, output `a5_argmax_rest_share.csv`. True rest share of test trials is 48.3%.

| Version | Fold 0 | Fold 1 | Fold 2 | Fold 3 | Fold 4 | Overall |
|---|---|---|---|---|---|---|
| Stored T (10 negative) | 96.1% | 94.9% | 100% | 99.3% | 100% | 98.0% |
| Fixed T | 99.97% | 100% | 100% | 100% | 100% | 99.99% |
| Uncalibrated | 99.97% | 100% | 100% | 100% | 100% | 99.99% |

So the corrected accuracy of 0.483 is the majority-class rate. The probe has learned essentially nothing beyond the class prior on this dataset.

Draft: lines 215 to 217 call the probe "well above chance everywhere" and "competitive with DBConformer on PhysionetMI". Both readings are wrong for PhysionetMI: 48.3% equals always predicting rest.

## A6. ACI replay

DONE: every preview value is confirmed.

Source: `a6_aci_replay.csv`. Static to ACI.

| Cell | Coverage | Set size | Firing | Fired accuracy | Max alpha_t |
|---|---|---|---|---|---|
| BNCI2014_001 EEGNet_EA | 0.905 to 0.900 | 1.92 to 2.04 | 42.6% to 41.9% | 0.872 to 0.867 | 0.315 |
| BNCI2014_001 DBConformer | 0.922 to 0.900 | 1.81 to 1.79 | 50.6% to 49.6% | 0.900 to 0.892 | 0.290 |
| Zhou2016 EEGNet_EA | 0.837 to 0.900 | 1.13 to 1.48 | 75.3% to 65.3% | 0.878 to 0.866 | 0.285 |
| Zhou2016 DBConformer | 0.828 to 0.897 | 0.98 to 1.35 | 90.1% to 72.9% | 0.877 to 0.896 | 0.220 |

Zhou2016 subject 3 ACI coverage: 0.894 (EEGNet_EA), 0.897 (DBConformer). Draft: no change.

## A7. Zhou2016 subject 3 and empty sets

DONE: confirmed. No multi-label sets occur.

Source: `a7_zhou_subject3.csv`, 301 test trials.

| Model | Empty | Singleton | Coverage | 1 - q_hat |
|---|---|---|---|---|
| EEGNet_EA | 24.6% | 75.4% | 0.615 | 0.771 |
| DBConformer | 20.9% | 79.1% | 0.714 | 0.883 |

Draft: no change.

## A8. C9 recompute

DONE: 96.9% on BNCI2014_001; the draft does use this figure.

Source: `results/phase5/phase5_abstain_curve.csv`, linear interpolation on a 100001-point grid over throughput 0.265 to 0.711 (`a8_matched_throughput.csv`). DBConformer is higher over 96.9% of the range; EEGNet's largest advantage is 0.022. On the other three datasets DBConformer is higher over the whole range.

The check list assumed that the draft does not use this. The paper draft (lines 265 to 267) states "over 96.5% of it on BNCI2014_001". The 96.5% could not be reproduced.

## A9. Housekeeping

DONE: gal2016 is missing, two scripts write q_hat, nothing reads it.

* `references.bib` has no `gal2016` entry and no Gal and Ghahramani entry under another key. Missing: Gal and Ghahramani, ICML 2016, PMLR 48, pages 1050 to 1059. The file was not edited. Its metadata here comes from the check list and has not been checked against a PDF.
* Writers: `scripts/phase4_conformal.py:117` and `scripts/phase6_foundation_model.py:280`.
* Readers: none. A search of `scripts/` and `notebooks/` for indexed or attribute access to q_hat finds nothing.

## B. LaBraM readout rerun (plan only, not run)

DONE: plan written; one decision (the lower band edge) is needed before running.

Put the new code in a copy of the phase 6 script with new output folders. The original skips datasets already present in its CSV (`phase6_foundation_model.py:306-315`) and writes into `results/phase6`.

1. **Masked mean pooling.** Replace `out["cls_token"]` (`phase6_foundation_model.py:165-166`) with a mean over `out["features"]`, shape (batch, n_chans x 15, 200) (`labram.py`, `return_features` branch in `forward`; `use_mean_pooling=False` is the default at line 374). Tokens are ordered by channel, then time (`_adj_temporal_embedding` flattens channels by patches). Reshape to (batch, n_chans, 15, 200) and average over all channels and the first `ceil(n_real / 200)` patches, where `n_real` is the length before padding in `to_labram_input` (line 149). A partly real last patch needs a stated rule.
   Limit: masking the pooling does not remove the effect of padding. In a test forward pass, changing one second of input changed every patch token, and attention also runs over padded tokens.
2. **Wider band.** At line 132 pass `MotorImagery(fmin=..., fmax=75)`. Also change the second filter at lines 86 to 87 and 135, otherwise 40 Hz remains the cap. Add a 60 Hz notch for PhysionetMI and 50 Hz for the others, preferably on continuous data, since notch filters on short epochs distort. Cap fmax below Nyquist per subject. The 128 Hz rate of subject 88 is taken from the check list; it could not be checked because the data drive is not mounted.
   **Decision needed:** the lower edge. The current text promises 4 Hz (the confound filter from B5), the code actually used 8 Hz, and the phase 6 docstring (lines 20 to 21) gives 0.1 Hz as LaBraM's own requirement.
3. **Unchanged:** 200 Hz resampling (lines 138 to 139) and 0.1 mV scaling (line 148). The 1 s post-cue crop (lines 136 to 137) also stays.
4. **Temperature fix:** clamp or reparameterise in the new script (fit log T). Editing `common.py` would also change the phase 2 to 4 code path.

Also rerun, pointed at the new probability folders: the conformal summary, phase 7 ablations and the post-fix checks. `phase7_ablations.py:40-41` hardcodes the folders.

**Run time** on this machine (RTX 4060 Laptop, 8 GB). Measured: 0.42 s per batch of 32 trials with 64 channels, peak 2.6 GB. PhysionetMI has 19,022 trials; the current code re-extracts them in each of 5 folds (about 21 min of forward passes), once-only caching needs about 4 min. The earlier full runs took about 49 min (native) and 43 min (harmonized) by npz file times. Estimate: 1 to 1.5 h per setting with the current structure, 2 to 3 h for both. Probe training is minor. The data drive must be mounted.

**Would change:** all LaBraM figures, native and harmonized (Results R1, R2, R4, R6 to R10 and Discussion D4, as named in the check list; those labels do not appear in any paper file). In the draft this includes tables 4.1, 4.2 and 4.6, the LaBraM text in 4.4 and 4.5, and every "of 12" count, because LaBraM supplies 4 of the 12 cells.

**Would not change:** every EEGNet and DBConformer figure, provided the MOABB defaults used by phases 2 to 4 are left alone.

## Closing table

| Paper number (draft line) | Old | New | Source |
|---|---|---|---|
| LaBraM PhysionetMI accuracy (211, 322) | 47.6% | 48.3% | A1 |
| LaBraM PhysionetMI coverage / set size (235) | 93.9% / 4.51 | 93.9% / 4.49 | A1 |
| LaBraM PhysionetMI native coverage, set size (322) | 0.940, 4.51 | 0.939, 4.49 | A1 |
| LaBraM commands fired on PhysionetMI, 80/90/95 (269) | 2 to 40 | 2 to 42 | A1 |
| Pooled calibration, cells below 90% (286 to 287) | 9 of 12 | 10 of 12 | A1 |
| LaBraM rest class coverage (294) | 0.998 | 1.000 | A1 |
| LaBraM set size, rest against others (297) | 4.49 vs 4.51 to 4.54 | 4.47 vs 4.49 to 4.52 | A1 |
| DBConformer PhysionetMI harmonized accuracy, coverage, set size (321) | 0.524, 0.934, 2.41 | 0.525, 0.933, 2.40 | A1 |
| DBConformer safer on BNCI2014_001, share of range (266) | 96.5% | 96.9% | A8 |
| LaBraM input band (162 to 163) | 4 to 40 Hz | 8 to 32 Hz as run | extra finding |
| LaBraM "well above chance everywhere", "competitive" on PhysionetMI (215 to 217) | stated | PhysionetMI equals majority class | A5 |
