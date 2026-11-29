# X2 report (x35, R = 0.95)

Aggregation: trial -> group -> signal. Held-out values only (LOGO inside each signal, LOSO for the shared knob).
bytes = 8 M + 2 x union of 128-sample windows, % of raw. rho = bytes / bytes of the true events.

## Per-signal knob (LOGO): bytes % of raw at recall >= R (held-out recall), or 'R miss (folds)'

| detector | ECG | NSTDB-ECG | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj |
|---|---|---|---|---|---|---|---|
| running mean/dev | 44.64 (0.943) | 41.22 (0.935) | 5.43 (0.953) | 15.20 (0.942) | 5.11 (0.951) | 6.23 (0.947) | 7.13 (0.950) |
| page-restarted running mean | 44.67 (0.944) | 41.63 (0.949) | 9.45 (0.944) | 16.61 (0.937) | 5.61 (0.937) | 8.00 (0.953) | 6.61 (0.955) |
| running mean, fixed 1-page warm-up | 44.62 (0.943) | 41.74 (0.947) | 5.45 (0.949) | 18.39 (0.948) | 5.45 (0.950) | 6.95 (0.964) | 7.17 (0.950) |
| running mean, fixed 2-page warm-up | 44.69 (0.944) | 41.73 (0.946) | 5.49 (0.953) | 16.53 (0.946) | 5.08 (0.935) | 6.52 (0.958) | 6.88 (0.953) |
| running mean, fixed 4-page warm-up | 44.52 (0.941) | 41.24 (0.936) | 5.45 (0.953) | 16.09 (0.934) | 5.11 (0.951) | 6.48 (0.958) | 6.89 (0.952) |
| PACT | 44.79 (0.947) | 41.81 (0.953) | 5.80 (0.948) | 18.92 (0.946) | 7.53 (0.958) | 11.04 (0.954) | 6.88 (0.962) |

## Per-signal knob (LOGO): held-out recall at mean rho <= 2 (rho)

| detector | ECG | NSTDB-ECG | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj | mean |
|---|---|---|---|---|---|---|---|---|
| running mean/dev | 0.996 (1.01) | 0.998 (1.09) | 1.000 (1.84) | 0.780 (1.88) | 0.968 (1.73) | 0.978 (1.94) | 0.983 (1.86) | 0.957 |
| page-restarted running mean | 0.996 (1.01) | 0.996 (1.07) | 0.958 (2.26) | 0.802 (1.87) | 0.978 (1.93) | 0.948 (1.87) | 0.977 (1.83) | 0.950 |
| running mean, fixed 1-page warm-up | 0.996 (1.01) | 0.998 (1.09) | 0.997 (2.04) | 0.765 (1.86) | 0.952 (1.62) | 0.976 (1.83) | 0.985 (1.88) | 0.953 |
| running mean, fixed 2-page warm-up | 0.996 (1.01) | 0.998 (1.09) | 0.998 (1.86) | 0.768 (1.86) | 0.972 (1.53) | 0.983 (1.95) | 0.983 (1.86) | 0.957 |
| running mean, fixed 4-page warm-up | 0.996 (1.01) | 0.998 (1.09) | 1.000 (1.85) | 0.769 (1.85) | 0.978 (1.58) | 0.979 (1.86) | 0.983 (1.84) | 0.958 |
| PACT | 0.995 (1.01) | 0.997 (1.08) | 0.993 (2.02) | 0.731 (1.83) | 0.958 (1.91) | 0.946 (1.66) | 0.985 (1.87) | 0.944 |

## Shared knob (leave-one-signal-out): held-out bytes % (recall); 'R miss' if no knob meets R on all 6 others

