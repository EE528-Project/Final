# X56: page size versus the page-local loss on BirdVox (2026-11-30, mechanism test)

Same 360 segments as X55; page size swept in the software model; scored from sample 32,768; held-out recall at a budget of 10 x the true-event bytes, knob chosen leaving one unit out; difference to the stateful running mean per unit (mean, 95 % t). Stateful recall (independent of P): 0.407.

| P (samples) | page (ms) | stateful, page-scoped events | page-local | backward-pass start | lookback L = 1 | lookback L = 2 |
|---|---|---|---|---|---|---|
| 1,024 | 43 | +0.024 (-0.013 to +0.061) | -0.233 (-0.323 to -0.142) | -0.238 (-0.318 to -0.158) | -0.065 (-0.100 to -0.030) | +0.072 (-0.006 to +0.149) |
| 2,048 | 85 | +0.024 (-0.013 to +0.061) | -0.187 (-0.282 to -0.093) | -0.199 (-0.271 to -0.128) | +0.013 (-0.062 to +0.088) | +0.046 (-0.017 to +0.109) |
| 4,096 | 171 | +0.018 (-0.021 to +0.056) | -0.087 (-0.199 to +0.026) | -0.098 (-0.197 to +0.001) | +0.032 (-0.082 to +0.146) | +0.002 (-0.052 to +0.056) |
| 8,192 | 341 | +0.018 (-0.021 to +0.056) | -0.020 (-0.154 to +0.114) | -0.037 (-0.095 to +0.021) | +0.010 (-0.042 to +0.062) | +0.020 (-0.040 to +0.080) |

## Decision (prediction fixed before running)

- Page-local difference by P: 1,024: -0.233, 2,048: -0.187, 4,096: -0.087, 8,192: -0.020; monotone increase: yes
- (P = 8,192) minus (P = 1,024) page-local difference: +0.213 (+0.052 to +0.374) -> **M1: mechanism supported**
