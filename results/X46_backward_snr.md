# X46: zero-read backward-pass start, SNR sensitivity, shared knob (2026-11-30)

Bytes (% of raw) at matched held-out recall 0.95 (X41 method); ratio to the stateful running mean with a 95 % t interval over signals.

## X46a: backward-pass start (main seed, seven signals)

| detector | ECG | NSTDB-ECG | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj | geo. mean | detector / stateful |
|---|---|---|---|---|---|---|---|---|---|
| stateful (converged) | 44.96 | 41.89 | 5.42 | 16.45 | 5.91 | 6.68 | 7.13 | 12.48 | 1.000 (1.00-1.00) |
| page-local (L = 0) | 44.95 | 41.74 | 10.38 | 18.98 | 6.26 | 7.71 | 6.53 | 14.20 | 1.138 (0.91-1.43) |
| lookback L = 1 | 44.96 | 41.82 | 5.71 | 18.44 | 5.08 | 6.31 | 7.85 | 12.58 | 1.008 (0.93-1.10) |
| lookback L = 2 | 44.95 | 41.86 | 5.65 | 17.08 | 6.06 | 6.39 | 6.84 | 12.52 | 1.003 (0.97-1.04) |
| page-local, backward-pass start (no extra read) | 44.94 | 41.87 | 5.87 | 18.20 | 5.59 | 6.51 | 6.55 | 12.51 | 1.002 (0.94-1.07) |

## X46b: injection SNR 3 (five injected signals)

| detector | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj | geo. mean | detector / stateful |
|---|---|---|---|---|---|---|---|
| stateful (converged) | 14.63 | - | - | 39.76 | 73.09 | 34.90 | 1.000 (1.00-1.00) |
| page-local (L = 0) | 20.73 | - | 85.36 | 45.58 | 79.78 | 42.24 | 1.210 (0.86-1.71) |
| lookback L = 1 | 14.22 | - | 86.16 | 39.47 | 75.42 | 34.85 | 0.998 (0.93-1.08) |
| lookback L = 2 | 13.86 | - | - | 39.88 | 77.22 | 34.95 | 1.001 (0.87-1.15) |

## X46b: injection SNR 8 (five injected signals)

| detector | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj | geo. mean | detector / stateful |
|---|---|---|---|---|---|---|---|
| stateful (converged) | 5.03 | 8.25 | 4.76 | 5.03 | 4.77 | 5.44 | 1.000 (1.00-1.00) |
| page-local (L = 0) | 5.69 | 8.24 | 4.72 | 5.05 | 4.78 | 5.57 | 1.024 (0.96-1.10) |
| lookback L = 1 | 4.99 | 8.71 | 4.73 | 5.09 | 4.77 | 5.49 | 1.010 (0.98-1.04) |
| lookback L = 2 | 4.99 | 8.59 | 4.73 | 5.14 | 4.78 | 5.48 | 1.009 (0.98-1.04) |

## Shared knob (leave one signal out), X37 run

| detector | held-out recall, bytes <= 2x (mean of signals) | signals meeting recall 0.95 | bytes at recall 0.95 where met (geo. mean) |
|---|---|---|---|
| stateful (converged) | 0.873 | 7 / 7 | 15.68 |
| page-local (L = 0) | 0.826 | 7 / 7 | 19.52 |
| lookback L = 1 | 0.877 | 7 / 7 | 16.32 |
| lookback L = 2 | 0.852 | 7 / 7 | 15.91 |
| lookback L = 4 | 0.865 | 7 / 7 | 13.83 |

