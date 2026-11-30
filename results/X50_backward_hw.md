# X50: the datapath's backward-pass start against the float model (2026-11-30, exploratory)

RBh = 02-algorithm 3.6.3 (the page's raw samples reversed and filtered from a zero history, Q.16 recursion, threshold from Sd >> 8); RB = float model of X46 (forward filter output reversed). Bytes (% of raw); ratios are geometric means over signals with 95 % t intervals.

## Scored from page 16

| detector | matched recall 0.95: bytes (geo.) | / stateful, 7 signals | / stateful, 5 injected | selected knob: / stateful, 7 signals | realized recall |
|---|---|---|---|---|---|
| stateful | 12.40 | 1.000 (1.00-1.00) | 1.000 (1.00-1.00) | 1.000 (1.00-1.00) | 0.941 |
| page-local (L = 0) | 14.90 | 1.201 (0.98-1.48) | 1.293 (0.97-1.72) | 1.236 (0.99-1.54) | 0.939 |
| lookback L = 2 | 12.28 | 0.990 (0.96-1.02) | 0.986 (0.94-1.03) | 1.039 (0.98-1.10) | 0.942 |
| backward-pass start, float model (X46) | 12.91 | 1.040 (0.96-1.13) | 1.057 (0.93-1.21) | 1.080 (0.99-1.18) | 0.942 |
| backward-pass start, datapath definition | 12.93 | 1.043 (0.96-1.13) | 1.061 (0.94-1.20) | 1.085 (0.98-1.20) | 0.941 |

Datapath / float backward start: matched recall 1.002 (0.99-1.01), selected knob 1.005 (0.98-1.03).

| detector | ECG | NSTDB-ECG | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj |
|---|---|---|---|---|---|---|---|
| stateful | 44.88 | 41.51 | 5.32 | 16.86 | 5.95 | 6.98 | 6.52 |
| page-local (L = 0) | 44.89 | 41.52 | 9.83 | 20.51 | 7.87 | 8.60 | 6.42 |
| lookback L = 2 | 44.90 | 41.53 | 5.20 | 17.63 | 5.89 | 6.55 | 6.40 |
| backward-pass start, float model (X46) | 44.88 | 41.51 | 5.73 | 21.33 | 5.88 | 6.97 | 6.39 |
| backward-pass start, datapath definition | 44.88 | 41.39 | 5.74 | 21.10 | 5.98 | 7.07 | 6.36 |

## Scored from page 0

| detector | matched recall 0.95: bytes (geo.) | / stateful, 7 signals | / stateful, 5 injected | selected knob: / stateful, 7 signals | realized recall |
|---|---|---|---|---|---|
| stateful | 12.48 | 1.000 (1.00-1.00) | 1.000 (1.00-1.00) | 1.000 (1.00-1.00) | 0.946 |
| page-local (L = 0) | 14.20 | 1.138 (0.91-1.43) | 1.199 (0.85-1.70) | 1.141 (0.94-1.39) | 0.945 |
| lookback L = 2 | 12.52 | 1.003 (0.97-1.04) | 1.004 (0.95-1.06) | 0.986 (0.96-1.01) | 0.939 |
| backward-pass start, float model (X46) | 12.51 | 1.002 (0.94-1.07) | 1.003 (0.91-1.11) | 1.027 (0.96-1.10) | 0.945 |
| backward-pass start, datapath definition | 12.50 | 1.002 (0.95-1.06) | 1.003 (0.92-1.10) | 1.042 (0.97-1.12) | 0.949 |

Datapath / float backward start: matched recall 0.999 (0.99-1.01), selected knob 1.015 (1.00-1.03).

| detector | ECG | NSTDB-ECG | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj |
|---|---|---|---|---|---|---|---|
| stateful | 44.96 | 41.89 | 5.42 | 16.45 | 5.91 | 6.68 | 7.13 |
| page-local (L = 0) | 44.95 | 41.74 | 10.38 | 18.98 | 6.26 | 7.71 | 6.53 |
| lookback L = 2 | 44.95 | 41.86 | 5.65 | 17.08 | 6.06 | 6.39 | 6.84 |
| backward-pass start, float model (X46) | 44.94 | 41.87 | 5.87 | 18.20 | 5.59 | 6.51 | 6.55 |
| backward-pass start, datapath definition | 44.94 | 41.73 | 5.81 | 17.95 | 5.64 | 6.56 | 6.59 |

