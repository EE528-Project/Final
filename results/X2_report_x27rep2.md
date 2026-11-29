# X2 report (x27rep2, R = 0.95)

Aggregation: trial -> group -> signal. Held-out values only (LOGO inside each signal, LOSO for the shared knob).
bytes = 8 M + 2 x union of 128-sample windows, % of raw. rho = bytes / bytes of the true events.

## Per-signal knob (LOGO): bytes % of raw at recall >= R (held-out recall), or 'R miss (folds)'

| detector | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj |
|---|---|---|---|---|---|
| running mean/dev | 5.43 (0.950) | 14.48 (0.946) | 5.10 (0.940) | 6.87 (0.938) | 6.29 (0.945) |
| page-reset running mean | 7.42 (0.947) | 25.34 (0.956) | 7.87 (0.946) | 9.94 (0.944) | 10.37 (0.957) |
| page-reset running mean, page-stat init | 9.46 (0.959) | 16.39 (0.954) | 5.57 (0.951) | 9.67 (0.951) | 6.26 (0.953) |
| PACT, one candidate | 23.32 (0.952) | 17.39 (0.947) | 6.63 (0.958) | 15.75 (0.952) | 6.33 (0.957) |
| PACT | 6.04 (0.945) | 17.70 (0.950) | 6.63 (0.958) | 11.13 (0.958) | 6.35 (0.957) |

## Per-signal knob (LOGO): held-out recall at mean rho <= 2 (rho)

| detector | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj | mean |
|---|---|---|---|---|---|---|
| running mean/dev | 0.994 (1.77) | 0.783 (1.88) | 0.984 (1.78) | 0.981 (1.93) | 0.980 (1.87) | 0.944 |
| page-reset running mean | 0.980 (2.04) | 0.724 (1.78) | 0.962 (1.87) | 0.946 (1.67) | 0.937 (1.85) | 0.910 |
| page-reset running mean, page-stat init | 0.960 (2.21) | 0.817 (1.89) | 0.987 (1.87) | 0.959 (1.92) | 0.967 (1.75) | 0.938 |
| PACT, one candidate | 0.872 (1.97) | 0.754 (1.86) | 0.983 (1.91) | 0.922 (1.69) | 0.970 (1.83) | 0.900 |
| PACT | 0.982 (1.90) | 0.742 (1.83) | 0.983 (1.91) | 0.938 (1.64) | 0.973 (1.87) | 0.924 |

## Shared knob (leave-one-signal-out): held-out bytes % (recall); 'R miss' if no knob meets R on all 6 others

| detector | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj |
|---|---|---|---|---|---|
| running mean/dev | 13.13 (1.000) | 15.65 (0.956) | 5.56 (0.988) | 7.51 (0.963) | 6.54 (0.952) |
| page-reset running mean | 21.01 (0.999) | 21.27 (0.934) | 9.29 (0.962) | 15.29 (0.973) | 14.76 (0.963) |
| page-reset running mean, page-stat init | 11.19 (0.975) | 18.39 (0.954) | 6.57 (0.968) | 9.82 (0.962) | 11.21 (0.972) |
| PACT, one candidate | 10.14 (0.889) | 38.88 (0.984) | 30.88 (1.000) | 39.36 (0.984) | 62.89 (1.000) |
| PACT | 12.16 (0.991) | 19.35 (0.960) | 7.53 (0.983) | 11.13 (0.958) | 13.12 (0.992) |

## Shared knob, byte budget (every other signal rho <= 2): held-out recall (rho)

| detector | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj | mean |
|---|---|---|---|---|---|---|
| running mean/dev | 0.996 (1.60) | 0.932 (2.99) | 0.779 (0.78) | 0.834 (0.93) | 0.657 (0.68) | 0.840 |
| page-reset running mean | 0.927 (1.50) | 0.856 (2.75) | 0.619 (0.69) | 0.779 (0.93) | 0.527 (0.55) | 0.742 |
| page-reset running mean, page-stat init | 0.743 (0.84) | 0.937 (3.12) | 0.764 (0.77) | 0.809 (0.89) | 0.677 (0.70) | 0.786 |
| PACT, one candidate | 0.602 (0.70) | 0.943 (3.30) | 0.726 (0.73) | 0.672 (0.75) | 0.780 (0.79) | 0.745 |
| PACT | 0.930 (1.11) | 0.929 (2.97) | 0.632 (0.63) | 0.708 (0.78) | 0.692 (0.69) | 0.778 |

## Paired test (per-signal knob, rho <= 2): held-out recall, baseline - PACT, over all groups (Wilcoxon, Holm)

| detector | groups | mean diff | median diff | p | p (Holm, baselines) |
|---|---|---|---|---|---|
| running mean/dev | 31 | +0.027 | +0.020 | 0.0013 | 0.005 |
| page-reset running mean | 31 | -0.006 | -0.007 | 0.42 | 0.42 |
| page-reset running mean, page-stat init | 31 | +0.014 | +0.000 | 0.076 | 0.15 |
| PACT, one candidate | 31 | -0.018 | +0.000 | 0.074 | 0.22 |

## D0 (fixed tau per trial chosen with the truth; fixed-threshold bound only): bytes % at R95, trials meeting R95

| signal | bytes % (feasible trials, group mean) | feasible trials |
|---|---|---|
| Noise+inj | 10.10 | 22/24 |
| EEG+inj | 14.88 | 84/84 |
| Seismic+inj | 5.79 | 6/6 |
| Audio+inj | 8.46 | 20/20 |
| Vib+inj | 7.00 | 10/10 |
