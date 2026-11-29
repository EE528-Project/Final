# X2 report (x27rep1, R = 0.95)

Aggregation: trial -> group -> signal. Held-out values only (LOGO inside each signal, LOSO for the shared knob).
bytes = 8 M + 2 x union of 128-sample windows, % of raw. rho = bytes / bytes of the true events.

## Per-signal knob (LOGO): bytes % of raw at recall >= R (held-out recall), or 'R miss (folds)'

| detector | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj |
|---|---|---|---|---|---|
| running mean/dev | 5.45 (0.948) | 14.91 (0.946) | 5.27 (0.952) | 7.18 (0.948) | 6.85 (0.952) |
| page-reset running mean | 7.50 (0.948) | 22.55 (0.951) | 7.41 (0.950) | 13.59 (0.944) | 17.01 (0.953) |
| page-reset running mean, page-stat init | 7.96 (0.954) | 16.37 (0.950) | 5.13 (0.943) | 9.63 (0.949) | 7.84 (0.957) |
| PACT, one candidate | 20.02 (0.953) | 17.37 (0.946) | 6.82 (0.957) | 14.78 (0.957) | 7.50 (0.962) |
| PACT | 6.21 (0.942) | 17.69 (0.949) | 6.11 (0.960) | 9.90 (0.955) | 6.87 (0.958) |

## Per-signal knob (LOGO): held-out recall at mean rho <= 2 (rho)

| detector | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj | mean |
|---|---|---|---|---|---|---|
| running mean/dev | 0.980 (1.77) | 0.773 (1.87) | 0.960 (1.33) | 0.966 (1.87) | 0.978 (1.89) | 0.931 |
| page-reset running mean | 0.982 (2.07) | 0.726 (1.78) | 0.972 (1.92) | 0.915 (1.62) | 0.922 (1.82) | 0.904 |
| page-reset running mean, page-stat init | 0.962 (2.21) | 0.807 (1.88) | 0.993 (1.88) | 0.952 (2.08) | 0.965 (1.84) | 0.936 |
| PACT, one candidate | 0.888 (1.99) | 0.749 (1.85) | 0.987 (1.91) | 0.922 (1.72) | 0.973 (1.86) | 0.904 |
| PACT | 0.990 (2.03) | 0.732 (1.82) | 0.990 (1.91) | 0.949 (1.65) | 0.973 (1.90) | 0.927 |

## Shared knob (leave-one-signal-out): held-out bytes % (recall); 'R miss' if no knob meets R on all 6 others

| detector | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj |
|---|---|---|---|---|---|
| running mean/dev | 15.54 (1.000) | 15.61 (0.938) | 7.03 (0.972) | 9.31 (0.973) | 6.47 (0.928) |
| page-reset running mean | 21.23 (0.999) | 22.55 (0.951) | 9.51 (0.972) | 15.31 (0.958) | 14.53 (0.953) |
| page-reset running mean, page-stat init | 6.13 (0.890) | 18.39 (0.951) | 6.59 (0.987) | 9.87 (0.952) | 11.13 (0.957) |
| PACT, one candidate | 10.29 (0.905) | 38.95 (0.981) | 30.47 (1.000) | 39.26 (0.984) | 62.56 (1.000) |
| PACT | 12.32 (0.995) | 19.31 (0.958) | 7.69 (0.984) | 11.24 (0.966) | 13.26 (0.977) |

## Shared knob, byte budget (every other signal rho <= 2): held-out recall (rho)

| detector | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj | mean |
|---|---|---|---|---|---|---|
| running mean/dev | 0.994 (1.63) | 0.953 (3.46) | 0.808 (0.81) | 0.822 (0.91) | 0.593 (0.60) | 0.834 |
| page-reset running mean | 0.932 (1.49) | 0.858 (2.77) | 0.647 (0.74) | 0.775 (0.92) | 0.522 (0.54) | 0.747 |
| page-reset running mean, page-stat init | 0.688 (0.73) | 0.945 (3.06) | 0.783 (0.79) | 0.788 (0.87) | 0.668 (0.69) | 0.774 |
| PACT, one candidate | 0.631 (0.72) | 0.941 (3.30) | 0.693 (0.70) | 0.696 (0.77) | 0.787 (0.79) | 0.750 |
| PACT | 0.941 (1.19) | 0.928 (2.97) | 0.700 (0.70) | 0.782 (0.87) | 0.792 (0.80) | 0.828 |

## Paired test (per-signal knob, rho <= 2): held-out recall, baseline - PACT, over all groups (Wilcoxon, Holm)

| detector | groups | mean diff | median diff | p | p (Holm, baselines) |
|---|---|---|---|---|---|
| running mean/dev | 31 | +0.005 | +0.012 | 0.071 | 0.14 |
| page-reset running mean | 31 | -0.029 | -0.020 | 0.007 | 0.021 |
| page-reset running mean, page-stat init | 31 | +0.003 | +0.000 | 0.64 | 0.64 |
| PACT, one candidate | 31 | -0.023 | +0.000 | 0.0037 | 0.015 |

## D0 (fixed tau per trial chosen with the truth; fixed-threshold bound only): bytes % at R95, trials meeting R95

| signal | bytes % (feasible trials, group mean) | feasible trials |
|---|---|---|
| Noise+inj | 9.17 | 24/24 |
| EEG+inj | 13.53 | 81/84 |
| Seismic+inj | 5.35 | 6/6 |
| Audio+inj | 11.10 | 20/20 |
| Vib+inj | 7.13 | 10/10 |
