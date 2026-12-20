# V5. What fires, all three models

Read-only verification. Cached npz files only (results/phase4 for EEGNet and DBConformer, results/phase6 for LaBraM), native classes, alpha 0.10, per-subject-fold quantile recomputed as the k-th smallest calibration score. A command fires when the set holds exactly one class. All fold arrays are pooled over trials. Script kept in a temporary folder only.

## Rest index (from the encoder code, the stored labels and MOABB source; no dataset was loaded)

- Label encoding: `scripts/phase2_baseline_suite.py` lines 70 to 73 and 143 to 145 (and the same pattern in `phase3_transformer_baseline.py` lines 101 to 103): `classes = sorted(np.unique(y))`, index = position in the sorted list of label strings. Phase 6 does the same (`phase6_foundation_model.py` lines 251 to 253).
- PhysionetMI: stored arrays hold 5 classes (labels 0 to 4). MOABB's event names (`moabb/datasets/physionet_mi.py` lines 177 and 311) are left_hand, right_hand, hands, feet, rest. Sorted: feet 0, hands 1, left_hand 2, **rest 3**, right_hand 4. The stored labels agree: class 3 makes up 48.1% of calibration plus test trials and each of the other four classes about 12.9% to 13.3%.
- Weibo2014: stored arrays hold 7 classes, each 13.9% to 14.5%, so the stored labels cannot identify rest by frequency. MOABB's event names (`moabb/datasets/Weibo2014.py` lines 214 to 221) are left_hand, right_hand, hands, feet, left_hand_right_foot, right_hand_left_foot, rest. Sorted: feet 0, hands 1, left_hand 2, left_hand_right_foot 3, **rest 4**, right_hand 5, right_hand_left_foot 6. Rest is 4 by the encoder rule and the source; it is not independently confirmed from the stored arrays.

## PhysionetMI (19,022 test trials, 545 subject-folds)

| Model | Total fired | Rest share of fired | Movement firing (share of all test trials) | Movement correct | Rest fired accuracy |
|---|---|---|---|---|---|
| EEGNet | 1,860 | 96.3% (1,791) | 0.36% (69) | 40 of 69 (58.0%) | 0.896 (1,605 of 1,791) |
| DBConformer | 3,013 | 98.0% (2,954) | 0.31% (59) | 40 of 59 (67.8%) | 0.908 (2,682 of 2,954) |
| LaBraM probe | 57 | 100% (57) | 0.00% (0) | none (0 of 0) | 0.684 (39 of 57) |

| Check | Paper | Found | Result |
|---|---|---|---|
| EEGNet rest share of fired | 96.3% | 96.3% | PASS |
| EEGNet movement firing | 0.36% | 0.36% | PASS |
| EEGNet movement correct | 40 of 69 | 40 of 69 | PASS |
| EEGNet rest accuracy | 0.896 | 0.896 | PASS |
| DBConformer rest share of fired | 98.0% | 98.0% | PASS |
| DBConformer movement firing | 0.31% | 0.31% | PASS |
| DBConformer movement correct | 40 of 59 | 40 of 59 | PASS |
| DBConformer rest accuracy | 0.908 | 0.908 | PASS |
| LaBraM rest share of fired | 100% | 100% | PASS |
| LaBraM movement correct | none | none (no movement command fires) | PASS |
| LaBraM fired and correct | 57 fired, 39 correct | 57 fired, 39 correct | PASS |
| LaBraM movement firing | not stated | 0.00% | n/a |

## Weibo2014 (5,540 test trials, 10 subjects, 5 folds)

| Model | Total fired | Rest share of fired | Movement firing | Movement correct | Rest fired accuracy |
|---|---|---|---|---|---|
| EEGNet | 1,132 | 45.2% (512) | 11.2% (620) | 509 of 620 (82.1%) | 0.988 (506 of 512) |
| DBConformer | 1,438 | 49.3% (709) | 13.2% (729) | 607 of 729 (83.3%) | 0.993 (704 of 709) |
| LaBraM probe | 0 | not defined (0 fired) | 0.00% | 0 | not defined |

| Check | Paper | Found | Result |
|---|---|---|---|
| EEGNet rest share of fired | 45.2% | 45.2% | PASS |
| EEGNet movement firing | 11.2% | 11.2% (11.19%) | PASS |
| EEGNet movement correct | 509 of 620 | 509 of 620 | PASS |
| EEGNet rest accuracy | 0.988 | 0.988 | PASS |
| DBConformer rest share of fired | 49.3% | 49.3% | PASS |
| DBConformer movement firing | 13.2% | 13.2% (13.16%) | PASS |
| DBConformer movement correct | 607 of 729 | 607 of 729 | PASS |
| DBConformer rest accuracy | 0.993 | 0.993 | PASS |
| LaBraM fires 0 times | 0 | 0 | PASS |

Weibo2014 test trials in total: **5,540** (identical for all three models). The paper's implied "about 5,540" matches.

## The eight EEGNet and DBConformer cells (overall firing and fired accuracy)

| Model | BNCI2014_001 | Zhou2016 | Weibo2014 | PhysionetMI |
|---|---|---|---|---|
| EEGNet firing | 42.6% (1,103 of 2,592) | 75.3% (893 of 1,186) | 20.4% (1,132 of 5,540) | 9.8% (1,860 of 19,022) |
| EEGNet fired accuracy | 0.872 | 0.878 | 0.897 | 0.884 |
| DBConformer firing | 50.6% (1,312) | 90.1% (1,068) | 26.0% (1,438) | 15.8% (3,013) |
| DBConformer fired accuracy | 0.9002 (1,181 of 1,312) | 0.877 | 0.912 | 0.903 |

| Check | Paper | Found | Result |
|---|---|---|---|
| Overall firing range over the 8 cells | 9.8% to 90.1% | 9.8% to 90.1% | PASS |
| Fired accuracy range | 0.872 to 0.912 | 0.872 to 0.912 | PASS |
| Fired accuracy below 0.90 | 5 of 8 | 5 of 8 (EEGNet in all four, DBConformer on Zhou2016; DBConformer on BNCI2014_001 is 0.9002) | PASS |
| LaBraM firing, BNCI2014_001 | 0 | 0 of 2,592 | PASS |
| LaBraM firing, Weibo2014 | 0 | 0 of 5,540 | PASS |
| LaBraM firing, PhysionetMI | 0.30% | 0.30% (57 of 19,022) | PASS |
| LaBraM firing, Zhou2016 | 4.6% (55 fired, 26 correct) | 4.64% (55 fired, 26 correct) | PASS |
| LaBraM predicts rest on 99.99% of PhysionetMI test trials | 99.99% | 99.995% (19,021 of 19,022; one trial is not rest). It rounds to 99.99% if truncated and to 100.00% if rounded to two decimals. | PASS (rounding) |

## MISMATCH list

None.
