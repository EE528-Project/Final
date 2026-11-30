# SM5 smoke: recency-weighted write-time sketch (2026-12-01, exploratory)

## BirdVox (X55 exploration segments, 360), budget-10x held-out recall, stateful 0.407

| detector | recall | difference to stateful (95 % t) | minus L = 1 | minus exact-state ceiling (D2p) |
|---|---|---|---|---|
| stateful, page-scoped events (exact-state ceiling) | 0.431 | +0.024 (-0.013 to +0.061) | +0.011 | +0.000 |
| page-local, own-page start | 0.220 | -0.187 (-0.282 to -0.093) | -0.201 | -0.212 |
| lookback L = 1 | 0.420 | +0.013 (-0.062 to +0.088) | +0.000 | -0.011 |
| lookback L = 2 | 0.453 | +0.046 (-0.017 to +0.109) | +0.033 | +0.022 |
| stored 17-value page sketch (X62) | 0.434 | +0.027 (-0.089 to +0.143) | +0.014 | +0.003 |
| recency-weighted sketch, 54 values | 0.438 | +0.031 (-0.088 to +0.150) | +0.018 | +0.007 |
| recency-weighted sketch, 147 values (pair-exact) | 0.406 | -0.001 (-0.029 to +0.026) | -0.014 | -0.026 |

Per unit (held-out recall): 01: D2 0.24, G1 0.24, Sr 0.32, Sp 0.24; 02: D2 0.40, G1 0.42, Sr 0.38, Sp 0.38; 03: D2 0.51, G1 0.46, Sr 0.54, Sp 0.49; 05: D2 0.55, G1 0.68, Sr 0.77, Sp 0.59; 07: D2 0.31, G1 0.26, Sr 0.24, Sp 0.31; 10: D2 0.43, G1 0.46, Sr 0.37, Sp 0.43

## Seven design signals (bytes in % of raw at matched held-out recall 0.95, scored from page 16)

| detector | ECG | NSTDB-ECG | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj | / stateful (95 % t) | / L = 1 (95 % t) |
|---|---|---|---|---|---|---|---|---|---|
| stateful (reference) | 44.88 | 41.51 | 5.32 | 16.86 | 5.95 | 6.98 | 6.52 | 1.000 (1.00-1.00) | 0.993 (0.92-1.08) |
| stateful, page-scoped events (exact-state ceiling) | 44.89 | 41.52 | 5.33 | 16.80 | 5.95 | 6.98 | 6.52 | 1.000 (1.00-1.00) | 0.993 (0.92-1.08) |
| lookback L = 1 | 44.91 | 41.53 | 5.55 | 19.14 | 5.09 | 6.89 | 6.81 | 1.007 (0.93-1.09) | 1.000 (1.00-1.00) |
| stored 17-value page sketch (X62) | 44.89 | 42.16 | 9.45 | 20.08 | 5.16 | 8.18 | 6.99 | 1.130 (0.92-1.39) | 1.122 (0.94-1.34) |
| recency-weighted sketch, 54 values | 44.90 | 42.17 | 10.24 | 15.76 | 5.81 | 7.64 | 6.04 | 1.089 (0.86-1.38) | 1.082 (0.85-1.38) |
| recency-weighted sketch, 147 values (pair-exact) | 44.88 | 42.17 | 5.05 | 15.48 | 6.17 | 7.39 | 6.49 | 0.996 (0.95-1.04) | 0.989 (0.88-1.11) |

## Cost (report only)

| start | values stored per page | multiplies per written sample |
|---|---|---|
| stored 17-value page sketch (X62) | 17 | 16 (at page end: 16 lags x 2,048) |
| recency-weighted sketch, 54 values | 54 | 48 |
| recency-weighted sketch, 147 values (pair-exact) | 147 | 144 |

Feasibility (BirdVox stateful recall >= 0.3): met (0.407).

Criteria: Sr: BirdVox minus L = 1 +0.018 (>= -0.03), design / L = 1 1.082 (<= 1.03); Sp: BirdVox minus L = 1 -0.014 (>= -0.03), design / L = 1 0.989 (<= 1.03).

**Go/no-go (fixed before running): GO (Sp)**
