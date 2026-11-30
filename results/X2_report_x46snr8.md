# X2 report (x46snr8, R = 0.95)

Aggregation: trial -> group -> signal. Held-out values only (LOGO inside each signal, LOSO for the shared knob).
bytes = 8 M + 2 x union of 128-sample windows, % of raw. rho = bytes / bytes of the true events.

## Per-signal knob (LOGO): bytes % of raw at recall >= R (held-out recall), or 'R miss (folds)'

| detector | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj |
|---|---|---|---|---|---|
| running mean/dev | 4.93 (0.955) | 7.96 (0.941) | 4.88 (0.977) | 4.98 (0.942) | 4.84 (0.963) |
| page-restarted running mean | 5.30 (0.949) | 8.33 (0.952) | 4.70 (0.945) | 5.05 (0.949) | 4.83 (0.960) |
| running mean, 1-page lookback (page-stat start) | 5.02 (0.955) | 8.62 (0.948) | 4.83 (0.970) | 4.96 (0.938) | 4.79 (0.953) |
| running mean, 2-page lookback (page-stat start) | 5.07 (0.954) | 8.38 (0.946) | 4.84 (0.974) | 4.91 (0.929) | 4.74 (0.943) |
| page-local, backward-pass start (no extra read) | 4.83 (0.948) | 8.41 (0.950) | 4.81 (0.968) | 4.98 (0.938) | 4.73 (0.942) |

## Per-signal knob (LOGO): held-out recall at mean rho <= 2 (rho)

| detector | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj | mean |
|---|---|---|---|---|---|---|
| running mean/dev | 1.000 (1.09) | 0.960 (2.00) | 0.994 (1.02) | 0.994 (1.21) | 0.998 (1.00) | 0.989 |
| page-restarted running mean | 0.992 (2.08) | 0.957 (1.96) | 0.993 (1.00) | 0.995 (1.93) | 0.998 (1.00) | 0.987 |
| running mean, 1-page lookback (page-stat start) | 0.999 (1.40) | 0.943 (1.94) | 0.990 (1.00) | 0.992 (1.30) | 0.998 (1.01) | 0.985 |
| running mean, 2-page lookback (page-stat start) | 0.999 (1.26) | 0.951 (1.95) | 0.990 (0.99) | 0.989 (1.36) | 0.998 (1.00) | 0.986 |
| page-local, backward-pass start (no extra read) | 0.999 (1.25) | 0.953 (1.95) | 0.994 (0.99) | 0.995 (1.43) | 0.998 (1.00) | 0.988 |

## Shared knob (leave-one-signal-out): held-out bytes % (recall); 'R miss' if no knob meets R on all 6 others

| detector | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj |
|---|---|---|---|---|---|
| running mean/dev | 6.11 (1.000) | 8.22 (0.936) | 4.71 (0.938) | 5.45 (0.979) | 4.98 (0.993) |
| page-restarted running mean | 4.67 (0.916) | 9.13 (0.942) | 4.84 (0.974) | 5.15 (0.964) | 5.04 (0.995) |
| running mean, 1-page lookback (page-stat start) | 5.49 (0.986) | 7.77 (0.936) | 4.91 (0.988) | 5.27 (0.979) | 4.93 (0.980) |
| running mean, 2-page lookback (page-stat start) | 5.53 (0.997) | 8.18 (0.934) | 4.86 (0.978) | 5.26 (0.975) | 4.83 (0.960) |
| page-local, backward-pass start (no extra read) | 5.25 (0.990) | 7.48 (0.938) | 4.78 (0.962) | 5.18 (0.968) | 4.90 (0.975) |

## Shared knob, byte budget (every other signal rho <= 2): held-out recall (rho)

| detector | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj | mean |
|---|---|---|---|---|---|---|
| running mean/dev | 1.000 (1.44) | 0.992 (3.07) | 0.988 (1.01) | 0.992 (1.09) | 0.992 (0.99) | 0.993 |
| page-restarted running mean | 0.942 (1.00) | 0.990 (3.07) | 0.990 (0.99) | 0.974 (1.05) | 0.998 (1.02) | 0.979 |
| running mean, 1-page lookback (page-stat start) | 0.990 (1.18) | 0.994 (3.17) | 0.994 (0.99) | 0.986 (1.08) | 0.997 (1.01) | 0.992 |
| running mean, 2-page lookback (page-stat start) | 0.998 (1.23) | 0.991 (2.65) | 0.994 (0.99) | 0.992 (1.08) | 0.997 (1.00) | 0.994 |
| page-local, backward-pass start (no extra read) | 0.995 (1.15) | 0.993 (3.03) | 0.994 (0.99) | 0.985 (1.07) | 0.993 (1.01) | 0.992 |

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
| Noise+inj | 5.24 | 24/24 |
| EEG+inj | 6.83 | 84/84 |
| Seismic+inj | 4.97 | 6/6 |
| Audio+inj | 5.26 | 20/20 |
| Vib+inj | 4.98 | 10/10 |
