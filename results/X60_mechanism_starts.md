# X60: start states of the page-local detector on the X55 segments (2026-11-30, mechanism test)

Same 360 BirdVox segments as X55 and X56; scored from page 16; held-out recall at a budget of 10 x the true-event bytes, knob chosen leaving one unit out; difference to the stateful running mean per unit (mean, 95 % t over 6 units). Stateful recall: 0.407.

| detector | budget-10x recall (mean) | difference to stateful (95 % t) |
|---|---|---|
| page-local, own-page start | 0.220 | -0.187 (-0.282 to -0.093) |
| page-local, robust median start | 0.220 | -0.187 (-0.241 to -0.133) |
| PACT (robust page detector) | 0.190 | -0.217 (-0.292 to -0.141) |
| page-local, call-masked start (oracle) | 0.426 | +0.019 (-0.097 to +0.135) |
| page-local, previous-page statistics (oracle sketch) | 0.432 | +0.025 (-0.088 to +0.138) |
| page-local, stored 17-value sketch | 0.434 | +0.027 (-0.089 to +0.143) |
| lookback L = 1 | 0.420 | +0.013 (-0.062 to +0.088) |
| lookback L = 2 | 0.453 | +0.046 (-0.017 to +0.109) |

## Decisions (fixed before running)

- M1, call contamination: masked minus own-page start +0.207 (+0.067 to +0.346) -> **masking the calls recovers part of the loss (contamination supported)**
- M2, zero-read robust starts: median start **does not remove the cost**; PACT **does not remove the cost**
- M3, exact previous-page statistics (upper bound for any stored sketch): **inconclusive**
- M4, stored 17-value sketch: **inconclusive**

Measured call extents (envelope above max(peak - 20 dB, floor + 3 dB) around each annotation): median 5 ms, IQR 2-18 ms (r = extent / 85 ms: median 0.06); 338 calls. Pages where the masked start borrowed the previous page: 37 of 23040.
