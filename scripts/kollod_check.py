"""Check of PhysionetMI subjects 88, 89, 92, 100 (Kollod et al. 2023 exclusions).

Reads the raw EDF files MOABB already downloaded (no download, no MOABB call) and the
cached npz probabilities. Retrains nothing. Output: results/kollod_check_2026-12/*.json
and *.csv, which reports/kollod_check_2026-12.md quotes.

Run from the project root:  PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -B scripts/kollod_check.py [edf|cache|all]
"""
import glob
import json
import math
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
EDF = ROOT / "data/MNE-eegbci-data/files/eegmmidb/1.0.0"
OUT = ROOT / "results/kollod_check_2026-12"
RUNS = [4, 6, 8, 10, 12, 14]          # imagery runs MOABB uses (hands 4/8/12, fists vs feet 6/10/14)
SPECIAL = [88, 89, 92, 100]
NORMAL = [1, 2, 3]
ALPHA = 0.10
REST = 3                                # PhysionetMI native class index of rest (sorted label strings)


# ----------------------------------------------------------------------------- EDF
def read_run(s, r, preload=False):
    import mne
    mne.set_log_level("ERROR")
    return mne.io.read_raw_edf(EDF / f"S{s:03d}" / f"S{s:03d}R{r:02d}.edf", preload=preload)


def run_events(raw):
    a = raw.annotations
    return [(d, float(o), float(du)) for d, o, du in zip(a.description, a.onset, a.duration)]


def edf_scan():
    rows = []
    for s in range(1, 110):
        for r in RUNS:
            raw = read_run(s, r)
            ev = run_events(raw)
            end = raw.times[-1] + 1 / raw.info["sfreq"]
            for i, (d, o, du) in enumerate(ev):
                nxt = ev[i + 1][1] if i + 1 < len(ev) else end
                rows.append(dict(subject=s, run=r, sfreq=raw.info["sfreq"], desc=d, onset=o, dur=du,
                                 gap=nxt - o, last=i + 1 == len(ev)))
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "edf_events.csv", index=False)
    return df


