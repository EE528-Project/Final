# X2 report (x40rep1, R = 0.95)

Aggregation: trial -> group -> signal. Held-out values only (LOGO inside each signal, LOSO for the shared knob).
bytes = 8 M + 2 x union of 128-sample windows, % of raw. rho = bytes / bytes of the true events.

## Per-signal knob (LOGO): bytes % of raw at recall >= R (held-out recall), or 'R miss (folds)'

| detector | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj |
|---|---|---|---|---|---|
| running mean/dev | 5.45 (0.948) | 14.91 (0.946) | 5.27 (0.952) | 7.18 (0.948) | 6.85 (0.952) |
| page-restarted running mean | 7.96 (0.954) | 16.37 (0.950) | 5.13 (0.943) | 9.63 (0.949) | 7.84 (0.957) |
| running mean, 1-page lookback (page-stat start) | 5.37 (0.922) | 15.90 (0.949) | 5.26 (0.940) | 7.89 (0.943) | 7.63 (0.955) |
| running mean, 2-page lookback (page-stat start) | 5.09 (0.921) | 14.68 (0.943) | 5.06 (0.943) | 7.40 (0.935) | 7.45 (0.962) |
| running mean, 4-page lookback (page-stat start) | 5.49 (0.942) | 15.08 (0.949) | 4.95 (0.953) | 6.99 (0.946) | 6.51 (0.957) |
| running mean, restart every 3 pages | 6.49 (0.947) | 16.36 (0.950) | 5.13 (0.923) | 7.84 (0.945) | 7.45 (0.958) |

## Per-signal knob (LOGO): held-out recall at mean rho <= 2 (rho)

| detector | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj | mean |
|---|---|---|---|---|---|---|
| running mean/dev | 0.980 (1.77) | 0.773 (1.87) | 0.960 (1.33) | 0.966 (1.87) | 0.978 (1.89) | 0.931 |
| page-restarted running mean | 0.962 (2.21) | 0.807 (1.88) | 0.993 (1.88) | 0.952 (2.08) | 0.965 (1.84) | 0.936 |
| running mean, 1-page lookback (page-stat start) | 0.998 (1.96) | 0.776 (1.88) | 0.984 (1.67) | 0.956 (1.95) | 0.962 (1.85) | 0.935 |
| running mean, 2-page lookback (page-stat start) | 0.996 (1.97) | 0.790 (1.89) | 0.968 (1.56) | 0.964 (1.69) | 0.972 (1.82) | 0.938 |
| running mean, 4-page lookback (page-stat start) | 0.998 (2.12) | 0.770 (1.88) | 0.972 (1.42) | 0.973 (2.05) | 0.968 (1.78) | 0.936 |
| running mean, restart every 3 pages | 0.982 (2.12) | 0.778 (1.90) | 0.984 (1.67) | 0.964 (1.95) | 0.965 (1.80) | 0.935 |

## Shared knob (leave-one-signal-out): held-out bytes % (recall); 'R miss' if no knob meets R on all 6 others

| detector | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj |
|---|---|---|---|---|---|
| running mean/dev | 15.54 (1.000) | 15.61 (0.938) | 7.03 (0.972) | 9.31 (0.973) | 6.47 (0.928) |
| page-restarted running mean | 6.13 (0.890) | 18.39 (0.951) | 6.59 (0.987) | 9.87 (0.952) | 11.13 (0.957) |
| running mean, 1-page lookback (page-stat start) | 10.39 (0.992) | 16.73 (0.942) | 7.24 (0.988) | 10.01 (0.973) | 11.38 (0.963) |
| running mean, 2-page lookback (page-stat start) | 11.65 (0.998) | 17.57 (0.960) | 6.75 (0.984) | 8.97 (0.960) | 9.76 (0.953) |
| running mean, 4-page lookback (page-stat start) | 8.52 (0.969) | 17.18 (0.951) | 6.51 (0.978) | 8.42 (0.964) | 7.35 (0.937) |
| running mean, restart every 3 pages | 10.33 (0.969) | 17.96 (0.959) | 6.87 (0.988) | 9.92 (0.970) | 10.65 (0.960) |

## Shared knob, byte budget (every other signal rho <= 2): held-out recall (rho)

| detector | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj | mean |
|---|---|---|---|---|---|---|
| running mean/dev | 0.994 (1.63) | 0.953 (3.46) | 0.808 (0.81) | 0.822 (0.91) | 0.593 (0.60) | 0.834 |
| page-restarted running mean | 0.688 (0.73) | 0.945 (3.06) | 0.783 (0.79) | 0.788 (0.87) | 0.668 (0.69) | 0.774 |
| running mean, 1-page lookback (page-stat start) | 0.993 (1.60) | 0.942 (3.34) | 0.804 (0.81) | 0.819 (0.91) | 0.650 (0.67) | 0.842 |
| running mean, 2-page lookback (page-stat start) | 0.993 (1.62) | 0.944 (3.33) | 0.808 (0.81) | 0.820 (0.91) | 0.650 (0.67) | 0.843 |
| running mean, 4-page lookback (page-stat start) | 0.993 (1.62) | 0.951 (3.43) | 0.808 (0.81) | 0.820 (0.91) | 0.650 (0.67) | 0.844 |
| running mean, restart every 3 pages | 0.887 (1.18) | 0.940 (3.27) | 0.821 (0.82) | 0.792 (0.90) | 0.633 (0.65) | 0.815 |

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
| Noise+inj | 9.17 | 24/24 |
| EEG+inj | 13.53 | 81/84 |
| Seismic+inj | 5.35 | 6/6 |
| Audio+inj | 11.10 | 20/20 |
| Vib+inj | 7.13 | 10/10 |
