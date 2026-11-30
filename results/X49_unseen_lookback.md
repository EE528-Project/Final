# X49: lookback claims on data not used in design (2026-11-30, confirmatory, rules fixed before results)

Unchanged protocol: every detector run over the whole trial and scored from page 16; selection leaving one group out within each signal; bytes (% of raw) at matched held-out recall 0.95 (X41 method; - = recall 0.95 not reached or out of interpolation range) and held-out recall at a budget of twice the true-event bytes.

Trials (groups): SVDB-ECG 78 (78), Spike-pos 20 (4), Spike-neg 20 (4).

## Bytes at matched held-out recall 0.95

| detector | SVDB-ECG | Spike-pos | Spike-neg | ratio to stateful, SVDB-ECG | ratio to stateful, Spike-pos | ratio to stateful, Spike-neg |
|---|---|---|---|---|---|---|
| stateful | 99.38 | - | - | 1.000 | - | - |
| page-local (L = 0) | 99.52 | - | - | 1.001 | - | - |
| lookback L = 1 | 99.50 | - | - | 1.001 | - | - |
| lookback L = 2 | 99.50 | - | - | 1.001 | - | - |
| page-local, backward-pass start | 99.61 | - | - | 1.002 | - | - |

## Held-out recall at a budget of twice the true-event bytes

| detector | SVDB-ECG | Spike-pos | Spike-neg |
|---|---|---|---|
| stateful | 0.978 | 0.706 | 0.366 |
| page-local (L = 0) | 0.979 | 0.718 | 0.361 |
| lookback L = 1 | 0.981 | 0.717 | 0.355 |
| lookback L = 2 | 0.979 | 0.727 | 0.384 |
| page-local, backward-pass start | 0.979 | 0.711 | 0.353 |

## Decisions (criteria fixed before the results)

- C1, two pages of lookback match the stateful detector (G2 / D2 bytes within 0.95-1.05 on every unseen signal where both reach recall 0.95, and recall at the budget not more than 0.02 below): **confirmed** (ratios: SVDB-ECG 1.001).
- C2, page-local detection costs bytes (R2w / D2 above 1.05 on at least one signal and below 0.95 on none; contradicted if at most 1.00 on all): **inconclusive** (ratios: SVDB-ECG 1.001).
