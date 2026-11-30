# X55: BirdVox confirmatory test at a reachable operating point, fresh segments (2026-11-30)

Segments disjoint from X52 (same recordings and night), 60 per unit; recall, bytes and rho pooled over each unit's trials; knob chosen leaving one unit out. Primary: held-out recall at a budget of 10 x the true-event bytes, difference to the stateful running mean per unit (mean, 95 % t). Secondary: bytes at matched held-out recall 0.5 (selection targets 0.40-0.60), ratio per unit (geometric mean, 95 % t).

Trials: 360; calls per trial: mean 0.94, trials without calls 221; calls scored from page 16: 252.

## Scored from page 16

| detector | budget-10x recall (mean) | difference to stateful (95 % t) | bytes at recall 0.5, ratio (95 % t) |
|---|---|---|---|
| stateful | 0.407 | +0.000 (+0.000 to +0.000) | 1.000 (1.00-1.00), 5 units |
| stateful, page-scoped events (control) | 0.431 | +0.024 (-0.013 to +0.061) | 1.037 (0.72-1.50), 3 units |
| page-local (L = 0) | 0.220 | -0.187 (-0.282 to -0.093) | 1.738 (1.24-2.45), 3 units |
| lookback L = 1 | 0.420 | +0.013 (-0.062 to +0.088) | 0.915 (0.79-1.06), 5 units |
| lookback L = 2 | 0.453 | +0.046 (-0.017 to +0.109) | 0.754 (0.06-10.12), 2 units |
| backward-pass start, float model | 0.208 | -0.199 (-0.271 to -0.128) | - |
| backward-pass start, datapath definition | 0.195 | -0.213 (-0.255 to -0.170) | 1.964 (0.20-19.33), 2 units |

## Scored from page 0

| detector | budget-10x recall (mean) | difference to stateful (95 % t) | bytes at recall 0.5, ratio (95 % t) |
|---|---|---|---|
| stateful | 0.378 | +0.000 (+0.000 to +0.000) | 1.000 (1.00-1.00), 5 units |
| stateful, page-scoped events (control) | 0.402 | +0.025 (-0.019 to +0.068) | 1.077 (1.04-1.12), 3 units |
| page-local (L = 0) | 0.233 | -0.145 (-0.241 to -0.049) | 1.681 (0.94-3.01), 3 units |
| lookback L = 1 | 0.408 | +0.030 (-0.068 to +0.128) | 0.975 (0.60-1.58), 3 units |
| lookback L = 2 | 0.435 | +0.057 (-0.003 to +0.116) | 0.919 (0.85-0.99), 4 units |
| backward-pass start, float model | 0.198 | -0.180 (-0.243 to -0.118) | 1.679 (0.87-3.24), 3 units |
| backward-pass start, datapath definition | 0.188 | -0.190 (-0.234 to -0.146) | 1.771 (1.23-2.55), 4 units |

## Decisions (criteria fixed before the segments were drawn; scored from page 16)

- Feasibility (stateful budget-10x recall >= 0.3): **met** (0.407)
- C2'', page-local cost: **cost confirmed**
- C1', two pages of lookback equivalent to the stateful detector (margin 0.05): **equivalence not shown**
- C3', backward-pass start (datapath definition): **does not remove the cost**
- Control, stateful with page-scoped events: **control differs**
