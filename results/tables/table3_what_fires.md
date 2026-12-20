Table 3. What fires: rest and movement commands on PhysionetMI and Weibo2014 (alpha = 0.10, all folds)

| Dataset | Model | Fired | Rest share of fired | Movement firing | Movement fired correct | Rest fired correct (accuracy) |
|---|---|---|---|---|---|---|
| PhysionetMI | EEGNet | 1860 | 96.3% | 0.36% | 40 of 69 (58.0%) | 1605 of 1791 (0.896) |
| PhysionetMI | DBConformer | 3013 | 98.0% | 0.31% | 40 of 59 (67.8%) | 2682 of 2954 (0.908) |
| PhysionetMI | LaBraM probe | 57 | 100.0% | 0.00% | 0 of 0 (n/a) | 39 of 57 (0.684) |
| Weibo2014 | EEGNet | 1132 | 45.2% | 11.19% | 509 of 620 (82.1%) | 506 of 512 (0.988) |
| Weibo2014 | DBConformer | 1438 | 49.3% | 13.16% | 607 of 729 (83.3%) | 704 of 709 (0.993) |
| Weibo2014 | LaBraM probe | 0 | n/a | 0.00% | 0 of 0 (n/a) | 0 of 0 (n/a) |

Native classes, alpha = 0.10, all folds pooled over trials. Rest is class index 3 on PhysionetMI and 4 on Weibo2014 (as in scripts/deferred/deferred_checks.py). Movement firing is the fraction of all trials where a non-rest singleton fires. n/a means no command fired.
