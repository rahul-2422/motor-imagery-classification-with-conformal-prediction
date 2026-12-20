"""Shared helpers for paper figures/tables. Read-only on cached results."""
import glob, re
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
FIG, TAB, DER = ROOT/"results/figures", ROOT/"results/tables", ROOT/"results/derived"
for p in (FIG, TAB, DER): p.mkdir(parents=True, exist_ok=True)

DATASETS = ["BNCI2014_001", "Zhou2016", "Weibo2014", "PhysionetMI"]
MODELS = ["EEGNet_EA", "DBConformer", "LaBraM_probe"]
MLABEL = {"EEGNet_EA": "EEGNet", "DBConformer": "DBConformer", "LaBraM_probe": "LaBraM probe"}
# Okabe-Ito, fixed per model across all figures
MCOL = {"EEGNet_EA": "#0072B2", "DBConformer": "#D55E00", "LaBraM_probe": "#009E73"}
MMARK = {"BNCI2014_001": "o", "Zhou2016": "s", "Weibo2014": "^", "PhysionetMI": "D"}
MM = 1/25.4
W1, W2 = 89*MM, 183*MM
plt.rcParams.update({"font.size": 8, "axes.labelsize": 8, "xtick.labelsize": 8, "ytick.labelsize": 8,
                     "legend.fontsize": 8, "axes.spines.top": False, "axes.spines.right": False,
                     "pdf.fonttype": 42, "text.usetex": False, "figure.constrained_layout.use": True,
                     "figure.constrained_layout.h_pad": 0.04, "figure.constrained_layout.w_pad": 0.04})
NFOLDS = {"BNCI2014_001": 1, "Zhou2016": 1, "Weibo2014": 5, "PhysionetMI": 5}


def probs_dir(model, harmonized=False):
    ph = "phase6" if model == "LaBraM_probe" else "phase4"
    return ROOT/"results"/(ph + ("_harmonized" if harmonized else ""))/"probs"


def quantile(scores, alpha):
    n = len(scores); k = int(np.ceil(round((n+1)*(1-alpha), 9)))
    if k > n: return np.inf
    if k < 1: return -np.inf
    return float(np.sort(scores)[k-1])


ONEFOLD_KEY = ("DBConformer", True, "PhysionetMI", 33, 1)      # stored T = -4.09 (negative); decision for the paper: refit this one fold with a positive T


def onefold_T():
    t = pd.read_csv(DER/"harmonized_dbconformer_fixedT_temperatures.csv"); t = t[(t.subject == 33) & (t.fold == 1)].iloc[0]
    return float(t.T_refit)


def load_all(model, harmonized=False, onefold=False):
    """Yield dict per subject-fold from cached npz. onefold=True: harmonized DBConformer PhysionetMI subject 33 fold 1 is rebuilt with the positive refit T."""
    out = []
    pat = re.compile(r"(.+?)_%s_subj(\d+)_fold(\d+)\.npz" % model)
    for f in sorted(glob.glob(str(probs_dir(model, harmonized)/f"*_{model}_subj*_fold*.npz"))):
        m = pat.match(Path(f).name)
        d = np.load(f)
        out.append(dict(dataset=m.group(1), subject=int(m.group(2)), fold=int(m.group(3)),
                        vp=d["val_probs"], yv=d["y_val"], tp=d["test_probs"], yt=d["y_test"],
                        T=float(d["T"])))
        if onefold and (model, harmonized, out[-1]["dataset"], out[-1]["subject"], out[-1]["fold"]) == ONEFOLD_KEY:
            r = out[-1]; Tn = onefold_T(); lg = lambda p: np.log(np.maximum(p.astype(np.float64), 1e-38))
            def sm(z): e = np.exp(z - z.max(1, keepdims=True)); return e/e.sum(1, keepdims=True)
            r["vp"], r["tp"], r["T_negative"], r["T"] = sm(r["T"]*lg(r["vp"])/Tn), sm(r["T"]*lg(r["tp"])/Tn), r["T"], Tn
    return out


def fold_stats(r, alpha=0.10):
    sc = 1 - r["vp"][np.arange(len(r["yv"])), r["yv"]]
    q = quantile(sc, alpha)
    mask = r["tp"] >= (1 - q)
    sz = mask.sum(1); cov = mask[np.arange(len(r["yt"])), r["yt"]]
    fire = sz == 1; pred = mask.argmax(1)
    return dict(n_cal=len(sc), n_test=len(r["yt"]), covered=int(cov.sum()), size_sum=int(sz.sum()),
                fired=int(fire.sum()), fired_correct=int((pred[fire] == r["yt"][fire]).sum()),
                k=int(np.ceil(round((len(sc)+1)*(1-alpha), 9))))


_cache = {}
def subject_table(model, harmonized=False, alpha=0.10):
    """One row per (dataset, subject), folds pooled."""
    key = (model, harmonized, alpha)
    if key in _cache: return _cache[key]
    rows = []
    for r in load_all(model, harmonized):
        s = fold_stats(r, alpha); s.update(dataset=r["dataset"], subject=r["subject"], fold=r["fold"], model=model)
        rows.append(s)
    f = pd.DataFrame(rows)
    g = f.groupby(["dataset", "subject"]).agg(n_test=("n_test", "sum"), covered=("covered", "sum"),
        size_sum=("size_sum", "sum"), fired=("fired", "sum"), fired_correct=("fired_correct", "sum"),
        n_cal_list=("n_cal", list), k_list=("k", list), nt_list=("n_test", list)).reset_index()
    g["model"] = model
    g["coverage"] = g.covered/g.n_test; g["set_size"] = g.size_sum/g.n_test
    g["firing"] = g.fired/g.n_test
    g["fired_acc"] = g.fired_correct/g.fired.replace(0, np.nan)
    _cache[key] = (f, g)
    return f, g


FIGCHECK = []


def save(fig, name):
    """Save PDF + 300 dpi PNG at the exact figsize (no bbox tight); print width and smallest font size."""
    import matplotlib.text as mtext
    fig.canvas.draw()
    sizes = [(t.get_fontsize(), t.get_text()) for t in fig.findobj(mtext.Text) if t.get_text().strip() and t.get_visible()]
    mn = min(sizes)[0]
    w_mm = fig.get_size_inches()[0]*25.4
    fig.savefig(FIG/f"{name}.pdf"); fig.savefig(FIG/f"{name}.png", dpi=300)
    from PIL import Image
    px = Image.open(FIG/f"{name}.png").size[0]
    msg = f"FIGCHECK {name}: width {w_mm:.1f} mm (PNG {px/300*25.4:.1f} mm), smallest font {mn:.1f} pt"
    if mn < 8: msg += "  <-- BELOW 8 pt: " + repr([x for x in sizes if x[0] < 8][:3])
    print(msg); FIGCHECK.append(msg)
    plt.close(fig)
