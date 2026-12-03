# X126: Cape Cod Bay 2019 re-test of link-capped retrieval (2026-12-03, registered)

X125 settings frozen (tau = 347.13, 2-h sessions). Reviewer: published Koogu detections, score >= 0.75. Recall = hours confirmed within 24 h / hours with a true candidate (uncapped), pooled over node-days (channel x day).

## N

| | F | R1 | D | S0 | S | S(Tr=24h) |
|---|---|---|---|---|---|---|
| recall (pooled) | 0.790 | 0.979 | 0.900 | 1.000 | 1.000 | 1.000 |
| missed hours | 240 | 24 | 114 | 0 | 0 | 0 |

## Decisions (fixed before download; N)

- Node-days: 75; detectable hours 1143; candidates per node-day median 461 (range of daily medians 9-1524)
- Feasible (F missed hours >= 30): 240 -> **yes**
- G (F miss >= 0.05): 0.210 -> **supported**
- P1 (S miss <= 0.5 x F miss): 0.000 vs 0.105 -> **supported**
- P2 (S >= R1): 1.000 vs 0.979 -> **supported**
- P3 (S Tr=24h >= F): 1.000 vs 0.790 -> **supported**
- P4 (node-days with S < F <= 10 %): 0.0 % -> **supported**
- Report: D 0.900, S0 1.000

## N/2

| | F | R1 | D | S0 | S | S(Tr=24h) |
|---|---|---|---|---|---|---|
| recall (pooled) | 0.703 | 0.932 | 0.791 | 0.970 | 1.000 | 1.000 |
| missed hours | 339 | 78 | 239 | 34 | 0 | 0 |

## 2N

| | F | R1 | D | S0 | S | S(Tr=24h) |
|---|---|---|---|---|---|---|
| recall (pooled) | 0.877 | 0.997 | 0.982 | 1.000 | 1.000 | 1.000 |
| missed hours | 141 | 3 | 21 | 0 | 0 | 0 |

