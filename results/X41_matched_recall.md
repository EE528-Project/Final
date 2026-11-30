# X41: bytes at matched held-out recall 0.95 (re-analysis of the X37 / X39 curves, 2026-11-30)

Bytes (% of raw) interpolated at held-out recall 0.95 from selections with recall targets 0.90-0.99 (knob per signal, leave one group out). Ratio = detector / stateful, geometric mean over signals with a 95 % t interval.

| detector | ECG | NSTDB-ECG | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj | geo. mean | detector / stateful |
|---|---|---|---|---|---|---|---|---|---|
| stateful (converged) | 44.96 | 41.89 | 5.42 | 16.45 | 5.91 | 6.68 | 7.13 | 12.48 | 1.000 (1.00-1.00) |
| page-local (L = 0) | 44.95 | 41.74 | 10.38 | 18.98 | 6.26 | 7.71 | 6.53 | 14.20 | 1.138 (0.91-1.43) |
| lookback L = 1 | 44.96 | 41.82 | 5.71 | 18.44 | 5.08 | 6.31 | 7.85 | 12.58 | 1.008 (0.93-1.10) |
| lookback L = 2 | 44.95 | 41.86 | 5.65 | 17.08 | 6.06 | 6.39 | 6.84 | 12.52 | 1.003 (0.97-1.04) |
| lookback L = 4 | 44.95 | 41.84 | 5.76 | 17.42 | 5.24 | 6.52 | 7.53 | 12.53 | 1.004 (0.95-1.07) |
| restart every 3 pages | 44.94 | 41.84 | 6.46 | 19.27 | 5.67 | 6.85 | 6.82 | 12.98 | 1.040 (0.96-1.13) |

Realized held-out recall when the selection targets 0.95 (mean over signals): stateful (converged) 0.946, page-local (L = 0) 0.945, lookback L = 1 0.945, lookback L = 2 0.939, lookback L = 4 0.947, restart every 3 pages 0.948.
