# X97: self-censored page start against stateful, page-local and lookback (2026-12-02)

X55's 360 segments, same front-end, matching, merging, scoring from page 16, held-out knob at a budget of 10 x the true-event bytes. R2c: page-local running mean started from the page's samples outside runs with z > k (+- 128 samples) of a first page-local pass at the same structure and knob; R2c3: censoring at 3.

| detector | held-out recall per unit | mean | difference to stateful (95 % t) |
|---|---|---|---|
| stateful | 0.24, 0.40, 0.51, 0.55, 0.31, 0.43 | 0.407 | - |
| page-local (L = 0) | 0.15, 0.30, 0.37, 0.27, 0.09, 0.13 | 0.220 | -0.187 (-0.282 to -0.093) |
| lookback L = 2 | 0.26, 0.45, 0.49, 0.64, 0.31, 0.57 | 0.453 | +0.046 (-0.017 to +0.109) |
| self-censored start (censor at k) | 0.15, 0.30, 0.37, 0.27, 0.09, 0.13 | 0.220 | -0.187 (-0.282 to -0.093) |
| self-censored start (censor at 3) | 0.12, 0.33, 0.40, 0.41, 0.13, 0.24 | 0.270 | -0.137 (-0.185 to -0.089) |

## Judgement (fixed in SPEC/experiments.md X97)

- C-1 R2c - stateful: -0.187 (-0.282 to -0.093) -> **censoring does not remove the loss**
- report: R2c - page-local +0.000 (+0.000 to +0.000)
- check against X55 (same pipeline): stateful, page-local and L = 2 means should equal X55's 0.41 / 0.22 / 0.45

Note (after the run): R2c's held-out recall equals page-local detection's in every unit. Censoring at the detection
knob changes only pages where the first pass already crossed k: over all 68,040 (trial, structure, knob) rows it changes
the event count in 7,601 and the true positives in only 65 (16 up, 49 down), so the calls that page-local detection
misses - in pages where nothing crossed k - are untouched. Censoring at 3 (below the selected knobs) recovers +0.05.
