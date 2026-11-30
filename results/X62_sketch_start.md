# X62: stored 17-value sketch start (2026-11-30/12-01, confirmatory)

## A. BirdVox, 1,800 fresh segments (disjoint from X52 and X55), scored from page 16

Calls scored per unit: 01: 98, 02: 159, 03: 248, 05: 172, 07: 200, 10: 319; stateful recall 0.337.

| detector | budget-10x recall (mean) | difference to stateful (95 % t) |
|---|---|---|
| page-local, own-page start | 0.212 | -0.125 (-0.249 to -0.001) |
| lookback L = 1 | 0.348 | +0.011 (-0.062 to +0.085) |
| lookback L = 2 | 0.378 | +0.040 (-0.039 to +0.119) |
| page-local, previous-page statistics (oracle) | 0.344 | +0.007 (-0.065 to +0.079) |
| page-local, stored 17-value sketch | 0.338 | +0.001 (-0.096 to +0.098) |

## B. Seven design signals (bytes at matched held-out recall 0.95, scored from page 16)

| family | ECG | NSTDB-ECG | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj | / stateful (95 % t) | / own-page start (95 % t) |
|---|---|---|---|---|---|---|---|---|---|
| stateful (reference) | 44.88 | 41.51 | 5.32 | 16.86 | 5.95 | 6.98 | 6.52 | 1.000 (1.00-1.00) | 0.832 (0.68-1.02) |
| page-local, own-page start | 44.89 | 41.52 | 9.83 | 20.51 | 7.87 | 8.60 | 6.42 | 1.201 (0.98-1.48) | 1.000 (1.00-1.00) |
| lookback L = 1 | 44.91 | 41.53 | 5.55 | 19.14 | 5.09 | 6.89 | 6.81 | 1.007 (0.93-1.09) | 0.838 (0.67-1.05) |
| lookback L = 2 | 44.90 | 41.53 | 5.20 | 17.63 | 5.89 | 6.55 | 6.40 | 0.990 (0.96-1.02) | 0.824 (0.66-1.02) |
| page-local, previous-page statistics (oracle) | 44.89 | 41.54 | 10.28 | 19.94 | 6.04 | 8.39 | 7.23 | 1.176 (0.95-1.46) | 0.979 (0.88-1.09) |
| page-local, stored 17-value sketch | 44.89 | 42.16 | 9.45 | 20.08 | 5.16 | 8.18 | 6.99 | 1.130 (0.92-1.39) | 0.940 (0.81-1.10) |

## Decisions (fixed before running)

- Feasibility (A, stateful recall >= 0.3): **met** (0.337)
- E1, page-local cost on fresh segments: R2w -0.125 (-0.249 to -0.001) -> **page-local cost replicated on fresh segments**
- E2, stored sketch: Sa +0.001 (-0.096 to +0.098) -> **inconclusive**
- E3, seven design signals: Sa / stateful 1.130 (0.92-1.39) -> **not shown**; Sa / own-page start 0.940 (0.81-1.10) -> **not shown**
