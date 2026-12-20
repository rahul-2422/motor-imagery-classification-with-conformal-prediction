# Post-fix checks (conformal threshold fix, recomputed from cache)

Numbers only. alpha = 0.10, target coverage 0.90.

## 1. Subject-level coverage below 0.90 (C1)

| setting    | dataset      | model        |   n_subjects |   n_below_0.90 |   min_cov |
|:-----------|:-------------|:-------------|-------------:|---------------:|----------:|
| native     | BNCI2014_001 | DBConformer  |            9 |              2 |     0.858 |
| native     | BNCI2014_001 | EEGNet_EA    |            9 |              4 |     0.844 |
| native     | BNCI2014_001 | LaBraM_probe |            9 |              4 |     0.806 |
| native     | PhysionetMI  | DBConformer  |          109 |              9 |     0.862 |
| native     | PhysionetMI  | EEGNet_EA    |          109 |             15 |     0.862 |
| native     | PhysionetMI  | LaBraM_probe |          109 |              8 |     0.868 |
| native     | Weibo2014    | DBConformer  |           10 |              8 |     0.886 |
| native     | Weibo2014    | EEGNet_EA    |           10 |              2 |     0.88  |
| native     | Weibo2014    | LaBraM_probe |           10 |              3 |     0.871 |
| native     | Zhou2016     | DBConformer  |            4 |              4 |     0.714 |
| native     | Zhou2016     | EEGNet_EA    |            4 |              2 |     0.615 |
| native     | Zhou2016     | LaBraM_probe |            4 |              2 |     0.831 |
| harmonized | BNCI2014_001 | DBConformer  |            9 |              4 |     0.796 |
| harmonized | BNCI2014_001 | EEGNet_EA    |            9 |              1 |     0.889 |
| harmonized | BNCI2014_001 | LaBraM_probe |            9 |              3 |     0.792 |
| harmonized | PhysionetMI  | DBConformer  |          109 |             26 |     0.824 |
| harmonized | PhysionetMI  | EEGNet_EA    |          109 |             26 |     0.821 |
| harmonized | PhysionetMI  | LaBraM_probe |          109 |             32 |     0.788 |
| harmonized | Weibo2014    | DBConformer  |           10 |              2 |     0.875 |
| harmonized | Weibo2014    | EEGNet_EA    |           10 |              4 |     0.846 |
| harmonized | Weibo2014    | LaBraM_probe |           10 |              5 |     0.883 |
| harmonized | Zhou2016     | DBConformer  |            4 |              4 |     0.714 |
| harmonized | Zhou2016     | EEGNet_EA    |            4 |              2 |     0.615 |
| harmonized | Zhou2016     | LaBraM_probe |            4 |              2 |     0.831 |

Subjects below 0.90:

