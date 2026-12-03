# X128: catalog lookups vs a fixed trigger that spends the whole SBD share (2026-12-03, registered)

B1: streaming D2p, candidates at k = 3, each day the 9 with the largest peak |z| (structure held out within the deployment). Lookups: <= 9 cataloged events a day by magnitude, answer = first trigger in tp +- 60 s (GLs, X124 theta). Unqueried truth counts as missed.

| dep | station | truth | B1 (structure) | lookups GLs | lookups streaming | queries/day |
|---|---|---|---|---|---|---|
| X116b | FS01B | 7 | 7 (D2p(Tb=128,Ts=8192)) | 7 | 7 | 3.6 |
| X116b | FS05B | 20 | 16 (D2p(Tb=128,Ts=8192)) | 18 | 18 | 3.6 |
| X116b | FS20B | 3 | 3 (D2p(Tb=128,Ts=8192)) | 3 | 3 | 3.6 |
| X116b | G10B | 15 | 14 (D2p(Tb=128,Ts=8192)) | 8 | 8 | 2.6 |
| X120 | LA32 | 4 | 4 (D2p(Tb=128,Ts=2048)) | 2 | 2 | 2.2 |
| X120 | LA33 | 9 | 8 (D2p(Tb=128,Ts=2048)) | 5 | 5 | 2.0 |
| X120 | LA34 | 11 | 7 (D2p(Tb=128,Ts=2048)) | 9 | 9 | 2.1 |
| X120 | LT13 | 6 | 5 (D2p(Tb=128,Ts=2048)) | 5 | 5 | 2.7 |
| X123 | GB030 | 1 | 1 (D2p(Tb=128,Ts=8192)) | 1 | 1 | 0.1 |
| X123 | GB100 | 3 | 3 (D2p(Tb=128,Ts=8192)) | 3 | 3 | 0.3 |
| X123 | GB210 | 13 | 1 (D2p(Tb=128,Ts=8192)) | 4 | 4 | 0.8 |
| X123 | GB220 | 7 | 0 (D2p(Tb=128,Ts=2048)) | 6 | 6 | 0.4 |

Pooled (event-weighted, 99 truth): B1 0.697, lookups GLs 0.717, lookups streaming 0.717

Station means per deployment: X116b: B1 0.933, lookups 0.858; X120: B1 0.840, lookups 0.677; X123: B1 0.519, lookups 0.791

## Decisions (fixed before computing)

- P1 (lookups - B1 >= +0.10 pooled): +0.020 -> **not supported**
- P2 (lookups >= B1 in every deployment, station means): **not supported**
