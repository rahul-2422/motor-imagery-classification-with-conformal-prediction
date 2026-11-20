"""Shared utilities for Phase 2: EEGNet training plus the three calibration
baselines (uncalibrated softmax, temperature scaling, MC dropout)."""
import os
import time

import numpy as np
import torch
import torch.nn.functional as F
from torch.utils.data import DataLoader, TensorDataset
from braindecode.models import EEGNet

SEED = 42
N_EPOCHS = 100
DOWNLOAD_RETRY_ATTEMPTS = 5
DOWNLOAD_RETRY_BACKOFF_S = 10

# Class-harmonized re-run (PROGRESS.md, Blocker B2): HARMONIZED=1 restricts every
# dataset to the 3 classes all four share, and writes to results/phaseN_harmonized.
HARMONIZED = os.environ.get("HARMONIZED") == "1"
HARMONIZED_CLASSES = ("left_hand", "right_hand", "feet")
RESULTS_SUFFIX = "_harmonized" if HARMONIZED else ""
# Optional parallelism: ONLY_DATASET=<name> and SHARD="i/n" (subjects with index % n == i).
ONLY_DATASET = os.environ.get("ONLY_DATASET")
SHARD_I, SHARD_N = map(int, os.environ.get("SHARD", "0/1").split("/"))
RUN_TAG = f"_{ONLY_DATASET}_shard{SHARD_I}of{SHARD_N}" if ONLY_DATASET else ""


def harmonize_mask(y):
    """Boolean mask of trials whose raw string label is in HARMONIZED_CLASSES
    (all-True when HARMONIZED is off)."""
    if not HARMONIZED:
        return np.ones(len(y), dtype=bool)
    return np.isin(y, HARMONIZED_CLASSES)


def with_download_retries(fn):
    """Retry a MOABB data-loading call against transient server errors, e.g. the
    physionet.org 502/read-timeouts already seen once in this project
    (see PROGRESS.md). Same 5-attempt/10s-backoff policy as download_physionet.py."""
    for attempt in range(DOWNLOAD_RETRY_ATTEMPTS):
        try:
            return fn()
        except Exception as e:
            if attempt == DOWNLOAD_RETRY_ATTEMPTS - 1:
                raise
            print(f"    download attempt {attempt + 1} failed: {e}; "
                  f"retrying in {DOWNLOAD_RETRY_BACKOFF_S}s", flush=True)
            time.sleep(DOWNLOAD_RETRY_BACKOFF_S)


BATCH_SIZE = 32
LR = 1e-3


def set_seed(seed=SEED):
    torch.manual_seed(seed)
    np.random.seed(seed)


def train_torch_model(model, optimizer, X_train, y_train, device,
                       n_epochs=N_EPOCHS, batch_size=BATCH_SIZE):
    """Model/optimizer-agnostic training loop, shared by train_eegnet (AdamW) and
    Phase 3's DBConformer (plain Adam, per its confirmed hyperparameters)."""
    train_ds = TensorDataset(torch.from_numpy(X_train), torch.from_numpy(y_train).long())
    train_loader = DataLoader(train_ds, batch_size=batch_size, shuffle=True)
    criterion = torch.nn.CrossEntropyLoss()
    for _ in range(n_epochs):
        model.train()
        for xb, yb in train_loader:
            xb, yb = xb.to(device), yb.to(device)
            optimizer.zero_grad()
            loss = criterion(model(xb), yb)
            loss.backward()
            optimizer.step()
    return model


def train_eegnet(X_train, y_train, n_channels, n_times, n_classes, device,
                  n_epochs=N_EPOCHS, lr=LR, batch_size=BATCH_SIZE):
    model = EEGNet(n_chans=n_channels, n_outputs=n_classes, n_times=n_times).to(device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=1e-4)
    return train_torch_model(model, optimizer, X_train, y_train, device,
                              n_epochs=n_epochs, batch_size=batch_size)


def get_logits(model, X, device, batch_size=64):
    model.eval()
    loader = DataLoader(TensorDataset(torch.from_numpy(X)), batch_size=batch_size)
    logits = []
    with torch.no_grad():
        for (xb,) in loader:
            logits.append(model(xb.to(device)).cpu())
    return torch.cat(logits)


