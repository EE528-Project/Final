# X26: natural seismic events (Ridgecrest 2019, analyst P picks; 6 stations x 48 h at 20 Hz)

Trials: station x 6-h segment; picks: 9891 per band in total. Held-out = leave one station out within a band. Values: mean over the 3 stations (per-station in brackets).

## Byte budget rho <= 2, 6 stations (CLC / JRC2 / TEH / SRT / MPM / WAS2): held-out recall (per station), held-out bytes % of raw

| detector | Ridgecrest 1-9 Hz |
|---|---|
| PACT | 0.271 (0.16 / 0.19 / 0.32 / 0.25 / 0.27 / 0.45), 9.5 % |
| page-restarted running mean | 0.321 (0.18 / 0.20 / 0.40 / 0.29 / 0.32 / 0.53), 9.6 % |
| page-restarted running mean (HW fixed point) | 0.325 (0.18 / 0.20 / 0.40 / 0.30 / 0.34 / 0.53), 9.7 % |
| running mean | 0.316 (0.17 / 0.20 / 0.41 / 0.28 / 0.32 / 0.51), 9.5 % |
| STA/LTA | 0.330 (0.16 / 0.18 / 0.39 / 0.29 / 0.36 / 0.60), 9.6 % |

## Byte budget rho <= 2, the 3 stations of the X26 rule only (selection among them): held-out recall

| detector | Ridgecrest 1-9 Hz |
|---|---|
| PACT | 0.263 (0.17 / 0.20 / 0.42), 11.3 % |
| page-restarted running mean | 0.288 (0.19 / 0.21 / 0.47), 10.7 % |
| page-restarted running mean (HW fixed point) | 0.298 (0.19 / 0.21 / 0.50), 11.3 % |
| running mean | 0.289 (0.18 / 0.21 / 0.48), 10.7 % |
| STA/LTA | 0.322 (0.16 / 0.30 / 0.51), 11.8 % |

## Held-out recall vs held-out bytes across budgets (mean of stations; recall @ bytes %)

| detector | band | B=1 | B=1.5 | B=2 | B=3 | B=4 |
|---|---|---|---|---|---|---|
| PACT | Ridgecrest 1-9 Hz | - | - | 0.271 @ 9.5 | 0.330 @ 13.7 | 0.368 @ 17.8 |
| page-restarted running mean | Ridgecrest 1-9 Hz | - | - | 0.321 @ 9.6 | 0.361 @ 14.1 | 0.386 @ 18.2 |
| page-restarted running mean (HW fixed point) | Ridgecrest 1-9 Hz | - | - | 0.325 @ 9.7 | 0.363 @ 14.0 | 0.383 @ 17.6 |
| running mean | Ridgecrest 1-9 Hz | - | 0.218 @ 6.6 | 0.316 @ 9.5 | 0.351 @ 13.8 | 0.370 @ 18.0 |
| STA/LTA | Ridgecrest 1-9 Hz | - | 0.203 @ 5.8 | 0.330 @ 9.6 | 0.502 @ 14.4 | 0.530 @ 18.3 |
