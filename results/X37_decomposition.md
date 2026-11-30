# X37: page-local cost decomposition and the datapath lookback family (X37 run, 2026-11-30)

Bytes = % of raw at held-out recall >= 0.95 (per-signal knob, LOGO), per signal and geometric mean over the seven signals. Effects are geometric-mean ratios over signals with 95 % t intervals (> 1: costs bytes).

## 1. Bytes per signal

| detector | ECG | NSTDB-ECG | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj | geo. mean | recall at rho <= 2 |
|---|---|---|---|---|---|---|---|---|---|
| stateful | 44.64 | 41.22 | 5.43 | 15.20 | 5.11 | 6.23 | 7.13 | 11.93 | 0.957 |
| stateful, page-scoped events | 44.61 | 41.23 | 5.44 | 15.21 | 5.11 | 6.24 | 7.13 | 11.94 | 0.957 |
| stateful baseline, restarted scale | 44.66 | 41.67 | 5.31 | 17.47 | 5.43 | 6.83 | 6.70 | 12.31 | 0.958 |
| restarted baseline, stateful scale | 44.61 | 41.22 | 6.19 | 15.27 | 5.14 | 6.47 | 6.99 | 12.21 | 0.956 |
| page-restarted (L = 0) | 44.67 | 41.63 | 9.45 | 16.61 | 5.61 | 8.00 | 6.61 | 13.61 | 0.950 |
| lookback L = 1 (page-stat start) | 44.70 | 41.34 | 5.38 | 17.15 | 4.90 | 6.44 | 6.85 | 12.05 | 0.959 |
| lookback L = 2 | 44.68 | 41.33 | 5.20 | 15.60 | 4.91 | 6.19 | 6.83 | 11.76 | 0.959 |
| lookback L = 4 | 44.62 | 41.42 | 5.35 | 15.41 | 4.94 | 6.34 | 6.81 | 11.83 | 0.955 |
| L = 1, HW fixed point | 44.71 | 41.36 | 5.38 | 17.16 | 4.90 | 6.45 | 6.85 | 12.05 | 0.959 |
| L = 2, HW fixed point | 44.66 | 41.33 | 5.21 | 15.61 | 4.91 | 6.19 | 6.84 | 11.76 | 0.959 |
| PACT | 44.79 | 41.81 | 5.80 | 18.92 | 7.53 | 11.04 | 6.88 | 14.22 | 0.944 |

## 2. Decomposition of page-restarted / stateful (bytes ratio)

Baseline and scale effects average the two orders (restart one, then the other). The interaction is in the total, so baseline x scale = restart total / event effect exactly.

| effect | geo. mean ratio (t interval) | ECG | NSTDB-ECG | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj |
|---|---|---|---|---|---|---|---|---|
| event scope (page-scoped / carried) | 1.000 (1.00-1.00) | 0.999 | 1.000 | 1.000 | 1.001 | 1.000 | 1.000 | 1.000 |
| baseline restart (order-averaged) | 1.063 (0.94-1.20) | 1.000 | 0.999 | 1.423 | 0.977 | 1.020 | 1.102 | 0.984 |
| scale restart (order-averaged) | 1.073 (0.99-1.17) | 1.001 | 1.010 | 1.222 | 1.118 | 1.077 | 1.163 | 0.943 |
| baseline only | 1.023 (0.98-1.07) | 1.000 | 1.000 | 1.139 | 1.004 | 1.007 | 1.038 | 0.981 |
| scale only | 1.032 (0.97-1.10) | 1.001 | 1.011 | 0.978 | 1.149 | 1.064 | 1.095 | 0.940 |
| interaction (both / product of the two alone) | 1.081 (0.92-1.27) | 1.000 | 0.999 | 1.562 | 0.947 | 1.026 | 1.128 | 1.007 |
| total (page-local / stateful) | 1.141 (0.94-1.39) | 1.001 | 1.010 | 1.740 | 1.093 | 1.099 | 1.283 | 0.928 |

## 3. Lookback family: bytes versus L

Page-statistics start: page j - L starts from its page statistics (the datapath keep bit); first-block start: from its first 128-sample block. Ratio = page-restarted / detector (> 1: the detector needs fewer bytes); stateful / detector (> 1: the detector needs fewer bytes than the stateful running mean).

| L | detector | bytes | page-restarted / detector | stateful / detector | recall at rho <= 2 | reads per one-page query |
|---|---|---|---|---|---|---|
| 0 | page-restarted | 13.61 | 1.000 (1.00-1.00) | 0.877 (0.72-1.07) | 0.950 | 1 |
| 1 | lookback, page-statistics start | 12.05 | 1.130 (0.93-1.38) | 0.990 (0.94-1.04) | 0.959 | 2 |
| 1 | lookback, first-block start | 12.61 | 1.080 (0.88-1.33) | 0.946 (0.89-1.01) | 0.953 | 2 |
| 2 | lookback, page-statistics start | 11.76 | 1.158 (0.94-1.42) | 1.015 (0.99-1.04) | 0.959 | 3 |
| 2 | lookback, first-block start | 12.13 | 1.123 (0.93-1.36) | 0.984 (0.95-1.02) | 0.957 | 3 |
| 4 | lookback, page-statistics start | 11.83 | 1.151 (0.95-1.40) | 1.009 (0.99-1.03) | 0.955 | 5 |
| 4 | lookback, first-block start | 12.04 | 1.131 (0.93-1.37) | 0.991 (0.96-1.02) | 0.958 | 5 |
| converged | stateful | 11.93 | 1.141 (0.94-1.39) | 1.000 (1.00-1.00) | 0.957 | 5-34 |

## 4. HW fixed point versus float (same knobs)

| L | bytes float | bytes HW | max abs. difference per signal (bytes %) | recall float | recall HW |
|---|---|---|---|---|---|
| 1 | 12.05 | 12.05 | 0.015 | 0.959 | 0.959 |
| 2 | 11.76 | 11.76 | 0.022 | 0.959 | 0.959 |