- native BNCI2014_001 DBConformer subject 5: 0.878
- native BNCI2014_001 DBConformer subject 8: 0.858
- native BNCI2014_001 EEGNet_EA subject 2: 0.868
- native BNCI2014_001 EEGNet_EA subject 5: 0.844
- native BNCI2014_001 EEGNet_EA subject 7: 0.889
- native BNCI2014_001 EEGNet_EA subject 9: 0.872
- native BNCI2014_001 LaBraM_probe subject 2: 0.806
- native BNCI2014_001 LaBraM_probe subject 4: 0.882
- native BNCI2014_001 LaBraM_probe subject 5: 0.885
- native BNCI2014_001 LaBraM_probe subject 7: 0.885
- native PhysionetMI DBConformer subject 25: 0.897
- native PhysionetMI DBConformer subject 39: 0.874
- native PhysionetMI DBConformer subject 42: 0.874
- native PhysionetMI DBConformer subject 47: 0.891
- native PhysionetMI DBConformer subject 51: 0.891
- native PhysionetMI DBConformer subject 69: 0.897
- native PhysionetMI DBConformer subject 80: 0.897
- native PhysionetMI DBConformer subject 83: 0.862
- native PhysionetMI DBConformer subject 100: 0.862
- native PhysionetMI EEGNet_EA subject 7: 0.868
- native PhysionetMI EEGNet_EA subject 19: 0.891
- native PhysionetMI EEGNet_EA subject 26: 0.874
- native PhysionetMI EEGNet_EA subject 34: 0.885
- native PhysionetMI EEGNet_EA subject 38: 0.897
- native PhysionetMI EEGNet_EA subject 45: 0.885
- native PhysionetMI EEGNet_EA subject 47: 0.862
- native PhysionetMI EEGNet_EA subject 48: 0.879
- native PhysionetMI EEGNet_EA subject 57: 0.885
- native PhysionetMI EEGNet_EA subject 71: 0.897
- native PhysionetMI EEGNet_EA subject 94: 0.885
- native PhysionetMI EEGNet_EA subject 96: 0.862
- native PhysionetMI EEGNet_EA subject 98: 0.897
- native PhysionetMI EEGNet_EA subject 100: 0.891
- native PhysionetMI EEGNet_EA subject 101: 0.891
- native PhysionetMI LaBraM_probe subject 2: 0.885
- native PhysionetMI LaBraM_probe subject 71: 0.897
- native PhysionetMI LaBraM_probe subject 73: 0.897
- native PhysionetMI LaBraM_probe subject 84: 0.868
- native PhysionetMI LaBraM_probe subject 90: 0.885
- native PhysionetMI LaBraM_probe subject 91: 0.885
- native PhysionetMI LaBraM_probe subject 92: 0.878
- native PhysionetMI LaBraM_probe subject 97: 0.897
- native Weibo2014 DBConformer subject 3: 0.893
- native Weibo2014 DBConformer subject 4: 0.893
- native Weibo2014 DBConformer subject 5: 0.886
- native Weibo2014 DBConformer subject 6: 0.896
- native Weibo2014 DBConformer subject 7: 0.896
- native Weibo2014 DBConformer subject 8: 0.891
- native Weibo2014 DBConformer subject 9: 0.891
- native Weibo2014 DBConformer subject 10: 0.898
- native Weibo2014 EEGNet_EA subject 6: 0.880
- native Weibo2014 EEGNet_EA subject 9: 0.896
- native Weibo2014 LaBraM_probe subject 3: 0.882
- native Weibo2014 LaBraM_probe subject 8: 0.871
- native Weibo2014 LaBraM_probe subject 9: 0.891
- native Zhou2016 DBConformer subject 1: 0.833
- native Zhou2016 DBConformer subject 2: 0.877
- native Zhou2016 DBConformer subject 3: 0.714
- native Zhou2016 DBConformer subject 4: 0.887
- native Zhou2016 EEGNet_EA subject 1: 0.880
- native Zhou2016 EEGNet_EA subject 3: 0.615
- native Zhou2016 LaBraM_probe subject 3: 0.831
- native Zhou2016 LaBraM_probe subject 4: 0.893
- harmonized BNCI2014_001 DBConformer subject 2: 0.796
- harmonized BNCI2014_001 DBConformer subject 5: 0.875
- harmonized BNCI2014_001 DBConformer subject 6: 0.898
- harmonized BNCI2014_001 DBConformer subject 7: 0.880
- harmonized BNCI2014_001 EEGNet_EA subject 2: 0.889
- harmonized BNCI2014_001 LaBraM_probe subject 1: 0.889
- harmonized BNCI2014_001 LaBraM_probe subject 2: 0.792
- harmonized BNCI2014_001 LaBraM_probe subject 9: 0.898
- harmonized PhysionetMI DBConformer subject 1: 0.899
- harmonized PhysionetMI DBConformer subject 3: 0.855
- harmonized PhysionetMI DBConformer subject 6: 0.824
- harmonized PhysionetMI DBConformer subject 8: 0.896
- harmonized PhysionetMI DBConformer subject 12: 0.868
- harmonized PhysionetMI DBConformer subject 14: 0.848
- harmonized PhysionetMI DBConformer subject 17: 0.894
- harmonized PhysionetMI DBConformer subject 21: 0.879
- harmonized PhysionetMI DBConformer subject 22: 0.884
- harmonized PhysionetMI DBConformer subject 24: 0.897
- harmonized PhysionetMI DBConformer subject 25: 0.879
- harmonized PhysionetMI DBConformer subject 29: 0.882
- harmonized PhysionetMI DBConformer subject 32: 0.868
- harmonized PhysionetMI DBConformer subject 34: 0.897
- harmonized PhysionetMI DBConformer subject 45: 0.879
- harmonized PhysionetMI DBConformer subject 52: 0.853
- harmonized PhysionetMI DBConformer subject 53: 0.881
- harmonized PhysionetMI DBConformer subject 60: 0.855
- harmonized PhysionetMI DBConformer subject 74: 0.896
- harmonized PhysionetMI DBConformer subject 79: 0.884
- harmonized PhysionetMI DBConformer subject 80: 0.879
- harmonized PhysionetMI DBConformer subject 91: 0.853
- harmonized PhysionetMI DBConformer subject 93: 0.866
- harmonized PhysionetMI DBConformer subject 95: 0.853
- harmonized PhysionetMI DBConformer subject 101: 0.894
- harmonized PhysionetMI DBConformer subject 104: 0.864
- harmonized PhysionetMI EEGNet_EA subject 1: 0.884
- harmonized PhysionetMI EEGNet_EA subject 2: 0.894
- harmonized PhysionetMI EEGNet_EA subject 3: 0.855
- harmonized PhysionetMI EEGNet_EA subject 6: 0.897
- harmonized PhysionetMI EEGNet_EA subject 13: 0.897
- harmonized PhysionetMI EEGNet_EA subject 14: 0.879
- harmonized PhysionetMI EEGNet_EA subject 15: 0.897
- harmonized PhysionetMI EEGNet_EA subject 19: 0.897
- harmonized PhysionetMI EEGNet_EA subject 23: 0.896
- harmonized PhysionetMI EEGNet_EA subject 24: 0.838
- harmonized PhysionetMI EEGNet_EA subject 27: 0.897
- harmonized PhysionetMI EEGNet_EA subject 33: 0.868
- harmonized PhysionetMI EEGNet_EA subject 37: 0.882
- harmonized PhysionetMI EEGNet_EA subject 38: 0.821
- harmonized PhysionetMI EEGNet_EA subject 39: 0.896
- harmonized PhysionetMI EEGNet_EA subject 41: 0.851
- harmonized PhysionetMI EEGNet_EA subject 48: 0.894
- harmonized PhysionetMI EEGNet_EA subject 50: 0.833
- harmonized PhysionetMI EEGNet_EA subject 51: 0.855
- harmonized PhysionetMI EEGNet_EA subject 61: 0.894
- harmonized PhysionetMI EEGNet_EA subject 68: 0.882
- harmonized PhysionetMI EEGNet_EA subject 75: 0.870
- harmonized PhysionetMI EEGNet_EA subject 81: 0.853
- harmonized PhysionetMI EEGNet_EA subject 82: 0.848
- harmonized PhysionetMI EEGNet_EA subject 84: 0.838
- harmonized PhysionetMI EEGNet_EA subject 104: 0.894
- harmonized PhysionetMI LaBraM_probe subject 1: 0.884
- harmonized PhysionetMI LaBraM_probe subject 3: 0.826
- harmonized PhysionetMI LaBraM_probe subject 5: 0.896
- harmonized PhysionetMI LaBraM_probe subject 12: 0.882
- harmonized PhysionetMI LaBraM_probe subject 17: 0.788
- harmonized PhysionetMI LaBraM_probe subject 21: 0.848
- harmonized PhysionetMI LaBraM_probe subject 23: 0.806
- harmonized PhysionetMI LaBraM_probe subject 28: 0.821
- harmonized PhysionetMI LaBraM_probe subject 32: 0.853
- harmonized PhysionetMI LaBraM_probe subject 35: 0.864
- harmonized PhysionetMI LaBraM_probe subject 36: 0.853
- harmonized PhysionetMI LaBraM_probe subject 39: 0.836
- harmonized PhysionetMI LaBraM_probe subject 41: 0.896
- harmonized PhysionetMI LaBraM_probe subject 44: 0.866
- harmonized PhysionetMI LaBraM_probe subject 46: 0.897
- harmonized PhysionetMI LaBraM_probe subject 48: 0.894
- harmonized PhysionetMI LaBraM_probe subject 59: 0.897
- harmonized PhysionetMI LaBraM_probe subject 60: 0.870
- harmonized PhysionetMI LaBraM_probe subject 64: 0.897
- harmonized PhysionetMI LaBraM_probe subject 67: 0.851
- harmonized PhysionetMI LaBraM_probe subject 68: 0.853
- harmonized PhysionetMI LaBraM_probe subject 69: 0.897
- harmonized PhysionetMI LaBraM_probe subject 71: 0.866
- harmonized PhysionetMI LaBraM_probe subject 82: 0.803
- harmonized PhysionetMI LaBraM_probe subject 88: 0.847
- harmonized PhysionetMI LaBraM_probe subject 90: 0.824
- harmonized PhysionetMI LaBraM_probe subject 93: 0.896
- harmonized PhysionetMI LaBraM_probe subject 94: 0.897
- harmonized PhysionetMI LaBraM_probe subject 97: 0.896
- harmonized PhysionetMI LaBraM_probe subject 99: 0.870
- harmonized PhysionetMI LaBraM_probe subject 100: 0.889
- harmonized PhysionetMI LaBraM_probe subject 109: 0.851
- harmonized Weibo2014 DBConformer subject 9: 0.887
- harmonized Weibo2014 DBConformer subject 10: 0.875
- harmonized Weibo2014 EEGNet_EA subject 3: 0.896
- harmonized Weibo2014 EEGNet_EA subject 4: 0.887
- harmonized Weibo2014 EEGNet_EA subject 8: 0.846
- harmonized Weibo2014 EEGNet_EA subject 9: 0.871
- harmonized Weibo2014 LaBraM_probe subject 3: 0.883
- harmonized Weibo2014 LaBraM_probe subject 7: 0.883
- harmonized Weibo2014 LaBraM_probe subject 8: 0.883
- harmonized Weibo2014 LaBraM_probe subject 9: 0.896
- harmonized Weibo2014 LaBraM_probe subject 10: 0.883
- harmonized Zhou2016 DBConformer subject 1: 0.833
- harmonized Zhou2016 DBConformer subject 2: 0.877
- harmonized Zhou2016 DBConformer subject 3: 0.714
- harmonized Zhou2016 DBConformer subject 4: 0.887
- harmonized Zhou2016 EEGNet_EA subject 1: 0.880
- harmonized Zhou2016 EEGNet_EA subject 3: 0.615
- harmonized Zhou2016 LaBraM_probe subject 3: 0.831
- harmonized Zhou2016 LaBraM_probe subject 4: 0.893