def edf_summaries(df):
    res = {}
    sf = df.groupby("subject").sfreq.agg(lambda x: sorted(set(x)))
    res["sfreq_by_subject_not_160"] = {int(k): v for k, v in sf.items() if v != [160.0]}
    per_subj_ev = df.groupby(["subject", "run"]).desc.value_counts().unstack(fill_value=0)
    per_subj_ev.to_csv(OUT / "event_counts_per_run.csv")
    # timing for special + normal subjects
    t = {}
    for s in SPECIAL + NORMAL:
        d = df[df.subject == s]
        cue = d[d.desc.isin(["T1", "T2"])]
        rest = d[d.desc == "T0"]
        ent = {"sfreq": sorted(set(d.sfreq)), "n_events": len(d),
               "cue_dur_median": float(cue.dur.median()), "cue_dur_min": float(cue.dur.min()), "cue_dur_max": float(cue.dur.max()),
               "rest_dur_median": float(rest.dur.median()), "rest_dur_min": float(rest.dur.min()), "rest_dur_max": float(rest.dur.max()),
               "cue_gap_median": float(cue[~cue["last"]].gap.median()), "cue_gap_min": float(cue[~cue["last"]].gap.min()), "cue_gap_max": float(cue[~cue["last"]].gap.max())}
        # cue-to-next-cue interval = onset(next T1/T2) - onset(this T1/T2), skipping the T0 between
        gaps = []
        for r, g in cue.groupby("run"):
            on = g.onset.values
            gaps += list(np.diff(on))
        ent["cue_to_next_cue_median"] = float(np.median(gaps)); ent["cue_to_next_cue_min"] = float(np.min(gaps)); ent["cue_to_next_cue_max"] = float(np.max(gaps))
        # overlap of the [0,3] s window and the LaBraM [1,3] s window with the next event onset
        for kind, sel in (("rest", rest), ("imagery", cue)):
            s_ = sel[~sel["last"]]  # epochs that have a following event
            for lab, lo in (("win0_3", 0.0), ("win1_3", 1.0)):
                ov = np.clip(3.0 - np.maximum(s_.gap.values, lo), 0, None)   # seconds of the window after the next onset
                ov = np.where(s_.gap.values < 3.0, ov, 0.0)
                ent[f"{kind}_{lab}_n"] = int(len(s_)); ent[f"{kind}_{lab}_n_overlap"] = int((ov > 0).sum())
                ent[f"{kind}_{lab}_mean_overlap_s_all"] = float(ov.mean())
                ent[f"{kind}_{lab}_mean_overlap_s_overlapping"] = float(ov[ov > 0].mean()) if (ov > 0).any() else 0.0
        t[s] = ent
    res["timing"] = t
    # distribution of rest duration over all subjects (who has short rest?)
    rd = df[df.desc == "T0"].groupby("subject").dur.median()
    res["rest_median_lt_3"] = {int(k): float(v) for k, v in rd.items() if v < 3.0}
    cd = df[df.desc.isin(["T1", "T2"])].groupby("subject").dur.median()
    res["cue_median_gt_4_5"] = {int(k): float(v) for k, v in cd.items() if v > 4.5}
    # event counts per run for subject 89 vs the others
    cnt = df.groupby(["subject", "run"]).apply(lambda g: pd.Series({"T0": (g.desc == "T0").sum(), "T1": (g.desc == "T1").sum(), "T2": (g.desc == "T2").sum(), "n": len(g)}), include_groups=False).reset_index()
    cnt.to_csv(OUT / "event_counts_tidy.csv", index=False)
    res["event_count_n_per_run_value_counts"] = {int(k): int(v) for k, v in cnt.n.value_counts().items()}
    res["subjects_with_n_events_ne_30"] = {int(s): sorted(set(cnt[cnt.subject == s].n.tolist())) for s in cnt.subject.unique() if set(cnt[cnt.subject == s].n) != {30}}
    s89 = cnt[cnt.subject == 89]
    res["s89_counts_per_run"] = s89.drop(columns="subject").to_dict("records")
    res["s89_dur_by_desc"] = {d: [float(df[(df.subject == 89) & (df.desc == d)].dur.median()), float(df[(df.subject == 89) & (df.desc == d)].dur.min()), float(df[(df.subject == 89) & (df.desc == d)].dur.max())] for d in ("T0", "T1", "T2")}
    allo = df[df.subject != 89]
    res["others_dur_by_desc_median_min_max"] = {d: [float(allo[allo.desc == d].dur.median()), float(allo[allo.desc == d].dur.min()), float(allo[allo.desc == d].dur.max())] for d in ("T0", "T1", "T2")}
    # alternation pattern: does every cue follow a T0?  count T0->cue sequences
    seq_ok = {}
    for s in (89, 1, 2, 3):
        ok = 0; tot = 0
        for r in RUNS:
            d = df[(df.subject == s) & (df.run == r)].desc.tolist()
            tot += 1; ok += all((d[i] == "T0") == (i % 2 == 0) for i in range(len(d)))
        seq_ok[s] = f"{ok}/{tot} runs strictly alternate T0, cue, T0, ..."
    res["alternation"] = seq_ok
    return res


