# X47: stateful reference warmed up before scoring (2026-11-30, exploratory)

Every detector runs over the whole trial; events, truths and bytes count only from page W (W = 0 is the X46 run, the same detectors and grid). Trials have 35-64 pages, so W = 16 leaves 19-48 scored pages. Ratio = detector / stateful running mean, geometric mean over signals with a 95 % t interval.

## Bytes at matched held-out recall 0.95 (X41 method)

| detector | 7 signals, W = 0 | 7 signals, W = 4 | 7 signals, W = 16 | 5 injected, W = 0 | 5 injected, W = 4 | 5 injected, W = 16 |
|---|---|---|---|---|---|---|
| page-local (L = 0) | 1.138 (0.91-1.43) | 1.208 (0.96-1.53) | 1.201 (0.98-1.48) | 1.199 (0.85-1.70) | 1.304 (0.94-1.81) | 1.293 (0.97-1.72) |
| lookback L = 1 | 1.008 (0.93-1.10) | 1.030 (0.96-1.10) | 1.007 (0.93-1.09) | 1.011 (0.88-1.16) | 1.042 (0.93-1.17) | 1.009 (0.89-1.15) |
| lookback L = 2 | 1.003 (0.97-1.04) | 1.011 (0.98-1.04) | 0.990 (0.96-1.02) | 1.004 (0.95-1.06) | 1.015 (0.96-1.07) | 0.986 (0.94-1.03) |
| page-local, backward-pass start | 1.002 (0.94-1.07) | 1.055 (0.99-1.13) | 1.040 (0.96-1.13) | 1.003 (0.91-1.11) | 1.078 (0.98-1.18) | 1.057 (0.93-1.21) |

## Bytes at the knob selected for recall 0.95 (leave one group out)

| detector | 7 signals, W = 0 | 7 signals, W = 4 | 7 signals, W = 16 | 5 injected, W = 0 | 5 injected, W = 4 | 5 injected, W = 16 |
|---|---|---|---|---|---|---|
| page-local (L = 0) | 1.141 (0.94-1.39) | 1.183 (0.96-1.46) | 1.236 (0.99-1.54) | 1.200 (0.89-1.61) | 1.264 (0.94-1.71) | 1.347 (1.02-1.78) |
| lookback L = 1 | 1.010 (0.96-1.06) | 1.037 (0.98-1.09) | 1.050 (0.98-1.12) | 1.013 (0.93-1.10) | 1.053 (0.98-1.14) | 1.072 (0.98-1.18) |
| lookback L = 2 | 0.986 (0.96-1.01) | 1.020 (0.98-1.06) | 1.039 (0.98-1.10) | 0.979 (0.94-1.02) | 1.028 (0.97-1.09) | 1.056 (0.96-1.16) |
| page-local, backward-pass start | 1.027 (0.96-1.10) | 1.066 (0.98-1.16) | 1.080 (0.99-1.18) | 1.040 (0.93-1.16) | 1.091 (0.97-1.23) | 1.114 (0.98-1.26) |

Realized held-out recall at the selected knob (mean over signals): W = 0: stateful 0.946, page-local (L = 0) 0.945, lookback L = 1 0.945, lookback L = 2 0.939, page-local, backward-pass start 0.945; W = 4: stateful 0.947, page-local (L = 0) 0.944, lookback L = 1 0.944, lookback L = 2 0.944, page-local, backward-pass start 0.950; W = 16: stateful 0.941, page-local (L = 0) 0.939, lookback L = 1 0.941, lookback L = 2 0.942, page-local, backward-pass start 0.942.

## Per signal, W = 0: bytes (% of raw) at matched recall 0.95

