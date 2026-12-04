# X141: write-time low-threshold log (B2) vs catalog lookups, X132 confirmation stations (registered)

B2 theta fixed before deployment on the 12 development stations: D2p(Tb=512,Ts=8192)|6.0 (pooled lookup recall 0.869). Lookups as X132 (GLs, theta held out on the other stations of the same window).

| set | station | truth | lookups | B2 (pre-deployment theta) | B2 held-out (report) | B2 log entries/day |
|---|---|---|---|---|---|---|
| X129bw1 | LA29 | 9 | 9 | 9 | 9 | 536 |
| X129bw1 | LA30 | 4 | 4 | 4 | 4 | 24 |
| X129bw1 | LD44 | 3 | 3 | 3 | 3 | 9 |
| X129bw1 | LD45 | 3 | 3 | 3 | 3 | 20 |
| X129bw1 | LT15 | 4 | 4 | 4 | 4 | 68 |
| X129bw1 | WD52 | 8 | 7 | 7 | 7 | 32 |
| X129bw1 | WD61 | 3 | 3 | 3 | 3 | 45 |
| X129bw1 | WS74 | 10 | 10 | 10 | 10 | 55 |
| X129bw2 | LA29 | 2 | 2 | 2 | 2 | 12 |
| X129bw2 | LA30 | 2 | 2 | 2 | 2 | 252 |
| X129bw2 | LD44 | 0 | 0 | 0 | 0 | 8 |
| X129bw2 | LD45 | 0 | 0 | 0 | 0 | 50 |
| X129bw2 | LT15 | 0 | 0 | 0 | 0 | 127 |
| X129bw2 | WD52 | 3 | 1 | 1 | 1 | 43 |
| X129bw2 | WD61 | 2 | 2 | 2 | 2 | 75 |
| X129bw2 | WS74 | 3 | 2 | 2 | 2 | 92 |

Pooled: truth 56; lookups 0.929, B2 0.929, B2 held-out 0.929; B2 log median 47 entries/day (0.4 KB/day at 8 B)

## Decisions (fixed before computing)

- Q1 (lookups - B2 >= +0.05): +0.000 -> **not supported**
