# X26: natural seismic events (Ridgecrest 2019, analyst P picks; 6 stations x 48 h at 20 Hz)

Trials: station x 6-h segment; picks: 9891 per band in total. Held-out = leave one station out within a band. Values: mean over the 3 stations (per-station in brackets).

## Byte budget rho <= 2, 6 stations (CLC / JRC2 / TEH / SRT / MPM / WAS2): held-out recall (per station), held-out bytes % of raw

| detector | Ridgecrest 1-9 Hz |
|---|---|
| PACT | 0.287 (0.25 / 0.19 / 0.32 / 0.25 / 0.27 / 0.45), 10.3 % |
| page-restarted running mean | 0.339 (0.29 / 0.20 / 0.40 / 0.29 / 0.32 / 0.53), 10.4 % |
| PACT, one candidate | 0.288 (0.25 / 0.19 / 0.31 / 0.24 / 0.27 / 0.46), 10.3 % |
| running mean | 0.334 (0.28 / 0.20 / 0.41 / 0.28 / 0.32 / 0.51), 10.3 % |
| STA/LTA | 0.345 (0.25 / 0.18 / 0.39 / 0.29 / 0.36 / 0.60), 10.4 % |
| page-reset STA/LTA | 0.354 (0.25 / 0.18 / 0.46 / 0.28 / 0.36 / 0.59), 10.2 % |
| page-restarted STA/LTA | 0.335 (0.24 / 0.17 / 0.38 / 0.28 / 0.35 / 0.58), 10.3 % |
| centred MAD | - |
| CA-CFAR | 0.279 (0.20 / 0.17 / 0.33 / 0.28 / 0.29 / 0.40), 10.1 % |
| OS-CFAR | 0.262 (0.23 / 0.21 / 0.24 / 0.21 / 0.23 / 0.44), 14.1 % |

## Byte budget rho <= 2, the 3 stations of the X26 rule only (selection among them): held-out recall

| detector | Ridgecrest 1-9 Hz |
|---|---|
| PACT | 0.297 (0.27 / 0.20 / 0.42), 13.0 % |
| page-restarted running mean | 0.325 (0.30 / 0.21 / 0.47), 12.5 % |
| PACT, one candidate | 0.291 (0.26 / 0.19 / 0.42), 12.6 % |
| running mean | 0.325 (0.28 / 0.21 / 0.48), 12.3 % |
| STA/LTA | 0.353 (0.25 / 0.30 / 0.51), 13.4 % |
| page-reset STA/LTA | 0.352 (0.26 / 0.30 / 0.50), 13.0 % |
| page-restarted STA/LTA | 0.345 (0.25 / 0.28 / 0.50), 13.4 % |
| CA-CFAR | 0.305 (0.21 / 0.18 / 0.52), 13.2 % |
| OS-CFAR | - |

## Held-out recall vs held-out bytes across budgets (mean of stations; recall @ bytes %)

| detector | band | B=1 | B=1.5 | B=2 | B=3 | B=4 |
|---|---|---|---|---|---|---|
| PACT | Ridgecrest 1-9 Hz | - | - | 0.287 @ 10.3 | 0.348 @ 14.7 | 0.388 @ 19.1 |
| page-restarted running mean | Ridgecrest 1-9 Hz | - | - | 0.339 @ 10.4 | 0.382 @ 15.2 | 0.407 @ 19.5 |
| PACT, one candidate | Ridgecrest 1-9 Hz | - | - | 0.288 @ 10.3 | 0.350 @ 14.5 | 0.389 @ 19.0 |
| running mean | Ridgecrest 1-9 Hz | - | 0.228 @ 7.1 | 0.334 @ 10.3 | 0.371 @ 14.8 | 0.391 @ 19.4 |
| STA/LTA | Ridgecrest 1-9 Hz | - | 0.210 @ 6.2 | 0.345 @ 10.4 | 0.531 @ 15.6 | 0.561 @ 19.7 |
| page-reset STA/LTA | Ridgecrest 1-9 Hz | - | - | 0.354 @ 10.2 | 0.518 @ 15.4 | 0.549 @ 19.7 |
| page-restarted STA/LTA | Ridgecrest 1-9 Hz | - | 0.219 @ 7.0 | 0.335 @ 10.3 | 0.512 @ 15.4 | 0.545 @ 19.7 |
| centred MAD | Ridgecrest 1-9 Hz | - | - | - | - | - |
| CA-CFAR | Ridgecrest 1-9 Hz | 0.140 @ 5.9 | 0.194 @ 8.6 | 0.279 @ 10.1 | 0.348 @ 14.3 | 0.391 @ 17.9 |
| OS-CFAR | Ridgecrest 1-9 Hz | - | - | 0.262 @ 14.1 | 0.304 @ 14.5 | 0.375 @ 21.4 |
