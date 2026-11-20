Compared `phase3_transformer_baseline.py` (`run_subject`) with `phase4_conformal.py` (`run_subject`). No retraining.

Identical in both:
- Splits: same `get_raw_splits` (Phase 4 imports it from Phase 3), StratifiedKFold seed 42 for within-session, same cross-session loaders.
- EA per domain, same `train_test_split(test_size=0.2, stratify, random_state=42)` for the val split.
- Training: both call `train_dbconformer` / `train_eegnet` from the same functions (Adam lr 1e-3, batch 32 for DBConformer; AdamW for EEGNet; `N_EPOCHS` = 100; no early stopping, no checkpoint selection).
- Seeding: `set_seed()` (`torch.manual_seed(42)`, `np.random.seed(42)`) is called once at the start of each subject in both. Model order per fold is EEGNet_EA then DBConformer in both.
- Determinism flags: neither sets `torch.backends.cudnn.deterministic`, `cudnn.benchmark` or `torch.use_deterministic_algorithms`.

Different:
- Phase 3 calls `mc_dropout_predict` (30 stochastic forward passes, which draw dropout masks from the global torch RNG) after each model; Phase 4 does not. So after the first EEGNet in a subject, the RNG stream feeding DBConformer's initialisation and DataLoader shuffling differs between the two phases, and for within-session datasets the same applies to EEGNet in folds 1 to 4.
- Phase 3 also uses the val split for temperature scaling and MC dropout metrics only; Phase 4 uses it for temperature scaling plus conformal calibration. This does not affect training.

Pattern in the accuracy differences: EEGNet is identical between phases on BNCI2014_001 and Zhou2016 (one fold, so no RNG consumption precedes it) and differs only on Weibo2014 and PhysionetMI (five folds); DBConformer differs on all four datasets (it always follows an EEGNet MC-dropout pass). This matches the RNG-stream difference above, and DBConformer's Zhou2016 accuracy is identical between the Phase 4 run and the harmonized rerun, which shares Phase 4's code path. It is consistent with, but does not prove, a seed-stream effect; GPU non-determinism was not separately tested (no retraining).
