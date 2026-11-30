# R1b: budget recall with the knob held out (2026-12-01, exploratory)

Definition: SPEC/experiments.md R1b. Scored from page 16; differences over the six units, 95 % t and the exact two-sided sign-flip test (64 sign patterns).

## X55 segments (360)

| detector | recall at 10x (realized rho) | minus D2p (95 % t; sign-flip p) | minus D2 (95 % t) | minus D2p at 5x / 20x |
|---|---|---|---|---|
| stateful, cross-page runs | 0.149 (1.2) | -0.325 (-0.481 to -0.170; p = 0.031) | +0.000 (+0.000 to +0.000) | -0.241 / -0.480 |
| stateful, page-scoped events (primary reference) | 0.474 (10.2) | +0.000 (+0.000 to +0.000; p = 1.000) | +0.325 (+0.170 to +0.481) | +0.000 / +0.000 |
| page-local, own-page start | 0.254 (10.7) | -0.220 (-0.313 to -0.128; p = 0.031) | +0.105 (-0.009 to +0.219) | -0.211 / -0.279 |
| lookback L = 1 | 0.460 (10.5) | -0.014 (-0.059 to +0.031; p = 0.406) | +0.311 (+0.132 to +0.491) | -0.019 / -0.054 |
| lookback L = 2 | 0.500 (10.5) | +0.026 (-0.017 to +0.068; p = 0.250) | +0.351 (+0.166 to +0.536) | +0.010 / +0.006 |
| backward-pass start (float) | 0.241 (10.2) | -0.234 (-0.340 to -0.127; p = 0.031) | +0.092 (-0.026 to +0.209) | -0.228 / -0.265 |
| backward-pass start (datapath) | 0.226 (10.3) | -0.248 (-0.364 to -0.132; p = 0.031) | +0.077 (-0.039 to +0.194) | -0.224 / -0.272 |
| call-masked start (oracle) | 0.437 (10.6) | -0.038 (-0.110 to +0.035; p = 0.219) | +0.288 (+0.099 to +0.476) | -0.062 / -0.095 |
| robust median start | 0.274 (11.0) | -0.201 (-0.310 to -0.091; p = 0.031) | +0.125 (-0.016 to +0.265) | -0.200 / -0.267 |
| PACT | 0.234 (10.4) | -0.240 (-0.368 to -0.112; p = 0.031) | +0.085 (+0.002 to +0.168) | -0.223 / -0.246 |
| previous-page statistics (oracle) | 0.460 (10.4) | -0.014 (-0.066 to +0.037; p = 0.500) | +0.311 (+0.132 to +0.490) | -0.026 / -0.055 |
| stored 17-value page sketch | 0.462 (10.6) | -0.012 (-0.073 to +0.049; p = 0.625) | +0.313 (+0.136 to +0.491) | -0.037 / -0.056 |
| recency-weighted sketch, 54 values | 0.434 (10.6) | -0.041 (-0.111 to +0.030; p = 0.219) | +0.284 (+0.105 to +0.464) | -0.041 / -0.083 |
| recency-weighted sketch, 147 values | 0.462 (10.2) | -0.012 (-0.036 to +0.012; p = 0.281) | +0.313 (+0.171 to +0.455) | -0.039 / -0.019 |

## X62 fresh segments (1,800)

| detector | recall at 10x (realized rho) | minus D2p (95 % t; sign-flip p) | minus D2 (95 % t) | minus D2p at 5x / 20x |
|---|---|---|---|---|
| stateful, cross-page runs | 0.097 (1.2) | -0.317 (-0.387 to -0.247; p = 0.031) | +0.000 (+0.000 to +0.000) | -0.209 / -0.434 |
| stateful, page-scoped events (primary reference) | 0.414 (10.5) | +0.000 (+0.000 to +0.000; p = 1.000) | +0.317 (+0.247 to +0.387) | +0.000 / +0.000 |
| page-local, own-page start | 0.201 (10.6) | -0.212 (-0.277 to -0.148; p = 0.031) | +0.104 (+0.054 to +0.155) | -0.177 / -0.205 |
| lookback L = 1 | 0.374 (10.5) | -0.040 (-0.098 to +0.018; p = 0.156) | +0.277 (+0.193 to +0.361) | -0.037 / -0.025 |
| lookback L = 2 | 0.398 (10.4) | -0.016 (-0.059 to +0.028; p = 0.438) | +0.301 (+0.226 to +0.376) | -0.013 / +0.009 |
| previous-page statistics (oracle) | 0.376 (10.6) | -0.038 (-0.101 to +0.025; p = 0.250) | +0.279 (+0.199 to +0.359) | -0.038 / -0.031 |
| stored 17-value page sketch | 0.372 (10.7) | -0.041 (-0.105 to +0.022; p = 0.188) | +0.276 (+0.189 to +0.362) | -0.043 / -0.043 |
| recency-weighted sketch, 54 values | 0.373 (10.8) | -0.040 (-0.134 to +0.054; p = 0.438) | +0.277 (+0.175 to +0.379) | -0.050 / -0.039 |
| recency-weighted sketch, 147 values | 0.399 (10.5) | -0.014 (-0.025 to -0.004; p = 0.031) | +0.302 (+0.228 to +0.377) | -0.012 / +0.003 |

