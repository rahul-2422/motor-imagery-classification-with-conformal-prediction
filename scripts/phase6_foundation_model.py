"""Phase 6: third model family -- frozen LaBraM embeddings, a linear probe per
dataset, then the same conformal pipeline as Phases 4-5.

Checkpoint (PROGRESS.md, Blocker B4, resolved): NeuroAtlas is a benchmark, not a
checkpoint -- corrected that premise in PLAN.md. Using LaBraM (Jiang et al.,
ICLR 2024), loaded via `braindecode.models.Labram.from_pretrained
("braindecode/labram-pretrained")` (confirmed live, ~5.8M params, verified
directly). EEGPT was the named fallback but wasn't needed --
LaBraM loaded and ran without issue once the details below were worked out.

Input band (changed 2026-12-07): 4-75 Hz plus a line-frequency notch (60 Hz
PhysionetMI, 50 Hz others), both applied to the
continuous signal inside the MOABB pull, then a crop to start no earlier than
1 s past the cue and resampling to 200 Hz. The 4 Hz lower edge and the post-cue
crop are the confound filter of PROGRESS.md, Blocker B5. The upper edge is capped
below Nyquist for the three 128 Hz PhysionetMI subjects. Earlier runs called
MotorImagery() with its default 8-32 Hz filter, so the later 4-40 Hz filter
could not restore anything (git tag results-v3-pre-labram-rerun).

Readout (changed 2026-12-07): mean of the patch tokens that cover real signal
(all channels, first round(n_samples / 200) one-second patches), not the CLS
token. Zero padding still reaches these tokens through the patch embedding's
normalisation and through attention. The temperature is fitted as log T, so it
cannot go negative.

Two more compatibility details, verified empirically (not
assumed) rather than derived from either B4 or B5's answers, since they're
below the level either open question spoke to:

- The pretrained checkpoint's `temporal_embedding` parameter is a fixed-shape
  learned tensor sized for exactly 15 one-second patches (n_times=3000 at
  200 Hz) -- confirmed by a real RuntimeError when trying to override n_times
  at load time (shape mismatch loading the state_dict). There's no way to use
  this checkpoint's actual pretrained weights on a shorter window via
  braindecode's current API. So every trial (already far shorter than 15s
  even before cropping) is zero-padded on the time axis to 3000 samples
  before the forward pass. This is a mechanical compatibility accommodation,
  not a scientific/methodological choice -- there wasn't a second option.
- LaBraM's amplitude scaling ("0.1 mV units", per B4) is implemented as
  microvolts / 100 (so a typical ~100 uV EEG swing lands near +-1).

Linear probe, "per dataset" (PLAN.md's literal wording, a deliberate
departure from every other phase's per-subject-model convention -- LaBraM is
frozen, so there's no per-subject retraining cost the way there was for
EEGNet/DBConformer): for each dataset (and, for within-session datasets, each
of the 5 folds independently, to avoid leaking a fold's held-out test trials
into a pooled probe trained across subjects), pool every subject's own TRAIN
portion (excluding each subject's own held-out val split) into one shared
training set and fit one linear probe on the frozen embeddings. Each subject's
own val/test trials (identical splits/seeds to Phases 2-4) still go through
that shared probe individually, preserving Mondrian-by-subject calibration
exactly as in Phase 4. A light dropout (p=0.2) sits before the final linear
layer purely so MC dropout (one of this project's three established
calibration methods) stays a meaningful, non-degenerate method here too --
the classifier itself is still a single linear transformation.

Caches val/test probe probabilities to results/phase6/probs/ in the same
schema Phase 4 used (val_probs, y_val, test_probs, y_test, T, q_hat, alpha),
so Phase 7's ablations can reuse them across all three model families without
re-extracting embeddings.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from moabb.datasets import BNCI2014_001, PhysionetMI, Weibo2014, Zhou2016
from moabb.paradigms import MotorImagery
from sklearn.model_selection import StratifiedKFold, train_test_split
from braindecode.models import Labram

from common import (
    set_seed, train_torch_model, get_logits, mc_dropout_predict,
    compute_ece, accuracy, conformal_quantile, with_download_retries, N_EPOCHS,
    harmonize_mask, RESULTS_SUFFIX, ONLY_DATASET, RUN_TAG,
)

RESULTS_DIR = Path(__file__).resolve().parent.parent / "results" / f"phase6{RESULTS_SUFFIX}"
PROBS_DIR = RESULTS_DIR / "probs"
PROBS_DIR.mkdir(parents=True, exist_ok=True)

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print("device:", device, flush=True)

BAND_LOW = 4.0
BAND_HIGH = 75.0
LINE_FREQ = {"BNCI2014_001": 50.0, "Zhou2016": 50.0, "Weibo2014": 50.0, "PhysionetMI": 60.0}
LOW_SFREQ_SUBJECTS = {"PhysionetMI": (88, 92, 100)}  # 128 Hz recordings
LOW_SFREQ_BAND_HIGH = 63.0
PATCH_SAMPLES = 200
POST_CUE_CROP_S = 1.0
TARGET_SFREQ = 200.0
LABRAM_N_TIMES = 3000          # fixed by the pretrained checkpoint's temporal_embedding table
AMPLITUDE_SCALE_UV = 100.0     # "0.1 mV" units, per B4
EMBED_DIM = 200
PROBE_DROPOUT = 0.2
ALPHA = 0.10                   # matches Phase 4/5's target coverage
N_FOLDS = 5

DATASETS = {
    "BNCI2014_001": {"subjects": list(range(1, 10)), "kind": "cross_session", "cls": BNCI2014_001},
    "Zhou2016": {"subjects": [1, 2, 3, 4], "kind": "cross_session", "cls": Zhou2016},
    "Weibo2014": {"subjects": list(range(1, 11)), "kind": "within_session", "cls": Weibo2014},
    "PhysionetMI": {"subjects": list(range(1, 110)), "kind": "within_session", "cls": PhysionetMI},
}


class LinearProbe(nn.Module):
    def __init__(self, n_classes):
        super().__init__()
        self.dropout = nn.Dropout(PROBE_DROPOUT)
        self.fc = nn.Linear(EMBED_DIM, n_classes)

    def forward(self, x):
        return self.fc(self.dropout(x))


_labram_model = None


def get_labram():
    global _labram_model
    if _labram_model is None:
        _labram_model = Labram.from_pretrained("braindecode/labram-pretrained").to(device)
        _labram_model.eval()
    return _labram_model


def load_and_preprocess_epochs(dataset_name, subject, dataset_cls):
    """LaBraM-ready epochs for one subject: line notch and 4-75 Hz bandpass on
    the continuous signal, crop to start no earlier than 1s post-cue, resample
    to 200 Hz. Returns (X: (n_trials, n_chans, n_times) float32, y: raw string
    labels, ch_names, metadata)."""
    dataset = dataset_cls()
    load_raw = dataset._get_single_subject_data

    def load_notched(subj):
        data = load_raw(subj)
        for runs in data.values():
            for raw in runs.values():
                raw.load_data().notch_filter(LINE_FREQ[dataset_name], verbose="ERROR")
        return data

    dataset._get_single_subject_data = load_notched
    high = LOW_SFREQ_BAND_HIGH if subject in LOW_SFREQ_SUBJECTS.get(dataset_name, ()) else BAND_HIGH
    epochs, y, metadata = with_download_retries(
        lambda: MotorImagery(fmin=BAND_LOW, fmax=high).get_data(
            dataset=dataset, subjects=[subject], return_epochs=True)
    )
    epochs.load_data()
    crop_tmin = max(epochs.tmin, POST_CUE_CROP_S)
    epochs.crop(tmin=crop_tmin, verbose="ERROR")
    if abs(epochs.info["sfreq"] - TARGET_SFREQ) > 1e-6:
        epochs.resample(TARGET_SFREQ, verbose="ERROR")
    X = epochs.get_data(copy=True).astype(np.float32)  # volts
    m = harmonize_mask(y)
    return X[m], y[m], epochs.ch_names, metadata[m].reset_index(drop=True)


def to_labram_input(X_volts):
    """volts -> LaBraM's expected units/window: microvolts/100, zero-padded on
    the time axis to the checkpoint's fixed 3000-sample window."""
    X_uv_scaled = (X_volts * 1e6) / AMPLITUDE_SCALE_UV
    n_times = X_uv_scaled.shape[-1]
    if n_times > LABRAM_N_TIMES:
        X_uv_scaled = X_uv_scaled[..., :LABRAM_N_TIMES]
    elif n_times < LABRAM_N_TIMES:
        pad = LABRAM_N_TIMES - n_times
        X_uv_scaled = np.pad(X_uv_scaled, ((0, 0), (0, 0), (0, pad)))
    return X_uv_scaled


