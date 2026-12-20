"""P16: Table S6b, temperature sensitivity. Refit side from p15 outputs; stored side from the cached probs exactly as Table 2 (subject_table)."""
from pcommon import *
import json
C = pd.read_csv(DER/"temperature_check_cells.csv"); E = pd.read_csv(DER/"temperature_check_effect.csv")
meta = json.load(open(DER/"temperature_check_meta.json"))
def stored(m, h, d):
    """Stored side as in Table 2 (subject_table logic), with the one-fold variant for harmonized DBConformer PhysionetMI."""
    f = pd.DataFrame([dict(subject=r["subject"], **fold_stats(r)) for r in load_all(m, h, onefold=True) if r["dataset"] == d])
    g = f.groupby("subject").agg(nt=("n_test", "sum"), cv=("covered", "sum"), sz=("size_sum", "sum"), fi=("fired", "sum"), fc=("fired_correct", "sum"))
    return dict(coverage=(g.cv/g.nt).mean(), set_size=(g.sz/g.nt).mean(), firing=g.fi.sum()/g.nt.sum(), fired_acc=g.fc.sum()/g.fi.sum() if g.fi.sum() else np.nan)
COLS = ["coverage", "set_size", "firing", "fired_acc"]
rows, mism, chg = [], [], {c: [] for c in COLS}
t2 = (TAB/"table2_main.md").read_text().splitlines()
for h in (False, True):
    for d in DATASETS:
        for m in MODELS:
            c = C[(C.harmonized == h) & (C.dataset == d) & (C.model == m)].iloc[0]; e = E[(E.harmonized == h) & (E.dataset == d) & (E.model == m)].iloc[0]
            st = stored(m, h, d); star = h and d == "PhysionetMI" and m == "DBConformer"
            for k in COLS:                                   # p15 'stored' side must equal the cached-prob stored side (it omits the one negative-T fold)
                a, b = st[k], e[k + "_stored"]
                if not (a == a and b == b and abs(a-b) < 5e-4) and not (a != a and b != b): mism.append((h, d, m, k, round(a, 4), round(b, 4)))
            if not h:                                        # native rows: compare with Table 2
                ln = [l for l in t2 if l.startswith(f"| {d} | {MLABEL[m]} |")][0].split("|")
                cov2, sz2, fire2 = float(ln[4]), float(ln[6]), float(ln[9].strip().rstrip("%"))/100
                if abs(cov2-st["coverage"]) > 5e-4 or abs(sz2-st["set_size"]) > 5e-3 or abs(fire2-st["firing"]) > 5e-4: mism.append(("Table2", d, m, cov2, sz2, fire2))
            rf = {k: e[k + "_refit"] for k in COLS}
            for k in COLS:
                if st[k] == st[k] and rf[k] == rf[k]: chg[k].append((abs(rf[k]-st[k]), rf[k]-st[k], "harm" if h else "native", d, m))
            rows.append((h, d, m, c, st, rf, star))
pc = lambda x: "n/a" if x != x else (f"{x*100:.2f}%" if x < .01 else f"{x*100:.1f}%")
f3 = lambda x: "n/a" if x != x else f"{x:.3f}"
L = ["| Setting | Dataset | Model | Median T_refit / T_stored | Folds at a bound | Coverage (stored / refit) | Set size (stored / refit) | Firing (stored / refit) | Fired accuracy (stored / refit) |", "|" + "---|"*9]
for h, d, m, c, st, rf, star in rows:
    L.append(f"| {'harmonized' if h else 'native'} | {d} | {MLABEL[m]}{'*' if star else ''} | {c.ratio_median:.2f} | {int(c.at_bound)} of {int(c.folds)} | {f3(st['coverage'])} / {f3(rf['coverage'])} | {st['set_size']:.2f} / {rf['set_size']:.2f} | {pc(st['firing'])} / {pc(rf['firing'])} | {f3(st['fired_acc'])} / {f3(rf['fired_acc'])} |")
note = ("\n\nTable S6b. Temperature sensitivity: conformal outputs with the stored temperature against a refit temperature, alpha = 0.10, per-subject thresholds, native and harmonized classes. "
 "Coverage and set size are means over subjects; firing and fired accuracy are pooled over trials. The stored side is computed from the cached probabilities as in Table 2 (native rows equal Table 2). "
 "Stored T: 50 L-BFGS iterations from T = 1.5 (learning rate 0.01, no line search) for EEGNet and DBConformer, which stops short of the NLL minimum; LaBraM: log T with a strong-Wolfe line search, 200 iterations. "
 "Refit T: NLL minimum over log T in [-7, 7] on the same calibration trials and cached models. Folds at the upper bound (T about 1100) have calibration NLL that keeps falling as the probabilities approach uniform. "
 "Folds at a bound counts folds whose refit is at either end of [-7, 7] (all at the upper end). "
 "* Harmonized DBConformer PhysionetMI: subject 33 fold 1 had a negative fitted temperature and was refitted with a positive one (T = " + f"{onefold_T():.3f}" + "); all other folds keep their stored temperature. On the refit side that fold is recovered from its positive T (z = T log p) and refitted like the others.\n")
(TAB/"tableS6b_temperature_sensitivity.md").write_text("\n".join(L) + note)
print("\n".join(L)); print("MISMATCHES stored side vs p15/Table2:", mism)
print("\nLargest change per column:")
for k in COLS:
    top = sorted(chg[k], reverse=True)[0]; print(k, f"{top[1]:+.4f}", top[2:])
print("\nCells moving > 0.01 in any column (firing as a fraction):")
for h, d, m, c, st, rf, star in rows:
    mv = {k: rf[k]-st[k] for k in COLS if st[k] == st[k] and rf[k] == rf[k]}; big = {k: round(v, 3) for k, v in mv.items() if abs(v) > .01}
    if big: print(" ", "harm" if h else "native", d, m, big)
