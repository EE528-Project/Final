# X2 report (x31, R = 0.95)

Aggregation: trial -> group -> signal. Held-out values only (LOGO inside each signal, LOSO for the shared knob).
bytes = 8 M + 2 x union of 128-sample windows, % of raw. rho = bytes / bytes of the true events.

## Per-signal knob (LOGO): bytes % of raw at recall >= R (held-out recall), or 'R miss (folds)'

| detector | ECG | NSTDB-ECG | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj |
|---|---|---|---|---|---|---|---|
| PACT | 44.79 (0.947) | 41.81 (0.953) | 5.80 (0.948) | 18.92 (0.946) | 7.53 (0.958) | 11.04 (0.954) | 6.88 (0.962) |
| PACT, HW integer | 44.81 (0.947) | 41.89 (0.955) | 5.80 (0.948) | 18.94 (0.946) | 7.53 (0.958) | 11.07 (0.954) | 6.91 (0.962) |

## Per-signal knob (LOGO): held-out recall at mean rho <= 2 (rho)

| detector | ECG | NSTDB-ECG | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj | mean |
|---|---|---|---|---|---|---|---|---|
| PACT | 0.995 (1.01) | 0.997 (1.08) | 0.993 (2.02) | 0.731 (1.83) | 0.958 (1.91) | 0.946 (1.66) | 0.985 (1.87) | 0.944 |
| PACT, HW integer | 0.996 (1.01) | 0.997 (1.08) | 0.993 (2.00) | 0.731 (1.83) | 0.958 (1.91) | 0.946 (1.67) | 0.985 (1.88) | 0.944 |

## Shared knob (leave-one-signal-out): held-out bytes % (recall); 'R miss' if no knob meets R on all 6 others

| detector | ECG | NSTDB-ECG | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj |
|---|---|---|---|---|---|---|---|
| PACT | 47.50 (0.995) | 46.96 (0.998) | 12.19 (0.994) | 19.36 (0.952) | 7.53 (0.958) | 11.19 (0.963) | 13.35 (0.990) |
| PACT, HW integer | 47.50 (0.995) | 47.01 (0.998) | 12.20 (0.994) | 19.39 (0.952) | 7.53 (0.958) | 11.22 (0.963) | 13.37 (0.990) |

## Shared knob, byte budget (every other signal rho <= 2): held-out recall (rho)

| detector | ECG | NSTDB-ECG | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj | mean |
|---|---|---|---|---|---|---|---|---|
| PACT | 0.980 (0.98) | 0.990 (1.02) | 0.955 (1.18) | 0.924 (2.97) | 0.741 (0.74) | 0.756 (0.84) | 0.770 (0.78) | 0.874 |
| PACT, HW integer | 0.980 (0.99) | 0.990 (1.02) | 0.955 (1.18) | 0.924 (2.98) | 0.741 (0.74) | 0.756 (0.84) | 0.777 (0.78) | 0.875 |

## Paired test (per-signal knob, rho <= 2): held-out recall, baseline - PACT, over all groups (Wilcoxon, Holm)

| detector | groups | mean diff | median diff | p | p (Holm, baselines) |
|---|---|---|---|---|---|
| PACT, HW integer | 74 | +0.000 | +0.000 | 0.11 | 0.11 |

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