## 2. Theory vs observed under exchangeability (Beta-binomial)

Per fold: coverage prob U ~ Beta(k, n_cal + 1 - k), k = ceil((n_cal+1)(1-alpha)); U = 1 if k > n_cal. Covered count ~ Binomial(n_test, U). Subject coverage pools folds. 20,000 draws, actual per-fold n_cal and n_test from the npz files. Expected mean = mean over subjects.

| setting    | dataset      | model        |   mean_n_cal |   expected_mean_cov |   observed_mean_cov |   expected_n_below_0.90 |   observed_n_below_0.90 |   n_subjects |
|:-----------|:-------------|:-------------|-------------:|--------------------:|--------------------:|------------------------:|------------------------:|-------------:|
| native     | BNCI2014_001 | DBConformer  |         58   |               0.915 |               0.922 |                     2.9 |                       2 |            9 |
| native     | BNCI2014_001 | EEGNet_EA    |         58   |               0.915 |               0.905 |                     2.9 |                       4 |            9 |
| native     | BNCI2014_001 | LaBraM_probe |         58   |               0.915 |               0.907 |                     2.9 |                       4 |            9 |
| native     | PhysionetMI  | DBConformer  |         28.1 |               0.931 |               0.932 |                    14.8 |                       9 |          109 |
| native     | PhysionetMI  | EEGNet_EA    |         28.1 |               0.931 |               0.93  |                    14.8 |                      15 |          109 |
| native     | PhysionetMI  | LaBraM_probe |         28.1 |               0.931 |               0.936 |                    14.8 |                       8 |          109 |
| native     | Weibo2014    | DBConformer  |         89   |               0.901 |               0.899 |                     4.4 |                       8 |           10 |
| native     | Weibo2014    | EEGNet_EA    |         89   |               0.901 |               0.91  |                     4.4 |                       2 |           10 |
| native     | Weibo2014    | LaBraM_probe |         89   |               0.901 |               0.904 |                     4.4 |                       3 |           10 |
| native     | Zhou2016     | DBConformer  |         30.8 |               0.913 |               0.828 |                     1.3 |                       4 |            4 |
| native     | Zhou2016     | EEGNet_EA    |         30.8 |               0.913 |               0.837 |                     1.3 |                       2 |            4 |
| native     | Zhou2016     | LaBraM_probe |         30.8 |               0.913 |               0.89  |                     1.3 |                       2 |            4 |
| harmonized | BNCI2014_001 | DBConformer  |         44   |               0.911 |               0.915 |                     3.2 |                       4 |            9 |
| harmonized | BNCI2014_001 | EEGNet_EA    |         44   |               0.911 |               0.938 |                     3.2 |                       1 |            9 |
| harmonized | BNCI2014_001 | LaBraM_probe |         44   |               0.911 |               0.9   |                     3.2 |                       3 |            9 |
| harmonized | PhysionetMI  | DBConformer  |         11.1 |               0.917 |               0.934 |                    37.6 |                      26 |          109 |
| harmonized | PhysionetMI  | EEGNet_EA    |         11.1 |               0.917 |               0.93  |                    37.6 |                      26 |          109 |
| harmonized | PhysionetMI  | LaBraM_probe |         11.1 |               0.917 |               0.921 |                    37.6 |                      32 |          109 |
| harmonized | Weibo2014    | DBConformer  |         38.5 |               0.901 |               0.905 |                     4.3 |                       2 |           10 |
| harmonized | Weibo2014    | EEGNet_EA    |         38.5 |               0.901 |               0.906 |                     4.3 |                       4 |           10 |
| harmonized | Weibo2014    | LaBraM_probe |         38.5 |               0.901 |               0.905 |                     4.3 |                       5 |           10 |
| harmonized | Zhou2016     | DBConformer  |         30.8 |               0.913 |               0.828 |                     1.3 |                       4 |            4 |
| harmonized | Zhou2016     | EEGNet_EA    |         30.8 |               0.913 |               0.837 |                     1.3 |                       2 |            4 |
| harmonized | Zhou2016     | LaBraM_probe |         30.8 |               0.913 |               0.89  |                     1.3 |                       2 |            4 |


