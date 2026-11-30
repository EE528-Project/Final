# X39: periodic restart versus sliding lookback (X39 run, 2026-11-30)

Bytes = % of raw at held-out recall >= 0.95 (knob per signal, leave one group out). Ratio = detector / converged stateful running mean (the same protocol and seed), geometric mean over signals with a 95 % t interval (< 1: fewer bytes). Reads = pages read by a one-page query, mean over page offsets.

| detector | ECG | NSTDB-ECG | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj | geo. mean | detector / stateful | recall at rho <= 2 | reads per one-page query |
|---|---|---|---|---|---|---|---|---|---|---|---|
| page-local (L = 0) | 44.67 | 41.63 | 9.45 | 16.61 | 5.61 | 8.00 | 6.61 | 13.61 | 1.141 (0.94-1.39) | 0.950 | 1 |
| sliding lookback L = 2 | 44.68 | 41.33 | 5.20 | 15.60 | 4.91 | 6.19 | 6.83 | 11.76 | 0.986 (0.96-1.01) | 0.959 | 3 |
| restart every 2 pages | 44.70 | 41.22 | 6.95 | 16.54 | 5.28 | 7.56 | 6.99 | 12.89 | 1.080 (0.98-1.19) | 0.949 | 1.5 |
| restart every 3 pages | 44.58 | 41.31 | 6.60 | 16.40 | 5.63 | 6.81 | 6.89 | 12.68 | 1.062 (0.99-1.14) | 0.955 | 2 |
| restart every 5 pages | 44.61 | 41.35 | 6.32 | 16.94 | 5.46 | 6.89 | 6.79 | 12.60 | 1.056 (0.99-1.13) | 0.954 | 3 |
| converged stateful | 44.64 | 41.22 | 5.43 | 15.20 | 5.11 | 6.23 | 7.13 | 11.93 | 1 | 0.957 | 5-34 |
