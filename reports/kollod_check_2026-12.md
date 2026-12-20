# PhysionetMI subjects 88, 89, 92 and 100 (Kollod et al. 2023 check)

Code: `scripts/kollod_check.py` (modes `edf`, `cache`, `signal`, `move`). Outputs: `results/kollod_check_2026-12/` (`edf_events.csv`, `edf_summary.json`, `event_counts_tidy.csv`, `signal_check.csv`, `movement_accuracy.csv`, `cache_analysis.json`). Nothing was retrained. The raw EDF files were read directly from `data/MNE-eegbci-data/.../eegmmidb/1.0.0/` (runs 4, 6, 8, 10, 12, 14 for all 109 subjects, 654 files); MOABB was not called and nothing was downloaded. Cache numbers use `results/phase4/probs` (EEGNet_EA, DBConformer) and `results/phase6/probs` (LaBraM probe, 4 Hz mean-pooled run), native classes, alpha 0.10, quantile recomputed as the k-th smallest calibration score.

## 1. MOABB handling

- Installed MOABB 1.7.2. Loader: `.venv/lib/python3.14/site-packages/moabb/datasets/physionet_mi.py`.
- The loader does not resample. It reads each EDF with `read_raw_edf`, relabels T0, T1, T2 and cuts the interval [0, 3] s from `interval=[0, 3]` (line 100); `sampling_rate=160.0` (line 95) is only metadata. A search of the file for "resampl", "128", "89", "92", "100", "incorrect" and "exclude" finds only the docstring note at lines 62 to 67: "Subject 88 was recorded at 128 Hz instead of 160 Hz like all other subjects." It says nothing about subjects 89, 92 or 100, and nothing about rest or trial durations.
- Raw sampling rate, read from the EDF header of every imagery run of every subject: **128 Hz for subjects 88, 92 and 100 only**, in all six runs; all 106 other subjects are 160 Hz. This confirms that 92 and 100 are 128 Hz, which the MOABB source alone did not.

## 2. Timing of 88, 92, 100 (EDF annotations, imagery runs 4 to 14)

Seconds. "Cue" is T1 or T2. "Gap" is onset of the event to onset of the next event. Subject 3 stands in for 1 to 3 (subjects 1, 2 and 3 are the same to within 0.1 s).

| Subject | Rate | Events per run | Cue duration | Rest (T0) duration | Cue to next event | Cue to next cue |
|---|---|---|---|---|---|---|
| 1 | 160 | 30 | 4.1 | 4.2 | 4.1 | 8.3 |
| 2 | 160 | 30 | 4.1 | 4.1 | 4.1 | 8.2 |
| 3 | 160 | 30 | 4.1 | 4.2 | 4.1 | 8.3 |
| 88 | 128 | 38 | 5.125 | **1.375** | 5.12 (5.10 to 5.125) | 6.5 |
| 92 | 128 | 38 | 5.125 | **1.375** | 5.12 (5.10 to 5.125) | 6.5 |
| 100 | 128 | 24 | 5.125 (5.10 to 5.125) | **5.125** | 5.125 (5.12 to 5.20) | 10.26 |

Subjects 88 and 92 match the Kollod et al. description exactly (imagery 5.125 s, rest 1.375 s, 19 rest and 19 cues per run). **Subject 100 does not**: in these files its rest is 5.125 s, not 1.375 s. It differs in other ways: 12 rest and 12 cues per run (24 events) instead of 15 and 15, and 128 Hz. Among all 109 subjects only 88 and 92 have a median rest below 3 s, and only 88, 92 and 100 have a median cue above 4.5 s.

Overlap of the epoch windows with the next event (rest epochs and imagery epochs; MOABB window [0, 3] s, LaBraM window [1, 3] s):

| Subject | Epoch type | Epochs | Window [0, 3] s: overlapping | mean overlap | Window [1, 3] s: overlapping | mean overlap |
|---|---|---|---|---|---|---|
| 88 | rest | 114 | **114 (100%)** | 1.62 s | **114 (100%)** | 1.62 s |
| 92 | rest | 114 | **114 (100%)** | 1.62 s | **114 (100%)** | 1.62 s |
| 100 | rest | 72 | 0 | 0 | 0 | 0 |
| 1, 2, 3 (each) | rest | 90 | 0 | 0 | 0 | 0 |
| 88, 92 | imagery | 108 | 0 | 0 | 0 | 0 |
| 100 | imagery | 66 | 0 | 0 | 0 | 0 |
| 1, 2, 3 (each) | imagery | 84 | 0 | 0 | 0 | 0 |

For 88 and 92 every rest epoch holds only its first 1.38 s of rest and then 1.62 s of the next imagery trial (3 s minus 1.38 s). For the LaBraM window the 1 to 3 s crop removes 0.38 s of true rest and keeps the full 1.62 s of imagery, so about 81% of that window is imagery. Imagery epochs are clean (imagery lasts 5.125 s, longer than the 3 s window).