# ----------------------------------------------------------------------------- signal check (subject 89 labels)
def signal_check():
    """Per subject: CSP+LDA 5-fold CV accuracy on (A) T1 vs T2 in hands runs 4/8/12 and (B) T1 vs T2 in
    runs 6/10/14, plus a C3/C4 lateralisation index for left vs right hand imagery in runs 4/8/12."""
    import mne
    from mne.decoding import CSP
    from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
    from sklearn.model_selection import StratifiedKFold, cross_val_score
    from scipy import stats
    mne.set_log_level("ERROR")
    rows = []
    for s in range(1, 110):
        out = {"subject": s}
        for task, runs in (("A_hands", [4, 8, 12]), ("B_fists_feet", [6, 10, 14])):
            X, y, li = [], [], []
            sf = None
            for r in runs:
                raw = read_run(s, r, preload=True)
                raw.rename_channels(lambda x: x.strip(".").upper())
                sf = raw.info["sfreq"]
                raw.filter(8.0, 30.0, verbose="ERROR")
                ev = [(i, e) for i, e in enumerate(run_events(raw)) if e[0] in ("T1", "T2")]
                for _, (d, o, du) in ev:
                    a, b = int(round((o + 1.0) * sf)), int(round((o + 3.0) * sf))      # the LaBraM window, 1 to 3 s
                    seg = raw.get_data(start=a, stop=b)
                    if seg.shape[1] < b - a: continue
                    X.append(seg); y.append(1 if d == "T1" else 2)
                    if task == "A_hands":
                        c3, c4 = raw.ch_names.index("C3"), raw.ch_names.index("C4")
                        li.append(np.log(seg[c4].var()) - np.log(seg[c3].var()))
            # equalise length across sampling rates not needed (per subject one rate)
            n = min(x.shape[1] for x in X)
            X = np.stack([x[:, :n] for x in X]); y = np.array(y)
            clf = __import__("sklearn.pipeline", fromlist=["make_pipeline"]).make_pipeline(CSP(n_components=4, log=True), LinearDiscriminantAnalysis())
            acc = cross_val_score(clf, X, y, cv=StratifiedKFold(5, shuffle=True, random_state=0)).mean()
            out[f"csp_acc_{task}"] = float(acc); out[f"n_{task}"] = int(len(y))
            if task == "A_hands":
                li = np.array(li); t1, t2 = li[y == 1], li[y == 2]
                out["LI_T1_minus_T2"] = float(t1.mean() - t2.mean())          # expected negative if T1 = left hand
                out["LI_t"] = float(stats.ttest_ind(t1, t2, equal_var=False).statistic)
        rows.append(out)
        print("signal", s, {k: round(v, 3) for k, v in out.items() if k != "subject"}, flush=True)
    df = pd.DataFrame(rows); df.to_csv(OUT / "signal_check.csv", index=False)
    return df


# ----------------------------------------------------------------------------- cache analysis
NAME = re.compile(r"PhysionetMI_(EEGNet_EA|DBConformer|LaBraM_probe)_subj(\d+)_fold(\d+)\.npz")


def kk(n, alpha=ALPHA):
    return int(math.ceil(round((n + 1) * (1 - alpha), 9)))


def qhat(scores, alpha=ALPHA):
    n = len(scores); k = kk(n, alpha)
    return np.inf if k > n else float(np.sort(scores)[k - 1])


def load_units():
    units = {}
    for d in ("results/phase4", "results/phase6"):
        for p in glob.glob(str(ROOT / d / "probs" / "PhysionetMI_*.npz")):
            m, s, f = NAME.fullmatch(Path(p).name).groups()
            z = np.load(p)
            units[(m, int(s), int(f))] = {k: z[k] for k in ("val_probs", "y_val", "test_probs", "y_test")}
    return units


def unit_arrays(u):
    q = qhat(1 - u["val_probs"][np.arange(len(u["y_val"])), u["y_val"]])
    P, y = u["test_probs"], u["y_test"]
    mask = P >= 1 - q
    i = np.arange(len(y))
    one = mask.sum(1) == 1
    return dict(n=len(y), cov=mask[i, y], size=mask.sum(1), acc=P.argmax(1) == y, one=one, pred=mask.argmax(1), y=y,
                ncal=len(u["y_val"]))


def expected_misses(units, model, subjects, S=20000, seed=0):
    rng = np.random.default_rng(seed)
    tot = 0.0
    for s in subjects:
        cov = np.zeros(S); n = 0
        for (m, ss, f), u in sorted(units.items()):
            if m != model or ss != s: continue
            nc, nt = len(u["y_val"]), len(u["y_test"]); k = kk(nc)
            U = np.ones(S) if k > nc else rng.beta(k, nc + 1 - k, S)
            cov += rng.binomial(nt, U); n += nt
        tot += float(np.mean(cov / n < 0.90))
    return tot


