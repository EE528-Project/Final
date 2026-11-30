# X2 report (x46, R = 0.95)

Aggregation: trial -> group -> signal. Held-out values only (LOGO inside each signal, LOSO for the shared knob).
bytes = 8 M + 2 x union of 128-sample windows, % of raw. rho = bytes / bytes of the true events.

## Per-signal knob (LOGO): bytes % of raw at recall >= R (held-out recall), or 'R miss (folds)'

| detector | ECG | NSTDB-ECG | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj |
|---|---|---|---|---|---|---|---|
| running mean/dev | 44.64 (0.943) | 41.22 (0.935) | 5.43 (0.953) | 15.20 (0.942) | 5.11 (0.951) | 6.23 (0.947) | 7.13 (0.950) |
| page-restarted running mean | 44.67 (0.944) | 41.63 (0.949) | 9.45 (0.944) | 16.61 (0.937) | 5.61 (0.937) | 8.00 (0.953) | 6.61 (0.955) |
| running mean, 1-page lookback (page-stat start) | 44.70 (0.945) | 41.34 (0.940) | 5.38 (0.945) | 17.15 (0.945) | 4.90 (0.941) | 6.44 (0.954) | 6.85 (0.942) |
| running mean, 2-page lookback (page-stat start) | 44.68 (0.944) | 41.33 (0.938) | 5.20 (0.941) | 15.60 (0.941) | 4.91 (0.928) | 6.19 (0.935) | 6.83 (0.948) |
| page-local, backward-pass start (no extra read) | 44.65 (0.944) | 40.66 (0.925) | 5.40 (0.944) | 17.40 (0.948) | 5.59 (0.950) | 6.64 (0.952) | 6.55 (0.950) |

## Per-signal knob (LOGO): held-out recall at mean rho <= 2 (rho)

| detector | ECG | NSTDB-ECG | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj | mean |
|---|---|---|---|---|---|---|---|---|
| running mean/dev | 0.996 (1.01) | 0.998 (1.09) | 1.000 (1.84) | 0.780 (1.88) | 0.968 (1.73) | 0.978 (1.94) | 0.983 (1.86) | 0.957 |
| page-restarted running mean | 0.996 (1.01) | 0.996 (1.07) | 0.958 (2.26) | 0.802 (1.87) | 0.978 (1.93) | 0.948 (1.87) | 0.977 (1.83) | 0.950 |
| running mean, 1-page lookback (page-stat start) | 0.996 (1.01) | 0.996 (1.07) | 0.997 (2.04) | 0.776 (1.88) | 0.981 (1.63) | 0.983 (2.07) | 0.980 (1.82) | 0.959 |
| running mean, 2-page lookback (page-stat start) | 0.996 (1.01) | 0.996 (1.07) | 0.993 (2.10) | 0.786 (1.89) | 0.988 (2.07) | 0.978 (1.69) | 0.975 (1.87) | 0.959 |
| page-local, backward-pass start (no extra read) | 0.996 (1.02) | 0.996 (1.07) | 0.993 (2.00) | 0.794 (1.85) | 0.975 (1.81) | 0.969 (1.79) | 0.982 (1.81) | 0.958 |

## Shared knob (leave-one-signal-out): held-out bytes % (recall); 'R miss' if no knob meets R on all 6 others

| detector | ECG | NSTDB-ECG | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj |
|---|---|---|---|---|---|---|---|
| running mean/dev | 47.28 (0.993) | 46.32 (0.994) | 15.37 (1.000) | 16.80 (0.943) | 6.83 (0.946) | 9.46 (0.982) | 6.37 (0.927) |
| page-restarted running mean | 47.61 (0.997) | 47.66 (0.998) | 7.52 (0.942) | 18.38 (0.948) | 10.27 (0.981) | 14.37 (0.976) | 23.28 (0.995) |
| running mean, 1-page lookback (page-stat start) | 47.46 (0.995) | 46.96 (0.997) | 10.36 (0.990) | 16.26 (0.948) | 7.05 (0.981) | 10.12 (0.982) | 11.48 (0.983) |
| running mean, 2-page lookback (page-stat start) | 47.41 (0.993) | 47.07 (0.997) | 11.48 (0.998) | 17.53 (0.954) | 6.54 (0.959) | 8.98 (0.961) | 9.79 (0.978) |
| page-local, backward-pass start (no extra read) | 47.45 (0.996) | 46.97 (0.997) | 9.78 (0.993) | 15.54 (0.943) | 6.69 (0.975) | 9.65 (0.974) | 11.35 (0.982) |

## Shared knob, byte budget (every other signal rho <= 2): held-out recall (rho)

| detector | ECG | NSTDB-ECG | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj | mean |
|---|---|---|---|---|---|---|---|---|
| running mean/dev | 0.974 (0.98) | 0.982 (1.01) | 0.992 (1.61) | 0.953 (3.48) | 0.752 (0.76) | 0.851 (0.94) | 0.607 (0.62) | 0.873 |
| page-restarted running mean | 0.980 (0.99) | 0.988 (1.02) | 0.703 (0.74) | 0.933 (3.12) | 0.741 (0.74) | 0.761 (0.84) | 0.675 (0.70) | 0.826 |
| running mean, 1-page lookback (page-stat start) | 0.975 (0.98) | 0.984 (1.02) | 0.990 (1.57) | 0.948 (3.25) | 0.752 (0.75) | 0.849 (0.94) | 0.643 (0.65) | 0.877 |
| running mean, 2-page lookback (page-stat start) | 0.975 (0.98) | 0.984 (1.02) | 0.817 (0.92) | 0.942 (3.34) | 0.752 (0.75) | 0.851 (0.94) | 0.643 (0.65) | 0.852 |
| page-local, backward-pass start (no extra read) | 0.980 (0.99) | 0.989 (1.03) | 0.797 (0.85) | 0.943 (3.11) | 0.805 (0.80) | 0.844 (0.93) | 0.715 (0.74) | 0.868 |

## Paired test (per-signal knob, rho <= 2): held-out recall, baseline - PACT, over all groups (Wilcoxon, Holm)

| detector | groups | mean diff | median diff | p | p (Holm, baselines) |
|---|---|---|---|---|---|
| running mean/dev | 0 | +nan | +nan | nan | nan |
| page-restarted running mean | 0 | +nan | +nan | nan | nan |
| running mean, 1-page lookback (page-stat start) | 0 | +nan | +nan | nan | nan |
| running mean, 2-page lookback (page-stat start) | 0 | +nan | +nan | nan | nan |
| page-local, backward-pass start (no extra read) | 0 | +nan | +nan | nan | nan |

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
