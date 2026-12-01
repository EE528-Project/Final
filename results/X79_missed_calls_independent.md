# X79: calls missed by page-local detection among those the page-scoped stateful detector finds (2026-12-01, exploratory)

Configurations: in-sample best at 10x per detector and unit (X75 sums). Variables fixed before computing; predicted signs: miss rises with page event share / rho*(n_on) and with call share, and falls with call strength.

| unit | calls found by D2p | missed by page-local | rho(miss, page share / rho*) | rho(miss, call share) | rho(miss, strength) |
|---|---|---|---|---|---|
| CINMS-B_18 | 398 | 0.382 | -0.06 (p = 0.244) | -0.05 (p = 0.299) | -0.34 (p = 2.57e-12) |
| DCPP-A_01 | 178 | 0.410 | +0.20 (p = 0.00621) | +0.21 (p = 0.00581) | -0.43 (p = 1.84e-09) |
| SB01_01 | 52 | 0.000 | +nan (p = nan) | +nan (p = nan) | +nan (p = nan) |
| SB01_12 | 49 | 0.000 | +nan (p = nan) | +nan (p = nan) | +nan (p = nan) |
| greenwich2015 | 576 | 0.073 | +0.01 (p = 0.732) | +0.01 (p = 0.844) | -0.26 (p = 2.48e-10) |
| all | 1253 | 0.213 | +0.11 (p = 0.000141) | +0.03 (p = 0.272) | -0.05 (p = 0.0946) |

Miss rate by quartile of each variable (all units):

- page_share_over_rho: Q1 [0.00, 0.49] 0.175; Q2 [0.49, 1.11] 0.204; Q3 [1.11, 1.69] 0.150; Q4 [1.69, 3.37] 0.323
- call_share: Q1 [0.00, 0.20] 0.194; Q2 [0.20, 0.44] 0.208; Q3 [0.44, 0.65] 0.204; Q4 [0.65, 1.00] 0.246
- strength: Q1 [-0.42, 1.05] 0.242; Q2 [1.05, 1.16] 0.214; Q3 [1.16, 1.38] 0.217; Q4 [1.38, 5.53] 0.179
- calls with page share above rho*(n_on): 684 of 1253, miss rate 0.231 vs 0.192 below
