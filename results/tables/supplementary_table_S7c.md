| Class set | Dataset | Model | Per-subject mean | Per-subject SD | Per-subject min | Pooled mean | Pooled SD | Pooled min |
|---|---|---|---|---|---|---|---|---|
| native | BNCI2014_001 | EEGNet | 0.905 | 0.038 | 0.844 | 0.888 | 0.067 | 0.806 |
| native | BNCI2014_001 | DBConformer | 0.922 | 0.037 | 0.858 | 0.880 | 0.065 | 0.795 |
| native | BNCI2014_001 | LaBraM probe | 0.907 | 0.050 | 0.806 | 0.890 | 0.084 | 0.764 |
| native | Zhou2016 | EEGNet | 0.837 | 0.150 | 0.615 | 0.860 | 0.038 | 0.804 |
| native | Zhou2016 | DBConformer | 0.828 | 0.079 | 0.714 | 0.817 | 0.029 | 0.782 |
| native | Zhou2016 | LaBraM probe | 0.890 | 0.043 | 0.831 | 0.873 | 0.088 | 0.797 |
| native | Weibo2014 | EEGNet | 0.910 | 0.015 | 0.880 | 0.912 | 0.039 | 0.850 |
| native | Weibo2014 | DBConformer | 0.899 | 0.012 | 0.886 | 0.891 | 0.035 | 0.834 |
| native | Weibo2014 | LaBraM probe | 0.904 | 0.017 | 0.871 | 0.890 | 0.078 | 0.798 |
| native | PhysionetMI | EEGNet | 0.930 | 0.027 | 0.862 | 0.899 | 0.036 | 0.805 |
| native | PhysionetMI | DBConformer | 0.932 | 0.024 | 0.862 | 0.897 | 0.042 | 0.734 |
| native | PhysionetMI | LaBraM probe | 0.936 | 0.025 | 0.868 | 0.894 | 0.027 | 0.822 |
| harmonized | BNCI2014_001 | EEGNet | 0.938 | 0.031 | 0.889 | 0.924 | 0.061 | 0.810 |
| harmonized | BNCI2014_001 | DBConformer | 0.915 | 0.060 | 0.796 | 0.893 | 0.071 | 0.778 |
| harmonized | BNCI2014_001 | LaBraM probe | 0.900 | 0.043 | 0.792 | 0.891 | 0.124 | 0.667 |
| harmonized | Zhou2016 | EEGNet | 0.837 | 0.150 | 0.615 | 0.860 | 0.038 | 0.804 |
| harmonized | Zhou2016 | DBConformer | 0.828 | 0.079 | 0.714 | 0.817 | 0.029 | 0.782 |
| harmonized | Zhou2016 | LaBraM probe | 0.890 | 0.043 | 0.831 | 0.873 | 0.088 | 0.797 |
| harmonized | Weibo2014 | EEGNet | 0.906 | 0.033 | 0.846 | 0.909 | 0.041 | 0.850 |
| harmonized | Weibo2014 | DBConformer | 0.905 | 0.015 | 0.875 | 0.899 | 0.052 | 0.800 |
| harmonized | Weibo2014 | LaBraM probe | 0.905 | 0.022 | 0.883 | 0.890 | 0.070 | 0.783 |
| harmonized | PhysionetMI | EEGNet | 0.930 | 0.041 | 0.821 | 0.914 | 0.055 | 0.706 |
| harmonized | PhysionetMI | DBConformer * | 0.933 | 0.043 | 0.824 | 0.905 | 0.045 | 0.803 |
| harmonized | PhysionetMI | LaBraM probe | 0.921 | 0.047 | 0.788 | 0.873 | 0.099 | 0.627 |

From results/phase7*/ablation2_mondrian_vs_pooled.csv, alpha = 0.10; SD is the sample SD over subjects. * Subject 33 fold 1 had a negative fitted temperature and was refitted with a positive one (T = 0.417); all other folds keep their stored temperature.
