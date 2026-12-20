# Temperature check, 2026-12-18 (cache only, no retraining)

## Verdict

**The stored temperatures are not at the NLL minimum for EEGNet and DBConformer, in any dataset or setting (native and harmonized). Cause: the optimiser did not converge, not a different set of trials.** The stored T is exactly what `common.fit_temperature` returns on the saved validation trials (rerun on 240 random folds, maximum relative difference 4.6e-05), and that function is an LBFGS with lr 0.01 and 50 iterations from 1.5 with no line search, which cannot leave the neighbourhood of its start. Stored T for EEGNet and DBConformer lies in 0.50 to 1.87 (median 1.73, SD 0.14) whatever the data, while the NLL minimum is often 2 to 5 and sometimes at a bound. The LaBraM probe uses a different, converging fit (log T, strong Wolfe, 200 iterations), and its native stored T is at the minimum (median ratio 1.00 to 1.01 in all four datasets), except 3 Weibo2014 folds at the upper bound; harmonized LaBraM matches in the median but not in many individual folds (see below).

Effect on the headline numbers is small for coverage and set size, and visible for firing and fired accuracy on the two within-session datasets (summary after the tables). No table or result was changed.

## 1. How T is fitted (quotes)

`scripts/common.py:96-110` (used for EEGNet and DBConformer via `phase4_conformal.py:101`, and `phase3_transformer_baseline.py:155`, `phase2_baseline_suite.py:101` and `:171`):

```
def fit_temperature(logits, labels, max_iter=50):
    T = torch.nn.Parameter(torch.ones(1) * 1.5)
    optimizer = torch.optim.LBFGS([T], lr=0.01, max_iter=max_iter)
    ...
        loss = F.cross_entropy(logits / T.clamp(min=1e-3), labels)
    optimizer.step(closure)
    return T.item()
```

- Parameter: T itself (not log T), initial value 1.5, optimiser LBFGS, learning rate 0.01, at most 50 iterations, no line search (default), default tolerances as the stopping rule, so it stops after 50 iterations or when the tolerance test passes.
- Trials: `phase4_conformal.py:101-105` fits T on `val_logits` and then saves `val_probs = softmax(val_logits / T)` with the same `y_val`. So the fit trials are exactly the trials in `val_probs`. The "different trials" explanation is ruled out.
- `T.clamp(min=1e-3)` is inside the loss only, so the returned T can be zero or negative. One fold is: DBConformer harmonized PhysionetMI subject 33 fold 1, T = -4.09 (skipped in the refit; its stored probabilities were produced with a negative T, i.e. flipped logits).
- Harmonized runs use the same scripts with the harmonize switch, hence the same fit.
- LaBraM probe: `scripts/phase6_foundation_model.py:197-209` (call at `:291`) fits log T, LBFGS lr 0.1, 200 iterations, strong Wolfe line search, and says in its docstring that it replaces `common.fit_temperature` because that one can return a negative T.

## 2. Method of the check

`scripts/analysis/p15_temperature_check.py`. For every subject-fold with T_stored > 0 (3,647 folds; 1 skipped): z = T_stored * log(val_probs) (equal to the logits up to a per-row constant, which softmax ignores; no probability was below 1e-38), then T_refit minimises the mean NLL of `y_val` over log T in [-7, 7] (T 0.0009 to 1097; 561-point grid plus bounded refinement). "At bound" means log T within 0.001 of -7 or 7. All 441 bound folds are at the upper bound (T about 1100, which flattens an uninformative validation set); none at the lower bound. Raw rows: `results/derived/temperature_check.csv`; per cell: `temperature_check_cells.csv`; effect: `temperature_check_effect.csv`.

## 3. Per cell

