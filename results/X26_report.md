# X26: natural seismic events (Ridgecrest 2019, analyst P picks; 3 stations x 48 h at 20 Hz)

Trials: station x 6-h segment; picks: 3297 per band in total. Held-out = leave one station out within a band. Values: mean over the 3 stations (per-station in brackets).

## Byte budget rho <= 2, 6 stations (CLC / JRC2 / TEH / SRT / MPM / WAS2): held-out recall (per station), held-out bytes % of raw

| detector | Ridgecrest 1-9 Hz | Ridgecrest 2-9 Hz | Ridgecrest 3-9 Hz |
|---|---|---|---|
| PACT | 0.271 (0.16 / 0.19 / 0.32 / 0.25 / 0.27 / 0.45), 9.5 % | - | - |
| page-restarted running mean | 0.321 (0.18 / 0.20 / 0.40 / 0.29 / 0.32 / 0.53), 9.6 % | - | - |
| PACT, one candidate | 0.272 (0.16 / 0.19 / 0.31 / 0.24 / 0.27 / 0.46), 9.5 % | - | - |
| running mean | 0.316 (0.17 / 0.20 / 0.41 / 0.28 / 0.32 / 0.51), 9.5 % | 0.271 (0.10 / 0.10 / 0.54 / 0.17 / 0.20 / 0.51), 8.4 % | 0.272 (0.10 / 0.11 / 0.53 / 0.18 / 0.21 / 0.51), 8.5 % |
| STA/LTA | 0.330 (0.16 / 0.18 / 0.39 / 0.29 / 0.36 / 0.60), 9.6 % | 0.283 (0.06 / 0.09 / 0.57 / 0.15 / 0.20 / 0.63), 7.6 % | 0.267 (0.06 / 0.06 / 0.49 / 0.15 / 0.20 / 0.64), 7.8 % |
| centred MAD | - | - | - |
| CA-CFAR | 0.267 (0.13 / 0.17 / 0.33 / 0.28 / 0.29 / 0.40), 9.4 % | 0.249 (0.09 / 0.09 / 0.48 / 0.18 / 0.33 / 0.33), 9.3 % | 0.237 (0.10 / 0.09 / 0.46 / 0.18 / 0.25 / 0.35), 8.7 % |
| OS-CFAR | 0.247 (0.15 / 0.21 / 0.24 / 0.21 / 0.23 / 0.44), 12.8 % | - | 0.272 (0.12 / 0.11 / 0.49 / 0.23 / 0.34 / 0.34), 9.5 % |

## Byte budget rho <= 2, the 3 stations of the X26 rule only (selection among them): held-out recall

| detector | Ridgecrest 1-9 Hz | Ridgecrest 2-9 Hz | Ridgecrest 3-9 Hz |
|---|---|---|---|
| PACT | 0.263 (0.17 / 0.20 / 0.42), 11.3 % | - | - |
| page-restarted running mean | 0.288 (0.19 / 0.21 / 0.47), 10.7 % | - | - |
| PACT, one candidate | 0.259 (0.16 / 0.19 / 0.42), 10.9 % | - | - |
| running mean | 0.289 (0.18 / 0.21 / 0.48), 10.7 % | 0.280 (0.10 / 0.11 / 0.63), 12.8 % | 0.294 (0.12 / 0.13 / 0.63), 11.0 % |
| STA/LTA | 0.322 (0.16 / 0.30 / 0.51), 11.8 % | 0.324 (0.09 / 0.09 / 0.79), 9.3 % | 0.296 (0.09 / 0.10 / 0.71), 8.9 % |
| centred MAD | - | - | - |
| CA-CFAR | 0.278 (0.13 / 0.18 / 0.52), 11.8 % | 0.296 (0.11 / 0.13 / 0.65), 12.6 % | 0.297 (0.11 / 0.13 / 0.65), 12.4 % |
| OS-CFAR | - | - | 0.305 (0.12 / 0.15 / 0.64), 11.3 % |

## Held-out recall vs held-out bytes across budgets (mean of stations; recall @ bytes %)