| detector | ECG | NSTDB-ECG | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj | geo. mean |
|---|---|---|---|---|---|---|---|---|
| stateful | 44.96 | 41.89 | 5.42 | 16.45 | 5.91 | 6.68 | 7.13 | 12.48 |
| page-local (L = 0) | 44.95 | 41.74 | 10.38 | 18.98 | 6.26 | 7.71 | 6.53 | 14.20 |
| lookback L = 1 | 44.96 | 41.82 | 5.71 | 18.44 | 5.08 | 6.31 | 7.85 | 12.58 |
| lookback L = 2 | 44.95 | 41.86 | 5.65 | 17.08 | 6.06 | 6.39 | 6.84 | 12.52 |
| page-local, backward-pass start | 44.94 | 41.87 | 5.87 | 18.20 | 5.59 | 6.51 | 6.55 | 12.51 |

## Per signal, W = 4: bytes (% of raw) at matched recall 0.95

| detector | ECG | NSTDB-ECG | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj | geo. mean |
|---|---|---|---|---|---|---|---|---|
| stateful | 44.92 | 41.84 | 5.34 | 16.91 | 5.73 | 6.48 | 6.79 | 12.31 |
| page-local (L = 0) | 44.93 | 41.64 | 10.01 | 19.34 | 6.62 | 10.13 | 6.62 | 14.87 |
| lookback L = 1 | 44.94 | 41.80 | 5.71 | 18.77 | 5.13 | 6.72 | 7.57 | 12.67 |
| lookback L = 2 | 44.96 | 41.79 | 5.17 | 17.51 | 6.20 | 6.46 | 6.77 | 12.44 |
| page-local, backward-pass start | 44.95 | 41.71 | 5.91 | 20.42 | 5.79 | 6.84 | 6.92 | 12.98 |

## Per signal, W = 16: bytes (% of raw) at matched recall 0.95

| detector | ECG | NSTDB-ECG | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj | geo. mean |
|---|---|---|---|---|---|---|---|---|
| stateful | 44.88 | 41.51 | 5.32 | 16.86 | 5.95 | 6.98 | 6.52 | 12.40 |
| page-local (L = 0) | 44.89 | 41.52 | 9.83 | 20.51 | 7.87 | 8.60 | 6.42 | 14.90 |
| lookback L = 1 | 44.91 | 41.53 | 5.55 | 19.14 | 5.09 | 6.89 | 6.81 | 12.49 |
| lookback L = 2 | 44.90 | 41.53 | 5.20 | 17.63 | 5.89 | 6.55 | 6.40 | 12.28 |
| page-local, backward-pass start | 44.88 | 41.51 | 5.73 | 21.33 | 5.88 | 6.97 | 6.39 | 12.91 |

## False alarms per scored page at the knob selected for recall 0.95

| W | detector | ECG | NSTDB-ECG | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj | mean | mean / stateful |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | stateful | 0.013 | 0.113 | 0.133 | 1.734 | 0.059 | 0.308 | 0.379 | 0.391 | 1.00 |
| 0 | page-local (L = 0) | 0.037 | 0.113 | 0.835 | 1.983 | 0.153 | 0.563 | 0.302 | 0.569 | 1.46 |
| 0 | lookback L = 1 | 0.036 | 0.120 | 0.125 | 2.072 | 0.037 | 0.331 | 0.341 | 0.437 | 1.12 |
| 0 | lookback L = 2 | 0.036 | 0.132 | 0.100 | 1.801 | 0.049 | 0.305 | 0.339 | 0.394 | 1.01 |
| 0 | page-local, backward-pass start | 0.039 | 0.109 | 0.131 | 2.084 | 0.140 | 0.344 | 0.296 | 0.449 | 1.15 |
| 4 | stateful | 0.006 | 0.108 | 0.124 | 1.673 | 0.041 | 0.302 | 0.324 | 0.368 | 1.00 |
| 4 | page-local (L = 0) | 0.033 | 0.103 | 0.840 | 1.985 | 0.150 | 0.784 | 0.300 | 0.599 | 1.63 |
| 4 | lookback L = 1 | 0.033 | 0.111 | 0.126 | 2.075 | 0.055 | 0.389 | 0.331 | 0.446 | 1.21 |
| 4 | lookback L = 2 | 0.036 | 0.115 | 0.081 | 1.888 | 0.107 | 0.345 | 0.312 | 0.412 | 1.12 |
| 4 | page-local, backward-pass start | 0.033 | 0.112 | 0.131 | 2.085 | 0.193 | 0.397 | 0.292 | 0.463 | 1.26 |
| 16 | stateful | 0.008 | 0.093 | 0.124 | 1.550 | 0.021 | 0.322 | 0.262 | 0.340 | 1.00 |
| 16 | page-local (L = 0) | 0.031 | 0.106 | 0.814 | 2.268 | 0.229 | 0.915 | 0.248 | 0.659 | 1.94 |
| 16 | lookback L = 1 | 0.034 | 0.114 | 0.131 | 2.073 | 0.042 | 0.399 | 0.299 | 0.442 | 1.30 |
| 16 | lookback L = 2 | 0.034 | 0.110 | 0.091 | 1.887 | 0.132 | 0.366 | 0.252 | 0.410 | 1.21 |
| 16 | page-local, backward-pass start | 0.032 | 0.121 | 0.142 | 2.199 | 0.156 | 0.415 | 0.267 | 0.476 | 1.40 |

