# X119: event share rho_E vs page-local loss (2026-12-03, confirmatory)

rho_E = median over truth pages of sum_{truth samples} |y - b| / sum_{page} |y - b| (b = page mean). Loss = stream minus page-local held-out recall at 10x the true-event bytes (fixed sources: X112 eq, X112b whale, SM16, X116b).

| unit | kind | truth windows | truth pages | rho_E | loss |
|---|---|---|---|---|---|
| DCPP02A_d11_130716_210808.s16 | harp-eq | 16 | 25 | 0.3987 | -0.000 |
| DCPP02A_d11_130714_035358.s16 | harp-eq | 11 | 16 | 0.5109 | +0.000 |
| DCPP01C_d01_121106_094430.s16 | harp-eq | 5 | 7 | 0.5370 | -0.000 |
| CINMS18B_d06_120626_214731.s16 | harp-eq | 3 | 6 | 0.6027 | -0.000 |
| FS09D | obs | 32 | 49 | 0.6064 | +0.039 |
| FS05B | obs | 20 | 30 | 0.6101 | +0.117 |
| FS20B | obs | 3 | 5 | 0.6210 | +0.000 |
| FS13D | obs | 30 | 44 | 0.6213 | +0.040 |
| G10D | obs | 16 | 26 | 0.7002 | +0.080 |
| G02D | obs | 5 | 7 | 0.7016 | +0.000 |
| FS01B | obs | 7 | 10 | 0.7371 | +0.009 |
| G10B | obs | 15 | 24 | 0.7373 | -0.031 |
| DCPP01A_d01_121115_054102 | harp-whale | 52 | 150 | 0.7790 | +0.025 |
| CINMS18B_d06_120626_214731 | harp-whale | 194 | 566 | 0.7794 | +0.135 |
| DCPP01A_d01_121109_191242 | harp-whale | 325 | 941 | 0.7832 | +0.067 |
| DCPP01C_d01_121106_094430 | harp-whale | 86 | 250 | 0.8001 | +0.007 |
| DCPP02A_d11_130716_210808 | harp-whale | 380 | 1104 | 0.8135 | +0.006 |
| DCPP02A_d11_130714_035358 | harp-whale | 455 | 1312 | 0.8458 | +0.008 |

## Decisions (fixed before computing rho_E)

- feasible: units 18
- R1 (Spearman >= 0.5, p <= 0.05): rho = 0.318, p = 0.1984 -> **not supported**
- R2 (lowest third loss <= 0.03, highest third >= 0.05; 6 units each): +0.026, +0.041 -> **not supported**
- **Overall: not supported**

## X119b (fixed after X120, before computing these rho_E)

rho_E: LA33 0.6380, LA34 0.6050, LA32 0.7961, LT13 0.6545; Cascadia median 0.6607
- Q1 (AACSE median 0.6462 > Cascadia median 0.6607): **not supported**
- Q2 (LA32 and LT13 > LA33): **supported**
- **Overall: not supported**
