# X150: board lookups of OBS pressure-channel earthquakes (registered)

Lookups: 23; requests on the board: 460; reference-only rows: 46.

| dep | eps | rows | J one-to-one vs streaming | median reads | max reads - (q+L+s) | median midnight / schedule reads |
|---|---|---|---|---|---|---|
| X116b | 0.005 | 42 | 0.9991 | 9 | 0 | 121 |
| X116b | 0.05 | 42 | 0.9987 | 6 | 0 | 181 |
| X120 | 0.005 | 6 | 1.0000 | 11 | 0 | 64 |
| X120 | 0.05 | 6 | 1.0000 | 6 | 0 | 117 |
| X123 | 0.005 | 36 | 1.0000 | 9 | 0 | 192 |
| X123 | 0.05 | 36 | 0.9939 | 6 | 0 | 275 |
| X129bw1 | 0.005 | 54 | 0.9985 | 10 | 0 | 72 |
| X129bw1 | 0.05 | 54 | 0.9955 | 7 | 0 | 95 |

## Decisions (fixed before computing)

- P1 (board = reference model, every board request): **supported**
- P2 (shared pages agree, every lookup): **supported**
- P3 (reads <= q + L + s, every lookup): **supported**
- P4 (eps 0.005: J >= 0.99 in each deployment): 4 / 4 -> **supported**
- P5 (median midnight-restart / schedule reads >= 10): 124 -> **supported**