| Setting | Dataset | Model | Folds | Median T_refit/T_stored | Range | Within 5% | Median NLL gap | At bound | Median T stored | Median T refit |
|---|---|---|---|---|---|---|---|---|---|---|
| native | BNCI2014_001 | DBConformer | 9 | 0.895 | 0.783 to 1.0 | 44.4% | 0.003 | 0 | 1.37 | 1.23 |
| native | BNCI2014_001 | EEGNet_EA | 9 | 1.247 | 1.095 to 2.0 | 0.0% | 0.011 | 0 | 1.65 | 2.06 |
| native | BNCI2014_001 | LaBraM_probe | 9 | 1.006 | 1.005 to 1.0 | 100.0% | 0.000 | 0 | 2.49 | 2.51 |
| native | PhysionetMI | DBConformer | 545 | 1.470 | 0.765 to 601.5 | 8.6% | 0.044 | 1 | 1.70 | 2.51 |
| native | PhysionetMI | EEGNet_EA | 545 | 1.692 | 0.865 to 15.3 | 3.7% | 0.073 | 0 | 1.73 | 2.95 |
| native | PhysionetMI | LaBraM_probe | 545 | 1.001 | 0.997 to 1.0 | 100.0% | 0.000 | 0 | 1.01 | 1.01 |
| native | Weibo2014 | DBConformer | 50 | 0.948 | 0.783 to 1.3 | 20.0% | 0.003 | 0 | 1.44 | 1.37 |
| native | Weibo2014 | EEGNet_EA | 50 | 1.878 | 0.976 to 2.7 | 2.0% | 0.171 | 0 | 1.77 | 3.32 |
| native | Weibo2014 | LaBraM_probe | 50 | 1.003 | 0.117 to 1.1 | 92.0% | 0.000 | 3 | 1.75 | 1.76 |
| native | Zhou2016 | DBConformer | 4 | 0.958 | 0.872 to 1.1 | 25.0% | 0.002 | 0 | 1.45 | 1.39 |
| native | Zhou2016 | EEGNet_EA | 4 | 1.004 | 0.750 to 1.3 | 50.0% | 0.005 | 0 | 1.50 | 1.51 |
| native | Zhou2016 | LaBraM_probe | 4 | 1.002 | 1.001 to 1.0 | 100.0% | 0.000 | 0 | 1.73 | 1.73 |
| harmonized | BNCI2014_001 | DBConformer | 9 | 0.912 | 0.755 to 1.3 | 11.1% | 0.003 | 0 | 1.39 | 1.27 |
| harmonized | BNCI2014_001 | EEGNet_EA | 9 | 1.500 | 0.920 to 4.2 | 0.0% | 0.030 | 0 | 1.74 | 2.61 |
| harmonized | BNCI2014_001 | LaBraM_probe | 9 | 1.013 | 0.375 to 1.0 | 88.9% | 0.000 | 1 | 3.90 | 3.95 |
| harmonized | PhysionetMI | DBConformer | 544 | 2.363 | 0.001 to 607.0 | 2.9% | 0.151 | 36 | 1.78 | 4.21 |
| harmonized | PhysionetMI | EEGNet_EA | 545 | 2.870 | 0.145 to 621.0 | 3.3% | 0.043 | 129 | 1.74 | 5.01 |
| harmonized | PhysionetMI | LaBraM_probe | 545 | 0.996 | 0.010 to 6.3 | 51.7% | 0.000 | 250 | 4.89 | 4.99 |
| harmonized | Weibo2014 | DBConformer | 50 | 1.317 | 0.001 to 2.3 | 8.0% | 0.020 | 0 | 1.68 | 2.21 |
| harmonized | Weibo2014 | EEGNet_EA | 50 | 1.785 | 0.002 to 595.8 | 4.0% | 0.085 | 1 | 1.77 | 3.17 |
| harmonized | Weibo2014 | LaBraM_probe | 50 | 1.003 | 0.024 to 3.0 | 54.0% | 0.000 | 20 | 6.41 | 6.59 |
| harmonized | Zhou2016 | DBConformer | 4 | 0.958 | 0.872 to 1.1 | 25.0% | 0.002 | 0 | 1.45 | 1.39 |
| harmonized | Zhou2016 | EEGNet_EA | 4 | 1.004 | 0.750 to 1.3 | 50.0% | 0.005 | 0 | 1.50 | 1.51 |
| harmonized | Zhou2016 | LaBraM_probe | 4 | 1.002 | 1.001 to 1.0 | 100.0% | 0.000 | 0 | 1.73 | 1.73 |

