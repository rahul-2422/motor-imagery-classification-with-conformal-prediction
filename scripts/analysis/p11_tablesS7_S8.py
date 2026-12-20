"""P11: Tables S7a, S7c and S8 (environment)."""
import subprocess, importlib.metadata as im
from pcommon import *
E_ = pd.read_csv(DER/"expected_miss_prob.csv")
rows = []
for m in MODELS:
    _, g = subject_table(m)
    for _, s in g.iterrows():
        e = E_[(E_.dataset == s.dataset) & (E_.model == m) & (E_.subject == s.subject)].iloc[0]
        rows.append(dict(dataset=s.dataset, model=m, subject=s.subject, n_cal_per_fold=" ".join(map(str, s.n_cal_list)), n_test=s.n_test,
                         coverage=round(s.coverage, 4), set_size=round(s.set_size, 4), firing=round(s.firing, 4),
                         fired_accuracy=round(s.fired_acc, 4) if s.fired_acc == s.fired_acc else "", expected_miss_prob=round(e.expected_miss_prob, 4)))
pd.DataFrame(rows).to_csv(TAB/"supplementary_table_S7a.csv", index=False); print("S7a rows", len(rows))

L = ["| Class set | Dataset | Model | Per-subject mean | Per-subject SD | Per-subject min | Pooled mean | Pooled SD | Pooled min |", "|" + "---|"*9]
for cs, p in (("native", "phase7"), ("harmonized", "phase7_harmonized")):
    df = pd.read_csv(ROOT/f"results/{p}/ablation2_mondrian_vs_pooled.csv")
    for d in DATASETS:
        for m in MODELS:
            s = df[(df.dataset == d) & (df.model == m)]; a, b = s.mondrian_coverage, s.pooled_coverage
            star = " *" if (cs == "harmonized" and d == "PhysionetMI" and m == "DBConformer") else ""
            if star:        # one-fold variant (p12c_onefold.py): subject 33 fold 1 refitted with a positive T, other folds stored
                o = pd.read_csv(DER/"harmonized_dbconformer_onefold.csv").iloc[0]
                L.append(f"| {cs} | {d} | {MLABEL[m]}{star} | {o.persubject_mean:.3f} | {o.persubject_sd:.3f} | {o.persubject_min:.3f} | {o.pooled_mean:.3f} | {o.pooled_sd:.3f} | {o.pooled_min:.3f} |"); continue
            L.append(f"| {cs} | {d} | {MLABEL[m]}{star} | {a.mean():.3f} | {a.std():.3f} | {a.min():.3f} | {b.mean():.3f} | {b.std():.3f} | {b.min():.3f} |")
(TAB/"supplementary_table_S7c.md").write_text("\n".join(L) + f"\n\nFrom results/phase7*/ablation2_mondrian_vs_pooled.csv, alpha = 0.10; SD is the sample SD over subjects. * Subject 33 fold 1 had a negative fitted temperature and was refitted with a positive one (T = {onefold_T():.3f}); all other folds keep their stored temperature.\n")

ver = lambda p: next((im.version(n) for n in p if _has(n)), "not recorded")
def _has(n):
    try: im.version(n); return True
    except im.PackageNotFoundError: return False
import platform; V = [("Python", platform.python_version())]
for lab, names in [("numpy", ["numpy"]), ("scipy", ["scipy"]), ("mne", ["mne"]), ("torch", ["torch"]), ("braindecode", ["braindecode"]), ("moabb", ["moabb"]), ("scikit-learn", ["scikit-learn"])]:
    V.append((lab, ver(names)))
gpu = subprocess.run(["nvidia-smi", "--query-gpu=name,driver_version,memory.total", "--format=csv,noheader"], capture_output=True, text=True).stdout.strip() or "not recorded"
L = ["# Environment (S8)", "", "Versions are read from the packages installed in .venv (this script runs with the .venv interpreter).", "", "| Item | Value |", "|---|---|"] + [f"| {a} | {b} |" for a, b in V] + [f"| GPU (name, driver, memory) | {gpu} |", "",
     "## Wall time per phase", "", "| Phase | Wall time |", "|---|---|", "| Phase 1 to 3 training | not recorded (only a PROGRESS.md note: about 46 s per PhysionetMI subject for both models and 5 folds) |",
     "| Phase 4 | not recorded |", "| Phase 5 and Phase 7 | 'ran in seconds' per PROGRESS.md (no measured value) |", "| Phase 6 | not recorded |", ""]
(TAB/"environment.md").write_text("\n".join(L)); print("\n".join(L[4:15]))
