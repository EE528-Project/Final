# X136c: C2 lookups with residual eps = 0.005 (2026-12-04 11:50, registered)

Same lookups as X136/X136b. L = ceil((Ts/P) ln(1/eps)), st = ceil(L/2). Rows with L > 15 (the tau field) are computed with the reference model only. J = one-to-one pairs (0.1 s) / union against the fixed-point streaming run.

| k | Ts | L | st | on board | lookups | bit-exact (board rows) | shared agree | events / stream | J one-to-one | median reads | max reads - limit |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 3.0 | 512 | 2 | 1 | yes | 60 | 60/60 | 60/60 | 2013/2013 | 1.0000 | 35 | -1 |
| 3.0 | 2048 | 6 | 3 | yes | 60 | 60/60 | 60/60 | 3813/3815 | 0.9995 | 39 | -1 |
| 3.0 | 8192 | 22 | 11 | no | 60 | - | 60/60 | 7162/7160 | 0.9983 | 58 | -1 |
| 4.5 | 512 | 2 | 1 | yes | 60 | 60/60 | 60/60 | 46/46 | 1.0000 | 35 | -1 |
| 4.5 | 2048 | 6 | 3 | yes | 60 | 60/60 | 60/60 | 228/228 | 1.0000 | 39 | -1 |
| 4.5 | 8192 | 22 | 11 | no | 60 | - | 60/60 | 1182/1183 | 0.9992 | 58 | -1 |

## Decisions (fixed before running)

- Q1 (one-to-one J >= 0.99 at k = 3.0 per Ts): k 3.0 Ts 512: 1.0000, k 3.0 Ts 2048: 0.9995, k 3.0 Ts 8192: 0.9983, k 4.5 Ts 512: 1.0000, k 4.5 Ts 2048: 1.0000, k 4.5 Ts 8192: 0.9992 -> **supported**
- Q2 (board rows bit-exact, shared pages agree): **supported**
- Q3 (reads <= q + L + st + 1): **supported**