## 3. Ablation 2 after the fix, per cell (C2)

**native** (sub = per-subject calibration, pool = pooled calibration)

| dataset      | model        |   sub_mean |   sub_sd |   sub_min |   sub_max |   pool_mean |   pool_sd |   pool_min |   pool_max |
|:-------------|:-------------|-----------:|---------:|----------:|----------:|------------:|----------:|-----------:|-----------:|
| BNCI2014_001 | DBConformer  |      0.922 |    0.037 |     0.858 |     0.969 |       0.88  |     0.065 |      0.795 |      0.972 |
| BNCI2014_001 | EEGNet_EA    |      0.905 |    0.038 |     0.844 |     0.951 |       0.888 |     0.067 |      0.806 |      0.962 |
| BNCI2014_001 | LaBraM_probe |      0.907 |    0.05  |     0.806 |     0.976 |       0.89  |     0.084 |      0.764 |      0.997 |
| PhysionetMI  | DBConformer  |      0.932 |    0.024 |     0.862 |     0.994 |       0.897 |     0.042 |      0.734 |      0.96  |
| PhysionetMI  | EEGNet_EA    |      0.93  |    0.027 |     0.862 |     0.983 |       0.899 |     0.036 |      0.805 |      0.971 |
| PhysionetMI  | LaBraM_probe |      0.936 |    0.025 |     0.868 |     0.983 |       0.894 |     0.027 |      0.822 |      0.966 |
| Weibo2014    | DBConformer  |      0.899 |    0.012 |     0.886 |     0.927 |       0.891 |     0.035 |      0.834 |      0.955 |
| Weibo2014    | EEGNet_EA    |      0.91  |    0.015 |     0.88  |     0.927 |       0.912 |     0.039 |      0.85  |      0.975 |
| Weibo2014    | LaBraM_probe |      0.904 |    0.017 |     0.871 |     0.927 |       0.89  |     0.078 |      0.798 |      1     |
| Zhou2016     | DBConformer  |      0.828 |    0.079 |     0.714 |     0.887 |       0.817 |     0.029 |      0.782 |      0.853 |
| Zhou2016     | EEGNet_EA    |      0.837 |    0.15  |     0.615 |     0.93  |       0.86  |     0.038 |      0.804 |      0.887 |
| Zhou2016     | LaBraM_probe |      0.89  |    0.043 |     0.831 |     0.933 |       0.873 |     0.088 |      0.797 |      1     |

