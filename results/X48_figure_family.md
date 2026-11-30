# X48: figure families scored from page 16, bytes at matched held-out recall 0.95 (2026-11-30, exploratory)

Every detector runs over the whole trial; events, truths and bytes count from page 16 (X47 window). Bytes (% of raw) interpolated at held-out recall 0.95 (X41 method). Ratio = family / stateful with all T_s, geometric mean over the seven signals with a 95 % t interval.

| family | ECG | NSTDB-ECG | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj | geo. mean | family / stateful |
|---|---|---|---|---|---|---|---|---|---|
| stateful, all T_s (reference) | 44.88 | 41.51 | 5.32 | 16.86 | 5.95 | 6.98 | 6.52 | 12.40 | 1.000 (1.00-1.00) |
| stateful, T_s <= 2,048 | 44.88 | 41.51 | 5.43 | 18.64 | 5.30 | 6.44 | 6.52 | 12.27 | 0.990 (0.93-1.06) |
| stateful, T_s <= 512 | 44.87 | 41.56 | 5.60 | 19.59 | 6.72 | 6.80 | 6.62 | 12.97 | 1.046 (0.98-1.11) |
| page-local (L = 0) | 44.89 | 41.52 | 9.83 | 20.51 | 7.87 | 8.60 | 6.42 | 14.90 | 1.201 (0.98-1.48) |
| page-local, backward-pass start (no extra read) | 44.88 | 41.51 | 5.73 | 21.33 | 5.88 | 6.97 | 6.39 | 12.91 | 1.040 (0.96-1.13) |
| lookback L = 1, page-statistics start | 44.91 | 41.53 | 5.55 | 19.14 | 5.09 | 6.89 | 6.81 | 12.49 | 1.007 (0.93-1.09) |
| lookback L = 2, page-statistics start | 44.90 | 41.53 | 5.20 | 17.63 | 5.89 | 6.55 | 6.40 | 12.28 | 0.990 (0.96-1.02) |
| lookback L = 4, page-statistics start | 44.89 | 41.52 | 5.35 | 18.23 | 5.81 | 6.19 | 6.58 | 12.32 | 0.993 (0.94-1.05) |
| lookback L = 1, first-block start | 44.88 | 41.57 | 5.62 | 18.82 | 7.31 | 7.44 | 6.99 | 13.33 | 1.075 (1.01-1.15) |
| lookback L = 2, first-block start | 44.89 | 41.57 | 5.47 | 18.80 | 6.42 | 6.56 | 6.69 | 12.73 | 1.026 (0.97-1.08) |
| lookback L = 4, first-block start | 44.91 | 41.52 | 5.44 | 18.49 | 5.30 | 6.96 | 6.34 | 12.35 | 0.996 (0.94-1.05) |
| restart every 2 pages | 44.89 | 41.55 | 8.84 | 19.32 | 6.71 | 8.13 | 6.67 | 14.19 | 1.144 (0.97-1.35) |
| restart every 3 pages | 44.88 | 41.48 | 6.58 | 20.53 | 6.22 | 6.68 | 6.67 | 13.20 | 1.064 (0.97-1.17) |
| restart every 5 pages | 44.88 | 41.51 | 6.22 | 22.63 | 6.67 | 6.83 | 6.42 | 13.38 | 1.078 (0.97-1.20) |