The pipeline labels 88's and 92's rest trials as class "rest" regardless. Each of the two subjects has 108 rest test trials (of 222 test trials), so 216 contaminated rest-labelled test trials in total: 1.1% of the 19,022 test trials and about 2.4% of the roughly 9,150 rest test trials (48.1% of 19,022).

## 3. Subject 89 labels

| Check | Subject 89 | Other 108 subjects | Verdict |
|---|---|---|---|
| Events per run | 30 (15 rest, 8 T1 and 7 T2, in every run) | 30 for 635 of 654 runs (88 and 92: 38; 100: 24; 104: 26 in one run) | normal |
| Strict alternation rest, cue, rest, ... | 6 of 6 runs | same (checked for 1, 2, 3) | normal |
| Rest duration, median (min to max) | 4.05 (4.05 to 4.10) | 4.1 | normal |
| T1 duration | 4.15 (4.10 to 4.15) | 4.1 | normal |
| T2 duration | 4.15 | 4.1 | normal |
| Rate | 160 Hz | 160 Hz | normal |

The EDF annotations carry only T0, T1 and T2; the run-to-label mapping (runs 4, 8, 12 left or right fist; runs 6, 10, 14 both fists or both feet) is not encoded in the files, so a mapping error cannot be seen from annotations. Signal checks, per subject on the [1, 3] s window after the cue, 8 to 30 Hz:

| Measure | Subject 89 | Others, mean (SD) | 89's rank (1 = lowest of 109) |
|---|---|---|---|
| CSP+LDA 5-fold accuracy, T1 vs T2, hand runs 4, 8, 12 (45 trials) | 0.467 | 0.557 (0.150) | 36 |
| CSP+LDA, T1 vs T2, runs 6, 10, 14 (45 trials) | 0.444 | 0.656 (0.170) | 10 |
| C3/C4 lateralisation, log power(C4) minus log power(C3), T1 minus T2 in runs 4, 8, 12 (expected negative if T1 is left hand) | -0.021 (t = -0.49) | -0.109 (0.192) | 73 |
| Cached EEGNet accuracy on movement trials | 0.267 | 0.240 (0.081) | 73 of 109 |
| Cached DBConformer accuracy on movement trials | 0.322 | 0.248 (0.103) | 84 of 109 |
| Cached EEGNet, DBConformer and LaBraM accuracy, all trials | 0.494, 0.534, 0.483 | 0.455, 0.514, 0.483 | above the mean |

CSP accuracy is low for subject 89, but 61 of 109 subjects are at or below 0.55 on the hand task, and 36 of 109 on the fist-or-feet task. The lateralisation sign is the expected one (negative, as for 71% of the other subjects) but weak. The cached decoders do better on 89 than on the average subject. **No evidence was found that subject 89's labels are wrong, and nothing in the files looks off.** This does not rule out a T1/T2 swap, which a single-subject test with 45 trials per task cannot detect; the fist-or-feet CSP accuracy (10th lowest) is the one measure that points weakly toward a problem.

## 4. Effect on the paper numbers (cache only)

Subject-level metrics are averages over subjects; firing, fired accuracy and rest share are pooled over trials; "rest coverage" is the share of true rest trials whose set contains rest, pooled. Expected misses are the sum over included subjects of the Beta-binomial probability of coverage below 0.90 (seed 0, 20,000 draws). Test trials: 19,022 (109 subjects), 18,440 (106), 18,266 (105).

| Model | Subjects | Accuracy | Coverage | Set size | Misses (observed / expected) | Firing | Fired accuracy | Rest share of fired | Rest coverage |
|---|---|---|---|---|---|---|---|---|---|
| EEGNet | 109 | 0.4553 | 0.9304 | 3.798 | 15 / 14.78 | 9.78% | 0.884 | 96.3% | 0.974 |
| | excl. 88, 92, 100 | 0.4565 | 0.9305 | 3.790 | 14 / 14.01 | 9.97% | 0.885 | 96.3% | 0.975 |
| | excl. 88, 89, 92, 100 | 0.4562 | 0.9303 | 3.792 | 14 / 13.88 | 9.96% | 0.885 | 96.2% | 0.974 |
| DBConformer | 109 | 0.5145 | 0.9322 | 3.439 | 9 / 14.78 | 15.84% | 0.903 | 98.0% | 0.978 |
| | excl. 88, 92, 100 | 0.5176 | 0.9331 | 3.430 | 8 / 14.01 | 16.11% | 0.906 | 98.0% | 0.977 |
| | excl. 88, 89, 92, 100 | 0.5175 | 0.9328 | 3.428 | 8 / 13.88 | 16.13% | 0.905 | 98.0% | 0.977 |
| LaBraM probe | 109 | 0.4828 | 0.9357 | 4.443 | 8 / 14.78 | 0.30% | 0.684 | 100% | 1.000 |
| | excl. 88, 92, 100 | 0.4828 | 0.9361 | 4.446 | 7 / 14.01 | 0.31% | 0.684 | 100% | 1.000 |
| | excl. 88, 89, 92, 100 | 0.4828 | 0.9358 | 4.442 | 7 / 13.88 | 0.31% | 0.684 | 100% | 1.000 |

