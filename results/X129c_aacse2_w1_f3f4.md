# X129c: X129b W1 F3 bootstrap and F4 event agreement (2026-12-04)

Same held-out theta (GLs structure and k chosen on the other stations, x122.choose) for the streaming trigger (D2p, whole record) and the fixed-start warm-up (GLs). Pair = event within 1 s; J = pairs / union.

| station | theta | events stream / fixed | J | truth | detected stream / fixed |
|---|---|---|---|---|---|
| LA29 | GLs(Tb=512,Ts=2048) k=6.0 | 10668 / 10683 | 0.9911 | 9 | 9 / 9 |
| LA30 | GLs(Tb=512,Ts=2048) k=6.0 | 395 / 394 | 0.9824 | 4 | 4 / 4 |
| LD44 | GLs(Tb=512,Ts=2048) k=6.0 | 136 / 135 | 0.9926 | 3 | 3 / 3 |
| LD45 | GLs(Tb=512,Ts=2048) k=6.0 | 347 / 345 | 0.9942 | 3 | 3 / 3 |
| LT15 | GLs(Tb=512,Ts=2048) k=6.0 | 1532 / 1539 | 0.9699 | 4 | 4 / 4 |
| WD52 | GLs(Tb=512,Ts=2048) k=6.0 | 599 / 599 | 1.0000 | 8 | 7 / 7 |
| WD61 | GLs(Tb=512,Ts=2048) k=6.0 | 873 / 871 | 0.9931 | 3 | 3 / 3 |
| WS74 | GLs(Tb=512,Ts=2048) k=6.0 | 997 / 996 | 0.9930 | 10 | 9 / 9 |

## Decisions (X129 rule, fixed before download)

- F4 (event agreement pooled >= 0.99): 0.9894 (min 0.9699) -> **not supported**
- F3 bootstrap (event-level, 2,000 resamples, at the held-out operating point; the curve script kept no event-level hits at 10x): mean +0.0000, 95 % CI [+0.0000, +0.0000] -> lower bound >= -0.05: **supported**
