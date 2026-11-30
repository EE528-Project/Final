# SM2 smoke: adaptive lookback (2026-11-30, exploratory)

## BirdVox (X55 exploration segments), stateful recall 0.407

| detector | recall | difference to stateful (95 % t) | minus L = 1 | pages read |
|---|---|---|---|---|
| G1 | 0.420 | +0.013 (-0.062 to +0.088) | +0.000 | 1.00 |
| Sa | 0.434 | +0.027 (-0.089 to +0.143) | +0.014 | 0.00 |
| A12 | 0.434 | +0.027 (-0.089 to +0.143) | +0.014 | 0.30 |
| A15 | 0.434 | +0.027 (-0.089 to +0.143) | +0.014 | 0.06 |
| A20 | 0.434 | +0.027 (-0.089 to +0.143) | +0.014 | 0.01 |

## Seven design signals (bytes at matched held-out recall 0.95)

| detector | ECG | NSTDB-ECG | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj | / stateful (95 % t) |
|---|---|---|---|---|---|---|---|---|
| G1 | 44.91 | 41.53 | 5.55 | 19.14 | 5.09 | 6.89 | 6.81 | 1.007 (0.93-1.09) |
| Sa | 44.89 | 42.16 | 9.45 | 20.08 | 5.16 | 8.18 | 6.99 | 1.130 (0.92-1.39) |
| A12 | 44.87 | 42.03 | 6.19 | 20.44 | 5.35 | 7.44 | 6.87 | 1.054 (0.96-1.16) |
| A15 | 44.92 | 42.08 | 6.45 | 19.23 | 5.85 | 8.04 | 6.92 | 1.078 (1.00-1.16) |
| A20 | 44.90 | 42.47 | 6.99 | 20.02 | 5.35 | 9.06 | 7.03 | 1.105 (0.97-1.26) |

**Go/no-go (fixed before running): NO-GO**
