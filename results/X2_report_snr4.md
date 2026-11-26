# X2 report (snr4, R = 0.95)

Aggregation: trial -> group -> signal. Held-out values only (LOGO inside each signal, LOSO for the shared knob).
bytes = 8 M + 2 x union of 128-sample windows, % of raw. rho = bytes / bytes of the true events.

## Per-signal knob (LOGO): bytes % of raw at recall >= R (held-out recall), or 'R miss (folds)'

| detector | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj |
|---|---|---|---|---|---|
| fixed (query-start cal.) | 18.61 (0.857) [2/3 miss] | 29.63 (0.940) | 21.05 (0.955) | 29.78 (0.954) | 30.65 (0.975) |
| running mean/dev | 6.29 (0.930) | 24.73 (0.948) | 8.90 (0.934) | 11.98 (0.949) | 20.26 (0.950) |
| STA/LTA | 10.37 (0.953) | 40.08 (0.951) | 31.43 (0.955) | 36.59 (0.953) | 50.39 (0.953) |
| MAD (centred) | 12.83 (0.948) | 28.08 (0.939) | 21.91 (0.958) | 36.70 (0.938) | 21.71 (0.960) |
| CA-CFAR | 7.92 (0.922) | 42.32 (0.961) | 33.19 (0.977) | 35.45 (0.951) | 29.70 (0.962) |
| OS-CFAR | 8.07 (0.919) | 32.33 (0.939) | 25.78 (0.951) | 37.25 (0.949) | 22.93 (0.955) |
| PACT | 7.94 (0.952) | 35.97 (0.951) | 28.66 (0.958) | 31.71 (0.959) | 28.70 (0.962) |
| abl: page MAD | 10.40 (0.887) [2/3 miss] | 35.57 (0.949) | 29.43 (0.967) | 42.26 (0.952) | 21.97 (0.953) |
| abl: sliding PACT | 6.91 (0.953) | 35.93 (0.953) | 31.92 (0.967) | 31.74 (0.959) | 28.79 (0.960) |

## Per-signal knob (LOGO): held-out recall at mean rho <= 2 (rho)

| detector | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj | mean |
|---|---|---|---|---|---|---|
| fixed (query-start cal.) | 0.723 (2.16) | 0.467 (1.79) | 0.845 (1.80) | 0.656 (1.84) | 0.862 (1.67) | 0.711 |
| running mean/dev | 0.985 (2.22) | 0.658 (1.86) | 0.941 (1.88) | 0.942 (1.96) | 0.875 (1.80) | 0.880 |
| STA/LTA | 0.961 (2.17) | 0.346 (2.03) | 0.794 (1.89) | 0.819 (1.94) | 0.772 (1.97) | 0.738 |
| MAD (centred) | 0.928 (2.06) | 0.841 (3.08) | 0.836 (1.87) | 0.834 (1.92) | 0.872 (1.80) | 0.862 |
| CA-CFAR | 0.966 (2.98) | 0.616 (1.72) | 0.870 (1.70) | 0.874 (2.04) | 0.860 (1.80) | 0.837 |
| OS-CFAR | 0.938 (2.71) | 0.664 (2.07) | 0.840 (1.81) | 0.729 (1.55) | 0.853 (1.77) | 0.805 |
| PACT | 0.982 (2.04) | 0.588 (1.74) | 0.827 (1.80) | 0.858 (1.61) | 0.873 (1.82) | 0.826 |
| abl: page MAD | 0.769 (2.03) | 0.839 (3.08) | 0.817 (1.88) | 0.802 (1.64) | 0.848 (1.76) | 0.815 |
| abl: sliding PACT | 0.981 (2.00) | 0.588 (1.72) | 0.843 (1.78) | 0.844 (1.54) | 0.880 (1.83) | 0.827 |

## Shared knob (leave-one-signal-out): held-out bytes % (recall); 'R miss' if no knob meets R on all 6 others