- (a) mean closer to 0.90: per-subject 7, pooled 5 of 12
- (b) smaller SD: per-subject 10, pooled 2 of 12
- (c) mean below 0.90: per-subject 4, pooled 11 of 12

**harmonized** (sub = per-subject calibration, pool = pooled calibration)

| dataset      | model        |   sub_mean |   sub_sd |   sub_min |   sub_max |   pool_mean |   pool_sd |   pool_min |   pool_max |
|:-------------|:-------------|-----------:|---------:|----------:|----------:|------------:|----------:|-----------:|-----------:|
| BNCI2014_001 | DBConformer  |      0.915 |    0.06  |     0.796 |     0.981 |       0.893 |     0.071 |      0.778 |      0.986 |
| BNCI2014_001 | EEGNet_EA    |      0.938 |    0.031 |     0.889 |     0.986 |       0.924 |     0.061 |      0.81  |      0.995 |
| BNCI2014_001 | LaBraM_probe |      0.9   |    0.043 |     0.792 |     0.935 |       0.891 |     0.124 |      0.667 |      1     |
| PhysionetMI  | DBConformer  |      0.934 |    0.042 |     0.824 |     1     |       0.906 |     0.044 |      0.803 |      1     |
| PhysionetMI  | EEGNet_EA    |      0.93  |    0.041 |     0.821 |     1     |       0.914 |     0.055 |      0.706 |      1     |
| PhysionetMI  | LaBraM_probe |      0.921 |    0.047 |     0.788 |     1     |       0.873 |     0.099 |      0.627 |      1     |
| Weibo2014    | DBConformer  |      0.905 |    0.015 |     0.875 |     0.924 |       0.899 |     0.052 |      0.8   |      0.988 |
| Weibo2014    | EEGNet_EA    |      0.906 |    0.033 |     0.846 |     0.954 |       0.909 |     0.041 |      0.85  |      0.971 |
| Weibo2014    | LaBraM_probe |      0.905 |    0.022 |     0.883 |     0.942 |       0.89  |     0.07  |      0.783 |      1     |
| Zhou2016     | DBConformer  |      0.828 |    0.079 |     0.714 |     0.887 |       0.817 |     0.029 |      0.782 |      0.853 |
| Zhou2016     | EEGNet_EA    |      0.837 |    0.15  |     0.615 |     0.93  |       0.86  |     0.038 |      0.804 |      0.887 |
| Zhou2016     | LaBraM_probe |      0.89  |    0.043 |     0.831 |     0.933 |       0.873 |     0.088 |      0.797 |      1     |

