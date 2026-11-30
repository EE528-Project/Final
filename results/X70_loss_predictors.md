# X70: variables that move with the page-local loss size (2026-12-01, exploratory)

Loss = page-local minus page-scoped stateful, in-sample best recall within 10x (same oracle for both). r = median label length / page length (labels with end times only).

| data | units | loss (mean) | D2p recall | slope 5x-20x | precision | n per page | r |
|---|---|---|---|---|---|---|---|
| BirdVox | 6 | -0.216 | 0.481 | +0.248 | 0.059 | 0.0146 | nan |
| right whale | 10 | -0.049 | 0.195 | +0.209 | 0.024 | 0.0087 | 1.86 |
| blue whale | 1 | -0.008 | 0.861 | +0.474 | 0.095 | 0.0723 | 0.89 |
| fin whale (control) | 6 | -0.005 | 0.375 | +0.045 | 0.068 | 1.0986 | 0.12 |

| variable (hypothesised sign of correlation with loss) | Spearman over units (n) | over data-set means (4) |
|---|---|---|
| recall (+) | -0.41 (p = 0.052, n = 23) | +0.00 (n = 4) |
| slope (-) | -0.65 (p = 0.001, n = 22) | -0.40 (n = 4) |
| prec (+) | -0.11 (p = 0.620, n = 23) | +0.60 (n = 4) |
| n (+) | +0.24 (p = 0.277, n = 23) | +0.80 (n = 4) |
| r (?) | -0.56 (p = 0.020, n = 17) | -1.00 (n = 3) |

Loss is negative when page-local loses, so a hypothesised 'larger loss when recall is lower' is a positive correlation between loss and recall.

Per unit: BirdVox/01: -0.118 (recall 0.26, slope +0.26, prec 0.032); BirdVox/02: -0.100 (recall 0.42, slope +0.18, prec 0.063); BirdVox/03: -0.200 (recall 0.51, slope +0.17, prec 0.060); BirdVox/05: -0.364 (recall 0.55, slope +0.23, prec 0.077); BirdVox/07: -0.204 (recall 0.46, slope +0.33, prec 0.050); BirdVox/10: -0.313 (recall 0.67, slope +0.31, prec 0.074); right whale/d0330: -0.060 (recall 0.36, slope +0.35, prec 0.037); right whale/d0331: -0.088 (recall 0.45, slope +0.40, prec 0.052); right whale/d0401: -0.055 (recall 0.35, slope +0.33, prec 0.037); right whale/d0402: -0.054 (recall 0.11, slope +0.18, prec 0.011); right whale/d0403: -0.099 (recall 0.20, slope +0.15, prec 0.023); right whale/MARI2016: -0.083 (recall 0.27, slope +0.26, prec 0.031); right whale/NC2018: -0.030 (recall 0.05, slope +0.05, prec 0.012); right whale/SBNMS2008: -0.025 (recall 0.12, slope +0.17, prec 0.017); right whale/GB2018: +0.000 (recall 0.03, slope +nan, prec 0.003); right whale/NEOFF2014: +0.000 (recall 0.02, slope +0.00, prec 0.013); blue whale/casey2014: -0.008 (recall 0.86, slope +0.47, prec 0.095); fin whale (control)/20090329: -0.003 (recall 0.37, slope +0.00, prec 0.126); fin whale (control)/20090330: -0.005 (recall 0.40, slope +0.07, prec 0.047); fin whale (control)/20090331: -0.004 (recall 0.39, slope +0.02, prec 0.071); fin whale (control)/20090401: +0.000 (recall 0.36, slope +0.00, prec 0.085); fin whale (control)/20090402: -0.005 (recall 0.38, slope +0.06, prec 0.042); fin whale (control)/20090403: -0.012 (recall 0.36, slope +0.11, prec 0.035)
