# X2 report (x37, R = 0.95)

Aggregation: trial -> group -> signal. Held-out values only (LOGO inside each signal, LOSO for the shared knob).
bytes = 8 M + 2 x union of 128-sample windows, % of raw. rho = bytes / bytes of the true events.

## Per-signal knob (LOGO): bytes % of raw at recall >= R (held-out recall), or 'R miss (folds)'

| detector | ECG | NSTDB-ECG | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj |
|---|---|---|---|---|---|---|---|
| running mean/dev | 44.64 (0.943) | 41.22 (0.935) | 5.43 (0.953) | 15.20 (0.942) | 5.11 (0.951) | 6.23 (0.947) | 7.13 (0.950) |
| running mean/dev, page-scoped events | 44.61 (0.943) | 41.23 (0.935) | 5.44 (0.953) | 15.21 (0.942) | 5.11 (0.951) | 6.24 (0.947) | 7.13 (0.950) |
| stateful baseline, page-restarted scale | 44.66 (0.944) | 41.67 (0.950) | 5.31 (0.955) | 17.47 (0.944) | 5.43 (0.947) | 6.83 (0.951) | 6.70 (0.953) |
| page-restarted baseline, stateful scale | 44.61 (0.943) | 41.22 (0.935) | 6.19 (0.958) | 15.27 (0.943) | 5.14 (0.951) | 6.47 (0.943) | 6.99 (0.950) |
| page-restarted running mean | 44.67 (0.944) | 41.63 (0.949) | 9.45 (0.944) | 16.61 (0.937) | 5.61 (0.937) | 8.00 (0.953) | 6.61 (0.955) |
| running mean, 1-page lookback (page-stat start) | 44.70 (0.945) | 41.34 (0.940) | 5.38 (0.945) | 17.15 (0.945) | 4.90 (0.941) | 6.44 (0.954) | 6.85 (0.942) |
| running mean, 2-page lookback (page-stat start) | 44.68 (0.944) | 41.33 (0.938) | 5.20 (0.941) | 15.60 (0.941) | 4.91 (0.928) | 6.19 (0.935) | 6.83 (0.948) |
| running mean, 4-page lookback (page-stat start) | 44.62 (0.943) | 41.42 (0.941) | 5.35 (0.945) | 15.41 (0.945) | 4.94 (0.941) | 6.34 (0.958) | 6.81 (0.953) |
| 1-page lookback, HW fixed point | 44.71 (0.945) | 41.36 (0.940) | 5.38 (0.945) | 17.16 (0.945) | 4.90 (0.941) | 6.45 (0.954) | 6.85 (0.942) |
| 2-page lookback, HW fixed point | 44.66 (0.944) | 41.33 (0.938) | 5.21 (0.941) | 15.61 (0.941) | 4.91 (0.928) | 6.19 (0.935) | 6.84 (0.948) |
| PACT | 44.79 (0.947) | 41.81 (0.953) | 5.80 (0.948) | 18.92 (0.946) | 7.53 (0.958) | 11.04 (0.954) | 6.88 (0.962) |

## Per-signal knob (LOGO): held-out recall at mean rho <= 2 (rho)