| detector | band | B=1 | B=1.5 | B=2 | B=3 | B=4 |
|---|---|---|---|---|---|---|
| PACT | Ridgecrest 1-9 Hz | - | - | 0.271 @ 9.5 | 0.330 @ 13.7 | 0.368 @ 17.8 |
| page-restarted running mean | Ridgecrest 1-9 Hz | - | - | 0.321 @ 9.6 | 0.361 @ 14.1 | 0.386 @ 18.2 |
| PACT, one candidate | Ridgecrest 1-9 Hz | - | - | 0.272 @ 9.5 | 0.332 @ 13.5 | 0.369 @ 17.8 |
| running mean | Ridgecrest 1-9 Hz | - | 0.218 @ 6.6 | 0.316 @ 9.5 | 0.351 @ 13.8 | 0.370 @ 18.0 |
| STA/LTA | Ridgecrest 1-9 Hz | - | 0.203 @ 5.8 | 0.330 @ 9.6 | 0.502 @ 14.4 | 0.530 @ 18.3 |
| centred MAD | Ridgecrest 1-9 Hz | - | - | - | - | - |
| CA-CFAR | Ridgecrest 1-9 Hz | 0.135 @ 5.2 | 0.186 @ 7.7 | 0.267 @ 9.4 | 0.334 @ 13.5 | 0.374 @ 16.9 |
| OS-CFAR | Ridgecrest 1-9 Hz | - | - | 0.247 @ 12.8 | 0.289 @ 13.5 | 0.354 @ 19.7 |
| PACT | Ridgecrest 2-9 Hz | - | - | - | 0.331 @ 12.5 | 0.367 @ 16.5 |
| page-restarted running mean | Ridgecrest 2-9 Hz | - | - | - | 0.365 @ 12.5 | 0.378 @ 16.3 |
| PACT, one candidate | Ridgecrest 2-9 Hz | - | - | - | 0.332 @ 12.4 | 0.369 @ 16.7 |
| running mean | Ridgecrest 2-9 Hz | - | - | 0.271 @ 8.4 | 0.353 @ 12.6 | 0.364 @ 16.1 |
| STA/LTA | Ridgecrest 2-9 Hz | - | 0.208 @ 6.1 | 0.283 @ 7.6 | 0.475 @ 13.5 | 0.547 @ 18.0 |
| centred MAD | Ridgecrest 2-9 Hz | - | - | - | - | - |
| CA-CFAR | Ridgecrest 2-9 Hz | 0.151 @ 4.7 | 0.199 @ 7.1 | 0.249 @ 9.3 | 0.328 @ 14.6 | 0.354 @ 17.0 |
| OS-CFAR | Ridgecrest 2-9 Hz | - | - | - | 0.281 @ 12.8 | 0.342 @ 15.4 |
| PACT | Ridgecrest 3-9 Hz | - | - | - | 0.341 @ 12.8 | 0.366 @ 16.8 |
| page-restarted running mean | Ridgecrest 3-9 Hz | - | - | - | 0.363 @ 12.9 | 0.381 @ 16.8 |
| PACT, one candidate | Ridgecrest 3-9 Hz | - | - | - | 0.343 @ 13.1 | 0.371 @ 16.8 |
| running mean | Ridgecrest 3-9 Hz | - | - | 0.272 @ 8.5 | 0.349 @ 12.9 | 0.360 @ 16.8 |
| STA/LTA | Ridgecrest 3-9 Hz | - | 0.192 @ 6.4 | 0.267 @ 7.8 | 0.461 @ 13.7 | 0.541 @ 18.3 |
| centred MAD | Ridgecrest 3-9 Hz | - | - | - | - | 0.356 @ 17.7 |
| CA-CFAR | Ridgecrest 3-9 Hz | 0.142 @ 4.6 | 0.195 @ 7.4 | 0.237 @ 8.7 | 0.326 @ 13.6 | 0.372 @ 16.1 |
| OS-CFAR | Ridgecrest 3-9 Hz | - | 0.223 @ 6.2 | 0.272 @ 9.5 | 0.330 @ 12.7 | 0.404 @ 15.0 |