_embedding_cache = {}  # trial bytes hash -> embedding; folds reuse the same trials


@torch.no_grad()
def extract_embeddings(X_volts, ch_names, batch_size=32):
    keys = [(tuple(ch_names), hash(x.tobytes())) for x in X_volts]
    todo = [i for i, k in enumerate(keys) if k not in _embedding_cache]
    if todo:
        model = get_labram()
        n_real = max(1, round(X_volts.shape[-1] / PATCH_SAMPLES))
        n_chans = X_volts.shape[1]
        X_in = to_labram_input(X_volts[todo])
        for i in range(0, len(X_in), batch_size):
            xb = torch.from_numpy(X_in[i:i + batch_size]).float().to(device)
            tokens = model(xb, ch_names=ch_names, return_features=True)["features"]
            # tokens are ordered channel by channel, then time
            tokens = tokens.reshape(len(xb), n_chans, -1, EMBED_DIM)[:, :, :n_real]
            for j, e in zip(todo[i:i + batch_size], tokens.mean(dim=(1, 2)).cpu().numpy()):
                _embedding_cache[keys[j]] = e
    return np.stack([_embedding_cache[k] for k in keys])


def fit_temperature(logits, labels):
    """Temperature scaling fitted over log T, so T > 0 (common.fit_temperature
    clamps only inside the loss and can return a negative T)."""
    log_t = torch.zeros(1, requires_grad=True)
    optimizer = torch.optim.LBFGS([log_t], lr=0.1, max_iter=200, line_search_fn="strong_wolfe")

    def closure():
        optimizer.zero_grad()
        loss = nn.functional.cross_entropy(logits / log_t.exp(), labels.long())
        loss.backward()
        return loss

    optimizer.step(closure)
    return log_t.exp().item()


