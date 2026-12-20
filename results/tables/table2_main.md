| Dataset | Model | Accuracy | Coverage (mean) | Expected coverage | Set size | Misses (< 0.90) | Expected misses | Firing | Fired accuracy |
|---|---|---|---|---|---|---|---|---|---|
| BNCI2014_001 | EEGNet | 0.667 | 0.905 | 0.915 | 1.92 | 4 of 9 | 2.9 | 42.6% | 0.872 |
| BNCI2014_001 | DBConformer | 0.716 | 0.922 | 0.915 | 1.81 | 2 of 9 | 2.9 | 50.6% | 0.900 |
| BNCI2014_001 | LaBraM probe | 0.283 | 0.907 | 0.915 | 3.49 | 4 of 9 | 2.9 | 0.00% | no commands fired |
| Zhou2016 | EEGNet | 0.793 | 0.837 | 0.913 | 1.13 | 2 of 4 | 1.3 | 75.3% | 0.878 |
| Zhou2016 | DBConformer | 0.855 | 0.828 | 0.913 | 0.98 | 4 of 4 | 1.3 | 90.1% | 0.877 |
| Zhou2016 | LaBraM probe | 0.437 | 0.890 | 0.914 | 2.54 | 2 of 4 | 1.3 | 4.6% | 0.473 |
| Weibo2014 | EEGNet | 0.510 | 0.910 | 0.901 | 3.47 | 2 of 10 | 4.4 | 20.4% | 0.897 |
| Weibo2014 | DBConformer | 0.570 | 0.899 | 0.901 | 2.51 | 8 of 10 | 4.4 | 26.0% | 0.912 |
| Weibo2014 | LaBraM probe | 0.189 | 0.904 | 0.901 | 5.99 | 3 of 10 | 4.4 | 0.00% | no commands fired |
| PhysionetMI | EEGNet | 0.455 | 0.930 | 0.931 | 3.80 | 15 of 109 | 14.8 | 9.8% | 0.884 |
| PhysionetMI | DBConformer | 0.515 | 0.932 | 0.931 | 3.44 | 9 of 109 | 14.8 | 15.8% | 0.903 |
| PhysionetMI | LaBraM probe | 0.483 | 0.936 | 0.931 | 4.44 | 8 of 109 | 14.8 | 0.30% | 0.684 |
| Total | all 12 cells | | | | | 63 of 396 | 70.2 | | |

Native classes, alpha = 0.10. Accuracy from results/native_vs_harmonized_summary.csv. Coverage and set size are means over subjects (folds pooled); expected coverage and misses are from the Beta-Binomial simulation in P2 (20,000 draws, seed 0). Firing and fired accuracy are pooled over trials. ECE is in Table S6.
