# Conformal Prediction Safety Layer for Motor-Imagery BCI

A distribution-free conformal prediction "abstain-to-command" layer for
motor-imagery brain-computer interface (BCI) decoders, validated across four
MOABB datasets and three model families: a CNN (EEGNet), a dual-branch
convolutional transformer (DBConformer), and frozen foundation-model
embeddings (LaBraM) with a linear probe.

The central claim this project is built around: cross-dataset and
cross-architecture generalization of conformal coverage guarantees for
motor-imagery decoding, and what that buys a real BCI system in an
abstain-to-command setting (fire a command only when the decoder is
confident enough to be trusted).

## Quickstart: reproduce the headline result

```bash
git clone <this repo>
cd motor-imagery-classification-with-conformal-prediction
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
jupyter nbconvert --to notebook --execute notebooks/headline_result.ipynb
```

This trains EEGNet and DBConformer on one subject of BNCI2014_001 (BCI
Competition IV-2a), builds split conformal prediction sets at 90% target
coverage, and reports test accuracy, empirical coverage, and average
prediction set size for both architectures -- about a minute end to end on a
single consumer GPU (CPU also works, just slower). The notebook is checked in
with its own output already populated, so you can read the expected result
(`notebooks/headline_result.ipynb`) before running it yourself. On the
reference machine (RTX 4060) it reproduces:

| Model | Test accuracy | Conformal coverage (target 90%) | Avg. prediction set size |
|---|---|---|---|
| EEGNet | 71.5% | 92.4% | 1.58 / 4 classes |
| DBConformer | 82.6% | 96.2% | 1.39 / 4 classes |

## What's in this repo

```
scripts/            All pipeline code, one script (or pair) per project phase
  common.py              shared training/calibration/conformal utilities
  vendor/dbconformer/    vendored DBConformer model + Euclidean Alignment (see below)
  phase1_eegnet_baseline.py
  phase2_baseline_suite.py, phase2_reliability_plots.py
  phase3_transformer_baseline.py, phase3_reliability_plots.py
  phase4_conformal.py
  phase5_drift_and_abstain.py
  phase6_foundation_model.py
  phase7_ablations.py
  download_datasets.py, download_physionet.py
notebooks/
  headline_result.ipynb   fast, single-subject reproduction (see Quickstart)
results/             All output tables, figures, and cached per-trial probabilities
  phase2/ .. phase7/
data/                 Downloaded MOABB datasets (not checked in; see below)
CLAUDE.md             Working instructions
PLAN.md               Original plan and dated amendments
PROGRESS.md           Phase summaries, problems and resolutions, blockers and their sources
```

`PLAN.md` and `PROGRESS.md` are the most useful files for
understanding *why* things were built the way they were -- every non-obvious
implementation choice (evaluation protocol, preprocessing, architecture
fidelity, checkpoint selection) is logged there with its reasoning and, where
it came from outside literature, its source.

## Setup

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

