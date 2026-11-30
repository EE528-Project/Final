# R1: interpolated budget recall with the page-scoped stateful reference (2026-12-01, exploratory)

Definitions: SPEC/experiments.md R1 (upper envelope of each structure's knob curve plus (0, 0), linear in rho; structure chosen on the other units by the same value). Scored from page 16.

## X55 segments (360, exploration set of X56, X60, X61, SM1, SM2, SM4, SM5)

| detector | interpolated recall at 10x | minus D2p (95 % t) | minus D2 (95 % t) | minus D2p at 3x / 5x / 20x | registered metric: recall, realized rho, precision |
|---|---|---|---|---|---|
| stateful, cross-page runs | 0.506 | +0.008 (-0.046 to +0.062) | +0.000 (+0.000 to +0.000) | +0.033 / +0.006 / -0.009 | 0.407, 8.7, 0.063 |
| stateful, page-scoped events (primary reference) | 0.497 | +0.000 (+0.000 to +0.000) | -0.008 (-0.062 to +0.046) | +0.000 / +0.000 / +0.000 | 0.431, 7.6, 0.063 |
| page-local, own-page start | 0.285 | -0.213 (-0.316 to -0.110) | -0.221 (-0.327 to -0.115) | -0.162 / -0.188 / -0.249 | 0.220, 9.8, 0.029 |
| lookback L = 1 | 0.509 | +0.011 (-0.054 to +0.077) | +0.003 (-0.056 to +0.063) | -0.030 / -0.013 / -0.020 | 0.420, 7.5, 0.066 |
| lookback L = 2 | 0.531 | +0.033 (-0.026 to +0.093) | +0.025 (-0.061 to +0.111) | +0.023 / +0.038 / +0.013 | 0.453, 7.9, 0.067 |
| backward-pass start (float) | 0.284 | -0.213 (-0.318 to -0.108) | -0.221 (-0.332 to -0.110) | -0.163 / -0.202 / -0.243 | 0.208, 8.5, 0.032 |
| backward-pass start (datapath) | 0.258 | -0.239 (-0.347 to -0.132) | -0.248 (-0.365 to -0.131) | -0.172 / -0.208 / -0.231 | 0.195, 7.7, 0.031 |
| call-masked start (oracle) | 0.436 | -0.061 (-0.147 to +0.025) | -0.069 (-0.189 to +0.051) | -0.037 / -0.062 / -0.052 | 0.426, 10.0, 0.057 |
| robust median start | 0.292 | -0.206 (-0.315 to -0.096) | -0.214 (-0.342 to -0.085) | -0.149 / -0.182 / -0.216 | 0.220, 7.9, 0.035 |
| PACT | 0.269 | -0.229 (-0.333 to -0.124) | -0.237 (-0.330 to -0.143) | -0.172 / -0.199 / -0.221 | 0.190, 6.2, 0.034 |
| previous-page statistics (oracle) | 0.505 | +0.007 (-0.062 to +0.076) | -0.001 (-0.076 to +0.074) | -0.023 / -0.019 / +0.003 | 0.432, 9.5, 0.057 |
| stored 17-value page sketch | 0.506 | +0.009 (-0.066 to +0.083) | +0.001 (-0.069 to +0.071) | -0.036 / -0.014 / -0.025 | 0.434, 9.1, 0.059 |
| recency-weighted sketch, 54 values | 0.491 | -0.006 (-0.055 to +0.042) | -0.014 (-0.057 to +0.028) | -0.008 / -0.003 / -0.025 | 0.438, 10.1, 0.059 |
| recency-weighted sketch, 147 values | 0.485 | -0.012 (-0.033 to +0.008) | -0.021 (-0.057 to +0.016) | -0.005 / -0.001 / -0.024 | 0.406, 7.2, 0.063 |

Per unit at 10x (D2p / R2w / G1 / G2): 01: 0.27 / 0.15 / 0.36 / 0.32; 02: 0.47 / 0.31 / 0.46 / 0.54; 03: 0.52 / 0.35 / 0.44 / 0.48; 05: 0.59 / 0.21 / 0.56 / 0.56; 07: 0.46 / 0.28 / 0.52 / 0.50; 10: 0.68 / 0.41 / 0.72 / 0.79

## X62 fresh segments (1,800)

| detector | interpolated recall at 10x | minus D2p (95 % t) | minus D2 (95 % t) | minus D2p at 3x / 5x / 20x | registered metric: recall, realized rho, precision |
|---|---|---|---|---|---|
| stateful, cross-page runs | 0.373 | -0.045 (-0.057 to -0.032) | +0.000 (+0.000 to +0.000) | +0.021 / -0.010 / -0.023 | 0.337, 6.6, 0.054 |
| stateful, page-scoped events (primary reference) | 0.417 | +0.000 (+0.000 to +0.000) | +0.045 (+0.032 to +0.057) | +0.000 / +0.000 / +0.000 | 0.389, 8.4, 0.052 |
| page-local, own-page start | 0.216 | -0.201 (-0.241 to -0.161) | -0.157 (-0.189 to -0.124) | -0.138 / -0.183 / -0.208 | 0.212, 10.3, 0.025 |
| lookback L = 1 | 0.395 | -0.022 (-0.049 to +0.005) | +0.023 (+0.002 to +0.043) | -0.008 / -0.029 / -0.027 | 0.348, 8.2, 0.049 |
| lookback L = 2 | 0.409 | -0.008 (-0.034 to +0.018) | +0.037 (+0.017 to +0.056) | +0.006 / -0.008 / +0.005 | 0.378, 8.5, 0.053 |
| previous-page statistics (oracle) | 0.385 | -0.032 (-0.068 to +0.003) | +0.012 (-0.016 to +0.041) | -0.010 / -0.029 / -0.020 | 0.344, 9.3, 0.047 |
| stored 17-value page sketch | 0.377 | -0.040 (-0.077 to -0.003) | +0.005 (-0.026 to +0.035) | -0.009 / -0.035 / -0.018 | 0.338, 8.7, 0.049 |

Per unit at 10x (D2p / R2w / G1 / G2): 01: 0.28 / 0.11 / 0.25 / 0.25; 02: 0.36 / 0.19 / 0.34 / 0.34; 03: 0.49 / 0.27 / 0.48 / 0.50; 05: 0.40 / 0.23 / 0.40 / 0.42; 07: 0.41 / 0.17 / 0.34 / 0.37; 10: 0.57 / 0.33 / 0.57 / 0.58

## Readings (criteria fixed before computing)

- Page-local cost (R2w - D2p upper bound < 0 on both sets): **holds** (X55 -0.213, -0.316 to -0.110; X62 -0.201, -0.241 to -0.161)
- lookback L = 1 vs D2p within +-0.05: X55 **no** (+0.011, -0.054 to +0.077); X62 **yes** (-0.022, -0.049 to +0.005)
- lookback L = 2 vs D2p within +-0.05: X55 **no** (+0.033, -0.026 to +0.093); X62 **yes** (-0.008, -0.034 to +0.018)