| detector | ECG | NSTDB-ECG | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj | mean |
|---|---|---|---|---|---|---|---|---|
| running mean/dev | 0.996 (1.01) | 0.998 (1.09) | 1.000 (1.84) | 0.780 (1.88) | 0.968 (1.73) | 0.978 (1.94) | 0.983 (1.86) | 0.957 |
| running mean/dev, page-scoped events | 0.996 (1.01) | 0.998 (1.09) | 1.000 (1.84) | 0.780 (1.88) | 0.968 (1.73) | 0.978 (1.94) | 0.983 (1.86) | 0.957 |
| stateful baseline, page-restarted scale | 0.996 (1.01) | 0.996 (1.07) | 0.996 (1.91) | 0.794 (1.89) | 0.971 (1.86) | 0.973 (1.85) | 0.977 (1.85) | 0.958 |
| page-restarted baseline, stateful scale | 0.996 (1.01) | 0.998 (1.09) | 0.991 (1.82) | 0.779 (1.89) | 0.972 (1.63) | 0.975 (1.83) | 0.982 (1.84) | 0.956 |
| page-restarted running mean | 0.996 (1.01) | 0.996 (1.07) | 0.958 (2.26) | 0.802 (1.87) | 0.978 (1.93) | 0.948 (1.87) | 0.977 (1.83) | 0.950 |
| running mean, 1-page lookback (page-stat start) | 0.996 (1.01) | 0.996 (1.07) | 0.997 (2.04) | 0.776 (1.88) | 0.981 (1.63) | 0.983 (2.07) | 0.980 (1.82) | 0.959 |
| running mean, 2-page lookback (page-stat start) | 0.996 (1.01) | 0.996 (1.07) | 0.993 (2.10) | 0.786 (1.89) | 0.988 (2.07) | 0.978 (1.69) | 0.975 (1.87) | 0.959 |
| running mean, 4-page lookback (page-stat start) | 0.996 (1.01) | 0.996 (1.07) | 0.995 (2.09) | 0.768 (1.91) | 0.966 (1.73) | 0.986 (2.05) | 0.980 (1.79) | 0.955 |
| 1-page lookback, HW fixed point | 0.996 (1.01) | 0.996 (1.07) | 0.997 (2.04) | 0.777 (1.88) | 0.981 (1.63) | 0.983 (2.07) | 0.980 (1.82) | 0.959 |
| 2-page lookback, HW fixed point | 0.996 (1.01) | 0.996 (1.07) | 0.993 (2.10) | 0.786 (1.89) | 0.988 (2.07) | 0.978 (1.69) | 0.975 (1.88) | 0.959 |
| PACT | 0.995 (1.01) | 0.997 (1.08) | 0.993 (2.02) | 0.731 (1.83) | 0.958 (1.91) | 0.946 (1.66) | 0.985 (1.87) | 0.944 |

## Shared knob (leave-one-signal-out): held-out bytes % (recall); 'R miss' if no knob meets R on all 6 others

| detector | ECG | NSTDB-ECG | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj |
|---|---|---|---|---|---|---|---|
| running mean/dev | 47.28 (0.993) | 46.32 (0.994) | 15.37 (1.000) | 16.80 (0.943) | 6.83 (0.946) | 9.46 (0.982) | 6.37 (0.927) |
| running mean/dev, page-scoped events | 47.32 (0.993) | 46.37 (0.994) | 15.37 (1.000) | 16.81 (0.943) | 6.83 (0.946) | 9.46 (0.982) | 6.37 (0.927) |
| stateful baseline, page-restarted scale | 47.27 (0.994) | 46.46 (0.997) | 14.97 (1.000) | 17.41 (0.954) | 6.06 (0.959) | 9.26 (0.974) | 8.61 (0.963) |
| page-restarted baseline, stateful scale | 47.31 (0.993) | 46.37 (0.994) | 15.98 (0.999) | 16.85 (0.945) | 6.62 (0.946) | 9.84 (0.981) | 6.35 (0.927) |
| page-restarted running mean | 47.61 (0.997) | 47.66 (0.998) | 7.52 (0.942) | 18.38 (0.948) | 10.27 (0.981) | 14.37 (0.976) | 23.28 (0.995) |
| running mean, 1-page lookback (page-stat start) | 47.46 (0.995) | 46.96 (0.997) | 10.36 (0.990) | 16.26 (0.948) | 7.05 (0.981) | 10.12 (0.982) | 11.48 (0.983) |
| running mean, 2-page lookback (page-stat start) | 47.41 (0.993) | 47.07 (0.997) | 11.48 (0.998) | 17.53 (0.954) | 6.54 (0.959) | 8.98 (0.961) | 9.79 (0.978) |
| running mean, 4-page lookback (page-stat start) | 47.32 (0.992) | 46.59 (0.997) | 8.17 (0.971) | 16.31 (0.953) | 5.78 (0.960) | 7.80 (0.981) | 7.33 (0.950) |
| 1-page lookback, HW fixed point | 47.46 (0.995) | 46.99 (0.997) | 10.37 (0.990) | 16.27 (0.948) | 7.05 (0.981) | 10.12 (0.982) | 11.51 (0.983) |
| 2-page lookback, HW fixed point | 47.42 (0.993) | 47.08 (0.997) | 11.48 (0.998) | 17.54 (0.954) | 6.54 (0.959) | 8.99 (0.961) | 9.82 (0.978) |
| PACT | 47.50 (0.995) | 46.96 (0.998) | 12.19 (0.994) | 19.36 (0.952) | 7.53 (0.958) | 11.19 (0.963) | 13.35 (0.990) |

