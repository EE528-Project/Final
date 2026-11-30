# X52: natural flight calls on non-stationary backgrounds, BirdVox-full-night (2026-11-30, confirmatory)

Six autonomous recording units (groups), 60 trials of 64 pages each per unit (24 kHz, 5.46 s), 16-tap 2-9 kHz band-pass, match +-1,200 samples, merge 1,200 samples; knob chosen leaving one unit out. Per held-out unit: recall at a budget of twice the true-event bytes, and bytes at matched recall 0.95 where reached. Differences and ratios to the stateful running mean: mean over units with a 95 % t interval.

Trials: 360 (60-60 per unit); true calls per trial: mean 0.94, trials without calls 228; calls scored from page 16: 248. Recall, bytes and rho are pooled over the trials of each held-out unit (deviation, SPEC/CHANGELOG).

## Scored from page 0

| detector | budget recall (mean over units) | difference to stateful (95 % t) | units | bytes at recall 0.95, ratio to stateful (95 % t) | units |
|---|---|---|---|---|---|
| stateful | 0.107 | +0.000 (+0.000 to +0.000) | 6 | - | 0 |
| page-local (L = 0) | 0.035 | -0.071 (-0.150 to +0.007) | 6 | - | 0 |
| lookback L = 1 | 0.099 | -0.008 (-0.058 to +0.043) | 6 | - | 0 |
| lookback L = 2 | 0.109 | +0.002 (-0.054 to +0.059) | 6 | - | 0 |
| backward-pass start, float model | 0.035 | -0.071 (-0.150 to +0.007) | 6 | - | 0 |
| backward-pass start, datapath definition | 0.024 | -0.082 (-0.160 to -0.004) | 6 | - | 0 |

## Scored from page 16

| detector | budget recall (mean over units) | difference to stateful (95 % t) | units | bytes at recall 0.95, ratio to stateful (95 % t) | units |
|---|---|---|---|---|---|
| stateful | 0.081 | +0.000 (+0.000 to +0.000) | 6 | - | 0 |
| page-local (L = 0) | 0.029 | -0.052 (-0.144 to +0.041) | 6 | - | 0 |
| lookback L = 1 | 0.093 | +0.012 (-0.046 to +0.069) | 6 | - | 0 |
| lookback L = 2 | 0.105 | +0.023 (-0.037 to +0.084) | 6 | - | 0 |
| backward-pass start, float model | 0.029 | -0.052 (-0.144 to +0.041) | 6 | - | 0 |
| backward-pass start, datapath definition | 0.020 | -0.062 (-0.146 to +0.023) | 6 | - | 0 |

## Decisions (criteria fixed before the audio was downloaded; scored from page 16)

- C2', page-local cost on natural non-stationary backgrounds: **inconclusive**
- C1, two pages of lookback within 0.02 of the stateful detector's budget recall: **not confirmed**
- C3, the backward-pass start removes more than half of the page-local cost: **not applicable**
