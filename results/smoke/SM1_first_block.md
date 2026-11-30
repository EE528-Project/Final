# SM1 smoke: page-local first-block start (2026-11-30, exploratory)

X55 exploration segments, scored from page 16, budget-10x held-out recall; stateful 0.407.

| detector | recall | difference to stateful (95 % t) |
|---|---|---|
| page-local, own-page start | 0.220 | -0.187 (-0.282 to -0.093) |
| page-local, first-128-sample start | 0.268 | -0.139 (-0.216 to -0.063) |
| page-local, first-512-sample start | 0.276 | -0.131 (-0.197 to -0.065) |
| lookback L = 1 | 0.420 | +0.013 (-0.062 to +0.088) |
| page-local, stored 17-value sketch | 0.434 | +0.027 (-0.089 to +0.143) |

**Go/no-go (fixed before running): NO-GO**
