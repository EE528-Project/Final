# X2 report (snr3, R = 0.95)

Aggregation: trial -> group -> signal. Held-out values only (LOGO inside each signal, LOSO for the shared knob).
bytes = 8 M + 2 x union of 128-sample windows, % of raw. rho = bytes / bytes of the true events.

## Per-signal knob (LOGO): bytes % of raw at recall >= R (held-out recall), or 'R miss (folds)'

| detector | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj |
|---|---|---|---|---|---|
| fixed (query-start cal.) | R miss (3/3) | R miss (2/2) | 52.91 (0.958) | R miss (16/16) | 82.76 (0.955) |
| running mean/dev | 8.83 (0.862) | 62.31 (0.950) | 35.86 (0.941) | 41.30 (0.956) | 79.79 (0.958) |
| STA/LTA | 17.67 (0.947) | 62.68 (0.952) | 55.85 (0.971) | 71.86 (0.951) | 89.33 (0.952) |
| MAD (centred) | 21.91 (0.958) | R miss (2/2) | 54.85 (0.950) [1/6 miss] | 68.59 (0.942) [3/16 miss] | 80.36 (0.960) |
| CA-CFAR | 16.78 (0.922) | R miss (2/2) | 101.58 (0.870) [4/6 miss] | 62.51 (0.953) | 80.83 (0.947) |
| OS-CFAR | 16.45 (0.922) | R miss (2/2) | 73.26 (0.912) [3/6 miss] | 65.95 (0.953) | 81.32 (0.960) |
| PACT | 14.26 (0.939) | R miss (2/2) | 78.66 (0.926) [5/6 miss] | 63.58 (0.954) | 79.98 (0.957) |
| abl: page MAD | R miss (3/3) | R miss (2/2) | R miss (6/6) | R miss (16/16) | 80.28 (0.960) |
| abl: sliding PACT | 12.66 (0.944) | R miss (2/2) | R miss (6/6) | 63.28 (0.937) [5/16 miss] | 80.34 (0.960) |

## Per-signal knob (LOGO): held-out recall at mean rho <= 2 (rho)

| detector | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj | mean |
|---|---|---|---|---|---|---|
| fixed (query-start cal.) | 0.586 (2.38) | 0.296 (1.97) | 0.679 (1.85) | 0.456 (1.95) | 0.543 (1.41) | 0.512 |
| running mean/dev | 0.940 (2.19) | 0.458 (1.73) | 0.817 (2.02) | 0.797 (1.85) | 0.545 (1.56) | 0.712 |
| STA/LTA | 0.838 (2.19) | 0.223 (2.03) | 0.580 (2.07) | 0.635 (1.93) | 0.457 (1.94) | 0.547 |
| MAD (centred) | 0.857 (2.06) | 0.446 (1.82) | 0.686 (1.86) | 0.641 (1.85) | 0.565 (1.63) | 0.639 |
| CA-CFAR | 0.919 (2.94) | 0.534 (1.87) | 0.693 (1.85) | 0.626 (1.67) | 0.563 (1.91) | 0.667 |
| OS-CFAR | 0.865 (2.77) | 0.526 (1.86) | 0.692 (1.85) | 0.676 (2.07) | 0.565 (1.89) | 0.665 |
| PACT | 0.886 (1.99) | 0.453 (1.81) | 0.702 (1.70) | 0.630 (1.60) | 0.530 (1.53) | 0.640 |
| abl: page MAD | 0.666 (2.05) | 0.710 (3.09) | 0.675 (1.75) | 0.582 (1.63) | 0.543 (1.67) | 0.635 |
| abl: sliding PACT | 0.934 (2.14) | 0.452 (1.80) | 0.696 (1.77) | 0.650 (1.73) | 0.537 (1.54) | 0.654 |

## Shared knob (leave-one-signal-out): held-out bytes % (recall); 'R miss' if no knob meets R on all 6 others

