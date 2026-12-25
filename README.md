# Conformal Prediction Safety Layer for Motor-Imagery BCI

A distribution-free conformal prediction "abstain-to-command" layer for
motor-imagery brain-computer interface (BCI) decoders, evaluated on four
MOABB datasets and three model families: a CNN (EEGNet), a dual-branch
convolutional transformer (DBConformer), and frozen foundation-model
embeddings (LaBraM) with a linear probe. A command fires only when the
prediction set holds exactly one class.

This repository holds the code and results for the paper
"When Should a Motor-Imagery BCI Act? Gating Commands with Conformal Prediction".

> Curated from a private working repository. Commit dates are original; version control began on 2026-11-20, and work from 2026-09-17 is recorded in PROGRESS.md. Files were edited for publication (wording, paths, and references to the private working logs, which are summarized in PLAN.md and PROGRESS.md, added in the commit tagged `v1.0-paper`). AI coding assistance was used.

## Quickstart: reproduce the headline result

```bash
git clone https://github.com/rahul-2422/motor-imagery-classification-with-conformal-prediction.git
cd motor-imagery-classification-with-conformal-prediction
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
jupyter nbconvert --to notebook --execute notebooks/headline_result.ipynb
```

This trains EEGNet and DBConformer on one subject of BNCI2014_001 (BCI
Competition IV-2a), builds split conformal prediction sets at 90% target
coverage, and reports test accuracy, empirical coverage and average
prediction set size, in about a minute on a single consumer GPU (CPU also
works, more slowly). The notebook is checked in with its output. On the
reference machine (RTX 4060) it reports:

| Model | Test accuracy | Conformal coverage (target 90%) | Avg. prediction set size |
|---|---|---|---|
| EEGNet | 71.5% | 92.4% | 1.58 / 4 classes |
| DBConformer | 82.6% | 95.1% | 1.32 / 4 classes |

These numbers come from one example run on one subject. Retraining can shift
them slightly, and they are not the paper's results.

## What's in this repo

```
scripts/
  common.py              shared training, calibration and conformal utilities
  phase1 ... phase7      one script (or pair) per project phase
  download_datasets.py, download_physionet.py
  recompute_conformal_from_cache.py, check_quantile.py, post_fix_checks.py
  kollod_check.py        PhysionetMI subject check
  analysis/              figures, tables and derived numbers from cached outputs
  deferred/              later checks (input band, temperature, ACI replay)
  vendor/dbconformer/    vendored DBConformer model and Euclidean Alignment
notebooks/
  headline_result.ipynb  single-subject reproduction (see Quickstart)
results/
  phase2/ ... phase7/    tables, figures and cached per-trial probabilities
  phase*_harmonized/     the same on the three shared classes
  phase6_0p1hz*/         LaBraM side check with a 0.1 Hz lower band edge
  derived/               numbers computed from the cached probabilities
  figures/, tables/      figures and tables, including supplementary tables
  deferred_2026-12-07/, kollod_check_2026-12/
  native_vs_harmonized_summary.csv
reports/                 dated check reports and verification_2026-12/
references.bib           citations, cited by key
PLAN.md                  original plan and dated amendments
PROGRESS.md              phase summaries, problems, resolutions, blockers and sources
CLAUDE.md                working instructions
data/                    downloaded MOABB datasets (not included)
```

`results/tables/supplementary_table_S7a.csv` gives the per-subject results
(calibration and test sizes, coverage, set size, firing rate, fired accuracy
and expected miss probability) for every dataset and model on the native classes.

## Setup

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