## Shared knob, byte budget (every other signal rho <= 2): held-out recall (rho)

| detector | ECG | NSTDB-ECG | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj | mean |
|---|---|---|---|---|---|---|---|---|
| running mean/dev | 0.974 (0.98) | 0.982 (1.01) | 0.992 (1.61) | 0.953 (3.48) | 0.752 (0.76) | 0.851 (0.94) | 0.607 (0.62) | 0.873 |
| running mean/dev, page-scoped events | 0.974 (0.98) | 0.982 (1.01) | 0.992 (1.61) | 0.953 (3.48) | 0.752 (0.76) | 0.851 (0.94) | 0.607 (0.62) | 0.873 |
| stateful baseline, page-restarted scale | 0.977 (0.98) | 0.987 (1.02) | 0.996 (1.58) | 0.918 (2.88) | 0.817 (0.82) | 0.858 (0.97) | 0.680 (0.69) | 0.890 |
| page-restarted baseline, stateful scale | 0.967 (0.97) | 0.971 (1.00) | 0.990 (1.78) | 0.939 (3.13) | 0.752 (0.76) | 0.843 (0.98) | 0.607 (0.62) | 0.867 |
| page-restarted running mean | 0.980 (0.99) | 0.988 (1.02) | 0.703 (0.74) | 0.933 (3.12) | 0.741 (0.74) | 0.761 (0.84) | 0.675 (0.70) | 0.826 |
| running mean, 1-page lookback (page-stat start) | 0.975 (0.98) | 0.984 (1.02) | 0.990 (1.57) | 0.948 (3.25) | 0.752 (0.75) | 0.849 (0.94) | 0.643 (0.65) | 0.877 |
| running mean, 2-page lookback (page-stat start) | 0.975 (0.98) | 0.984 (1.02) | 0.817 (0.92) | 0.942 (3.34) | 0.752 (0.75) | 0.851 (0.94) | 0.643 (0.65) | 0.852 |
| running mean, 4-page lookback (page-stat start) | 0.975 (0.98) | 0.984 (1.02) | 0.991 (1.60) | 0.953 (3.26) | 0.752 (0.75) | 0.796 (0.89) | 0.602 (0.61) | 0.865 |
| 1-page lookback, HW fixed point | 0.975 (0.98) | 0.984 (1.02) | 0.990 (1.57) | 0.948 (3.25) | 0.752 (0.75) | 0.849 (0.94) | 0.643 (0.65) | 0.877 |
| 2-page lookback, HW fixed point | 0.975 (0.98) | 0.984 (1.02) | 0.817 (0.92) | 0.942 (3.34) | 0.752 (0.75) | 0.851 (0.94) | 0.643 (0.65) | 0.852 |
| PACT | 0.980 (0.98) | 0.990 (1.02) | 0.955 (1.18) | 0.924 (2.97) | 0.741 (0.74) | 0.756 (0.84) | 0.770 (0.78) | 0.874 |

## Paired test (per-signal knob, rho <= 2): held-out recall, baseline - PACT, over all groups (Wilcoxon, Holm)

| detector | groups | mean diff | median diff | p | p (Holm, baselines) |
|---|---|---|---|---|---|
| running mean/dev | 74 | +0.009 | +0.000 | 0.011 | 0.066 |
| running mean/dev, page-scoped events | 74 | +0.009 | +0.000 | 0.0057 | 0.046 |
| stateful baseline, page-restarted scale | 74 | +0.009 | +0.000 | 0.074 | 0.15 |
| page-restarted baseline, stateful scale | 74 | +0.009 | +0.000 | 0.041 | 0.12 |
| page-restarted running mean | 74 | +0.002 | +0.000 | 0.72 | 0.72 |
| running mean, 1-page lookback (page-stat start) | 74 | +0.011 | +0.000 | 0.0051 | 0.046 |
| running mean, 2-page lookback (page-stat start) | 74 | +0.011 | +0.000 | 0.019 | 0.097 |
| running mean, 4-page lookback (page-stat start) | 74 | +0.010 | +0.000 | 0.0049 | 0.049 |
| 1-page lookback, HW fixed point | 74 | +0.011 | +0.000 | 0.0077 | 0.054 |
| 2-page lookback, HW fixed point | 74 | +0.011 | +0.000 | 0.027 | 0.11 |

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
