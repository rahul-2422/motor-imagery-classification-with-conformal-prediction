# Plan

The plan as first written, followed by dated amendments. Writing artifacts are kept outside this repository.

## 1. Research question

Can a distribution-free conformal prediction layer tell a motor-imagery brain-computer interface (BCI) decoder when not to act? The layer fires a command only when the prediction set holds one class and withholds it otherwise. It is validated across four MOABB datasets and three model families (a CNN, a transformer and frozen foundation-model embeddings). Cross-dataset and cross-architecture generalization is the central claim, and every phase below keeps it testable.

## 2. Datasets

All four are loaded through MOABB [chevallier2024].

| Dataset | Citation |
|---|---|
| BNCI2014_001 (BCI Competition IV-2a) | tangermann2012 |
| Zhou2016 | zhou2016 |
| Weibo2014 | yi2014 |
| PhysionetMI (EEG Motor Movement/Imagery) | schalk2004, goldberger2000 |

## 3. Models and baselines

- EEGNet [lawhern2018], through braindecode [schirrmeister2017].
- A transformer-based motor-imagery decoder informed by DBConformer [wang2026].
- Frozen foundation-model embeddings with a linear probe.
- Calibration baselines: uncalibrated softmax, temperature scaling [guo2017] and Monte Carlo dropout.

## 4. Phases and done-conditions

### Phase 1: Environment and first baseline
- Set up the Python environment, confirm PyTorch sees the GPU.
- Install MOABB. Pull BCI Competition IV-2a plus Weibo2014, Zhou2016, and PhysioNet EEGMMI.
- Reproduce a standard EEGNet training run on one dataset, one subject.
- Done when: one trained EEGNet model produces a sane accuracy number on held-out data, and the full data-loading-to-evaluation loop runs without manual intervention.

### Phase 2: Full baseline suite
- Train EEGNet across all subjects, all four datasets.
- Implement uncalibrated softmax, temperature scaling, and Monte Carlo dropout as the calibration baselines.
- Done when: an accuracy and calibration (ECE, reliability diagram) table exists across all four datasets for all three baseline methods.

### Phase 3: Second architecture (transformer)
- Implement or adapt a transformer-based motor-imagery decoder, informed by DBConformer. If the specifics of its architecture or training setup aren't already confirmed from outside review, raise it as a blocker rather than guessing.
- Train it on the same four datasets with the same splits used for EEGNet.
- Done when: the transformer has a matched accuracy/calibration table, directly comparable to Phase 2's EEGNet table.

### Phase 4: Core conformal prediction
- Implement split conformal prediction with Mondrian calibration, stratified by subject.
- Apply it on top of both EEGNet and the transformer, across all four datasets.
- Done when: coverage and average prediction-set-size numbers exist for both architectures, all datasets, and coverage is within a defensible margin of the target on at least the majority of dataset/architecture combinations. If it isn't, that is a blocker, not a "tune until it works" trigger.

### Phase 5: Non-exchangeability and deployment framing
- Implement one adaptive or weighted conformal variant designed for session drift.
- Build the abstain-to-command simulation: singleton prediction sets fire a command, multi-label or empty sets withhold it. Compute the throughput-vs-safety curve.
- Done when: drift-robust coverage numbers exist for both architectures, and the abstain-to-command curve is plotted for at least one dataset.

### Phase 6: Third model family (foundation-model embeddings)
- Extract frozen embeddings from a pretrained EEG foundation model checkpoint (NeuroAtlas, or LaBraM/EEGPT as fallback if NeuroAtlas access or documentation turns out to be insufficient, confirmed via literature/repo search, not assumption).
- Fit a linear probe per dataset, then apply the same conformal pipeline from Phases 4 to 5.
- Done when: the foundation-model row exists in every results table alongside EEGNet and the transformer.

### Phase 7: Ablations
- Calibration set size sensitivity.
- Per-subject (Mondrian) vs. pooled calibration.
- Class imbalance sensitivity.
- Target coverage level sweep (80 percent, 90 percent, 95 percent) and its effect on the abstain-to-command tradeoff.
- Done when: each of the four ablations has a corresponding figure or table.

### Phase 8: Packaging and writing
- Clean the codebase into a public repo structure: README with setup instructions, requirements file, one example notebook reproducing a headline result end to end.
- Draft the paper: intro, related work (grounded in the literature actually gathered during Phases 1 to 7, not written from memory), methods, experiments, limitations.
- Done when: a stranger could clone the repo and reproduce one headline number from the README alone, and a full paper draft exists.

Writing artifacts are kept outside this repository.

### Phase 9: Finalize and submit
- Polish figures and writing, format for arXiv.
- Submit. Identify a near-term workshop deadline as a retargeting option if one exists.
- Done when: the preprint is submitted and the repo is public.

## 5. Hardware and environment

Laptop with an Intel i9 Ultra, an RTX 4060 (8 GB VRAM) and 32 GB RAM, running Linux. PyTorch with CUDA; versions are pinned in `requirements.txt`. CUDA driver and PyTorch build compatibility are checked before training, not assumed.

## 6. Amendments

**2026-09-17, split protocol (B1).** Weibo2014 and PhysionetMI have one session per subject and use shuffled, stratified 5-fold within-session evaluation [chevallier2024]. BNCI2014_001 and Zhou2016 are evaluated across sessions. The literature answer had recommended within-session evaluation for all four; this deviation was logged on 2026-11-20.

**2026-09-17, class harmonization (B2).** Each dataset reports its native class set; cross-dataset comparisons use left hand, right hand and feet [chevallier2024]. The harmonized rerun was completed on 2026-11-09.

**2026-09-17, transformer (B3).** The released DBConformer code is used, not a reimplementation or a substitute [wang2026]. Euclidean Alignment [he2020] is applied to every architecture compared.

**2026-09-18, foundation model (B4, B5).** NeuroAtlas is a benchmark, not a checkpoint [kontras2026neuroatlas]. LaBraM is used [jiang2024], with a 4 to 40 Hz band and the first second after the cue removed.

**2026-09-19, method citations (B6).** Split conformal prediction [vovk2005, angelopoulos2023] with the score of [sadinle2019]; Mondrian calibration [vovk2003mondrian]; temperature scaling [guo2017]; adaptive conformal inference [gibbs2021].

**2026-11-20, conformal threshold fix.** The quantile function returned the (k+1)-th smallest calibration score instead of the k-th and did not return the full label set when k > n. All conformal results were recomputed from cached probabilities.

**2026-12-07, LaBraM rerun.** The input had been 8 to 32 Hz and the readout was the CLS token. The rerun uses 4 to 75 Hz with a line-frequency notch, mean pooling over patch tokens that cover real signal, and temperature fitted as log T.
