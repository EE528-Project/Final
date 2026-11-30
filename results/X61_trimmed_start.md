# X61: block-trimmed own-page start (2026-11-30, confirmatory)

## A. BirdVox (X55 segments, scored from page 16, budget-10x held-out recall, 6 units)

Stateful recall 0.407.

| detector | recall (mean) | difference to stateful (95 % t) |
|---|---|---|
| page-local, own-page start | 0.220 | -0.187 (-0.282 to -0.093) |
| block-trimmed start, k = 1 | 0.211 | -0.196 (-0.249 to -0.142) |
| block-trimmed start, k = 2 (primary) | 0.258 | -0.149 (-0.222 to -0.075) |
| block-trimmed start, k = 4 | 0.273 | -0.134 (-0.217 to -0.051) |
| sample-trimmed start, 10 % (control) | 0.234 | -0.173 (-0.233 to -0.112) |
| page-local, call-masked start (oracle) | 0.426 | +0.019 (-0.097 to +0.135) |
| page-local, previous-page statistics (oracle sketch) | 0.432 | +0.025 (-0.088 to +0.138) |
| page-local, stored 17-value sketch | 0.434 | +0.027 (-0.089 to +0.143) |
| lookback L = 1 | 0.420 | +0.013 (-0.062 to +0.088) |
| lookback L = 2 | 0.453 | +0.046 (-0.017 to +0.109) |

## B. Seven design signals (bytes at matched held-out recall 0.95, scored from page 16)

| family | ECG | NSTDB-ECG | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj | / stateful (95 % t) | / own-page start (95 % t) |
|---|---|---|---|---|---|---|---|---|---|
| stateful (reference) | 44.88 | 41.51 | 5.32 | 16.86 | 5.95 | 6.98 | 6.52 | 1.000 (1.00-1.00) | 0.832 (0.68-1.02) |
| page-local, own-page start | 44.89 | 41.52 | 9.83 | 20.51 | 7.87 | 8.60 | 6.42 | 1.201 (0.98-1.48) | 1.000 (1.00-1.00) |
| block-trimmed start, k = 1 | 44.89 | 41.55 | 9.67 | 23.13 | 7.22 | 8.53 | 7.15 | 1.222 (1.01-1.48) | 1.017 (0.95-1.09) |
| block-trimmed start, k = 2 (primary) | 44.86 | 41.47 | 8.52 | 21.81 | 7.17 | 7.64 | 6.27 | 1.148 (0.97-1.36) | 0.956 (0.89-1.02) |
| block-trimmed start, k = 4 | 44.85 | 41.52 | 7.21 | 23.97 | 8.48 | 7.85 | 6.62 | 1.178 (1.01-1.38) | 0.980 (0.85-1.12) |
| sample-trimmed start, 10 % (control) | 44.93 | 41.76 | 8.83 | 22.45 | 7.59 | 7.25 | 7.15 | 1.183 (0.99-1.41) | 0.985 (0.90-1.08) |
| lookback L = 2 | 44.90 | 41.53 | 5.20 | 17.63 | 5.89 | 6.55 | 6.40 | 0.990 (0.96-1.02) | 0.824 (0.66-1.02) |

## Decisions (fixed before running)

- T1 (BirdVox): **loss not removed within 0.05; B2 minus own-page start +0.039 (+0.011 to +0.067) -> recovers part of the loss**
- T2 (seven signals): B2 / own-page start 0.956 (0.89-1.02) -> **not worse than the own-page start (margin 5 %)**; B2 / stateful 1.148 (0.97-1.36) -> **not shown**
- T3 (statistic principle, BirdVox): Rt -0.173 (-0.233 to -0.112) -> **sample trimming fails (statistic mismatch)**
- Diagnostic: mean / (1.1829 x median) absolute deviation on 22101 event-free pages: median 1.001 (IQR 0.983-1.020)
