| Setting | Dataset | Model | Median T_refit / T_stored | Folds at a bound | Coverage (stored / refit) | Set size (stored / refit) | Firing (stored / refit) | Fired accuracy (stored / refit) |
|---|---|---|---|---|---|---|---|---|
| native | BNCI2014_001 | EEGNet | 1.25 | 0 of 9 | 0.905 / 0.906 | 1.92 / 1.93 | 42.6% / 41.2% | 0.872 / 0.878 |
| native | BNCI2014_001 | DBConformer | 0.89 | 0 of 9 | 0.922 / 0.922 | 1.81 / 1.81 | 50.6% / 51.2% | 0.900 / 0.899 |
| native | BNCI2014_001 | LaBraM probe | 1.01 | 0 of 9 | 0.907 / 0.907 | 3.49 / 3.49 | 0.00% / 0.00% | n/a / n/a |
| native | Zhou2016 | EEGNet | 1.00 | 0 of 4 | 0.837 / 0.839 | 1.13 / 1.14 | 75.3% / 75.0% | 0.878 / 0.879 |
| native | Zhou2016 | DBConformer | 0.96 | 0 of 4 | 0.828 / 0.827 | 0.98 / 0.98 | 90.1% / 90.1% | 0.877 / 0.876 |
| native | Zhou2016 | LaBraM probe | 1.00 | 0 of 4 | 0.890 / 0.890 | 2.54 / 2.54 | 4.6% / 4.6% | 0.473 / 0.473 |
| native | Weibo2014 | EEGNet | 1.88 | 0 of 50 | 0.910 / 0.907 | 3.47 / 3.43 | 20.4% / 18.3% | 0.897 / 0.896 |
| native | Weibo2014 | DBConformer | 0.95 | 0 of 50 | 0.899 / 0.899 | 2.51 / 2.51 | 26.0% / 26.0% | 0.912 / 0.911 |
| native | Weibo2014 | LaBraM probe | 1.00 | 3 of 50 | 0.904 / 0.903 | 5.99 / 5.98 | 0.00% / 0.00% | n/a / n/a |
| native | PhysionetMI | EEGNet | 1.69 | 0 of 545 | 0.930 / 0.931 | 3.80 / 3.82 | 9.8% / 7.8% | 0.884 / 0.902 |
| native | PhysionetMI | DBConformer | 1.47 | 1 of 545 | 0.932 / 0.933 | 3.44 / 3.46 | 15.8% / 13.5% | 0.903 / 0.917 |
| native | PhysionetMI | LaBraM probe | 1.00 | 0 of 545 | 0.936 / 0.936 | 4.44 / 4.44 | 0.30% / 0.30% | 0.684 / 0.684 |
| harmonized | BNCI2014_001 | EEGNet | 1.50 | 0 of 9 | 0.938 / 0.939 | 1.65 / 1.66 | 49.2% / 48.0% | 0.915 / 0.920 |
| harmonized | BNCI2014_001 | DBConformer | 0.91 | 0 of 9 | 0.915 / 0.916 | 1.36 / 1.36 | 69.8% / 69.4% | 0.897 / 0.899 |
| harmonized | BNCI2014_001 | LaBraM probe | 1.01 | 1 of 9 | 0.900 / 0.900 | 2.62 / 2.62 | 0.67% / 0.67% | 0.462 / 0.462 |
| harmonized | Zhou2016 | EEGNet | 1.00 | 0 of 4 | 0.837 / 0.839 | 1.13 / 1.14 | 75.3% / 75.0% | 0.878 / 0.879 |
| harmonized | Zhou2016 | DBConformer | 0.96 | 0 of 4 | 0.828 / 0.827 | 0.98 / 0.98 | 90.1% / 90.1% | 0.877 / 0.876 |
| harmonized | Zhou2016 | LaBraM probe | 1.00 | 0 of 4 | 0.890 / 0.890 | 2.54 / 2.54 | 4.6% / 4.6% | 0.473 / 0.473 |
| harmonized | Weibo2014 | EEGNet | 1.78 | 1 of 50 | 0.906 / 0.912 | 1.90 / 1.92 | 37.0% / 35.4% | 0.830 / 0.838 |
| harmonized | Weibo2014 | DBConformer | 1.32 | 0 of 50 | 0.905 / 0.905 | 1.43 / 1.43 | 61.4% / 60.8% | 0.895 / 0.899 |
| harmonized | Weibo2014 | LaBraM probe | 1.00 | 20 of 50 | 0.905 / 0.905 | 2.71 / 2.71 | 0.68% / 0.63% | 0.125 / 0.133 |
| harmonized | PhysionetMI | EEGNet | 2.87 | 129 of 545 | 0.930 / 0.929 | 2.67 / 2.67 | 2.4% / 2.2% | 0.611 / 0.631 |
| harmonized | PhysionetMI | DBConformer* | 2.36 | 36 of 545 | 0.933 / 0.931 | 2.40 / 2.40 | 14.4% / 12.7% | 0.787 / 0.793 |
| harmonized | PhysionetMI | LaBraM probe | 1.00 | 250 of 545 | 0.921 / 0.921 | 2.75 / 2.75 | 1.4% / 1.4% | 0.290 / 0.290 |

Table S6b. Temperature sensitivity: conformal outputs with the stored temperature against a refit temperature, alpha = 0.10, per-subject thresholds, native and harmonized classes. Coverage and set size are means over subjects; firing and fired accuracy are pooled over trials. The stored side is computed from the cached probabilities as in Table 2 (native rows equal Table 2). Stored T: 50 L-BFGS iterations from T = 1.5 (learning rate 0.01, no line search) for EEGNet and DBConformer, which stops short of the NLL minimum; LaBraM: log T with a strong-Wolfe line search, 200 iterations. Refit T: NLL minimum over log T in [-7, 7] on the same calibration trials and cached models. Folds at the upper bound (T about 1100) have calibration NLL that keeps falling as the probabilities approach uniform. Folds at a bound counts folds whose refit is at either end of [-7, 7] (all at the upper end). * Harmonized DBConformer PhysionetMI: subject 33 fold 1 had a negative fitted temperature and was refitted with a positive one (T = 0.417); all other folds keep their stored temperature. On the refit side that fold is recovered from its positive T (z = T log p) and refitted like the others.