| detector | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj |
|---|---|---|---|---|---|
| fixed (query-start cal.) | 15.27 (0.882) | R miss | R miss | R miss | R miss |
| running mean/dev | 26.14 (1.000) | 29.80 (0.959) | 21.94 (0.959) | 28.22 (0.982) | 21.58 (0.927) |
| STA/LTA | 26.65 (0.993) | 35.73 (0.940) | 37.22 (0.971) | 48.23 (0.965) | 65.21 (0.978) |
| MAD (centred) | 18.43 (0.915) | 61.62 (0.971) | 21.02 (0.918) | 50.71 (0.973) | 80.89 (0.997) |
| CA-CFAR | 23.59 (0.949) | 45.94 (0.936) | 43.52 (0.990) | 50.25 (0.966) | 79.95 (0.997) |
| OS-CFAR | 19.71 (0.921) | 53.24 (0.956) | 39.77 (0.951) | 48.42 (0.973) | 68.16 (0.990) |
| PACT | 27.78 (0.996) | 32.67 (0.946) | 31.54 (0.961) | 42.20 (0.972) | 63.63 (0.992) |
| abl: page MAD | 19.78 (0.907) | R miss | R miss | R miss | R miss |
| abl: sliding PACT | 26.20 (0.996) | 40.14 (0.961) | 31.92 (0.967) | 42.20 (0.970) | 63.22 (0.992) |

## Shared knob, byte budget (every other signal rho <= 2): held-out recall (rho)

| detector | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj | mean |
|---|---|---|---|---|---|---|
| fixed (query-start cal.) | 0.290 (0.54) | 0.810 (3.16) | 0.439 (0.44) | 0.314 (0.80) | 0.225 (0.23) | 0.416 |
| running mean/dev | 0.982 (1.71) | 0.884 (3.45) | 0.587 (0.59) | 0.724 (0.85) | 0.373 (0.39) | 0.710 |
| STA/LTA | 0.741 (1.41) | 0.739 (3.33) | 0.259 (0.61) | 0.392 (0.73) | 0.203 (0.32) | 0.467 |
| MAD (centred) | 0.745 (0.93) | 0.920 (4.36) | 0.251 (0.26) | 0.371 (0.44) | 0.173 (0.18) | 0.492 |
| CA-CFAR | 0.573 (0.69) | 0.764 (3.23) | 0.500 (0.66) | 0.641 (0.75) | 0.387 (0.77) | 0.573 |
| OS-CFAR | 0.908 (1.46) | 0.847 (3.87) | 0.432 (0.63) | 0.591 (0.74) | 0.322 (0.80) | 0.620 |
| PACT | 0.868 (1.11) | 0.834 (2.92) | 0.445 (0.45) | 0.532 (0.61) | 0.420 (0.43) | 0.620 |
| abl: page MAD | 0.379 (0.53) | 0.919 (4.39) | 0.173 (0.17) | 0.234 (0.31) | 0.140 (0.14) | 0.369 |
| abl: sliding PACT | 0.873 (0.99) | 0.869 (3.32) | 0.431 (0.43) | 0.527 (0.61) | 0.412 (0.42) | 0.623 |

## Paired test (per-signal knob, rho <= 2): held-out recall, baseline - PACT, over all groups (Wilcoxon, Holm)

| detector | groups | mean diff | median diff | p | p (Holm, baselines) |
|---|---|---|---|---|---|
| fixed (query-start cal.) | 31 | -0.135 | -0.060 | 0.0062 | 0.018 |
| running mean/dev | 31 | +0.071 | +0.060 | 0.00027 | 0.0013 |
| STA/LTA | 31 | -0.057 | -0.037 | 6.3e-05 | 0.00038 |
| MAD (centred) | 30 | -0.014 | -0.010 | 0.17 | 0.34 |
| CA-CFAR | 31 | +0.015 | +0.000 | 0.27 | 0.27 |
| OS-CFAR | 31 | -0.066 | -0.047 | 0.0014 | 0.0055 |
| abl: page MAD | 30 | -0.055 | -0.020 | 0.003 | nan |
| abl: sliding PACT | 31 | -0.003 | +0.000 | 0.45 | nan |

## D0 (fixed tau per trial chosen with the truth; fixed-threshold bound only): bytes % at R95, trials meeting R95

| signal | bytes % (feasible trials, group mean) | feasible trials |
|---|---|---|
| Noise+inj | 13.53 | 22/24 |
| EEG+inj | 23.81 | 79/84 |
| Seismic+inj | 15.94 | 6/6 |
| Audio+inj | 20.46 | 20/20 |
| Vib+inj | 22.33 | 10/10 |