Sanity check (step 4): LaBraM native, first 5 folds (a fit that should converge): refit/stored = 1.005, 1.007, 1.005, 1.012, 1.012, so the recovery z = T log p is sound (the upper-bound and near-zero refits are not a recovery artefact). The 240-fold rerun of `common.fit_temperature` on the recovered logits reproducing the stored T to 4.6e-05 is a second confirmation.

Notes on the table:
- Native EEGNet ratio median 1.25 (BNCI2014_001) to 1.88 (Weibo2014) and 1.69 (PhysionetMI); DBConformer is closer to 1 in the small datasets (0.90 to 0.96, its stored T of about 1.4 is nearer its minimum by chance) and far off in PhysionetMI (median 1.47, up to 601 in one fold).
- Harmonized PhysionetMI is the worst: EEGNet median 2.87 with 129 folds at the upper bound, DBConformer median 2.36 with 36 at the bound; matches the P12(b) finding (refit median 4.2, stored about 1.7 to 1.9).
- LaBraM harmonized: median ratio is 1.0, but 271 folds are at the upper bound and 109 folds refit to under 5% of the stored T (interpretation, not tested: the NLL minimum is near T = 0.001 when the validation split is almost perfectly classified, or at 1100 when it is uninformative). These are folds where the probe's own fit also has a very flat or very sharp objective. Not investigated further.
- NLL gaps are small in median (0.000 to 0.17) because the NLL is flat near the minimum; that is why a non-converged fit goes unnoticed.

## 4. Effect of using the refit T (per-subject thresholds, alpha 0.10, same cached models)

Test probabilities rebuilt as softmax(T_stored * log test_probs / T_refit); stored columns are recomputed with the same code and equal the published values.

