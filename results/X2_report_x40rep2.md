# X2 report (x40rep2, R = 0.95)

Aggregation: trial -> group -> signal. Held-out values only (LOGO inside each signal, LOSO for the shared knob).
bytes = 8 M + 2 x union of 128-sample windows, % of raw. rho = bytes / bytes of the true events.

## Per-signal knob (LOGO): bytes % of raw at recall >= R (held-out recall), or 'R miss (folds)'

| detector | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj |
|---|---|---|---|---|---|
| running mean/dev | 5.43 (0.950) | 14.48 (0.946) | 5.10 (0.940) | 6.87 (0.938) | 6.29 (0.945) |
| page-restarted running mean | 9.46 (0.959) | 16.39 (0.954) | 5.57 (0.951) | 9.67 (0.951) | 6.26 (0.953) |
| running mean, 1-page lookback (page-stat start) | 5.48 (0.945) | 15.91 (0.952) | 5.18 (0.953) | 7.72 (0.958) | 6.17 (0.945) |
| running mean, 2-page lookback (page-stat start) | 5.23 (0.944) | 14.71 (0.946) | 4.92 (0.931) | 7.15 (0.947) | 6.12 (0.948) |
| running mean, 4-page lookback (page-stat start) | 5.42 (0.938) | 14.63 (0.949) | 4.90 (0.934) | 7.15 (0.949) | 6.16 (0.950) |
| running mean, restart every 3 pages | 6.84 (0.951) | 16.39 (0.950) | 5.31 (0.933) | 7.57 (0.953) | 6.46 (0.947) |

## Per-signal knob (LOGO): held-out recall at mean rho <= 2 (rho)

| detector | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj | mean |
|---|---|---|---|---|---|---|
| running mean/dev | 0.994 (1.77) | 0.783 (1.88) | 0.984 (1.78) | 0.981 (1.93) | 0.980 (1.87) | 0.944 |
| page-restarted running mean | 0.960 (2.21) | 0.817 (1.89) | 0.987 (1.87) | 0.959 (1.92) | 0.967 (1.75) | 0.938 |
| running mean, 1-page lookback (page-stat start) | 0.998 (2.05) | 0.765 (1.85) | 0.990 (1.61) | 0.972 (1.89) | 0.975 (1.88) | 0.940 |
| running mean, 2-page lookback (page-stat start) | 0.998 (2.08) | 0.778 (1.93) | 0.994 (1.53) | 0.967 (1.79) | 0.980 (1.82) | 0.943 |
| running mean, 4-page lookback (page-stat start) | 0.998 (2.09) | 0.780 (1.86) | 1.000 (1.41) | 0.974 (1.99) | 0.978 (1.79) | 0.946 |
| running mean, restart every 3 pages | 0.978 (2.08) | 0.784 (1.90) | 0.994 (1.44) | 0.973 (2.03) | 0.970 (1.72) | 0.940 |

## Shared knob (leave-one-signal-out): held-out bytes % (recall); 'R miss' if no knob meets R on all 6 others

| detector | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj |
|---|---|---|---|---|---|
| running mean/dev | 13.13 (1.000) | 15.65 (0.956) | 5.56 (0.988) | 7.51 (0.963) | 6.54 (0.952) |
| page-restarted running mean | 11.19 (0.975) | 18.39 (0.954) | 6.57 (0.968) | 9.82 (0.962) | 11.21 (0.972) |
| running mean, 1-page lookback (page-stat start) | 9.02 (0.990) | 16.23 (0.958) | 5.88 (0.978) | 7.72 (0.958) | 7.71 (0.957) |
| running mean, 2-page lookback (page-stat start) | 11.49 (1.000) | 17.49 (0.960) | 6.58 (0.984) | 8.96 (0.961) | 6.20 (0.948) |
| running mean, 4-page lookback (page-stat start) | 8.09 (0.978) | 16.27 (0.960) | 5.90 (0.988) | 7.73 (0.961) | 7.40 (0.957) |
| running mean, restart every 3 pages | 10.23 (0.967) | 15.48 (0.945) | 6.71 (0.994) | 9.96 (0.971) | 10.70 (0.975) |

## Shared knob, byte budget (every other signal rho <= 2): held-out recall (rho)

| detector | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj | mean |
|---|---|---|---|---|---|---|
| running mean/dev | 0.996 (1.60) | 0.932 (2.99) | 0.779 (0.78) | 0.834 (0.93) | 0.657 (0.68) | 0.840 |
| page-restarted running mean | 0.743 (0.84) | 0.937 (3.12) | 0.764 (0.77) | 0.809 (0.89) | 0.677 (0.70) | 0.786 |
| running mean, 1-page lookback (page-stat start) | 0.996 (1.57) | 0.958 (3.24) | 0.785 (0.79) | 0.832 (0.92) | 0.655 (0.67) | 0.845 |
| running mean, 2-page lookback (page-stat start) | 0.996 (1.59) | 0.949 (3.33) | 0.785 (0.79) | 0.833 (0.92) | 0.655 (0.67) | 0.844 |
| running mean, 4-page lookback (page-stat start) | 0.996 (1.59) | 0.960 (3.25) | 0.785 (0.79) | 0.833 (0.92) | 0.655 (0.67) | 0.846 |
| running mean, restart every 3 pages | 0.876 (1.15) | 0.945 (3.09) | 0.783 (0.78) | 0.811 (0.92) | 0.640 (0.66) | 0.811 |

## Paired test (per-signal knob, rho <= 2): held-out recall, baseline - PACT, over all groups (Wilcoxon, Holm)

| detector | groups | mean diff | median diff | p | p (Holm, baselines) |
|---|---|---|---|---|---|
| running mean/dev | 0 | +nan | +nan | nan | nan |
| page-restarted running mean | 0 | +nan | +nan | nan | nan |
| running mean, 1-page lookback (page-stat start) | 0 | +nan | +nan | nan | nan |
| running mean, 2-page lookback (page-stat start) | 0 | +nan | +nan | nan | nan |
| running mean, 4-page lookback (page-stat start) | 0 | +nan | +nan | nan | nan |
| running mean, restart every 3 pages | 0 | +nan | +nan | nan | nan |

## D0 (fixed tau per trial chosen with the truth; fixed-threshold bound only): bytes % at R95, trials meeting R95

| signal | bytes % (feasible trials, group mean) | feasible trials |
|---|---|---|
| Noise+inj | 10.10 | 22/24 |
| EEG+inj | 14.88 | 84/84 |
| Seismic+inj | 5.79 | 6/6 |
| Audio+inj | 8.46 | 20/20 |
| Vib+inj | 7.00 | 10/10 |