PyTorch is pinned to `2.14.0`; install the CUDA build matching your GPU from
[pytorch.org](https://pytorch.org/get-started/locally/) first if you need
anything other than the default PyPI build. Everything was developed and
validated on an RTX 4060 (8GB VRAM).

Datasets download automatically via MOABB on first use, into `data/`
(~20GB total across all four datasets: BNCI2014_001, Zhou2016, Weibo2014,
PhysionetMI). `scripts/download_datasets.py` and `scripts/download_physionet.py`
pull everything up front if you'd rather not wait for on-demand downloads
mid-run; the latter exists separately because physionet.org's server has
intermittent transient failures under bulk download (see `PROGRESS.md`), and
retries with backoff there and throughout the phase scripts.

## Running the full pipeline

Each phase script is independently runnable and resumable (they check what's
already in their output CSV and skip completed work, so an interrupted run
can just be restarted):

```bash
cd scripts
python3 phase2_baseline_suite.py       # EEGNet baseline, all 4 datasets, ~2 hours
python3 phase3_transformer_baseline.py # + DBConformer, EA preprocessing, ~2.5-3 hours
python3 phase4_conformal.py            # split conformal prediction on both, ~2.5-3 hours
python3 phase5_drift_and_abstain.py    # adaptive conformal + abstain-to-command curve, seconds
python3 phase6_foundation_model.py     # LaBraM frozen embeddings + linear probe, ~10-15 min
python3 phase7_ablations.py            # all four ablations, seconds
```

Phases 4-7 reuse cached per-trial probabilities from Phases 4 and 6
(`results/phase4/probs/`, `results/phase6/probs/`), so Phase 5 and Phase 7
run in seconds rather than retraining anything.

## Results summary

Full numbers are in each phase's `results/phaseN/` directory and `PROGRESS.md`;
this is the condensed cross-architecture picture. Tables below use each dataset's native class set; a
class-harmonized rerun on left hand / right hand / feet (all four datasets, all three models) is in
`results/phase{4,5,6,7}_harmonized/`, summarized in `results/native_vs_harmonized_summary.csv` and
paper Section 4.6. Reproduce it with `HARMONIZED=1 python scripts/phase4_conformal.py` (likewise phase 6, 5, 7).

**Accuracy and calibration** (temperature-scaled, mean across subjects):

| Dataset | EEGNet | DBConformer | LaBraM (frozen + linear probe) |
|---|---|---|---|
| BNCI2014_001 (4-class) | 66.7% | 72.5% | 29.0% (chance 25%) |
| Zhou2016 (3-class) | 79.3% | 83.7% | 42.5% (chance 33.3%) |
| Weibo2014 (7-class) | 52.0% | 56.5% | 17.7% (chance 14.3%) |
| PhysionetMI (5-class) | 45.3% | 51.4% | 47.6% (chance 20%) |

DBConformer outperforms EEGNet on every dataset. LaBraM's frozen embeddings
land well below both task-trained architectures on three of four datasets and
close to DBConformer on PhysionetMI -- consistent with the literature this
project's own foundation-model checkpoint choice was grounded in (see
`PROGRESS.md`, Blockers B4 and B5): frozen general-purpose EEG encoders are known to
struggle on motor imagery specifically, even after confound-aware
preprocessing.

**Split conformal prediction** (per-subject split conformal, 90% target coverage; numbers recomputed after the
quantile fix logged in `PROGRESS.md`, git tag `results-v2-quantile-fix`; the pre-fix numbers are at tag
`results-v1-pre-quantile-fix`):

| Dataset | EEGNet coverage / set size | DBConformer coverage / set size | LaBraM coverage / set size |
|---|---|---|---|
| BNCI2014_001 | 90.5% / 1.92 | 92.2% / 1.81 | 89.7% / 3.43 |
| Zhou2016 | 83.7% / 1.13 | 82.8% / 0.98 | 87.0% / 2.38 |
| Weibo2014 | 91.0% / 3.47 | 89.9% / 2.51 | 91.1% / 6.07 |
| PhysionetMI | 93.0% / 3.80 | 93.2% / 3.44 | 93.9% / 4.51 |

Mean coverage is at or above the 90% target in 7 of the 12 dataset/architecture
combinations, within 0.3 points of it in two more (BNCI2014_001 LaBraM 89.7%,
Weibo2014 DBConformer 89.9%), and well below it on Zhou2016 (82.8-87.0%), where
calibration and test come from different sessions so exchangeability does not
hold. Subject-level coverage varies more than these means suggest; see
`reports/post_fix_checks.md`. DBConformer produces smaller prediction sets than
EEGNet on every dataset; LaBraM's weaker classifier needs larger sets.

**Beyond the core result:** Phase 5 adds an online adaptive-conformal variant
(ACI) for session drift and an abstain-to-command throughput-vs-safety curve;
Phase 7 adds four ablations (calibration set size, per-subject vs. pooled
calibration, class imbalance, target coverage sweep). See
`results/phase5/` and `results/phase7/` for the figures and tables.

## Methodological choices and where they came from

This project follows a hard rule (see `CLAUDE.md`): no methodological
decision gets guessed at when there's more than one defensible approach or
when fidelity to a named prior work matters. Every such decision was raised
as a blocker in `PROGRESS.md`, resolved by a literature and repository
search, and only then implemented. That file is the
record of record for *why* this pipeline looks the way it does -- among
other things, it covers:

- the train/test split protocol for single-session datasets (B1),
- class-set handling across datasets with different native label vocabularies (B2),
- DBConformer's exact architecture and training recipe, sourced from its
  actual public repository rather than reimplemented from the paper alone (B3),
- the foundation-model checkpoint choice and a correction to this project's
  own original plan -- NeuroAtlas turned out to be a benchmark, not a
  checkpoint (B4), and the specific confound-filtering preprocessing motor-imagery
  probing needs to produce a meaningful (not artifact-inflated) result (B5).

DBConformer's model code and Euclidean Alignment utility are vendored,
unmodified, in `scripts/vendor/dbconformer/`, from
[github.com/wzwvv/DBConformer](https://github.com/wzwvv/DBConformer).
