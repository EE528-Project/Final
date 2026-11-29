# X2 report (pagereset, R = 0.95)

Aggregation: trial -> group -> signal. Held-out values only (LOGO inside each signal, LOSO for the shared knob).
bytes = 8 M + 2 x union of 128-sample windows, % of raw. rho = bytes / bytes of the true events.

## Per-signal knob (LOGO): bytes % of raw at recall >= R (held-out recall), or 'R miss (folds)'

| detector | ECG | NSTDB-ECG | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj |
|---|---|---|---|---|---|---|---|
| page-reset running mean | 44.88 (0.947) | 42.72 (0.956) | 8.38 (0.958) | 24.49 (0.950) | 6.90 (0.953) | 9.50 (0.944) | 10.28 (0.953) |
| page-reset STA/LTA | 45.25 (0.949) | 39.25 (0.865) | 15.05 (0.952) | 53.82 (0.950) | 19.91 (0.944) | 29.04 (0.946) | 33.95 (0.948) |
| page-reset MAD | 48.26 (0.988) | 45.51 (0.991) | 9.16 (0.959) | 19.13 (0.930) | 10.66 (0.958) | 13.43 (0.956) | 7.70 (0.960) |
| page-reset CA-CFAR | 44.98 (0.953) | 39.83 (0.893) | 7.79 (0.955) | 22.72 (0.957) | 8.85 (0.955) | 13.48 (0.962) | 6.56 (0.960) |
| page-reset OS-CFAR | 47.56 (0.984) | 43.49 (0.978) | 6.78 (0.908) | 19.70 (0.936) | 7.86 (0.948) | 13.18 (0.951) | 6.89 (0.947) |
| PACT | 44.79 (0.947) | 41.81 (0.953) | 5.80 (0.948) | 18.92 (0.946) | 7.53 (0.958) | 11.04 (0.954) | 6.88 (0.962) |
| abl: page MAD | 48.20 (0.989) | 45.87 (0.995) | 24.06 (0.947) | 19.13 (0.930) | 10.66 (0.958) | 20.84 (0.952) | 7.70 (0.960) |

## Per-signal knob (LOGO): held-out recall at mean rho <= 2 (rho)

| detector | ECG | NSTDB-ECG | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj | mean |
|---|---|---|---|---|---|---|---|---|
| page-reset running mean | 0.995 (1.05) | 0.997 (1.13) | 0.979 (2.09) | 0.726 (1.79) | 0.956 (1.80) | 0.949 (1.68) | 0.930 (1.69) | 0.933 |
| page-reset STA/LTA | 0.978 (1.04) | 0.982 (1.10) | 0.839 (2.22) | - | 0.898 (1.98) | 0.832 (1.95) | 0.812 (1.94) | nan |
| page-reset MAD | 0.995 (1.13) | 0.998 (1.10) | 0.957 (2.07) | 0.915 (3.05) | 0.948 (1.99) | 0.924 (1.82) | 0.970 (1.87) | 0.958 |
| page-reset CA-CFAR | 0.997 (1.66) | 0.996 (1.24) | 0.969 (3.03) | 0.714 (1.73) | 0.958 (1.77) | 0.939 (1.95) | 0.983 (1.75) | 0.937 |
| page-reset OS-CFAR | 0.997 (1.56) | 0.998 (1.47) | 0.951 (2.76) | 0.775 (2.14) | 0.964 (1.97) | 0.888 (1.62) | 0.970 (1.83) | 0.935 |
| PACT | 0.995 (1.01) | 0.997 (1.08) | 0.993 (2.02) | 0.731 (1.83) | 0.958 (1.91) | 0.946 (1.66) | 0.985 (1.87) | 0.944 |
| abl: page MAD | 0.992 (1.09) | 0.998 (1.10) | 0.850 (2.11) | 0.915 (3.05) | 0.948 (1.99) | 0.926 (1.76) | 0.970 (1.87) | 0.943 |

## Shared knob (leave-one-signal-out): held-out bytes % (recall); 'R miss' if no knob meets R on all 6 others

