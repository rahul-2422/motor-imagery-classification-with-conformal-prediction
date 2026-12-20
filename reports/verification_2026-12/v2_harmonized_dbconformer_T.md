# V2. Harmonized DBConformer, PhysioNet MI, subject 33 fold 1

Read-only verification. Data: `results/phase4_harmonized/probs/PhysionetMI_DBConformer_subj33_fold1.npz`. Quantiles recomputed (k-th smallest calibration score, alpha = 0.10). No repository module was imported and nothing was written to the repository except this report.

## Procedure and findings

1. Stored T in that file is **-4.0928** (negative, as expected). The fold has 11 calibration trials, 14 test trials and 3 classes.
2. Logit recovery. Stored probabilities are softmax(logits / T_stored), so log(p) = logits / T_stored minus a per-trial constant. Hence `T_stored * log(p)` equals the logits up to one additive constant per trial. That is exactly what softmax and the negative log likelihood need, so the recovery is sufficient. Round trip check: softmax(recovered logits / T_stored) matches the stored probabilities to 5.8e-8 (validation) and 6.2e-8 (test), which is float32 storage precision. Smallest stored probability 0.050, so no underflow.
3. Refit: minimised the calibration NLL over log T (L-BFGS-B, bounds log T in [-7, 7]), so T > 0. Result **T = 0.4174** (optimiser converged). NLL profile: 0.372 at T = 0.1, 0.260 at 0.3, 0.257 at 0.5, 0.298 at 1, 0.421 at 2, so the optimum is interior and unique.
4. Effect on that fold (14 test trials):

| | Stored | Refit |
|---|---|---|
| Coverage | 1.000 | 0.571 |
| Set size | 3.00 (all classes) | 1.00 |
| Accuracy | 0.000 | 0.571 |
| Threshold q | 0.950 | 0.661 |
| Commands fired | 0 | 14 |

The stored negative T reversed the class ordering (argmax of the stored probabilities is the lowest logit), which is why the stored fold accuracy is 0.000 and every set holds all three classes.

## Cell results (harmonized DBConformer, PhysionetMI, 109 subjects)

| Check | Paper | Found (stored) | Found (refit) | Result | Source |
|---|---|---|---|---|---|
| Stored mean coverage | 0.934 | 0.9343 | | PASS | recomputed from the cell's 545 npz files (one per subject-fold) |
| Stored set size | 2.41 | 2.406 | | PASS | same |
| Stored subject misses | 26 | 26 | | PASS | subjects below 0.90 |
| Refit mean coverage | 0.933 | | 0.9335 | PASS (rounds to 0.933, 0.93348) | |
| Refit set size | 2.40 | | 2.402 | PASS | |
| Refit subject misses | 27 | | 27 | PASS | the added miss is subject 33 (0.926 to 0.838) |
| Refit accuracy | 0.525 | stored 0.524 | 0.5250 | PASS | |
| Stored pooled-threshold mean | 0.906 | 0.9057 | | PASS | also `results/phase7_harmonized/ablation2_summary.csv` pooled_mean 0.9057 |
| Stored pooled-threshold SD | 0.044 | 0.0440 | | PASS | ablation2_summary pooled_std 0.0440 |
| Refit pooled-threshold mean | not stated | | 0.9052 | | one threshold from all subjects' and folds' calibration scores |
| Refit pooled-threshold SD | not stated | | 0.0447 | | across subjects |

Per-subject threshold SD, for reference: stored 0.0417, refit 0.0427.

Subjects below 0.90 (stored, 26): 1, 3, 6, 8, 12, 14, 17, 21, 22, 24, 25, 29, 32, 34, 45, 52, 53, 60, 74, 79, 80, 91, 93, 95, 101, 104. The refit list is the same plus 33. Commands fired in the cell: 1,051 stored, 1,065 refit.

## Other units with T <= 0

| Run | Units | T <= 0 |
|---|---|---|
| phase4 (native) | 1,216 | none |
| phase4_harmonized | 1,216 | 1: PhysionetMI DBConformer subject 33 fold 1 (-4.0928) |
| phase6 (checked for completeness) | 608 | none |
| phase6_harmonized (checked for completeness) | 608 | none |

## MISMATCH list

None.