## One-page query energy at matched recall (X36 model, point values, no bootstrap)

Flash and core: page read 11.35 uJ, history read 3.7 uJ, core 0.94 uJ per processed page; the backward-pass start (not built) is charged one more processed page. Radio: bytes at matched recall x 4096 B x 8 x e; the connection cost (the same for every family) is left out. e* = extra flash and core energy / payload bits saved.

### W = 0

| family | bytes % (geo.) | bytes % (arith.) | flash + core uJ | BLE (14.4 nJ/bit) | IEEE 802.15.4, CC2420 (209 nJ/bit) | LoRa SX1276 SF7 (15.9 uJ/bit) |
|---|---|---|---|---|---|---|
| page-local (L = 0) | 14.20 | 19.51 | 15.99 | 83.0 | 987.5 | 74,032.7 |
| page-local, backward-pass start | 12.51 | 18.51 | 16.93 | 76.0 | 872.9 | 65,228.6 |
| lookback L = 1 | 12.58 | 18.59 | 28.28 | 87.6 | 888.9 | 65,592.7 |
| lookback L = 2 | 12.52 | 18.40 | 40.57 | 99.6 | 896.9 | 65,282.9 |

| cheaper family | costlier family | e* (geo. bytes, nJ/bit) | e* (arith. bytes, nJ/bit) |
|---|---|---|---|
| page-local (L = 0) | page-local, backward-pass start | 1.7 | 2.9 |
| page-local (L = 0) | lookback L = 1 | 23.1 | 41.1 |
| page-local (L = 0) | lookback L = 2 | 44.6 | 68.0 |
| page-local, backward-pass start | lookback L = 2 | never | 713.1 |

LoRa, energy saved against page-local (geo. bytes): page-local, backward-pass start 11.9 %, lookback L = 1 11.4 %, lookback L = 2 11.8 %.

### W = 4

| family | bytes % (geo.) | bytes % (arith.) | flash + core uJ | BLE (14.4 nJ/bit) | IEEE 802.15.4, CC2420 (209 nJ/bit) | LoRa SX1276 SF7 (15.9 uJ/bit) |
|---|---|---|---|---|---|---|
| page-local (L = 0) | 14.87 | 19.90 | 15.99 | 86.2 | 1,033.3 | 77,524.5 |
| page-local, backward-pass start | 12.98 | 18.94 | 16.93 | 78.2 | 904.9 | 67,671.9 |
| lookback L = 1 | 12.67 | 18.66 | 28.28 | 88.1 | 895.4 | 66,092.4 |
| lookback L = 2 | 12.44 | 18.41 | 40.57 | 99.3 | 891.9 | 64,898.1 |

| cheaper family | costlier family | e* (geo. bytes, nJ/bit) | e* (arith. bytes, nJ/bit) |
|---|---|---|---|
| page-local (L = 0) | page-local, backward-pass start | 1.5 | 3.0 |
| page-local (L = 0) | lookback L = 1 | 17.1 | 30.3 |
| page-local (L = 0) | lookback L = 2 | 30.9 | 50.4 |
| page-local, backward-pass start | lookback L = 2 | 134.4 | 137.0 |