| detector | ECG | NSTDB-ECG | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj |
|---|---|---|---|---|---|---|---|
| running mean/dev | 47.28 (0.993) | 46.32 (0.994) | 15.37 (1.000) | 16.80 (0.943) | 6.83 (0.946) | 9.46 (0.982) | 6.37 (0.927) |
| page-restarted running mean | 47.61 (0.997) | 47.66 (0.998) | 7.52 (0.942) | 18.38 (0.948) | 10.27 (0.981) | 14.37 (0.976) | 23.28 (0.995) |
| running mean, fixed 1-page warm-up | 47.24 (0.991) | 46.45 (0.994) | 16.46 (1.000) | 17.62 (0.946) | 7.07 (0.969) | 10.78 (0.984) | 9.88 (0.960) |
| running mean, fixed 2-page warm-up | 47.31 (0.993) | 46.38 (0.994) | 15.61 (1.000) | 17.61 (0.946) | 6.67 (0.975) | 9.79 (0.983) | 9.00 (0.963) |
| running mean, fixed 4-page warm-up | 47.32 (0.993) | 46.36 (0.994) | 15.38 (1.000) | 16.83 (0.943) | 6.46 (0.969) | 9.48 (0.982) | 6.41 (0.930) |
| PACT | 47.50 (0.995) | 46.96 (0.998) | 12.19 (0.994) | 19.36 (0.952) | 7.53 (0.958) | 11.19 (0.963) | 13.35 (0.990) |

## Shared knob, byte budget (every other signal rho <= 2): held-out recall (rho)

| detector | ECG | NSTDB-ECG | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj | mean |
|---|---|---|---|---|---|---|---|---|
| running mean/dev | 0.974 (0.98) | 0.982 (1.01) | 0.992 (1.61) | 0.953 (3.48) | 0.752 (0.76) | 0.851 (0.94) | 0.607 (0.62) | 0.873 |
| page-restarted running mean | 0.980 (0.99) | 0.988 (1.02) | 0.703 (0.74) | 0.933 (3.12) | 0.741 (0.74) | 0.761 (0.84) | 0.675 (0.70) | 0.826 |
| running mean, fixed 1-page warm-up | 0.974 (0.98) | 0.982 (1.01) | 0.992 (1.61) | 0.915 (3.14) | 0.752 (0.76) | 0.852 (0.94) | 0.647 (0.66) | 0.873 |
| running mean, fixed 2-page warm-up | 0.968 (0.97) | 0.972 (1.00) | 0.993 (1.57) | 0.941 (3.41) | 0.752 (0.76) | 0.842 (0.95) | 0.625 (0.63) | 0.870 |
| running mean, fixed 4-page warm-up | 0.974 (0.98) | 0.972 (1.00) | 0.992 (1.61) | 0.926 (2.99) | 0.752 (0.76) | 0.851 (0.94) | 0.608 (0.61) | 0.868 |
| PACT | 0.980 (0.98) | 0.990 (1.02) | 0.955 (1.18) | 0.924 (2.97) | 0.741 (0.74) | 0.756 (0.84) | 0.770 (0.78) | 0.874 |

## Paired test (per-signal knob, rho <= 2): held-out recall, baseline - PACT, over all groups (Wilcoxon, Holm)

| detector | groups | mean diff | median diff | p | p (Holm, baselines) |
|---|---|---|---|---|---|
| running mean/dev | 74 | +0.009 | +0.000 | 0.011 | 0.033 |
| page-restarted running mean | 74 | +0.002 | +0.000 | 0.72 | 0.72 |
| running mean, fixed 1-page warm-up | 74 | +0.007 | +0.000 | 0.028 | 0.056 |
| running mean, fixed 2-page warm-up | 74 | +0.011 | +0.000 | 0.0032 | 0.013 |
| running mean, fixed 4-page warm-up | 74 | +0.010 | +0.000 | 0.0022 | 0.011 |

## D0 (fixed tau per trial chosen with the truth; fixed-threshold bound only): bytes % at R95, trials meeting R95

| signal | bytes % (feasible trials, group mean) | feasible trials |
|---|---|---|
| ECG | 45.94 | 39/41 |
| NSTDB-ECG | 43.20 | 24/24 |
| Noise+inj | 8.74 | 24/24 |
| EEG+inj | 14.42 | 83/84 |
| Seismic+inj | 6.43 | 6/6 |
| Audio+inj | 7.22 | 19/20 |
| Vib+inj | 7.04 | 10/10 |