The 109-subject rows reproduce the V3, V5 and V6 verification numbers.

The four subjects' own values (109-subject run; n_fired in brackets):

| Model | Subject | Coverage | Accuracy | Firing | A counted miss? |
|---|---|---|---|---|---|
| EEGNet | 88 | 0.9234 | 0.356 | 1.4% (3) | no |
| | 89 | 0.9540 | 0.494 | 10.9% (19) | no |
| | 92 | 0.9640 | 0.482 | 4.1% (9) | no |
| | 100 | 0.8913 | 0.399 | 6.5% (9) | **yes** |
| DBConformer | 88 | 0.9189 | 0.329 | 0.0% (0) | no |
| | 89 | 0.9655 | 0.535 | 13.2% (23) | no |
| | 92 | 0.9189 | 0.342 | 0.9% (2) | no |
| | 100 | 0.8623 | 0.544 | 29.7% (41) | **yes** |
| LaBraM probe | 88 | 0.9144 | 0.487 | 0.0% (0) | no |
| | 89 | 0.9713 | 0.483 | 0.0% (0) | no |
| | 92 | 0.8784 | 0.487 | 0.0% (0) | **yes** |
| | 100 | 0.9710 | 0.478 | 0.0% (0) | no |

Accuracy on the true movement trials (rest excluded; chance is 0.25 among the four movement classes) for 88 and 92 is far below the other subjects for DBConformer (0.035 and 0.114 against a mean of 0.248) and for EEGNet on 88 (0.140 against 0.240); rest recall is also lower for them (DBConformer 0.64 and 0.58 against 0.80). This is the pattern expected if rest trials hold imagery, but it also reflects that these two subjects have 222 trials and different timing from the rest.

Subject 100 has 138 test trials (fewest), the largest DBConformer firing rate (29.7%) and the lowest DBConformer coverage of the four (0.862).

## 5. Verdict

(a) **88 and 92: yes. 100: no.** In their files subjects 88 and 92 have 1.375 s rest and 5.125 s imagery, so all 114 rest epochs of each (100%) run on average 1.62 s into the next imagery trial, in both the [0, 3] s window and the LaBraM [1, 3] s window. Subject 100 is 128 Hz with 5.125 s imagery too, but its rest is 5.125 s and its rest epochs are clean; Kollod et al.'s 1.375 s statement does not hold for subject 100 in these files. (Only the file contents were checked; whether their processed data differed from the EDFs was not examined.)

(b) **89: no evidence of a label problem.** Event structure, durations and alternation are normal and cached accuracy is above average. Low CSP accuracy on one of the two tasks is within the spread of the dataset. A swapped T1/T2 assignment cannot be excluded from these files.

(c) **No number moves by more than the stated thresholds.** Largest changes from 109 to either excluded set: coverage 0.0009 (DBConformer), accuracy 0.31 points (DBConformer), firing 0.27 points (DBConformer), fired accuracy 0.27 points, set size 0.009, rest coverage 0.0003. The miss count falls by exactly 1 for each model (EEGNet 15 to 14, DBConformer 9 to 8, LaBraM 8 to 7), which equals the threshold and does not exceed it; the missing subjects are 100 (EEGNet, DBConformer) and 92 (LaBraM). Expected misses fall from 14.78 to 14.01 and 13.88, because fewer subjects are summed. Excluding 89 as well changes nothing further beyond 0.0003 in coverage.

(d) **Recommendation: keep all 109 and disclose.** The numbers do not change materially, a rerun is not needed, and dropping subjects that contribute a miss would invite the objection that misses were removed. State in the paper that subjects 88 and 92 have rest epochs that overlap the next imagery cue (1.375 s rest), that subject 100 is 128 Hz with fewer trials, that Kollod et al. excluded 88, 89, 92 and 100, and report the exclusion sensitivity as one supplementary row (all three models, the table above). If a reviewer wants a clean claim about rest, excluding 88 and 92 only is the defensible minimum; there is no evidence from these files to exclude 89 or 100.

## Incidental findings

- Subject 104 has one imagery run with 26 events instead of 30 (the other five have 30). Not examined further.
- Subjects 88 and 92 have 222 test trials (vs 174 for most subjects) and n_cal = 36 per fold; subject 100 has 138 test trials and n_cal 22 to 23.

## references.bib

`kollod2023` is added to `references.bib`. The entry was not in the file (no match on the DOI, the title or the arXiv ID). Crossref's record for DOI 10.3390/electronics12122743 lists the authors as Csaba Marton Kollod, Andras Adolf, **Kristof Ivan**, Gergely Marton, Istvan Ulbert (volume 12, issue 12, article 2743, 2023-06-20). So the author written "Ivan, K." is the **third** author, given name **Kristof**, and the **fourth** author's given name is **Gergely** (family name Marton). The entry has Kristof in full. The metadata come from Crossref, not from the MDPI page and not from the PDF, and the PDF first page was not checked. Its unverified status is recorded here.
