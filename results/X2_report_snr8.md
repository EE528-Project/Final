# X2 report (snr8, R = 0.95)

Aggregation: trial -> group -> signal. Held-out values only (LOGO inside each signal, LOSO for the shared knob).
bytes = 8 M + 2 x union of 128-sample windows, % of raw. rho = bytes / bytes of the true events.

## Per-signal knob (LOGO): bytes % of raw at recall >= R (held-out recall), or 'R miss (folds)'

| detector | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj |
|---|---|---|---|---|---|
| fixed (query-start cal.) | 13.26 (0.951) | 9.69 (0.930) | 4.57 (0.917) | 6.33 (0.952) | 4.84 (0.965) |
| running mean/dev | 4.93 (0.955) | 7.96 (0.941) | 4.88 (0.977) | 4.98 (0.942) | 4.84 (0.963) |
| STA/LTA | 6.29 (0.987) | 13.79 (0.955) | 5.74 (0.951) | 6.07 (0.950) | 4.87 (0.952) |
| MAD (centred) | 5.71 (0.948) | 10.73 (0.943) | 4.78 (0.960) | 5.15 (0.934) | 4.79 (0.953) |
| CA-CFAR | 5.49 (0.957) | 8.78 (0.949) | 4.68 (0.937) | 5.01 (0.930) | 4.82 (0.958) |
| OS-CFAR | 5.80 (0.943) | 9.90 (0.930) | 4.78 (0.954) | 5.11 (0.951) | 4.74 (0.943) |
| PACT | 4.99 (0.971) | 9.02 (0.942) | 4.74 (0.954) | 5.08 (0.952) | 4.85 (0.965) |
| abl: page MAD | 10.56 (0.938) | 10.56 (0.949) | 4.72 (0.947) | 5.27 (0.953) | 4.81 (0.957) |
| abl: sliding PACT | 4.87 (0.970) | 8.92 (0.941) | 4.77 (0.957) | 5.07 (0.954) | 4.78 (0.952) |

## Per-signal knob (LOGO): held-out recall at mean rho <= 2 (rho)

| detector | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj | mean |
|---|---|---|---|---|---|---|
| fixed (query-start cal.) | 0.946 (2.15) | 0.960 (1.95) | 0.997 (1.03) | 0.994 (1.97) | 0.997 (1.01) | 0.978 |
| running mean/dev | 1.000 (1.09) | 0.960 (2.00) | 0.994 (1.02) | 0.994 (1.21) | 0.998 (1.00) | 0.989 |
| STA/LTA | 0.991 (1.80) | 0.854 (2.41) | 1.000 (1.29) | 0.990 (1.81) | 0.997 (1.44) | 0.966 |
| MAD (centred) | 0.988 (2.11) | 0.994 (3.12) | 1.000 (1.00) | 0.994 (1.76) | 0.998 (1.00) | 0.995 |
| CA-CFAR | 0.995 (2.79) | 0.950 (1.87) | 0.993 (1.10) | 0.989 (1.64) | 0.998 (1.01) | 0.985 |
| OS-CFAR | 0.989 (1.91) | 0.917 (2.21) | 0.997 (1.04) | 0.994 (1.79) | 0.998 (1.00) | 0.979 |
| PACT | 0.998 (1.92) | 0.937 (1.89) | 1.000 (1.11) | 0.994 (1.65) | 1.000 (1.00) | 0.986 |
| abl: page MAD | 0.950 (2.20) | 0.993 (3.11) | 0.993 (1.63) | 0.991 (1.82) | 0.998 (1.00) | 0.985 |
| abl: sliding PACT | 0.998 (1.66) | 0.933 (1.87) | 0.993 (1.09) | 0.989 (1.53) | 1.000 (1.00) | 0.983 |

## Shared knob (leave-one-signal-out): held-out bytes % (recall); 'R miss' if no knob meets R on all 6 others

