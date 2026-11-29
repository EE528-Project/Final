# X26: natural seismic events (Ridgecrest 2019, analyst P picks; 6 stations x 48 h at 20 Hz)

Trials: station x 6-h segment; picks: 9891 per band in total. Held-out = leave one station out within a band. Values: mean over the 3 stations (per-station in brackets).

## Byte budget rho <= 2, 6 stations (CLC / JRC2 / TEH / SRT / MPM / WAS2): held-out recall (per station), held-out bytes % of raw

| detector | Ridgecrest 1-9 Hz |
|---|---|
| PACT | - |
| PACT (HW integer) | - |
| page-restarted running mean | 0.330 (0.19 / 0.21 / 0.39 / 0.32 / 0.35 / 0.51), 9.8 % |
| page-restarted running mean (HW fixed point) | 0.329 (0.19 / 0.21 / 0.39 / 0.32 / 0.34 / 0.51), 9.8 % |
| PACT, one candidate | 0.273 (0.15 / 0.19 / 0.30 / 0.28 / 0.28 / 0.45), 9.8 % |
| running mean | 0.322 (0.18 / 0.22 / 0.38 / 0.32 / 0.34 / 0.50), 9.6 % |
| STA/LTA | 0.347 (0.17 / 0.21 / 0.39 / 0.33 / 0.38 / 0.62), 10.0 % |
| page-reset STA/LTA | 0.342 (0.17 / 0.21 / 0.38 / 0.32 / 0.37 / 0.60), 10.0 % |
| page-restarted STA/LTA | 0.334 (0.17 / 0.19 / 0.37 / 0.32 / 0.36 / 0.59), 9.9 % |
| centred MAD | 0.330 (0.21 / 0.27 / 0.33 / 0.35 / 0.33 / 0.50), 10.9 % |
| CA-CFAR | 0.257 (0.13 / 0.16 / 0.30 / 0.28 / 0.28 / 0.39), 9.1 % |
| OS-CFAR | 0.265 (0.15 / 0.16 / 0.35 / 0.28 / 0.35 / 0.30), 9.7 % |

## Byte budget rho <= 2, the 3 stations of the X26 rule only (selection among them): held-out recall

| detector | Ridgecrest 1-9 Hz |
|---|---|
| PACT | 0.253 (0.16 / 0.19 / 0.40), 10.8 % |
| PACT (HW integer) | 0.255 (0.16 / 0.20 / 0.40), 11.0 % |
| page-restarted running mean | 0.291 (0.20 / 0.23 / 0.45), 11.0 % |
| page-restarted running mean (HW fixed point) | 0.294 (0.20 / 0.23 / 0.46), 11.0 % |
| PACT, one candidate | 0.253 (0.17 / 0.20 / 0.40), 10.8 % |
| running mean | 0.292 (0.18 / 0.23 / 0.47), 11.1 % |
| STA/LTA | 0.283 (0.16 / 0.21 / 0.48), 10.8 % |
| page-reset STA/LTA | 0.282 (0.17 / 0.21 / 0.47), 11.0 % |
| page-restarted STA/LTA | 0.276 (0.17 / 0.19 / 0.47), 11.1 % |
| centred MAD | 0.271 (0.21 / 0.27 / 0.33), 12.4 % |
| CA-CFAR | 0.274 (0.14 / 0.18 / 0.50), 11.3 % |
| OS-CFAR | 0.234 (0.20 / 0.23 / 0.28), 12.2 % |

## Held-out recall vs held-out bytes across budgets (mean of stations; recall @ bytes %)

| detector | band | B=1 | B=1.5 | B=2 | B=3 | B=4 |
|---|---|---|---|---|---|---|
| PACT | Ridgecrest 1-9 Hz | - | - | - | 0.340 @ 14.2 | 0.370 @ 17.9 |
| PACT (HW integer) | Ridgecrest 1-9 Hz | - | - | - | 0.338 @ 14.0 | 0.372 @ 18.2 |
| page-restarted running mean | Ridgecrest 1-9 Hz | - | - | 0.330 @ 9.8 | 0.371 @ 14.4 | 0.393 @ 18.6 |
| page-restarted running mean (HW fixed point) | Ridgecrest 1-9 Hz | - | - | 0.329 @ 9.8 | 0.370 @ 14.2 | 0.390 @ 18.2 |
| PACT, one candidate | Ridgecrest 1-9 Hz | - | - | 0.273 @ 9.8 | 0.341 @ 14.3 | 0.369 @ 17.8 |
| running mean | Ridgecrest 1-9 Hz | - | - | 0.322 @ 9.6 | 0.360 @ 13.9 | 0.381 @ 18.3 |
| STA/LTA | Ridgecrest 1-9 Hz | - | 0.204 @ 5.9 | 0.347 @ 10.0 | 0.472 @ 14.2 | 0.550 @ 18.8 |
| page-reset STA/LTA | Ridgecrest 1-9 Hz | - | - | 0.342 @ 10.0 | 0.490 @ 14.5 | 0.539 @ 18.8 |
| page-restarted STA/LTA | Ridgecrest 1-9 Hz | - | 0.210 @ 6.6 | 0.334 @ 9.9 | 0.474 @ 14.4 | 0.535 @ 19.1 |
| centred MAD | Ridgecrest 1-9 Hz | - | - | 0.330 @ 10.9 | 0.390 @ 15.2 | 0.424 @ 19.8 |
| CA-CFAR | Ridgecrest 1-9 Hz | 0.133 @ 5.5 | 0.197 @ 8.5 | 0.257 @ 9.1 | 0.324 @ 12.8 | 0.368 @ 16.8 |
| OS-CFAR | Ridgecrest 1-9 Hz | - | 0.236 @ 7.5 | 0.265 @ 9.7 | 0.351 @ 15.9 | 0.387 @ 19.5 |

## X29a gain per station (log2 extra gain, page noise before in counts, clipped samples)

| station | gain (log2) | noise before | clipped |
|---|---|---|---|
| CLC | 8 | 0.32 | 0.305 % |
| JRC2 | 6 | 1.00 | 0.191 % |
| TEH | 6 | 1.39 | 0.195 % |
| SRT | 6 | 0.88 | 0.274 % |
| MPM | 6 | 0.98 | 0.232 % |
| WAS2 | 5 | 1.81 | 0.122 % |