LoRa, energy saved against page-local (geo. bytes): page-local, backward-pass start 12.7 %, lookback L = 1 14.7 %, lookback L = 2 16.3 %.

### W = 16

| family | bytes % (geo.) | bytes % (arith.) | flash + core uJ | BLE (14.4 nJ/bit) | IEEE 802.15.4, CC2420 (209 nJ/bit) | LoRa SX1276 SF7 (15.9 uJ/bit) |
|---|---|---|---|---|---|---|
| page-local (L = 0) | 14.90 | 19.95 | 15.99 | 86.3 | 1,035.5 | 77,690.6 |
| page-local, backward-pass start | 12.91 | 18.96 | 16.93 | 77.8 | 899.9 | 67,291.3 |
| lookback L = 1 | 12.49 | 18.56 | 28.28 | 87.2 | 882.6 | 65,113.4 |
| lookback L = 2 | 12.28 | 18.30 | 40.57 | 98.5 | 880.9 | 64,066.0 |

| cheaper family | costlier family | e* (geo. bytes, nJ/bit) | e* (arith. bytes, nJ/bit) |
|---|---|---|---|
| page-local (L = 0) | page-local, backward-pass start | 1.4 | 2.9 |
| page-local (L = 0) | lookback L = 1 | 15.5 | 27.0 |
| page-local (L = 0) | lookback L = 2 | 28.6 | 45.5 |
| page-local, backward-pass start | lookback L = 2 | 115.7 | 109.8 |

LoRa, energy saved against page-local (geo. bytes): page-local, backward-pass start 13.4 %, lookback L = 1 16.2 %, lookback L = 2 17.5 %.


## Post hoc diagnostic: folds of Noise+inj (scored from page 16, knob selected for recall 0.95)

| detector | held-out fold | structure, knob chosen on the other folds | held-out recall | bytes % |
|---|---|---|---|---|
| stateful | bw | D2(Tb=128,Ts=8192), 4.75 | 0.984 | 5.18 |
| stateful | em | D2(Tb=128,Ts=8192), 5 | 0.937 | 4.99 |
| stateful | ma | D2(Tb=128,Ts=8192), 5 | 0.946 | 5.81 |
| page-local (L = 0) | bw | R2w(Tb=32,Ts=2048), 2.25 | 0.910 | 5.01 |
| page-local (L = 0) | em | R2w(Tb=32,Ts=8192), 1.5 | 1.000 | 14.96 |
| page-local (L = 0) | ma | R2w(Tb=32,Ts=2048), 2.25 | 0.910 | 7.96 |
| lookback L = 1 | bw | G1(Tb=32,Ts=512), 5.25 | 0.993 | 5.29 |
| lookback L = 1 | em | G1(Tb=32,Ts=512), 6 | 0.882 | 4.66 |
| lookback L = 1 | ma | G1(Tb=32,Ts=512), 5.5 | 0.957 | 6.29 |
| lookback L = 2 | bw | G2(Tb=32,Ts=2048), 5.25 | 0.987 | 5.16 |
| lookback L = 2 | em | G2(Tb=32,Ts=2048), 6 | 0.905 | 4.61 |
| lookback L = 2 | ma | G2(Tb=32,Ts=2048), 5.5 | 0.961 | 5.90 |
| page-local, backward-pass start | bw | RB(Tb=32,Ts=512), 5 | 0.997 | 5.34 |
| page-local, backward-pass start | em | RB(Tb=32,Ts=512), 6 | 0.873 | 4.56 |
| page-local, backward-pass start | ma | RB(Tb=32,Ts=512), 5.25 | 0.964 | 6.44 |

| detector | bytes % with the knob chosen on each fold itself (mean over folds) | ratio to stateful |
|---|---|---|
| stateful | 5.38 | 1.00 |
| page-local (L = 0) | 7.68 | 1.43 |
| lookback L = 1 | 5.52 | 1.03 |
| lookback L = 2 | 5.33 | 0.99 |
| page-local, backward-pass start | 5.58 | 1.04 |
