# X100: independent confirmation on NBM community recordings (2026-12-02)

NBM (Zenodo 14039937) train_nbm_orig, 300 files drawn by rule; trials kept (>= 64 pages at 24 kHz): 295; six random file folds (not independent recorders). Truth: bird-species labels overlapping 2.5-8.5 kHz; label completeness not guaranteed. Scoring from page 16. Metric (a): structure from the other folds, each fold's own operating point at exactly 10 x the true-event bytes; (b) threshold transferred from the other folds.

Calls scored per fold: g1: 229, g2: 150, g3: 191, g4: 179, g5: 216, g6: 150; trials per fold: g1: 48, g2: 49, g3: 50, g4: 49, g5: 50, g6: 49

| detector | (a) recall per fold | (a) mean | (a) diff to reference (95 % t), p | (b) mean | (b) diff (95 % t) |
|---|---|---|---|---|---|
| stateful, page-scoped events (reference) | 0.60, 0.43, 0.59, 0.63, 0.63, 0.61 | 0.583 | - | 0.538 | - |
| page-local | 0.52, 0.37, 0.52, 0.56, 0.54, 0.56 | 0.510 | -0.073 (-0.088 to -0.057), p = 0.031 | 0.485 | -0.053 (-0.081 to -0.025) |
| stored 17-value sketch | 0.57, 0.42, 0.58, 0.61, 0.62, 0.64 | 0.574 | -0.009 (-0.031 to +0.014), p = 0.375 | 0.539 | +0.001 (-0.033 to +0.035) |
| page j-1 statistics (no read) | 0.56, 0.42, 0.58, 0.61, 0.62, 0.65 | 0.575 | -0.007 (-0.035 to +0.020), p = 0.531 | 0.545 | +0.007 (-0.027 to +0.041) |
| page j-2 statistics (no read, one-page gap) | 0.57, 0.41, 0.58, 0.62, 0.62, 0.64 | 0.574 | -0.008 (-0.032 to +0.015), p = 0.344 | 0.555 | +0.017 (-0.031 to +0.065) |
| lookback L = 1 | 0.60, 0.43, 0.59, 0.62, 0.65, 0.63 | 0.587 | +0.005 (-0.010 to +0.019), p = 0.500 | 0.540 | +0.002 (-0.008 to +0.012) |
| lookback L = 2 | 0.60, 0.43, 0.59, 0.62, 0.65, 0.63 | 0.588 | +0.005 (-0.009 to +0.019), p = 0.500 | 0.529 | -0.009 (-0.032 to +0.014) |

## Judgement (fixed in SPEC/experiments.md X100)

- feasibility (reference mean recall >= 0.3): **feasible** (0.583)
- N1 page-local - reference: -0.073 (-0.088 to -0.057), p = 0.031 -> **loss replicated**
- N2 lookback L = 2 - reference: +0.005 (-0.009 to +0.019), p = 0.500 -> **equivalent (0.05)**
- N3 page j-2 start - lookback L = 2: -0.014 (-0.031 to +0.004), p = 0.125 -> **gap start (no read) as good as lookback (0.05)**
- N4 page j-2 start - page j-1 start: -0.001 (-0.009 to +0.008), p = 0.812 -> **not shown**
