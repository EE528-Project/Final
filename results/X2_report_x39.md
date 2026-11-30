# X2 report (x39, R = 0.95)

Aggregation: trial -> group -> signal. Held-out values only (LOGO inside each signal, LOSO for the shared knob).
bytes = 8 M + 2 x union of 128-sample windows, % of raw. rho = bytes / bytes of the true events.

## Per-signal knob (LOGO): bytes % of raw at recall >= R (held-out recall), or 'R miss (folds)'

| detector | ECG | NSTDB-ECG | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj |
|---|---|---|---|---|---|---|---|
| page-restarted running mean | 44.67 (0.944) | 41.63 (0.949) | 9.45 (0.944) | 16.61 (0.937) | 5.61 (0.937) | 8.00 (0.953) | 6.61 (0.955) |
| running mean, 2-page lookback (page-stat start) | 44.68 (0.944) | 41.33 (0.938) | 5.20 (0.941) | 15.60 (0.941) | 4.91 (0.928) | 6.19 (0.935) | 6.83 (0.948) |
| running mean, restart every 2 pages | 44.70 (0.945) | 41.22 (0.937) | 6.95 (0.942) | 16.54 (0.943) | 5.28 (0.936) | 7.56 (0.937) | 6.99 (0.953) |
| running mean, restart every 3 pages | 44.58 (0.942) | 41.31 (0.938) | 6.60 (0.954) | 16.40 (0.936) | 5.63 (0.949) | 6.81 (0.959) | 6.89 (0.955) |
| running mean, restart every 5 pages | 44.61 (0.943) | 41.35 (0.940) | 6.32 (0.949) | 16.94 (0.940) | 5.46 (0.940) | 6.89 (0.951) | 6.79 (0.942) |

## Per-signal knob (LOGO): held-out recall at mean rho <= 2 (rho)

| detector | ECG | NSTDB-ECG | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj | mean |
|---|---|---|---|---|---|---|---|---|
| page-restarted running mean | 0.996 (1.01) | 0.996 (1.07) | 0.958 (2.26) | 0.802 (1.87) | 0.978 (1.93) | 0.948 (1.87) | 0.977 (1.83) | 0.950 |
| running mean, 2-page lookback (page-stat start) | 0.996 (1.01) | 0.996 (1.07) | 0.993 (2.10) | 0.786 (1.89) | 0.988 (2.07) | 0.978 (1.69) | 0.975 (1.87) | 0.959 |
| running mean, restart every 2 pages | 0.996 (1.01) | 0.996 (1.07) | 0.959 (2.02) | 0.773 (1.84) | 0.978 (1.83) | 0.959 (1.71) | 0.980 (1.84) | 0.949 |
| running mean, restart every 3 pages | 0.996 (1.01) | 0.996 (1.07) | 0.981 (2.08) | 0.780 (1.90) | 0.978 (2.04) | 0.975 (2.02) | 0.980 (1.82) | 0.955 |
| running mean, restart every 5 pages | 0.996 (1.01) | 0.996 (1.07) | 0.985 (2.20) | 0.783 (1.88) | 0.972 (1.52) | 0.964 (1.74) | 0.980 (1.86) | 0.954 |

## Shared knob (leave-one-signal-out): held-out bytes % (recall); 'R miss' if no knob meets R on all 6 others

| detector | ECG | NSTDB-ECG | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj |
|---|---|---|---|---|---|---|---|
| page-restarted running mean | 47.61 (0.997) | 47.66 (0.998) | 7.52 (0.942) | 18.38 (0.948) | 10.27 (0.981) | 14.37 (0.976) | 23.28 (0.995) |
| running mean, 2-page lookback (page-stat start) | 47.41 (0.993) | 47.07 (0.997) | 11.48 (0.998) | 17.53 (0.954) | 6.54 (0.959) | 8.98 (0.961) | 9.79 (0.978) |
| running mean, restart every 2 pages | 47.41 (0.996) | 46.97 (0.997) | 14.38 (0.990) | 17.02 (0.949) | 6.96 (0.975) | 11.20 (0.976) | 16.01 (0.988) |
| running mean, restart every 3 pages | 47.44 (0.995) | 47.02 (0.997) | 10.21 (0.972) | 17.96 (0.953) | 6.64 (0.969) | 9.95 (0.975) | 10.77 (0.973) |
| running mean, restart every 5 pages | 47.49 (0.995) | 46.98 (0.998) | 12.48 (0.974) | 16.36 (0.947) | 7.65 (0.964) | 10.92 (0.978) | 13.02 (0.983) |

## Shared knob, byte budget (every other signal rho <= 2): held-out recall (rho)

| detector | ECG | NSTDB-ECG | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj | mean |
|---|---|---|---|---|---|---|---|---|
| page-restarted running mean | 0.980 (0.99) | 0.988 (1.02) | 0.703 (0.74) | 0.933 (3.12) | 0.741 (0.74) | 0.761 (0.84) | 0.675 (0.70) | 0.826 |
| running mean, 2-page lookback (page-stat start) | 0.975 (0.98) | 0.984 (1.02) | 0.817 (0.92) | 0.942 (3.34) | 0.752 (0.75) | 0.851 (0.94) | 0.643 (0.65) | 0.852 |
| running mean, restart every 2 pages | 0.979 (0.98) | 0.990 (1.03) | 0.862 (1.04) | 0.923 (3.29) | 0.775 (0.77) | 0.794 (0.88) | 0.608 (0.62) | 0.847 |
| running mean, restart every 3 pages | 0.980 (0.99) | 0.990 (1.03) | 0.905 (1.19) | 0.934 (3.29) | 0.795 (0.80) | 0.838 (0.95) | 0.722 (0.75) | 0.880 |
| running mean, restart every 5 pages | 0.974 (0.98) | 0.987 (1.02) | 0.923 (1.26) | 0.937 (3.31) | 0.739 (0.74) | 0.818 (0.91) | 0.628 (0.64) | 0.858 |

## Paired test (per-signal knob, rho <= 2): held-out recall, baseline - PACT, over all groups (Wilcoxon, Holm)

| detector | groups | mean diff | median diff | p | p (Holm, baselines) |
|---|---|---|---|---|---|
| page-restarted running mean | 0 | +nan | +nan | nan | nan |
| running mean, 2-page lookback (page-stat start) | 0 | +nan | +nan | nan | nan |
| running mean, restart every 2 pages | 0 | +nan | +nan | nan | nan |
| running mean, restart every 3 pages | 0 | +nan | +nan | nan | nan |
| running mean, restart every 5 pages | 0 | +nan | +nan | nan | nan |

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