| detector | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj |
|---|---|---|---|---|---|
| fixed (query-start cal.) | R miss | R miss | R miss | R miss | R miss |
| running mean/dev | 52.37 (0.999) | 68.99 (0.954) | 54.61 (0.969) | 77.69 (0.980) | 96.60 (0.958) |
| STA/LTA | 46.51 (0.989) | 53.34 (0.928) | 67.83 (0.994) | 79.87 (0.963) | 99.49 (0.972) |
| MAD (centred) | R miss | R miss | R miss | R miss | R miss |
| CA-CFAR | R miss | R miss | R miss | R miss | R miss |
| OS-CFAR | R miss | R miss | R miss | R miss | R miss |
| PACT | R miss | R miss | R miss | R miss | R miss |
| abl: page MAD | R miss | R miss | R miss | R miss | R miss |
| abl: sliding PACT | R miss | R miss | R miss | R miss | R miss |

## Shared knob, byte budget (every other signal rho <= 2): held-out recall (rho)

| detector | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj | mean |
|---|---|---|---|---|---|---|
| fixed (query-start cal.) | 0.193 (0.50) | 0.620 (3.37) | 0.219 (0.23) | 0.189 (0.83) | 0.090 (0.09) | 0.262 |
| running mean/dev | 0.949 (1.91) | 0.633 (2.78) | 0.356 (0.37) | 0.562 (0.73) | 0.152 (0.19) | 0.530 |
| STA/LTA | 0.573 (1.32) | 0.472 (3.15) | 0.134 (0.50) | 0.199 (0.51) | 0.058 (0.18) | 0.287 |
| MAD (centred) | 0.610 (0.82) | 0.747 (3.77) | 0.105 (0.11) | 0.206 (0.28) | 0.055 (0.06) | 0.344 |
| CA-CFAR | 0.859 (1.44) | 0.605 (3.12) | 0.380 (0.62) | 0.499 (0.66) | 0.252 (0.86) | 0.519 |
| OS-CFAR | 0.838 (1.49) | 0.719 (3.77) | 0.312 (0.57) | 0.432 (0.63) | 0.212 (0.85) | 0.502 |
| PACT | 0.747 (1.10) | 0.644 (2.77) | 0.236 (0.24) | 0.321 (0.43) | 0.182 (0.21) | 0.426 |
| abl: page MAD | 0.243 (0.42) | 0.817 (4.32) | 0.049 (0.05) | 0.103 (0.18) | 0.040 (0.04) | 0.250 |
| abl: sliding PACT | 0.768 (0.97) | 0.708 (3.20) | 0.223 (0.22) | 0.325 (0.42) | 0.175 (0.20) | 0.440 |

## Paired test (per-signal knob, rho <= 2): held-out recall, baseline - PACT, over all groups (Wilcoxon, Holm)

| detector | groups | mean diff | median diff | p | p (Holm, baselines) |
|---|---|---|---|---|---|
| fixed (query-start cal.) | 31 | -0.132 | -0.040 | 0.011 | 0.054 |
| running mean/dev | 31 | +0.116 | +0.080 | 0.00046 | 0.0027 |
| STA/LTA | 31 | -0.050 | -0.040 | 0.02 | 0.078 |
| MAD (centred) | 31 | +0.004 | +0.000 | 0.92 | 0.92 |
| CA-CFAR | 31 | +0.009 | +0.003 | 0.32 | 0.64 |
| OS-CFAR | 31 | +0.029 | +0.027 | 0.1 | 0.31 |
| abl: page MAD | 30 | -0.049 | -0.017 | 0.062 | nan |
| abl: sliding PACT | 31 | +0.015 | +0.000 | 0.12 | nan |

## D0 (fixed tau per trial chosen with the truth; fixed-threshold bound only): bytes % at R95, trials meeting R95

| signal | bytes % (feasible trials, group mean) | feasible trials |
|---|---|---|
| Noise+inj | 24.13 | 15/24 |
| EEG+inj | 44.61 | 55/84 |
| Seismic+inj | 50.50 | 6/6 |
| Audio+inj | 49.74 | 15/20 |
| Vib+inj | 75.16 | 9/10 |
