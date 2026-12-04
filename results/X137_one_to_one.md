# X137: event agreement J re-scored with one-to-one pairs (registered)

Old = the reported value (min of the two one-directional counts, an upper bound of the one-to-one count); new = greedy one-to-one pairs. Same data, settings, tolerances and criteria.

| test | quantity | old | new | old - new | criterion | verdict old -> new |
|---|---|---|---|---|---|---|
| X127 P1 | pooled J (min station) | 0.9915 | 0.9915 | +0.0000 | >= 0.99 and every station >= 0.95 | met -> met |
| X127 | min station J | 0.9789 | 0.9789 | | | |
| X129c F4 | pooled J | 0.9894 | 0.9894 | +0.0000 | >= 0.99 | not met -> not met |
| X134 F4 | pooled J | 0.9995 | 0.9995 | +0.0000 | >= 0.99 | met -> met |
| X131 acoustic P1 | J median over configs | 0.9922 | 0.9834 | +0.0088 | >= 0.99 | met -> not met |
| X131 acoustic P2 | share of configs J >= 0.95 | 1.0000 | 1.0000 | +0.0000 | >= 0.90 | met -> met |
| X131 acoustic | J min | 0.9683 | 0.9606 | | | |
| X131 infra P1 | J median over configs | 0.9910 | 0.9910 | +0.0000 | >= 0.99 | met -> met |
| X131 infra P2 | share of configs J >= 0.95 | 1.0000 | 1.0000 | +0.0000 | >= 0.90 | met -> met |
| X131 infra | J min | 0.9856 | 0.9855 | | | |
| X131 struct P1 | J median over configs | 0.9937 | 0.9925 | +0.0011 | >= 0.99 | met -> met |
| X131 struct P2 | share of configs J >= 0.95 | 1.0000 | 1.0000 | +0.0000 | >= 0.90 | met -> met |
| X131 struct | J min | 0.9862 | 0.9843 | | | |
| X131 land P1 | J median over configs | 0.9910 | 0.9905 | +0.0006 | >= 0.99 | met -> met |
| X131 land P2 | share of configs J >= 0.95 | 0.8519 | 0.8519 | +0.0000 | >= 0.90 | not met -> not met |
| X131 land | J min | 0.9310 | 0.9287 | | | |
| X133 M2 | share J >= 0.95 | 1.0000 | 1.0000 | +0.0000 | >= 0.90 | met -> met |
| X133 mech | J median | 0.9998 | 0.9998 | | | |
| X133 C1 | J median | 0.9999 | 0.9999 | +0.0000 | >= 0.99 | met -> met |
| X133 C2 | share J >= 0.95 | 1.0000 | 1.0000 | +0.0000 | >= 0.90 | met -> met |
| X133 conf | J median | 0.9999 | 0.9999 | | | |

## Decisions (fixed before computing)

- Q1 (seismic-type J drops by <= 0.003): 7 / 7 -> **supported**
- Q2 (verdicts met before stay met): 11 / 12 -> **not supported**
- Q3 (verdicts not met stay not met): 2 / 2 -> **supported**

X136 (board, acoustic, 0.1 s): see X136b_c2_board.md (one-to-one J).