def remap_labels(y_train_full, y_test):
    classes = sorted(np.unique(y_train_full))
    class_to_idx = {c: i for i, c in enumerate(classes)}
    return (np.array([class_to_idx[c] for c in y_train_full]),
            np.array([class_to_idx[c] for c in y_test]), len(classes))


def run_dataset(dataset_name, cfg):
    subjects = cfg["subjects"]
    kind = cfg["kind"]

    # ---- load + preprocess every subject once, build this dataset's splits ----
    subject_data = {}  # subject -> list of (X_train_full, y_train_full, X_test, y_test) raw-label splits
    ch_names_by_subject = {}
    for subject in subjects:
        set_seed()
        X, y_raw, ch_names, metadata = load_and_preprocess_epochs(dataset_name, subject, cfg["cls"])
        ch_names_by_subject[subject] = ch_names
        if kind == "cross_session":
            if dataset_name == "BNCI2014_001":
                train_mask = (metadata["session"] == "0train").to_numpy()
                test_mask = (metadata["session"] == "1test").to_numpy()
            else:  # Zhou2016
                train_mask = (metadata["session"] == "0").to_numpy()
                test_mask = metadata["session"].isin(["1", "2"]).to_numpy()
            splits = [(X[train_mask], y_raw[train_mask], X[test_mask], y_raw[test_mask])]
        else:
            skf = StratifiedKFold(n_splits=N_FOLDS, shuffle=True, random_state=42)
            splits = [(X[tr], y_raw[tr], X[te], y_raw[te]) for tr, te in skf.split(X, y_raw)]
        subject_data[subject] = splits

    n_folds_here = 1 if kind == "cross_session" else N_FOLDS
    all_rows = []

    for fold_idx in range(n_folds_here):
        # ---- carve each subject's own val split; extract embeddings ----
        per_subject = {}
        pooled_train_embed, pooled_train_y = [], []
        classes_global = sorted(np.unique(np.concatenate(
            [subject_data[s][fold_idx][1] for s in subjects])))
        class_to_idx = {c: i for i, c in enumerate(classes_global)}
        n_classes = len(classes_global)

        for subject in subjects:
            X_train_full, y_train_full_raw, X_test, y_test_raw = subject_data[subject][fold_idx]
            y_train_full = np.array([class_to_idx[c] for c in y_train_full_raw])
            y_test = np.array([class_to_idx[c] for c in y_test_raw])

            X_train, X_val, y_train, y_val = train_test_split(
                X_train_full, y_train_full, test_size=0.2, stratify=y_train_full, random_state=42
            )
            ch_names = ch_names_by_subject[subject]
            emb_train = extract_embeddings(X_train, ch_names)
            emb_val = extract_embeddings(X_val, ch_names)
            emb_test = extract_embeddings(X_test, ch_names)

            pooled_train_embed.append(emb_train)
            pooled_train_y.append(y_train)
            per_subject[subject] = (emb_val, y_val, emb_test, y_test)

        pooled_train_embed = np.concatenate(pooled_train_embed).astype(np.float32)
        pooled_train_y = np.concatenate(pooled_train_y)

        # ---- fit one shared linear probe for this dataset/fold ----
        set_seed()
        probe = LinearProbe(n_classes).to(device)
        optimizer = torch.optim.Adam(probe.parameters(), lr=1e-3)
        train_torch_model(probe, optimizer, pooled_train_embed, pooled_train_y, device,
                           n_epochs=N_EPOCHS, batch_size=64)

        # ---- per-subject calibration/eval through the shared probe ----
        for subject in subjects:
            emb_val, y_val, emb_test, y_test = per_subject[subject]
            y_val_t = torch.from_numpy(y_val).long()
            y_test_t = torch.from_numpy(y_test).long()

            test_logits = get_logits(probe, emb_test, device)
            val_logits = get_logits(probe, emb_val, device)
            T = fit_temperature(val_logits, y_val_t)
            probs_val = torch.softmax(val_logits / T, dim=1)
            probs_test = torch.softmax(test_logits / T, dim=1)
            probs_uncal = torch.softmax(test_logits, dim=1)
            probs_mc = mc_dropout_predict(probe, emb_test, device)

            ece_uncal, bins_uncal = compute_ece(probs_uncal, y_test_t)
            acc_uncal = accuracy(probs_uncal, y_test_t)
            ece_temp, bins_temp = compute_ece(probs_test, y_test_t)
            acc_temp = accuracy(probs_test, y_test_t)
            ece_mc, bins_mc = compute_ece(probs_mc, y_test_t)
            acc_mc = accuracy(probs_mc, y_test_t)

            cal_scores = 1 - probs_val[torch.arange(len(y_val_t)), y_val_t].numpy()
            q_hat = conformal_quantile(cal_scores, ALPHA)
            set_mask = probs_test.numpy() >= (1 - q_hat)
            covered = set_mask[np.arange(len(y_test)), y_test]
            set_sizes = set_mask.sum(axis=1)

            print(f"  [{dataset_name}] fold {fold_idx} subject {subject}: n_train={len(pooled_train_y)} "
                  f"(pooled) n_test={len(y_test)} classes={n_classes} | uncal acc={acc_uncal:.3f} "
                  f"ece={ece_uncal:.3f} | temp(T={T:.2f}) acc={acc_temp:.3f} ece={ece_temp:.3f} | "
                  f"mc acc={acc_mc:.3f} ece={ece_mc:.3f} | conformal cov={covered.mean():.3f} "
                  f"set_size={set_sizes.mean():.2f}", flush=True)

            with open(RESULTS_DIR / f"{dataset_name}_LaBraM_probe_subj{subject}_fold{fold_idx}_reliability.json", "w") as f:
                json.dump({"uncalibrated": bins_uncal, "temperature_scaling": bins_temp,
                           "mc_dropout": bins_mc, "temperature": T}, f, indent=2)

            np.savez(PROBS_DIR / f"{dataset_name}_LaBraM_probe_subj{subject}_fold{fold_idx}.npz",
                     val_probs=probs_val.numpy(), y_val=y_val,
                     test_probs=probs_test.numpy(), y_test=y_test,
                     T=T, q_hat=q_hat, alpha=ALPHA)

            all_rows.append({"dataset": dataset_name, "model": "LaBraM_probe", "subject": subject,
                              "fold": fold_idx, "method": "uncalibrated_softmax",
                              "n_train_pooled": len(pooled_train_y), "n_test": len(y_test),
                              "n_classes": n_classes, "accuracy": acc_uncal, "ece": ece_uncal})
            all_rows.append({"dataset": dataset_name, "model": "LaBraM_probe", "subject": subject,
                              "fold": fold_idx, "method": "temperature_scaling",
                              "n_train_pooled": len(pooled_train_y), "n_test": len(y_test),
                              "n_classes": n_classes, "accuracy": acc_temp, "ece": ece_temp,
                              "temperature": T})
            all_rows.append({"dataset": dataset_name, "model": "LaBraM_probe", "subject": subject,
                              "fold": fold_idx, "method": "mc_dropout",
                              "n_train_pooled": len(pooled_train_y), "n_test": len(y_test),
                              "n_classes": n_classes, "accuracy": acc_mc, "ece": ece_mc})
            all_rows.append({"dataset": dataset_name, "model": "LaBraM_probe", "subject": subject,
                              "fold": fold_idx, "method": "conformal",
                              "n_train_pooled": len(pooled_train_y), "n_test": len(y_test),
                              "n_classes": n_classes, "target_coverage": 1 - ALPHA,
                              "empirical_coverage": float(covered.mean()),
                              "avg_set_size": float(set_sizes.mean())})
    return all_rows


