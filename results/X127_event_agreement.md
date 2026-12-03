# X127: event agreement at the same theta (2026-12-03, registered)

Reference: streaming trigger (whole record, one run). Pair = event within 1 s. J = pairs / union. Truth: earthquakes with SNR >= 5 (same definition as X116b/X120/X123). First A0 pages excluded.

| dep | station | theta | events stream / fixed / day | r, p (fixed) | J fixed | J day | truth | det stream / fixed / day |
|---|---|---|---|---|---|---|---|---|
| X116b | FS01B | GLs(Tb=128,Ts=2048) k=6.0 | 281 / 281 / 280 | 0.9893, 0.9893 | 0.9789 | 0.9964 | 7 | 7 / 7 / 7 |
| X120 | LA32 | GLs(Tb=512,Ts=512) k=3.0 | 10165 / 10195 / 10165 | 0.9974, 0.9946 | 0.9920 | 0.9998 | 4 | 4 / 4 / 4 |
| X116b | FS05B | GLs(Tb=512,Ts=2048) k=6.0 | 290 / 290 / 290 | 0.9931, 0.9931 | 0.9863 | 1.0000 | 20 | 18 / 18 / 18 |
| X120 | LA33 | GLs(Tb=512,Ts=512) k=3.0 | 6326 / 6368 / 6327 | 0.9970, 0.9906 | 0.9875 | 0.9992 | 9 | 9 / 9 / 9 |
| X116b | FS20B | GLs(Tb=128,Ts=2048) k=6.0 | 23 / 23 / 23 | 1.0000, 1.0000 | 1.0000 | 1.0000 | 3 | 3 / 3 / 3 |
| X120 | LA34 | GLs(Tb=512,Ts=512) k=3.0 | 8333 / 8370 / 8334 | 0.9981, 0.9938 | 0.9918 | 0.9999 | 11 | 11 / 11 / 11 |
| X116b | G10B | GLs(Tb=512,Ts=512) k=6.0 | 201 / 201 / 201 | 1.0000, 1.0000 | 1.0000 | 1.0000 | 15 | 11 / 11 / 11 |
| X120 | LT13 | GLs(Tb=512,Ts=2048) k=6.0 | 48 / 48 / 48 | 1.0000, 1.0000 | 1.0000 | 1.0000 | 6 | 5 / 5 / 5 |
| X123 | GB030 | GLs(Tb=512,Ts=8192) k=6.0 | 1377 / 1380 / 1377 | 0.9978, 0.9957 | 0.9935 | 1.0000 | 1 | 1 / 1 / 1 |
| X123 | GB100 | GLs(Tb=512,Ts=8192) k=6.0 | 359 / 357 / 359 | 0.9916, 0.9972 | 0.9889 | 1.0000 | 3 | 3 / 3 / 3 |
| X123 | GB210 | GLs(Tb=512,Ts=512) k=6.0 | 10245 / 10247 / 10244 | 0.9992, 0.9990 | 0.9982 | 0.9999 | 13 | 11 / 11 / 11 |
| X123 | GB220 | GLs(Tb=512,Ts=8192) k=6.0 | 6352 / 6354 / 6352 | 0.9921, 0.9917 | 0.9838 | 1.0000 | 7 | 7 / 7 / 7 |

## Decisions (fixed before computing)

- P1 (fixed-start J pooled >= 0.99 and every station >= 0.95): pooled 0.9915, min 0.9789 (FS01B) -> **supported**
- P2 (|truth detection difference| <= 0.02 on every station): max 0.0000 -> **supported**
- P3 (report, day restart): J pooled 0.9998, min 0.9964; truth difference range +0.0000 to +0.0000
- Truth detected pooled: stream 90, fixed 90, day 90 of 99
