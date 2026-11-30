# X2 report (x46snr3, R = 0.95)

Aggregation: trial -> group -> signal. Held-out values only (LOGO inside each signal, LOSO for the shared knob).
bytes = 8 M + 2 x union of 128-sample windows, % of raw. rho = bytes / bytes of the true events.

## Per-signal knob (LOGO): bytes % of raw at recall >= R (held-out recall), or 'R miss (folds)'

| detector | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj |
|---|---|---|---|---|---|
| running mean/dev | 8.83 (0.862) | 62.31 (0.950) | 35.86 (0.941) | 41.30 (0.956) | 79.79 (0.958) |
| page-restarted running mean | 21.48 (0.956) | 75.49 (0.942) [1/2 miss] | 50.18 (0.953) | 44.15 (0.954) | 79.90 (0.960) |
| running mean, 1-page lookback (page-stat start) | 8.20 (0.893) | 65.14 (0.937) [1/2 miss] | 38.86 (0.943) | 43.52 (0.954) | 79.52 (0.953) |
| running mean, 2-page lookback (page-stat start) | 8.53 (0.915) | 66.89 (0.944) [1/2 miss] | 38.86 (0.947) | 39.01 (0.944) | 79.49 (0.955) |
| page-local, backward-pass start (no extra read) | 9.74 (0.917) | 66.37 (0.935) [1/2 miss] | 50.70 (0.953) | 44.23 (0.961) | 79.99 (0.955) |

## Per-signal knob (LOGO): held-out recall at mean rho <= 2 (rho)

| detector | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj | mean |
|---|---|---|---|---|---|---|
| running mean/dev | 0.940 (2.19) | 0.458 (1.73) | 0.817 (2.02) | 0.797 (1.85) | 0.545 (1.56) | 0.712 |
| page-restarted running mean | 0.820 (2.15) | 0.496 (1.83) | 0.776 (2.28) | 0.761 (1.85) | 0.535 (1.93) | 0.678 |
| running mean, 1-page lookback (page-stat start) | 0.933 (1.96) | 0.452 (1.72) | 0.804 (1.86) | 0.794 (1.94) | 0.533 (1.68) | 0.703 |
| running mean, 2-page lookback (page-stat start) | 0.944 (2.16) | 0.450 (1.67) | 0.814 (1.96) | 0.767 (1.58) | 0.545 (1.51) | 0.704 |
| page-local, backward-pass start (no extra read) | 0.953 (2.04) | 0.490 (1.80) | 0.793 (1.77) | 0.782 (1.82) | 0.515 (1.62) | 0.707 |

## Shared knob (leave-one-signal-out): held-out bytes % (recall); 'R miss' if no knob meets R on all 6 others

| detector | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj |
|---|---|---|---|---|---|
| running mean/dev | 52.37 (0.999) | 68.99 (0.954) | 54.61 (0.969) | 77.69 (0.980) | 96.60 (0.958) |
| page-restarted running mean | R miss | 62.87 (0.942) | R miss | R miss | R miss |
| running mean, 1-page lookback (page-stat start) | 35.99 (0.994) | 59.85 (0.945) | 51.74 (0.962) | 68.86 (0.979) | 95.10 (0.953) |
| running mean, 2-page lookback (page-stat start) | 44.57 (0.998) | 61.34 (0.950) | 54.35 (0.962) | 74.41 (0.980) | 95.93 (0.955) |
| page-local, backward-pass start (no extra read) | 59.39 (0.999) | 69.51 (0.950) | 59.02 (0.962) | 80.35 (0.980) | 97.22 (0.962) |

## Shared knob, byte budget (every other signal rho <= 2): held-out recall (rho)

| detector | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj | mean |
|---|---|---|---|---|---|---|
| running mean/dev | 0.949 (1.91) | 0.633 (2.78) | 0.356 (0.37) | 0.562 (0.73) | 0.152 (0.19) | 0.530 |
| page-restarted running mean | 0.743 (1.18) | 0.701 (2.99) | 0.270 (0.28) | 0.463 (0.58) | 0.157 (0.21) | 0.467 |
| running mean, 1-page lookback (page-stat start) | 0.806 (1.24) | 0.719 (3.13) | 0.304 (0.31) | 0.552 (0.66) | 0.135 (0.16) | 0.503 |
| running mean, 2-page lookback (page-stat start) | 0.943 (1.78) | 0.702 (3.20) | 0.304 (0.31) | 0.552 (0.67) | 0.135 (0.16) | 0.527 |
| page-local, backward-pass start (no extra read) | 0.472 (0.57) | 0.775 (3.59) | 0.330 (0.34) | 0.537 (0.65) | 0.120 (0.15) | 0.447 |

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
| Noise+inj | 24.13 | 15/24 |
| EEG+inj | 44.61 | 55/84 |
| Seismic+inj | 50.50 | 6/6 |
| Audio+inj | 49.74 | 15/20 |
| Vib+inj | 75.16 | 9/10 |