- (a) mean closer to 0.90: per-subject 6, pooled 6 of 12
- (b) smaller SD: per-subject 10, pooled 2 of 12
- (c) mean below 0.90: per-subject 4, pooled 8 of 12


## 4. Ablation 1: minimum calibration size per fraction (validity minimum n >= 9 at alpha 0.10)

| setting    | dataset      |   fraction |   min_n_cal |   frac_units_n<9 | below_validity_min   |
|:-----------|:-------------|-----------:|------------:|-----------------:|:---------------------|
| native     | BNCI2014_001 |        0.1 |           6 |            1     | True                 |
| native     | BNCI2014_001 |        0.2 |          12 |            0     | False                |
| native     | BNCI2014_001 |        0.4 |          23 |            0     | False                |
| native     | BNCI2014_001 |        0.6 |          35 |            0     | False                |
| native     | BNCI2014_001 |        0.8 |          46 |            0     | False                |
| native     | BNCI2014_001 |        1   |          58 |            0     | False                |
| native     | Zhou2016     |        0.1 |           5 |            1     | True                 |
| native     | Zhou2016     |        0.2 |           5 |            1     | True                 |
| native     | Zhou2016     |        0.4 |          11 |            0     | False                |
| native     | Zhou2016     |        0.6 |          16 |            0     | False                |
| native     | Zhou2016     |        0.8 |          22 |            0     | False                |
| native     | Zhou2016     |        1   |          27 |            0     | False                |
| native     | Weibo2014    |        0.1 |           8 |            0.1   | True                 |
| native     | Weibo2014    |        0.2 |          16 |            0     | False                |
| native     | Weibo2014    |        0.4 |          32 |            0     | False                |
| native     | Weibo2014    |        0.6 |          48 |            0     | False                |
| native     | Weibo2014    |        0.8 |          64 |            0     | False                |
| native     | Weibo2014    |        1   |          80 |            0     | False                |
| native     | PhysionetMI  |        0.1 |           5 |            1     | True                 |
| native     | PhysionetMI  |        0.2 |           5 |            1     | True                 |
| native     | PhysionetMI  |        0.4 |           9 |            0     | False                |
| native     | PhysionetMI  |        0.6 |          13 |            0     | False                |
| native     | PhysionetMI  |        0.8 |          18 |            0     | False                |
| native     | PhysionetMI  |        1   |          22 |            0     | False                |
| harmonized | BNCI2014_001 |        0.1 |           5 |            1     | True                 |
| harmonized | BNCI2014_001 |        0.2 |           9 |            0     | False                |
| harmonized | BNCI2014_001 |        0.4 |          18 |            0     | False                |
| harmonized | BNCI2014_001 |        0.6 |          26 |            0     | False                |
| harmonized | BNCI2014_001 |        0.8 |          35 |            0     | False                |
| harmonized | BNCI2014_001 |        1   |          44 |            0     | False                |
| harmonized | Zhou2016     |        0.1 |           5 |            1     | True                 |
| harmonized | Zhou2016     |        0.2 |           5 |            1     | True                 |
| harmonized | Zhou2016     |        0.4 |          11 |            0     | False                |
| harmonized | Zhou2016     |        0.6 |          16 |            0     | False                |
| harmonized | Zhou2016     |        0.8 |          22 |            0     | False                |
| harmonized | Zhou2016     |        1   |          27 |            0     | False                |
| harmonized | Weibo2014    |        0.1 |           5 |            1     | True                 |
| harmonized | Weibo2014    |        0.2 |           7 |            1     | True                 |
| harmonized | Weibo2014    |        0.4 |          14 |            0     | False                |
| harmonized | Weibo2014    |        0.6 |          20 |            0     | False                |
| harmonized | Weibo2014    |        0.8 |          27 |            0     | False                |
| harmonized | Weibo2014    |        1   |          34 |            0     | False                |
| harmonized | PhysionetMI  |        0.1 |           5 |            1     | True                 |
| harmonized | PhysionetMI  |        0.2 |           5 |            1     | True                 |
| harmonized | PhysionetMI  |        0.4 |           5 |            1     | True                 |
| harmonized | PhysionetMI  |        0.6 |           5 |            1     | True                 |
| harmonized | PhysionetMI  |        0.8 |           7 |            0.009 | True                 |
| harmonized | PhysionetMI  |        1   |           9 |            0     | False                |


## 5. ACI step-size sensitivity (C5), drift datasets

