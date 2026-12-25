# Progress log

Phase summaries, problems and their resolutions, deviations and blockers, in date order. Blocker answers come from literature and repository surveys. Detail is in `reports/`.

## 2026-09-17: Phase 1 complete
PyTorch sees the RTX 4060. All four MOABB datasets were pulled and one EEGNet run on BNCI2014_001 completed end to end.

## 2026-09-17: Problem: PhysioNet download failures
The first PhysionetMI download failed with a server-side 502 error. Cause: transient errors on physionet.org. Resolution: a separate download script (`scripts/download_physionet.py`) with a per-subject retry loop. The same failure later stopped a training run and lost unsaved rows; retries were moved into `scripts/common.py` and results are now written after every subject.

## 2026-09-17: Blocker B1 encountered: split strategy for single-session datasets
Phase: 2. Context: Weibo2014 and PhysionetMI expose one session per subject. What is ambiguous: which held-out split to use. Why it blocks: the choice is built into every later table.

## 2026-09-17: Blocker B2 encountered: class sets across datasets
Phase: 2 onward. Context: the four datasets have different label vocabularies. What is ambiguous: native class sets or a common subset. Why it blocks: output sizes and cross-dataset tables depend on it.

## 2026-09-17: B1 answered after literature survey
Answer: MOABB's within-session evaluation (stratified 5-fold) is single-session-native. Resulting change: used for Weibo2014 and PhysionetMI. Sources: chevallier2024, wang2026.

## 2026-09-17: B2 answered after literature survey
Answer: report both. Resulting change: native class sets for per-dataset numbers; left hand, right hand and feet for cross-dataset claims. Sources: chevallier2024.

## 2026-09-17: Phase 2 complete
EEGNet accuracy and calibration (uncalibrated, temperature scaling, Monte Carlo dropout) exist for all four datasets in `results/phase2/`. Temperature scaling lowered mean ECE on each.

## 2026-09-17: Blocker B3 encountered: transformer architecture
Phase: 3. Context: braindecode has no DBConformer class, only other transformer models. What is ambiguous: reimplement DBConformer or substitute an available model. Why it blocks: all of Phase 3 depends on it.

## 2026-09-17: B3 answered after literature survey
Answer: DBConformer is fully specified and its code is public under a noncommercial license. Resulting change: model and Euclidean Alignment code vendored unmodified in `scripts/vendor/dbconformer/`; Alignment applied to EEGNet too. One discrepancy was left as released: the code uses 10 attention heads where the paper reports 2 as best. Sources: wang2026, https://github.com/wzwvv/DBConformer, https://huggingface.co/braindecode/EEGConformer.

## 2026-09-17: Phase 3 complete
DBConformer had higher accuracy and lower ECE than EEGNet on all four datasets under identical preprocessing and splits (`results/phase3/`). Training took about 46 s per PhysionetMI subject for both models and 5 folds. This is a separate training run from Phase 4.

## 2026-09-17: Phase 4 complete
Per-subject split conformal prediction at 90% target coverage for EEGNet and DBConformer (`results/phase4/`), with per-trial probabilities cached for later phases.

## 2026-09-18: Phase 5 complete
Adaptive conformal inference on the two cross-session datasets, and the abstain-to-command curve for all four datasets (`results/phase5/`).

## 2026-09-18: Blocker B4 encountered: foundation-model checkpoint
Phase: 6. Context: the plan names NeuroAtlas, with LaBraM or EEGPT as fallback. What is ambiguous: which checkpoint exists and can be used. Why it blocks: no embeddings without it.

## 2026-09-18: B4 answered after literature survey
Answer: NeuroAtlas is a benchmark without weights of its own. Resulting change: LaBraM. Sources: kontras2026neuroatlas, jiang2024, wang2024eegpt, https://huggingface.co/braindecode/labram-pretrained.

## 2026-09-18: Blocker B5 encountered: confound filtering for motor-imagery probing
Phase: 6. Context: frozen-encoder motor-imagery scores can be driven by cue and eye artifacts. What is ambiguous: the filtering step that controls for this. Why it blocks: a guess could corrupt the embeddings.

## 2026-09-18: B5 answered after literature survey
Answer: 4 to 40 Hz band and removal of the first second after the cue. Resulting change: applied before LaBraM preprocessing. Sources: kontras2026neuroatlas.

## 2026-09-19: Problem: LaBraM input window
The checkpoint's temporal embedding is fixed at 15 one-second patches. Resolution: trials are zero-padded to that length.

## 2026-09-19: Phase 6 complete
Frozen LaBraM embeddings with one linear probe per dataset, through the same conformal pipeline (`results/phase6/`). These first results were later superseded (see 2026-12-07).

## 2026-09-19: Phase 7 complete
Four ablations: calibration set size, per-subject against pooled calibration, class imbalance and target coverage (`results/phase7/`).