def fit_temperature(logits, labels, max_iter=50):
    """Guo et al. 2017 temperature scaling, fit on a held-out validation split."""
    T = torch.nn.Parameter(torch.ones(1) * 1.5)
    optimizer = torch.optim.LBFGS([T], lr=0.01, max_iter=max_iter)
    labels = labels.long()

    def closure():
        optimizer.zero_grad()
        loss = F.cross_entropy(logits / T.clamp(min=1e-3), labels)
        loss.backward()
        return loss

    optimizer.step(closure)
    return T.item()


def enable_mc_dropout(model):
    """Eval mode everywhere (so BatchNorm uses running stats), but keep Dropout
    layers stochastic so repeated forward passes sample different masks."""
    model.eval()
    for m in model.modules():
        if m.__class__.__name__.startswith("Dropout"):
            m.train()


def mc_dropout_predict(model, X, device, n_samples=30, batch_size=64):
    enable_mc_dropout(model)
    loader = DataLoader(TensorDataset(torch.from_numpy(X)), batch_size=batch_size)
    all_probs = []
    with torch.no_grad():
        for (xb,) in loader:
            xb = xb.to(device)
            samples = torch.stack([F.softmax(model(xb), dim=1) for _ in range(n_samples)])
            all_probs.append(samples.mean(dim=0).cpu())
    return torch.cat(all_probs)


def compute_ece(probs, labels, n_bins=15):
    confidences, predictions = probs.max(dim=1)
    accuracies = predictions.eq(labels)
    bin_boundaries = torch.linspace(0, 1, n_bins + 1)
    ece = 0.0
    bins = []
    for i in range(n_bins):
        lo, hi = bin_boundaries[i].item(), bin_boundaries[i + 1].item()
        in_bin = (confidences > lo) & (confidences <= hi)
        prop_in_bin = in_bin.float().mean().item()
        if prop_in_bin > 0:
            acc_in_bin = accuracies[in_bin].float().mean().item()
            conf_in_bin = confidences[in_bin].mean().item()
            ece += abs(conf_in_bin - acc_in_bin) * prop_in_bin
        else:
            acc_in_bin, conf_in_bin = None, None
        bins.append({"bin_lo": lo, "bin_hi": hi, "prop": prop_in_bin,
                      "acc": acc_in_bin, "conf": conf_in_bin})
    return ece, bins


def accuracy(probs, labels):
    preds = probs.argmax(dim=1)
    return preds.eq(labels).float().mean().item()


def conformal_quantile(cal_scores, alpha):
    """Split conformal threshold (Vovk, Gammerman & Shafer 2005/2022,
    Algorithmic Learning in a Random World; see PROGRESS.md, Blocker B6).
    With n calibration scores, let k = ceil((n + 1) * (1 - alpha)).
    Returns the k-th smallest score, np.sort(scores)[k - 1]. If k > n (the
    calibration set is too small for this alpha, i.e. n < 1/alpha - 1) the
    valid threshold is infinity, so the prediction set is every class. If
    k < 1 (alpha >= 1) it returns -inf, the empty set. The product is rounded
    to 9 decimals before ceil so float noise (e.g. 49.00000000000001) cannot
    bump k by one."""
    scores = np.asarray(cal_scores)
    n = len(scores)
    k = int(np.ceil(round((n + 1) * (1 - alpha), 9)))
    if k > n:
        return np.inf
    if k < 1:
        return -np.inf
    return float(np.sort(scores)[k - 1])


def conformal_set_mask(probs, q_hat):
    """LAC-style split conformal prediction set (the method's own name is
    LABEL -- Least Ambiguous set-valued classifiers with Bounded Error
    Levels -- per Sadinle, Lei & Wasserman 2019, JASA 114(525):223-234;
    "LAC" is the abbreviation later conformal prediction literature uses for
    this same score. See PROGRESS.md, Blocker B6). A class y is included
    whenever probs[:, y] >= 1 - q_hat. probs: (n, n_classes) tensor of
    (temperature-scaled) softmax probabilities. Returns a boolean
    (n, n_classes) tensor."""
    return probs >= (1 - q_hat)
