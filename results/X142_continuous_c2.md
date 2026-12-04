# X142: continuous warm-up vs the fixed-start schedule on overlapping C2 lookups (registered)

Two requests per lookup (start s and s+1). D1 = share of lookups whose shared pages differ between the requests; D2 = share of active shared pages that differ. The schedule's shared pages agreed on the board in every lookup (X136, X136b, X136c). J = one-to-one (0.1 s) vs streaming.

| eps | k | Ts | L | s | lookups | D1 | D2 | J continuous | median reads cont. / sched. | max extra reads sched. |
|---|---|---|---|---|---|---|---|---|---|---|
| 0.005 | 3.0 | 512 | 2 | 1 | 60 | 0.000 | 0.000 | 1.0000 | 35 / 35 | 0 |
| 0.005 | 3.0 | 2048 | 6 | 3 | 60 | 0.000 | 0.000 | 0.9997 | 39 / 39 | 2 |
| 0.005 | 3.0 | 8192 | 22 | 11 | 60 | 0.033 | 0.002 | 0.9994 | 55 / 58 | 10 |
| 0.005 | 4.5 | 512 | 2 | 1 | 60 | 0.000 | 0.000 | 1.0000 | 35 / 35 | 0 |
| 0.005 | 4.5 | 2048 | 6 | 3 | 60 | 0.000 | 0.000 | 1.0000 | 39 / 39 | 2 |
| 0.005 | 4.5 | 8192 | 22 | 11 | 60 | 0.000 | 0.000 | 1.0000 | 55 / 58 | 10 |
| 0.05 | 3.0 | 512 | 1 | 1 | 60 | 0.017 | 0.001 | 1.0000 | 34 / 34 | 0 |
| 0.05 | 3.0 | 2048 | 3 | 2 | 60 | 0.117 | 0.009 | 0.9974 | 36 / 36 | 1 |
| 0.05 | 3.0 | 8192 | 12 | 6 | 60 | 0.367 | 0.035 | 0.9955 | 45 / 47 | 5 |
| 0.05 | 4.5 | 512 | 1 | 1 | 60 | 0.000 | 0.000 | 1.0000 | 34 / 34 | 0 |
| 0.05 | 4.5 | 2048 | 3 | 2 | 60 | 0.000 | 0.000 | 1.0000 | 36 / 36 | 1 |
| 0.05 | 4.5 | 8192 | 12 | 6 | 60 | 0.033 | 0.019 | 0.9983 | 45 / 47 | 5 |

## Decisions (fixed before computing)

- P1 (eps 0.05, k 3: D1 >= 0.05 for >= 2 of 3 Ts): 2 / 3 -> **supported**
- P2 (eps 0.005, k 3, Ts 8192: D1 > 0): 0.033 -> **supported**