def cell(units, model, subjects):
    subjects = set(subjects)
    per = {}
    for (m, s, f), u in units.items():
        if m == model and s in subjects: per.setdefault(s, []).append(unit_arrays(u))
    rows = {}
    for s, lst in per.items():
        cat = {k: np.concatenate([a[k] for a in lst]) for k in ("cov", "size", "acc", "one", "pred", "y")}
        rows[s] = cat
    subj = sorted(rows)
    cov = np.array([rows[s]["cov"].mean() for s in subj]); size = np.array([rows[s]["size"].mean() for s in subj])
    acc = np.array([rows[s]["acc"].mean() for s in subj])
    ally = np.concatenate([rows[s]["y"] for s in subj]); one = np.concatenate([rows[s]["one"] for s in subj])
    pred = np.concatenate([rows[s]["pred"] for s in subj]); allcov = np.concatenate([rows[s]["cov"] for s in subj])
    fired_ok = (pred == ally)[one]
    rest = ally == REST
    return dict(n_subjects=len(subj), accuracy=acc.mean(), coverage=cov.mean(), set_size=size.mean(),
                misses=int((cov < 0.90).sum()), expected_misses=expected_misses(units, model, subj),
                firing=one.mean(), n_fired=int(one.sum()), fired_accuracy=fired_ok.mean() if one.any() else float("nan"),
                rest_share_of_fired=(pred[one] == REST).mean() if one.any() else float("nan"),
                rest_coverage=allcov[rest].mean(), n_trials=int(len(ally)),
                per_subject={int(s): dict(coverage=float(c), accuracy=float(a), set_size=float(z), firing=float(rows[s]["one"].mean()), n_fired=int(rows[s]["one"].sum()),
                                          rest_share_of_fired=float((rows[s]["pred"][rows[s]["one"]] == REST).mean()) if rows[s]["one"].any() else None)
                             for s, c, a, z in zip(subj, cov, acc, size)})


def cache_analysis():
    units = load_units()
    sets = {"all 109": list(range(1, 110)), "excl 88,92,100": [s for s in range(1, 110) if s not in (88, 92, 100)],
            "excl 88,89,92,100": [s for s in range(1, 110) if s not in SPECIAL]}
    out = {}
    for model in ("EEGNet_EA", "DBConformer", "LaBraM_probe"):
        out[model] = {k: cell(units, model, v) for k, v in sets.items()}
    json.dump(out, open(OUT / "cache_analysis.json", "w"), indent=1, default=float)
    return out


def movement_accuracy():
    """Per subject accuracy of the cached models on the true movement (non-rest) trials only."""
    units = load_units()
    rows = []
    for model in ("EEGNet_EA", "DBConformer", "LaBraM_probe"):
        per = {}
        for (m, s, f), u in units.items():
            if m != model: continue
            y, P = u["y_test"], u["test_probs"]
            mv = y != REST
            per.setdefault(s, []).append(((P.argmax(1) == y)[mv], (P.argmax(1) == y)[~mv]))
        for s, lst in per.items():
            rows.append(dict(model=model, subject=s, move_acc=np.concatenate([a for a, _ in lst]).mean(), rest_recall=np.concatenate([b for _, b in lst]).mean()))
    df = pd.DataFrame(rows); df.to_csv(OUT / "movement_accuracy.csv", index=False)
    return df


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    if what in ("edf", "all"):
        df = edf_scan(); res = edf_summaries(df); json.dump(res, open(OUT / "edf_summary.json", "w"), indent=1, default=float)
        print(json.dumps(res, indent=1, default=float)[:6000])
    if what in ("cache", "all"):
        cache_analysis(); print("cache done")
    if what in ("move", "all"):
        print(movement_accuracy().groupby("model").move_acc.describe())
    if what in ("signal", "all"):
        signal_check()
