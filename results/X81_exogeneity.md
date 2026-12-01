# X81: exogeneity vs convergence of the start state (2026-12-01, confirmatory)

Units: 01, 02, 03, 05, 07, 10; D2p-found calls: 452 (of 1081 labelled, pages 16-62).

Conditional miss among the calls the page-scoped stateful detector finds at theta_ref (unit mean):

| start | 01 | 02 | 03 | 05 | 07 | 10 | mean |
|---|---|---|---|---|---|---|---|
| PL | 0.900 | 0.833 | 0.685 | 0.727 | 0.784 | 0.723 | 0.775 |
| SUR | 0.267 | 0.167 | 0.087 | 0.197 | 0.353 | 0.311 | 0.230 |
| PREV | 0.400 | 0.267 | 0.165 | 0.273 | 0.510 | 0.318 | 0.322 |
| L1 | 0.367 | 0.233 | 0.150 | 0.242 | 0.490 | 0.277 | 0.293 |
| L2 | 0.200 | 0.033 | 0.087 | 0.136 | 0.333 | 0.189 | 0.163 |
| NEXT | 0.300 | 0.233 | 0.268 | 0.273 | 0.412 | 0.399 | 0.314 |

**H-A (T-A):** R = M_surrogate / M_page-local = 0.302 (bootstrap 95 % 0.177 to 0.408); p = 0.0000, Holm 0.0000 -> **supported: exogeneity sets the loss**
**H-B (T-B):** d = M_next - (M_PL + M_prev)/2 = -0.235 (-0.327 to -0.142); p = 0.0006, Holm 0.0013 -> **supported: exogeneity suffices (time direction irrelevant)**
**H-E (T-E):** Q = miss(L1 | call in page j-1) / miss(L1 | none) = 1.64 (bootstrap 95 % 1.30 to 2.12; 34 calls with a call in page j-1); p = 0.9650, Holm 0.9650 -> **inconclusive**