if __name__ == "__main__":
    CSV_PATH = RESULTS_DIR / f"phase6_results{RUN_TAG}.csv"
    existing_df = pd.read_csv(CSV_PATH) if CSV_PATH.exists() else pd.DataFrame()
    done_datasets = set(existing_df["dataset"].unique()) if not existing_df.empty else set()

    all_rows = existing_df.to_dict("records") if not existing_df.empty else []
    for dataset_name, cfg in DATASETS.items():
        if ONLY_DATASET and dataset_name != ONLY_DATASET:
            continue
        if dataset_name in done_datasets:
            print(f"=== {dataset_name}: already completed, skipping ===", flush=True)
            continue
        print(f"=== {dataset_name}: {len(cfg['subjects'])} subjects ({cfg['kind']}) ===", flush=True)
        rows = run_dataset(dataset_name, cfg)
        all_rows.extend(rows)
        pd.DataFrame(all_rows).to_csv(CSV_PATH, index=False)

    df = pd.DataFrame(all_rows)
    print(df[df["method"] != "conformal"].groupby(["dataset", "method"])[["accuracy", "ece"]].mean())
    print(df[df["method"] == "conformal"].groupby(["dataset"])[["empirical_coverage", "avg_set_size"]].mean())
    print("saved to", CSV_PATH, flush=True)
