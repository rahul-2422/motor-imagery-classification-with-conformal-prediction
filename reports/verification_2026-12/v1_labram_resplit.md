# V1. Stratified re-split of the LaBraM probe on PhysionetMI

Read-only verification. Data: `results/phase6/probs/PhysionetMI_LaBraM_probe_subj*_fold*.npz` (545 files, the current 4 Hz mean-pooled run). Quantile recomputed as the k-th smallest calibration score, k = ceil(round((n+1)(1-alpha), 9)), alpha = 0.10. Random seed 0 (`numpy.random.default_rng(0)`), 2,000 re-splits per scheme. Script kept in a temporary folder only.

Per subject-fold, the calibration (val) and test trials were combined, then re-split with n_cal and n_test fixed:
- (a) stratified: the class counts of the original calibration set held fixed (so the test class counts are fixed too);
- (b) fully random.

Coverage was pooled over each subject's folds, then averaged over the 109 subjects. The 95% interval is the 2.5th to 97.5th percentile across the 2,000 re-splits of that subject-averaged mean.

## Results

| Check | Paper | Found | Result | Source |
|---|---|---|---|---|
| Observed mean coverage | 0.936 | 0.9357 (rounds to 0.936) | PASS | recomputed from the npz files; the p >= 1 - q rule and the score rule agree |
| Expected k/(n+1), averaged over the 545 subject-folds | about 0.931 | 0.9307 | PASS | n_cal 22 to 36, mean 28.1, n = 28 in 530 of 545 files |
| Upper bound 1 - alpha + 1/(n+1) | about 0.934 | 0.9344 (0.9345 at n = 28) | PASS | computed from n_cal |
| Observed is above that bound | yes | 0.9357 > 0.9344 | PASS | |
| Scheme (a), stratified, mean | not stated | 0.9374 (95% interval 0.9329 to 0.9417) | | 2,000 re-splits |
| Scheme (b), random, mean | not stated | 0.9307 (95% interval 0.9254 to 0.9359) | | 2,000 re-splits |
| (a) reproduces the observed value | yes | observed 0.9357 lies inside (a)'s interval and 22% of re-splits are at or below it | PASS | |
| (b) does not reproduce the observed value | yes | observed 0.9357 lies inside (b)'s interval, at its 96.9th percentile (3.2% of re-splits are at or above it) | MISMATCH (weak) | |

## Reading

- The stratified scheme centres on 0.9374, which is 0.0017 above the observed 0.9357. The random scheme centres on 0.9307, which is 0.0050 below it and equals the theoretical expectation.
- The observed value is not outside the random scheme's 95% interval. It sits just inside the upper edge (upper limit 0.9359). The claim that random re-splitting "does not" reproduce it holds as a difference in centres, not as exclusion from a 95% interval.
- The two intervals overlap in the range 0.9329 to 0.9359.

## MISMATCH list

1. (b) does not reproduce the observed value: the observed 0.9357 is inside (b)'s 95% interval (0.9254 to 0.9359), at the 96.9th percentile. The paper wording should not say the random split is excluded.
