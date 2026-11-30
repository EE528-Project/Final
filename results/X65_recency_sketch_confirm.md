# X65: pair-exact recency-weighted write-time sketch, confirmatory (2026-12-01)

## A. BirdVox X62 fresh segments (1,800), scored from page 16; stateful recall 0.337

| detector | budget-10x recall | minus stateful (95 % t) | interpolated recall at 10x | minus D2p, interpolated (95 % t) |
|---|---|---|---|---|
| stateful | 0.337 | +0.000 (+0.000 to +0.000) | 0.373 | -0.045 (-0.057 to -0.032) |
| stateful, page-scoped events | 0.389 | +0.052 (-0.011 to +0.116) | 0.417 | +0.000 (+0.000 to +0.000) |
| page-local, own-page start | 0.212 | -0.125 (-0.249 to -0.001) | 0.216 | -0.201 (-0.241 to -0.161) |
| lookback L = 1 | 0.348 | +0.011 (-0.062 to +0.085) | 0.395 | -0.022 (-0.049 to +0.005) |
| lookback L = 2 | 0.378 | +0.040 (-0.039 to +0.119) | 0.409 | -0.008 (-0.034 to +0.018) |
| recency-weighted sketch, 54 values | 0.327 | -0.010 (-0.134 to +0.114) | 0.364 | -0.053 (-0.117 to +0.010) |
| recency-weighted sketch, 147 values (pair-exact) | 0.367 | +0.030 (-0.041 to +0.100) | 0.406 | -0.011 (-0.025 to +0.002) |

Per unit, budget-10x recall (D2 / Sp / G1): 01: 0.23 / 0.40 / 0.36; 02: 0.30 / 0.28 / 0.29; 03: 0.38 / 0.38 / 0.42; 05: 0.35 / 0.36 / 0.38; 07: 0.33 / 0.32 / 0.24; 10: 0.44 / 0.47 / 0.41

## B. Five injected design signals, fresh injection seed (rep = 3): bytes (% of raw) at matched held-out recall 0.95, scored from page 16

| detector | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj | / stateful (95 % t) | / L = 1 |
|---|---|---|---|---|---|---|---|
| stateful (reference) | 5.54 | 16.58 | - | 6.65 | 5.82 | 1.000 (1.00-1.00) | 0.948 |
| stateful, page-scoped events | 5.30 | 16.59 | - | 6.65 | 5.83 | 0.990 (0.96-1.02) | 0.938 |
| page-local, own-page start | 7.95 | 19.19 | 5.59 | 9.47 | 6.74 | 1.286 (1.06-1.56) | 1.220 |
| lookback L = 1 | 5.74 | 19.60 | - | 6.67 | 5.87 | 1.055 (0.93-1.19) | 1.000 |
| lookback L = 2 | 5.65 | 18.38 | 4.98 | 6.82 | 5.67 | 1.031 (0.95-1.12) | 0.977 |
| recency-weighted sketch, 54 values | 11.21 | 15.10 | 4.92 | 8.63 | 5.71 | 1.237 (0.70-2.20) | 1.173 |
| recency-weighted sketch, 147 values (pair-exact) | 4.83 | 15.75 | - | 7.85 | 5.64 | 0.987 (0.81-1.21) | 0.936 |

## C. Unseen data, X49 protocol (report only)

| detector | bytes at 0.95, SVDB-ECG | bytes at 0.95, Spike-pos | bytes at 0.95, Spike-neg | budget-2x recall, SVDB-ECG | budget-2x recall, Spike-pos | budget-2x recall, Spike-neg |
|---|---|---|---|---|---|---|
| stateful | 99.38 | - | - | 0.978 | 0.706 | 0.366 |
| page-local, own-page start | 99.52 | - | - | 0.979 | 0.718 | 0.361 |
| lookback L = 1 | 99.50 | - | - | 0.981 | 0.717 | 0.355 |
| recency-weighted sketch, 54 values | 99.71 | - | - | 0.980 | 0.680 | 0.347 |
| recency-weighted sketch, 147 values (pair-exact) | 99.54 | - | - | 0.980 | 0.717 | 0.357 |

## Decisions (fixed before running)

- Feasibility (A, stateful recall >= 0.3): **met** (0.337)
- F1 (A): Sp minus stateful +0.030 (-0.041 to +0.100) -> **inconclusive**
- F2 (B): Sp / stateful 0.987 (0.81-1.21) -> **not shown**; page-local 1.286 (1.06-1.56)