| Setting | Dataset | Model | Coverage stored / refit | Set size stored / refit | Firing stored / refit | Fired acc. stored / refit |
|---|---|---|---|---|---|---|
| native | BNCI2014_001 | DBConformer | 0.922 / 0.922 | 1.81 / 1.81 | 0.506 / 0.512 | 0.900 / 0.899 |
| native | BNCI2014_001 | EEGNet_EA | 0.905 / 0.906 | 1.92 / 1.93 | 0.426 / 0.412 | 0.872 / 0.878 |
| native | BNCI2014_001 | LaBraM_probe | 0.907 / 0.907 | 3.49 / 3.49 | 0.000 / 0.000 | n/a / n/a |
| native | PhysionetMI | DBConformer | 0.932 / 0.933 | 3.44 / 3.46 | 0.158 / 0.135 | 0.903 / 0.917 |
| native | PhysionetMI | EEGNet_EA | 0.930 / 0.931 | 3.80 / 3.82 | 0.098 / 0.078 | 0.884 / 0.902 |
| native | PhysionetMI | LaBraM_probe | 0.936 / 0.936 | 4.44 / 4.44 | 0.003 / 0.003 | 0.684 / 0.684 |
| native | Weibo2014 | DBConformer | 0.899 / 0.899 | 2.51 / 2.51 | 0.260 / 0.260 | 0.912 / 0.911 |
| native | Weibo2014 | EEGNet_EA | 0.910 / 0.907 | 3.47 / 3.43 | 0.204 / 0.183 | 0.897 / 0.896 |
| native | Weibo2014 | LaBraM_probe | 0.904 / 0.903 | 5.99 / 5.98 | 0.000 / 0.000 | n/a / n/a |
| native | Zhou2016 | DBConformer | 0.828 / 0.827 | 0.98 / 0.98 | 0.901 / 0.901 | 0.877 / 0.876 |
| native | Zhou2016 | EEGNet_EA | 0.837 / 0.839 | 1.13 / 1.14 | 0.753 / 0.750 | 0.878 / 0.879 |
| native | Zhou2016 | LaBraM_probe | 0.890 / 0.890 | 2.54 / 2.54 | 0.046 / 0.046 | 0.473 / 0.473 |
| harmonized | BNCI2014_001 | DBConformer | 0.915 / 0.916 | 1.36 / 1.36 | 0.698 / 0.694 | 0.897 / 0.899 |
| harmonized | BNCI2014_001 | EEGNet_EA | 0.938 / 0.939 | 1.65 / 1.66 | 0.492 / 0.480 | 0.915 / 0.920 |
| harmonized | BNCI2014_001 | LaBraM_probe | 0.900 / 0.900 | 2.62 / 2.62 | 0.007 / 0.007 | 0.462 / 0.462 |
| harmonized | PhysionetMI | DBConformer | 0.934 / 0.932 | 2.40 / 2.40 | 0.143 / 0.125 | 0.790 / 0.796 |
| harmonized | PhysionetMI | EEGNet_EA | 0.930 / 0.929 | 2.67 / 2.67 | 0.024 / 0.022 | 0.611 / 0.631 |
| harmonized | PhysionetMI | LaBraM_probe | 0.921 / 0.921 | 2.75 / 2.75 | 0.014 / 0.014 | 0.290 / 0.290 |
| harmonized | Weibo2014 | DBConformer | 0.905 / 0.905 | 1.43 / 1.43 | 0.614 / 0.608 | 0.895 / 0.899 |
| harmonized | Weibo2014 | EEGNet_EA | 0.906 / 0.912 | 1.90 / 1.92 | 0.370 / 0.354 | 0.830 / 0.838 |
| harmonized | Weibo2014 | LaBraM_probe | 0.905 / 0.905 | 2.71 / 2.71 | 0.007 / 0.006 | 0.125 / 0.133 |
| harmonized | Zhou2016 | DBConformer | 0.828 / 0.827 | 0.98 / 0.98 | 0.901 / 0.901 | 0.877 / 0.876 |
| harmonized | Zhou2016 | EEGNet_EA | 0.837 / 0.839 | 1.13 / 1.14 | 0.753 / 0.750 | 0.878 / 0.879 |
| harmonized | Zhou2016 | LaBraM_probe | 0.890 / 0.890 | 2.54 / 2.54 | 0.046 / 0.046 | 0.473 / 0.473 |

Largest effects:
- Coverage changes by at most 0.003 (native) and 0.006 (harmonized), set size by at most 0.03.
- Firing drops and fired accuracy rises on PhysionetMI: native EEGNet firing 0.098 to 0.078 and fired accuracy 0.884 to 0.902; native DBConformer 0.158 to 0.135 and 0.903 to 0.917; harmonized EEGNet fired accuracy 0.611 to 0.631. Weibo2014 EEGNet native firing 0.204 to 0.183.
- Zhou2016, BNCI2014_001 DBConformer and the LaBraM native rows are essentially unchanged.
- The refit uses the same calibration trials and the same conformal rule, so coverage guarantees are untouched; what moves is which sets are singletons.
- Not computed here but affected by the same T: the temperature-scaling ECE in Table S6 and the phase 3 reliability curves (the T there comes from the same function), and every Table 2 and Table 3 firing figure for EEGNet and DBConformer.

## 5. Decision needed (not acted on)

Whether to (a) keep the stored T and describe it as "temperature fitted by 50 LBFGS iterations at learning rate 0.01 from 1.5 (not converged)", or (b) refit T from the cached probabilities with a converging fit and regenerate the dependent tables and figures. This is a methods choice for the paper, so it is not made here. The one negative-T fold (DBConformer harmonized PhysionetMI subject 33 fold 1) needs handling in either case.

## Update, later on 2026-12-18

The paper uses the one-fold refit, so `p15_temperature_check.py` now includes harmonized DBConformer PhysionetMI subject 33 fold 1 with its positive refitted T (0.417) as the stored T, so that cell has 545 folds and nothing is skipped. Only that cell changes slightly (see Table S6b); the numbers above for it were computed before this change and left as written.
