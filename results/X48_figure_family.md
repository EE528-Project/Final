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

## Knob selected for recall 0.95 (pre-specified primary metric) and budget recall (secondary metric)

| family | selected knob: bytes (geo. mean) | / stateful | realized recall | budget recall (mean over signals) | difference to stateful (95 % t) |
|---|---|---|---|---|---|
| stateful, all T_s (reference) | 11.48 | 1.000 (1.00-1.00) | 0.941 | 0.951 | +0.000 (+0.000 to +0.000) |
| stateful, T_s <= 2,048 | 11.89 | 1.036 (0.99-1.08) | 0.944 | 0.953 | +0.002 (-0.003 to +0.007) |
| stateful, T_s <= 512 | 12.99 | 1.131 (0.99-1.29) | 0.947 | 0.953 | +0.002 (-0.008 to +0.013) |
| page-local (L = 0) | 14.19 | 1.236 (0.99-1.54) | 0.939 | 0.948 | -0.002 (-0.029 to +0.024) |
| page-local, backward-pass start (no extra read) | 12.40 | 1.080 (0.99-1.18) | 0.942 | 0.956 | +0.005 (-0.002 to +0.013) |
| lookback L = 1, page-statistics start | 12.06 | 1.050 (0.98-1.12) | 0.941 | 0.956 | +0.005 (-0.004 to +0.014) |
| lookback L = 2, page-statistics start | 11.93 | 1.039 (0.98-1.10) | 0.942 | 0.958 | +0.007 (-0.002 to +0.016) |
| lookback L = 4, page-statistics start | 11.74 | 1.023 (0.98-1.06) | 0.945 | 0.952 | +0.002 (-0.006 to +0.010) |
| lookback L = 1, first-block start | 12.47 | 1.086 (0.99-1.19) | 0.948 | 0.951 | +0.000 (-0.008 to +0.008) |
| lookback L = 2, first-block start | 12.12 | 1.056 (1.00-1.11) | 0.944 | 0.952 | +0.002 (-0.006 to +0.010) |
| lookback L = 4, first-block start | 11.86 | 1.033 (0.99-1.08) | 0.945 | 0.951 | -0.000 (-0.005 to +0.005) |
| restart every 2 pages | 13.40 | 1.167 (1.02-1.34) | 0.938 | 0.950 | -0.001 (-0.013 to +0.012) |
| restart every 3 pages | 12.72 | 1.108 (1.00-1.22) | 0.941 | 0.950 | -0.000 (-0.005 to +0.004) |
| restart every 5 pages | 12.50 | 1.089 (1.02-1.17) | 0.939 | 0.945 | -0.005 (-0.017 to +0.007) |