PyTorch is pinned to `2.14.0`; install the CUDA build matching your GPU from
[pytorch.org](https://pytorch.org/get-started/locally/) first if you need
anything other than the default PyPI build. Developed on an RTX 4060 (8 GB VRAM).

Datasets download through MOABB on first use, into `data/` (about 20 GB for
BNCI2014_001, Zhou2016, Weibo2014 and PhysionetMI). `scripts/download_datasets.py`
and `scripts/download_physionet.py` pull everything up front; the second exists
because physionet.org has intermittent failures under bulk download.

## Running the full pipeline

The phase scripts skip work already in their output CSV, so an interrupted run
can be restarted. Run them from a fresh `results/` folder to retrain.

```bash
cd scripts
python3 phase2_baseline_suite.py       # EEGNet baseline, all 4 datasets, hours
python3 phase3_transformer_baseline.py # + DBConformer with Euclidean Alignment, about 2 hours
python3 phase4_conformal.py            # split conformal prediction on both, about 2 hours
python3 phase5_drift_and_abstain.py    # adaptive conformal + abstain-to-command curve, seconds
python3 phase6_foundation_model.py     # LaBraM frozen embeddings + linear probe
python3 phase7_ablations.py            # four ablations, seconds
```

Phases 5 and 7 reuse the cached probabilities from Phases 4 and 6 and do not
retrain. `HARMONIZED=1` runs Phases 4 to 7 on left hand, right hand and feet.

## Results

Native class sets unless stated. Means over subjects.

### Accuracy (Phase 4 models)

| Dataset | EEGNet | DBConformer | LaBraM (frozen + linear probe) |
|---|---|---|---|
| BNCI2014_001 (4-class) | 66.7% | 71.6% | 28.3% (chance 25%) |
| Zhou2016 (3-class) | 79.3% | 85.5% | 43.7% (chance 33.3%) |
| Weibo2014 (7-class) | 51.0% | 57.0% | 18.9% (chance 14.3%) |
| PhysionetMI (5-class) | 45.5% | 51.5% | 48.3% (chance 20%) |

Source: `results/tables/table2_main.md`. `results/phase3/` holds an earlier,
separate training run of EEGNet and DBConformer; it is the source of the
paper's EEGNet and DBConformer calibration errors (ECE), and its accuracies
differ from the table above.

On PhysionetMI the LaBraM probe predicts "rest" on 99.99% of test trials, so
its 48.3% is the same as always predicting rest.

### Split conformal prediction (90% target coverage)

| Dataset | EEGNet coverage / set size | DBConformer coverage / set size | LaBraM coverage / set size |
|---|---|---|---|
| BNCI2014_001 | 90.5% / 1.92 | 92.2% / 1.81 | 90.7% / 3.49 |
| Zhou2016 | 83.7% / 1.13 | 82.8% / 0.98 | 89.0% / 2.54 |
| Weibo2014 | 91.0% / 3.47 | 89.9% / 2.51 | 90.4% / 5.99 |
| PhysionetMI | 93.0% / 3.80 | 93.2% / 3.44 | 93.6% / 4.44 |

Mean coverage is at or above the 90% target in 8 of the 12 dataset/model cells,
just under it in one more (Weibo2014 DBConformer, 89.9%), and below it on
Zhou2016 (82.8 to 89.0%), where calibration and test come from different
sessions and exchangeability does not hold. Subject-level coverage varies more
than these means suggest; see `reports/post_fix_checks.md`. DBConformer gives
smaller prediction sets than EEGNet on every dataset.

The stored EEGNet and DBConformer temperatures come from a fit that had not
converged. A converged fit changes coverage by at most 0.006; the effect on
firing is in `results/tables/tableS6b_temperature_sensitivity.md`.

The conformal quantile was fixed on 2026-11-20; see `PROGRESS.md`. Tag
`results-v1-pre-quantile-fix` holds the earlier numbers. The paper cites the
version tagged `v1.0-paper`. The older tag `paper-final-2026-12-20` marks the
private results freeze and is not the cited version.

### Class-harmonized comparison

Left hand, right hand and feet: `results/phase*_harmonized/`, summarized in
`results/native_vs_harmonized_summary.csv`.

For harmonized DBConformer on PhysionetMI, the stored results give 26 subjects
below 90% coverage (`reports/post_fix_checks.md`). The paper reports 27, after
refitting one negative temperature (subject 33, fold 1; T from -4.09 to 0.42).
See `results/derived/harmonized_dbconformer_onefold.csv` and
`reports/verification_2026-12/v2_harmonized_dbconformer_T.md`.

## How methodological choices were made

Ambiguous method choices were logged as blockers and answered from a literature
and repository search (`CLAUDE.md`). `PROGRESS.md`
records each with its sources: the split protocol (B1), class sets (B2), the
transformer (B3), the foundation-model checkpoint (B4), confound filtering (B5),
method citations (B6) and the open question on the LaBraM probe (B7).

## License and third-party code

MIT (see `LICENSE`), except `scripts/vendor/dbconformer/`, which is from
[github.com/wzwvv/DBConformer](https://github.com/wzwvv/DBConformer),
unmodified, under the PolyForm Noncommercial License 1.0.0. No dataset or model
weight is redistributed.