## 2026-09-19: Blocker B6 encountered: citations for the core methods
Phase: 8. Context: conformal prediction, Mondrian calibration, temperature scaling and adaptive conformal inference had been implemented without verified citations. What is ambiguous: the correct sources. Why it blocks: citation-bearing text.

## 2026-09-19: B6 answered after literature survey
Answer: the temperature scaling and adaptive conformal inference attributions were correct; the nonconformity score is due to Sadinle, Lei and Wasserman. Resulting change: docstrings in `scripts/common.py` corrected. Sources: sadinle2019, vovk2005, angelopoulos2023, vovk2003mondrian, guo2017, gibbs2021.

## 2026-09-19: Phase 8 packaging complete
Requirements file, README and an example notebook that was executed end to end.

## 2026-11-09: Class-harmonized rerun complete
Phases 4 to 7 were rerun on left hand, right hand and feet for all datasets and model families (`results/phase*_harmonized/`, `results/native_vs_harmonized_summary.csv`). Follows B2.

## 2026-11-20: Problem: conformal threshold off by one
The quantile function selected the (k+1)-th smallest calibration score and clamped instead of returning the full label set when k > n. Every conformal number was affected, on the conservative side. Resolution: fixed in `scripts/common.py`; recomputed from cached probabilities with no retraining; `scripts/check_quantile.py` added. Mean coverage then fell below 0.90 for Zhou2016 in all three models (0.828 to 0.870) and for LaBraM on BNCI2014_001 (0.897). Not tuned. See `reports/post_fix_checks.md`.

## 2026-11-20: Deviation: cross-session protocol for two datasets
BNCI2014_001 and Zhou2016 were evaluated across sessions from Phase 1, although the B1 answer recommended within-session evaluation for all datasets, and this had not been logged. It is kept. Consequences: dataset differences are confounded with protocol differences, and coverage on these two is an empirical result, not a guarantee.

## 2026-11-20: Correction: LaBraM PhysionetMI accuracy
The Phase 6 figure was recorded as 48.3%; the stored results of that run give 47.6%.

## 2026-12-07: Problem: LaBraM input band, readout and temperature
Deferred checks found that the input was 8 to 32 Hz, not 4 to 40 Hz, and that some fitted temperatures were negative (`reports/deferred_checks_2026-12-07.md`). Resolution: Phase 6 was rerun with a 4 to 75 Hz band and notch, mean pooling over patch tokens, and temperature fitted as log T; Phase 7, the summary table and the post-fix checks were recomputed. EEGNet and DBConformer numbers did not change. One negative temperature remains in harmonized DBConformer (PhysionetMI subject 33, fold 1).

## 2026-12-07: Blocker B7 encountered: LaBraM probe near chance
Phase: 6, interpretation. Context: the frozen probe stays near chance and predicts "rest" on 99.99% of PhysionetMI test trials. What is ambiguous: a property of the frozen model, or of this setup. Why it blocks: how the result can be described.

## 2026-12-08: B7: Open, non-blocking
The 2026-12-07 rerun and a 0.1 Hz side check (`reports/labram_rerun_2026-12-08.md`) rule out the readout and the input band as causes. Zero-padding to the 15 s window and the lack of fine-tuning are untested. The numbers stand for this setup.

## 2026-12-11: Read-only verification of results
Stored results were rechecked (`reports/verification_2026-12/`). Refitting the one negative temperature raises the harmonized DBConformer PhysionetMI miss count from 26 to 27. A random re-split of LaBraM scores does not exclude the observed coverage at the 95% level.

## 2026-12-17: PhysionetMI subjects 88, 89, 92 and 100
Checked against Kollod et al. [kollod2023] (`reports/kollod_check_2026-12.md`). Subjects 88 and 92 have rest epochs that run into the next cue. Excluding the four subjects moves no number materially. The final results keep all 109 subjects; the report gives the effect of excluding them.

## 2026-12-18: Deviation: temperature fit not converged
The stored EEGNet and DBConformer temperatures are not at the calibration likelihood minimum (`reports/temperature_check_2026-12-18.md`). The final results keep the stored temperatures, except one negative fold that the one-fold variant refits. `results/tables/tableS6b_temperature_sensitivity.md` gives the effect of a converged fit.

## 2026-12-20: Results frozen
Figures, tables and their generating scripts were added (`results/figures/`, `results/tables/`, `scripts/analysis/`).

## 2026-12-22: Tail probabilities
Added `scripts/analysis/tail_probabilities.py` and `results/derived/r3_tail_probabilities.csv`; README numbers updated to the rerun.

## 2026-12-25: Superseded shard files removed
Six partial CSVs in `results/phase4_harmonized/` still held numbers from before the 2026-11-20 threshold fix. They were deleted; `phase4_results.csv` in the same folder is the current file. Older commits and tags still contain them.
