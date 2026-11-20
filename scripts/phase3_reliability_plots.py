"""Phase 3: render reliability diagrams from the per-subject bin data saved by
phase3_transformer_baseline.py, averaged across subjects, one figure per
(dataset, model) pair -- same aggregation logic as phase2_reliability_plots.py."""
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

RESULTS_DIR = Path(__file__).resolve().parent.parent / "results" / "phase3"
METHODS = ["uncalibrated_softmax", "temperature_scaling", "mc_dropout"]
METHOD_LABELS = {"uncalibrated_softmax": "Uncalibrated softmax",
                  "temperature_scaling": "Temperature scaling",
                  "mc_dropout": "MC dropout"}
METHOD_KEY = {"uncalibrated_softmax": "uncalibrated", "temperature_scaling": "temperature_scaling",
              "mc_dropout": "mc_dropout"}
DATASETS = ("BNCI2014_001", "Zhou2016", "Weibo2014", "PhysionetMI")
MODELS = ("EEGNet_EA", "DBConformer")


def aggregate(dataset_name, model_name):
    files = sorted(RESULTS_DIR.glob(f"{dataset_name}_{model_name}_subj*_reliability.json"))
    n_bins = None
    sums = {m: None for m in METHODS}
    weights = {m: None for m in METHODS}
    for fp in files:
        data = json.loads(fp.read_text())
        for m in METHODS:
            bins = data[METHOD_KEY[m]]
            if n_bins is None:
                n_bins = len(bins)
            if sums[m] is None:
                sums[m] = np.zeros(n_bins)
                weights[m] = np.zeros(n_bins)
            for i, b in enumerate(bins):
                if b["prop"] > 0:
                    sums[m][i] += b["acc"] * b["prop"]
                    weights[m][i] += b["prop"]
    avg_acc = {m: np.divide(sums[m], weights[m], out=np.full_like(sums[m], np.nan), where=weights[m] > 0)
               for m in METHODS}
    return avg_acc, weights


def plot_dataset_model(dataset_name, model_name):
    avg_acc, weights = aggregate(dataset_name, model_name)
    fig, axes = plt.subplots(1, len(METHODS), figsize=(15, 5), sharey=True)
    bin_edges = np.linspace(0, 1, 16)
    bin_centers = (bin_edges[:-1] + bin_edges[1:]) / 2
    for ax, m in zip(axes, METHODS):
        ax.plot([0, 1], [0, 1], linestyle="--", color="gray", label="perfect calibration")
        mask = ~np.isnan(avg_acc[m])
        ax.bar(bin_centers[mask], avg_acc[m][mask], width=1 / 15, edgecolor="black", alpha=0.7)
        ax.set_title(METHOD_LABELS[m])
        ax.set_xlabel("confidence")
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
    axes[0].set_ylabel("accuracy")
    fig.suptitle(f"Reliability diagram (subject-averaged): {dataset_name} / {model_name}")
    fig.tight_layout()
    out_path = RESULTS_DIR / f"{dataset_name}_{model_name}_reliability_diagram.png"
    fig.savefig(out_path, dpi=150)
    plt.close(fig)
    print("saved", out_path)


for ds in DATASETS:
    for model in MODELS:
        plot_dataset_model(ds, model)
