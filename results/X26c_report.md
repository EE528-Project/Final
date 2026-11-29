# X26: natural seismic events (Ridgecrest 2019, analyst P picks; 3 stations x 48 h at 20 Hz)

Trials: station x 6-h segment; picks: 3297 per band in total. Held-out = leave one station out within a band. Values: mean over the 3 stations (per-station in brackets).

## Byte budget rho <= 2, 6 stations (CLC / JRC2 / TEH / SRT / MPM / WAS2): held-out recall (per station), held-out bytes % of raw

| detector | Ridgecrest 1-9 Hz | Ridgecrest 2-9 Hz | Ridgecrest 3-9 Hz |
|---|---|---|---|
| PACT | 0.271 (0.16 / 0.19 / 0.32 / 0.25 / 0.27 / 0.45), 9.5 % | - | - |
| page-restarted running mean | 0.321 (0.18 / 0.20 / 0.40 / 0.29 / 0.32 / 0.53), 9.6 % | - | - |
| running mean | 0.316 (0.17 / 0.20 / 0.41 / 0.28 / 0.32 / 0.51), 9.5 % | 0.271 (0.10 / 0.10 / 0.54 / 0.17 / 0.20 / 0.51), 8.4 % | 0.272 (0.10 / 0.11 / 0.53 / 0.18 / 0.21 / 0.51), 8.5 % |
| STA/LTA | 0.330 (0.16 / 0.18 / 0.39 / 0.29 / 0.36 / 0.60), 9.6 % | 0.283 (0.06 / 0.09 / 0.57 / 0.15 / 0.20 / 0.63), 7.6 % | 0.267 (0.06 / 0.06 / 0.49 / 0.15 / 0.20 / 0.64), 7.8 % |
| page-reset STA/LTA | 0.337 (0.16 / 0.18 / 0.46 / 0.28 / 0.35 / 0.59), 9.3 % | - | - |
| page-restarted STA/LTA | 0.320 (0.15 / 0.17 / 0.38 / 0.28 / 0.35 / 0.58), 9.5 % | 0.289 (0.08 / 0.07 / 0.56 / 0.17 / 0.24 / 0.62), 8.2 % | 0.271 (0.08 / 0.07 / 0.47 / 0.18 / 0.21 / 0.62), 8.5 % |

## Byte budget rho <= 2, the 3 stations of the X26 rule only (selection among them): held-out recall

| detector | Ridgecrest 1-9 Hz | Ridgecrest 2-9 Hz | Ridgecrest 3-9 Hz |
|---|---|---|---|
| PACT | 0.263 (0.17 / 0.20 / 0.42), 11.3 % | - | - |
| page-restarted running mean | 0.288 (0.19 / 0.21 / 0.47), 10.7 % | - | - |
| running mean | 0.289 (0.18 / 0.21 / 0.48), 10.7 % | 0.280 (0.10 / 0.11 / 0.63), 12.8 % | 0.294 (0.12 / 0.13 / 0.63), 11.0 % |
| STA/LTA | 0.322 (0.16 / 0.30 / 0.51), 11.8 % | 0.324 (0.09 / 0.09 / 0.79), 9.3 % | 0.296 (0.09 / 0.10 / 0.71), 8.9 % |
| page-reset STA/LTA | 0.320 (0.16 / 0.30 / 0.50), 11.5 % | 0.362 (0.15 / 0.17 / 0.77), 10.9 % | 0.326 (0.10 / 0.17 / 0.70), 10.5 % |
| page-restarted STA/LTA | 0.312 (0.15 / 0.28 / 0.50), 11.5 % | 0.314 (0.09 / 0.09 / 0.77), 9.6 % | 0.313 (0.09 / 0.08 / 0.76), 9.3 % |

## Held-out recall vs held-out bytes across budgets (mean of stations; recall @ bytes %)

| detector | band | B=1 | B=1.5 | B=2 | B=3 | B=4 |
|---|---|---|---|---|---|---|
| PACT | Ridgecrest 1-9 Hz | - | - | 0.271 @ 9.5 | 0.330 @ 13.7 | 0.368 @ 17.8 |
| page-restarted running mean | Ridgecrest 1-9 Hz | - | - | 0.321 @ 9.6 | 0.361 @ 14.1 | 0.386 @ 18.2 |
| running mean | Ridgecrest 1-9 Hz | - | 0.218 @ 6.6 | 0.316 @ 9.5 | 0.351 @ 13.8 | 0.370 @ 18.0 |
| STA/LTA | Ridgecrest 1-9 Hz | - | 0.203 @ 5.8 | 0.330 @ 9.6 | 0.502 @ 14.4 | 0.530 @ 18.3 |
| page-reset STA/LTA | Ridgecrest 1-9 Hz | - | - | 0.337 @ 9.3 | 0.490 @ 14.2 | 0.519 @ 18.4 |
| page-restarted STA/LTA | Ridgecrest 1-9 Hz | - | 0.212 @ 6.6 | 0.320 @ 9.5 | 0.484 @ 14.2 | 0.515 @ 18.3 |
| PACT | Ridgecrest 2-9 Hz | - | - | - | 0.331 @ 12.5 | 0.367 @ 16.5 |
| page-restarted running mean | Ridgecrest 2-9 Hz | - | - | - | 0.365 @ 12.5 | 0.378 @ 16.3 |
| running mean | Ridgecrest 2-9 Hz | - | - | 0.271 @ 8.4 | 0.353 @ 12.6 | 0.364 @ 16.1 |
| STA/LTA | Ridgecrest 2-9 Hz | - | 0.208 @ 6.1 | 0.283 @ 7.6 | 0.475 @ 13.5 | 0.547 @ 18.0 |
| page-reset STA/LTA | Ridgecrest 2-9 Hz | - | - | - | 0.467 @ 13.5 | 0.537 @ 17.8 |
| page-restarted STA/LTA | Ridgecrest 2-9 Hz | - | - | 0.289 @ 8.2 | 0.459 @ 13.5 | 0.534 @ 17.9 |
| PACT | Ridgecrest 3-9 Hz | - | - | - | 0.341 @ 12.8 | 0.366 @ 16.8 |
| page-restarted running mean | Ridgecrest 3-9 Hz | - | - | - | 0.363 @ 12.9 | 0.381 @ 16.8 |
| running mean | Ridgecrest 3-9 Hz | - | - | 0.272 @ 8.5 | 0.349 @ 12.9 | 0.360 @ 16.8 |
| STA/LTA | Ridgecrest 3-9 Hz | - | 0.192 @ 6.4 | 0.267 @ 7.8 | 0.461 @ 13.7 | 0.541 @ 18.3 |
| page-reset STA/LTA | Ridgecrest 3-9 Hz | - | - | - | 0.472 @ 13.8 | 0.548 @ 18.3 |
| page-restarted STA/LTA | Ridgecrest 3-9 Hz | - | - | 0.271 @ 8.5 | 0.448 @ 13.7 | 0.543 @ 18.3 |