| setting    | dataset      | model       |   gamma |   mean_cov |   min_cov |   mean_set_size |
|:-----------|:-------------|:------------|--------:|-----------:|----------:|----------------:|
| native     | BNCI2014_001 | EEGNet_EA   |   0.005 |      0.9   |     0.882 |           1.921 |
| native     | BNCI2014_001 | DBConformer |   0.005 |      0.907 |     0.872 |           1.705 |
| native     | Zhou2016     | EEGNet_EA   |   0.005 |      0.896 |     0.854 |           1.335 |
| native     | Zhou2016     | DBConformer |   0.005 |      0.888 |     0.874 |           1.131 |
| native     | BNCI2014_001 | EEGNet_EA   |   0.01  |      0.902 |     0.889 |           1.935 |
| native     | BNCI2014_001 | DBConformer |   0.01  |      0.903 |     0.878 |           1.676 |
| native     | Zhou2016     | EEGNet_EA   |   0.01  |      0.9   |     0.877 |           1.376 |
| native     | Zhou2016     | DBConformer |   0.01  |      0.892 |     0.884 |           1.159 |
| native     | BNCI2014_001 | EEGNet_EA   |   0.02  |      0.9   |     0.892 |           1.949 |
| native     | BNCI2014_001 | DBConformer |   0.02  |      0.901 |     0.889 |           1.686 |
| native     | Zhou2016     | EEGNet_EA   |   0.02  |      0.901 |     0.887 |           1.421 |
| native     | Zhou2016     | DBConformer |   0.02  |      0.895 |     0.89  |           1.227 |
| native     | BNCI2014_001 | EEGNet_EA   |   0.05  |      0.9   |     0.896 |           2.036 |
| native     | BNCI2014_001 | DBConformer |   0.05  |      0.9   |     0.896 |           1.787 |
| native     | Zhou2016     | EEGNet_EA   |   0.05  |      0.9   |     0.894 |           1.476 |
| native     | Zhou2016     | DBConformer |   0.05  |      0.897 |     0.893 |           1.349 |
| native     | BNCI2014_001 | EEGNet_EA   |   0.1   |      0.9   |     0.896 |           2.099 |
| native     | BNCI2014_001 | DBConformer |   0.1   |      0.9   |     0.899 |           1.902 |
| native     | Zhou2016     | EEGNet_EA   |   0.1   |      0.901 |     0.897 |           1.605 |
| native     | Zhou2016     | DBConformer |   0.1   |      0.899 |     0.897 |           1.581 |
| harmonized | BNCI2014_001 | EEGNet_EA   |   0.005 |      0.926 |     0.894 |           1.605 |
| harmonized | BNCI2014_001 | DBConformer |   0.005 |      0.91  |     0.856 |           1.332 |
| harmonized | Zhou2016     | EEGNet_EA   |   0.005 |      0.896 |     0.854 |           1.335 |
| harmonized | Zhou2016     | DBConformer |   0.005 |      0.888 |     0.874 |           1.131 |
| harmonized | BNCI2014_001 | EEGNet_EA   |   0.01  |      0.919 |     0.898 |           1.575 |
| harmonized | BNCI2014_001 | DBConformer |   0.01  |      0.906 |     0.87  |           1.329 |
| harmonized | Zhou2016     | EEGNet_EA   |   0.01  |      0.9   |     0.877 |           1.376 |
| harmonized | Zhou2016     | DBConformer |   0.01  |      0.892 |     0.884 |           1.159 |
| harmonized | BNCI2014_001 | EEGNet_EA   |   0.02  |      0.91  |     0.894 |           1.541 |
| harmonized | BNCI2014_001 | DBConformer |   0.02  |      0.903 |     0.884 |           1.348 |
| harmonized | Zhou2016     | EEGNet_EA   |   0.02  |      0.901 |     0.887 |           1.421 |
| harmonized | Zhou2016     | DBConformer |   0.02  |      0.895 |     0.89  |           1.227 |
| harmonized | BNCI2014_001 | EEGNet_EA   |   0.05  |      0.903 |     0.894 |           1.534 |
| harmonized | BNCI2014_001 | DBConformer |   0.05  |      0.9   |     0.894 |           1.404 |
| harmonized | Zhou2016     | EEGNet_EA   |   0.05  |      0.9   |     0.894 |           1.476 |
| harmonized | Zhou2016     | DBConformer |   0.05  |      0.897 |     0.893 |           1.349 |
| harmonized | BNCI2014_001 | EEGNet_EA   |   0.1   |      0.901 |     0.894 |           1.588 |
| harmonized | BNCI2014_001 | DBConformer |   0.1   |      0.899 |     0.894 |           1.514 |
| harmonized | Zhou2016     | EEGNet_EA   |   0.1   |      0.901 |     0.897 |           1.605 |
| harmonized | Zhou2016     | DBConformer |   0.1   |      0.899 |     0.897 |           1.581 |


