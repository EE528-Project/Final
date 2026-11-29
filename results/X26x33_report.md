# X26: natural seismic events (Ridgecrest 2019, analyst P picks; 6 stations x 48 h at 20 Hz)

Trials: station x 6-h segment; picks: 9891 per band in total. Held-out = leave one station out within a band. Values: mean over the 3 stations (per-station in brackets).

## Byte budget rho <= 2, 6 stations (CLC / JRC2 / TEH / SRT / MPM / WAS2): held-out recall (per station), held-out bytes % of raw

| detector | Ridgecrest 1-9 Hz |
|---|---|
| PACT | 0.430 (0.49 / 0.43 / 0.39 / 0.36 / 0.31 / 0.62), 10.3 % |
| page-restarted running mean | 0.507 (0.56 / 0.47 / 0.50 / 0.41 / 0.37 / 0.72), 10.4 % |
| PACT, one candidate | 0.433 (0.49 / 0.42 / 0.39 / 0.35 / 0.31 / 0.64), 10.3 % |
| running mean | 0.509 (0.54 / 0.47 / 0.53 / 0.42 / 0.38 / 0.71), 10.4 % |
| STA/LTA | 0.564 (0.59 / 0.53 / 0.54 / 0.44 / 0.42 / 0.86), 10.4 % |
| page-reset STA/LTA | 0.556 (0.59 / 0.52 / 0.56 / 0.43 / 0.42 / 0.83), 10.2 % |
| page-restarted STA/LTA | 0.540 (0.57 / 0.50 / 0.52 / 0.43 / 0.40 / 0.82), 10.3 % |
| centred MAD | - |
| CA-CFAR | 0.395 (0.43 / 0.38 / 0.39 / 0.29 / 0.33 / 0.55), 9.3 % |
| OS-CFAR | 0.417 (0.51 / 0.48 / 0.28 / 0.32 / 0.26 / 0.65), 14.1 % |

## Byte budget rho <= 2, the 3 stations of the X26 rule only (selection among them): held-out recall

| detector | Ridgecrest 1-9 Hz |
|---|---|
| PACT | 0.493 (0.51 / 0.45 / 0.52), 13.0 % |
| page-restarted running mean | 0.545 (0.57 / 0.48 / 0.58), 12.3 % |
| PACT, one candidate | 0.486 (0.50 / 0.44 / 0.51), 12.6 % |
| running mean | 0.562 (0.56 / 0.49 / 0.63), 12.3 % |
| STA/LTA | 0.607 (0.60 / 0.59 / 0.63), 13.4 % |
| page-reset STA/LTA | 0.593 (0.59 / 0.58 / 0.62), 13.2 % |
| page-restarted STA/LTA | 0.590 (0.58 / 0.56 / 0.63), 13.4 % |
| CA-CFAR | 0.494 (0.45 / 0.38 / 0.66), 14.1 % |
| OS-CFAR | - |

## Held-out recall vs held-out bytes across budgets (mean of stations; recall @ bytes %)

| detector | band | B=1 | B=1.5 | B=2 | B=3 | B=4 |
|---|---|---|---|---|---|---|
| PACT | Ridgecrest 1-9 Hz | - | - | 0.430 @ 10.3 | 0.523 @ 14.7 | 0.578 @ 19.1 |
| page-restarted running mean | Ridgecrest 1-9 Hz | - | - | 0.507 @ 10.4 | 0.581 @ 15.2 | 0.623 @ 19.5 |
| PACT, one candidate | Ridgecrest 1-9 Hz | - | - | 0.433 @ 10.3 | 0.525 @ 14.5 | 0.580 @ 19.0 |
| running mean | Ridgecrest 1-9 Hz | - | 0.356 @ 7.1 | 0.509 @ 10.4 | 0.566 @ 15.0 | 0.604 @ 19.0 |
| STA/LTA | Ridgecrest 1-9 Hz | - | 0.370 @ 6.2 | 0.564 @ 10.4 | 0.701 @ 15.6 | 0.745 @ 19.7 |
| page-reset STA/LTA | Ridgecrest 1-9 Hz | - | - | 0.556 @ 10.2 | 0.685 @ 15.4 | 0.729 @ 19.7 |
| page-restarted STA/LTA | Ridgecrest 1-9 Hz | - | 0.380 @ 7.0 | 0.540 @ 10.3 | 0.678 @ 15.4 | 0.724 @ 19.7 |
| centred MAD | Ridgecrest 1-9 Hz | - | - | - | - | - |
| CA-CFAR | Ridgecrest 1-9 Hz | 0.243 @ 5.9 | 0.330 @ 8.3 | 0.395 @ 9.3 | 0.518 @ 14.3 | 0.574 @ 17.9 |
| OS-CFAR | Ridgecrest 1-9 Hz | - | - | 0.417 @ 14.1 | 0.457 @ 14.4 | 0.538 @ 19.0 |