| detector | ECG | NSTDB-ECG | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj |
|---|---|---|---|---|---|---|---|
| page-reset running mean | 48.80 (0.996) | 48.49 (0.997) | 25.31 (1.000) | 21.24 (0.929) | 12.47 (0.984) | 21.97 (0.985) | 22.83 (0.985) |
| page-reset STA/LTA | 46.88 (0.968) | 45.34 (0.971) | 41.57 (0.967) | 35.20 (0.915) | 49.25 (0.974) | 63.75 (0.961) | 77.73 (0.962) |
| page-reset MAD | 64.74 (0.984) | 60.23 (0.993) | 11.65 (0.892) | 37.04 (0.973) | 8.41 (0.899) | 25.21 (0.980) | 34.28 (0.997) |
| page-reset CA-CFAR | 47.82 (0.993) | 47.01 (0.998) | 11.85 (0.926) | 26.00 (0.929) | 27.45 (0.977) | 36.74 (0.988) | 61.14 (1.000) |
| page-reset OS-CFAR | 58.04 (0.996) | 56.28 (0.997) | 10.94 (0.897) | 30.14 (0.959) | 12.06 (0.954) | 19.87 (0.977) | 26.30 (0.988) |
| PACT | 47.50 (0.995) | 46.96 (0.998) | 12.19 (0.994) | 19.36 (0.952) | 7.53 (0.958) | 11.19 (0.963) | 13.35 (0.990) |
| abl: page MAD | R miss | R miss | 11.65 (0.892) | R miss | R miss | R miss | R miss |

## Shared knob, byte budget (every other signal rho <= 2): held-out recall (rho)

| detector | ECG | NSTDB-ECG | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj | mean |
|---|---|---|---|---|---|---|---|---|
| page-reset running mean | 0.974 (0.98) | 0.971 (1.01) | 0.930 (1.49) | 0.852 (2.76) | 0.641 (0.72) | 0.770 (0.92) | 0.538 (0.56) | 0.811 |
| page-reset STA/LTA | - | - | - | 0.527 (2.35) | - | - | - | nan |
| page-reset MAD | 0.990 (1.05) | 0.995 (1.08) | 0.838 (1.02) | 0.951 (3.95) | 0.369 (0.38) | 0.500 (0.56) | 0.338 (0.34) | 0.712 |
| page-reset CA-CFAR | 0.952 (0.95) | 0.892 (0.91) | 0.732 (0.83) | 0.848 (3.11) | 0.737 (0.75) | 0.802 (0.92) | 0.815 (0.91) | 0.826 |
| page-reset OS-CFAR | 0.980 (1.08) | 0.979 (1.11) | 0.947 (1.48) | 0.918 (3.76) | 0.552 (0.73) | 0.719 (0.86) | 0.533 (0.99) | 0.804 |
| PACT | 0.980 (0.98) | 0.990 (1.02) | 0.955 (1.18) | 0.924 (2.97) | 0.741 (0.74) | 0.756 (0.84) | 0.770 (0.78) | 0.874 |
| abl: page MAD | 0.991 (1.04) | 0.996 (1.07) | 0.460 (0.57) | 0.951 (3.95) | 0.279 (0.28) | 0.329 (0.39) | 0.278 (0.28) | 0.612 |

## Paired test (per-signal knob, rho <= 2): held-out recall, baseline - PACT, over all groups (Wilcoxon, Holm)

| detector | groups | mean diff | median diff | p | p (Holm, baselines) |
|---|---|---|---|---|---|
| page-reset running mean | 74 | -0.003 | +0.000 | 0.16 | 0.32 |
| page-reset STA/LTA | 71 | -0.055 | -0.025 | 9.2e-13 | 4.6e-12 |
| page-reset MAD | 73 | -0.008 | +0.000 | 0.0098 | 0.029 |
| page-reset CA-CFAR | 74 | -0.002 | +0.000 | 0.4 | 0.4 |
| page-reset OS-CFAR | 74 | -0.013 | +0.000 | 0.0041 | 0.017 |
| abl: page MAD | 73 | -0.013 | +0.000 | 0.0023 | nan |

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