## 6. ECE: cells where temperature scaling lowers mean ECE vs uncalibrated softmax (C12)

| source            |   cells |   TS_lowers_ECE | TS_lowers_ECE_cells_list                                                                                                                                                               | TS_does_not_lower   |
|:------------------|--------:|----------------:|:---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|:--------------------|
| phase2            |       4 |               4 | BNCI2014_001/EEGNet, PhysionetMI/EEGNet, Weibo2014/EEGNet, Zhou2016/EEGNet                                                                                                             | none                |
| phase3            |       8 |               8 | BNCI2014_001/DBConformer, BNCI2014_001/EEGNet_EA, PhysionetMI/DBConformer, PhysionetMI/EEGNet_EA, Weibo2014/DBConformer, Weibo2014/EEGNet_EA, Zhou2016/DBConformer, Zhou2016/EEGNet_EA | none                |
| phase6 native     |       4 |               4 | BNCI2014_001/LaBraM_probe, PhysionetMI/LaBraM_probe, Weibo2014/LaBraM_probe, Zhou2016/LaBraM_probe                                                                                     | none                |
| phase6 harmonized |       4 |               4 | BNCI2014_001/LaBraM_probe, PhysionetMI/LaBraM_probe, Weibo2014/LaBraM_probe, Zhou2016/LaBraM_probe                                                                                     | none                |


## 7. Class index to label mapping (C6)

Training code uses `classes = sorted(np.unique(y))` over MOABB's string labels, index = position in the sorted list (`phase2_baseline_suite.py`, `get_raw_splits` in `phase3_transformer_baseline.py`). Labels below are MOABB's `MotorImagery().used_events(dataset)` keys, sorted.

| dataset      | native_index_to_label                                                                              | harmonized_index_to_label         |
|:-------------|:---------------------------------------------------------------------------------------------------|:----------------------------------|
| BNCI2014_001 | 0=feet, 1=left_hand, 2=right_hand, 3=tongue                                                        | 0=feet, 1=left_hand, 2=right_hand |
| Zhou2016     | 0=feet, 1=left_hand, 2=right_hand                                                                  | 0=feet, 1=left_hand, 2=right_hand |
| Weibo2014    | 0=feet, 1=hands, 2=left_hand, 3=left_hand_right_foot, 4=rest, 5=right_hand, 6=right_hand_left_foot | 0=feet, 1=left_hand, 2=right_hand |
| PhysionetMI  | 0=feet, 1=hands, 2=left_hand, 3=rest, 4=right_hand                                                 | 0=feet, 1=left_hand, 2=right_hand |


## 8. Phase 3 vs Phase 4 DBConformer accuracy gap (G3): code-path differences (no retraining)

Compared `phase3_transformer_baseline.py` (`run_subject`) with `phase4_conformal.py` (`run_subject`). No retraining.

Identical in both:
- Splits: same `get_raw_splits` (Phase 4 imports it from Phase 3), StratifiedKFold seed 42 for within-session, same cross-session loaders.
- EA per domain, same `train_test_split(test_size=0.2, stratify, random_state=42)` for the val split.
- Training: both call `train_dbconformer` / `train_eegnet` from the same functions (Adam lr 1e-3, batch 32 for DBConformer; AdamW for EEGNet; `N_EPOCHS` = 100; no early stopping, no checkpoint selection).
- Seeding: `set_seed()` (`torch.manual_seed(42)`, `np.random.seed(42)`) is called once at the start of each subject in both. Model order per fold is EEGNet_EA then DBConformer in both.
- Determinism flags: neither sets `torch.backends.cudnn.deterministic`, `cudnn.benchmark` or `torch.use_deterministic_algorithms`.

Different:
- Phase 3 calls `mc_dropout_predict` (30 stochastic forward passes, which draw dropout masks from the global torch RNG) after each model; Phase 4 does not. So after the first EEGNet in a subject, the RNG stream feeding DBConformer's initialisation and DataLoader shuffling differs between the two phases, and for within-session datasets the same applies to EEGNet in folds 1 to 4.
- Phase 3 also uses the val split for temperature scaling and MC dropout metrics only; Phase 4 uses it for temperature scaling plus conformal calibration. This does not affect training.

Pattern in the accuracy differences: EEGNet is identical between phases on BNCI2014_001 and Zhou2016 (one fold, so no RNG consumption precedes it) and differs only on Weibo2014 and PhysionetMI (five folds); DBConformer differs on all four datasets (it always follows an EEGNet MC-dropout pass). This matches the RNG-stream difference above, and DBConformer's Zhou2016 accuracy is identical between the Phase 4 run and the harmonized rerun, which shares Phase 4's code path. It is consistent with, but does not prove, a seed-stream effect; GPU non-determinism was not separately tested (no retraining).