| detector | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj |
|---|---|---|---|---|---|
| fixed (query-start cal.) | 5.41 (0.839) | 20.54 (0.998) | 12.27 (1.000) | 13.89 (0.998) | 11.42 (1.000) |
| running mean/dev | 6.11 (1.000) | 8.22 (0.936) | 4.71 (0.938) | 5.45 (0.979) | 4.98 (0.993) |
| STA/LTA | 7.19 (0.995) | 11.65 (0.892) | 5.99 (0.990) | 6.44 (0.980) | 6.04 (0.998) |
| MAD (centred) | 5.43 (0.878) | 14.86 (0.979) | 4.64 (0.928) | 5.90 (0.977) | 5.51 (0.998) |
| CA-CFAR | 4.79 (0.910) | 10.28 (0.922) | 5.58 (1.000) | 6.27 (0.985) | 6.81 (1.000) |
| OS-CFAR | 5.32 (0.888) | 13.26 (0.963) | 4.70 (0.938) | 5.61 (0.978) | 5.31 (0.995) |
| PACT | 5.53 (0.995) | 9.17 (0.957) | 4.81 (0.967) | 5.07 (0.952) | 5.00 (0.998) |
| abl: page MAD | 5.84 (0.874) | 22.20 (0.995) | 6.70 (0.997) | 9.13 (0.991) | 10.33 (1.000) |
| abl: sliding PACT | 5.18 (0.991) | 9.06 (0.955) | 4.86 (0.977) | 5.07 (0.954) | 5.00 (0.998) |

## Shared knob, byte budget (every other signal rho <= 2): held-out recall (rho)

| detector | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj | mean |
|---|---|---|---|---|---|---|
| fixed (query-start cal.) | 0.818 (1.02) | 0.996 (3.04) | 0.993 (0.99) | 0.946 (1.21) | 0.995 (0.99) | 0.950 |
| running mean/dev | 1.000 (1.44) | 0.992 (3.07) | 0.988 (1.01) | 0.992 (1.09) | 0.992 (0.99) | 0.993 |
| STA/LTA | - | 0.988 (3.46) | - | - | - | nan |
| MAD (centred) | 0.946 (1.06) | 0.997 (4.53) | 0.728 (0.73) | 0.869 (0.92) | 0.937 (0.94) | 0.895 |
| CA-CFAR | 0.910 (0.96) | 0.970 (3.29) | 0.993 (0.99) | 0.951 (1.02) | 1.000 (1.02) | 0.965 |
| OS-CFAR | 0.778 (0.80) | 0.988 (3.97) | 0.863 (0.86) | 0.919 (0.96) | 0.967 (0.97) | 0.903 |
| PACT | 0.996 (1.14) | 0.993 (3.33) | 0.977 (0.98) | 0.963 (1.03) | 1.000 (1.00) | 0.986 |
| abl: page MAD | 0.716 (0.80) | 0.995 (3.97) | 0.749 (0.75) | 0.795 (0.85) | 0.943 (0.95) | 0.840 |
| abl: sliding PACT | 0.994 (1.06) | 0.993 (3.31) | 0.987 (0.99) | 0.964 (1.03) | 0.998 (1.00) | 0.987 |

## Paired test (per-signal knob, rho <= 2): held-out recall, baseline - PACT, over all groups (Wilcoxon, Holm)

| detector | groups | mean diff | median diff | p | p (Holm, baselines) |
|---|---|---|---|---|---|
| fixed (query-start cal.) | 31 | -0.005 | +0.000 | 0.21 | 0.64 |
| running mean/dev | 31 | +0.000 | +0.000 | 0.68 | 0.68 |
| STA/LTA | 30 | -0.008 | +0.000 | 0.05 | 0.3 |
| MAD (centred) | 30 | -0.001 | +0.000 | 0.53 | 1 |
| CA-CFAR | 31 | -0.004 | +0.000 | 0.092 | 0.46 |
| OS-CFAR | 31 | -0.003 | +0.000 | 0.1 | 0.41 |
| abl: page MAD | 30 | -0.008 | +0.000 | 0.05 | nan |
| abl: sliding PACT | 31 | -0.004 | +0.000 | 0.043 | nan |

## D0 (fixed tau per trial chosen with the truth; fixed-threshold bound only): bytes % at R95, trials meeting R95

| signal | bytes % (feasible trials, group mean) | feasible trials |
|---|---|---|
| Noise+inj | 5.24 | 24/24 |
| EEG+inj | 6.83 | 84/84 |
| Seismic+inj | 4.97 | 6/6 |
| Audio+inj | 5.26 | 20/20 |
| Vib+inj | 4.98 | 10/10 |
