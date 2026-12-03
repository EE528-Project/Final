# X119c: event share rho_E vs page-local loss (2026-12-03, re-test on the same units)

rho_E (excess) = median over truth pages of sum_{truth samples} (|y - b| - s_B) / sum_{page} |y - b|, s_B = mean |y - b| outside the truth windows of the page (or of the nearest earlier clean page). Loss = stream minus page-local held-out recall at 10x the true-event bytes (fixed sources: X112 eq, X112b whale, SM16, X116b).

| unit | kind | truth windows | truth pages | rho_E | loss |
|---|---|---|---|---|---|
| DCPP01C_d01_121106_094430 | harp-whale | 86 | 250 | 0.0043 | +0.007 |
| DCPP02A_d11_130714_035358 | harp-whale | 455 | 1312 | 0.0190 | +0.008 |
| DCPP02A_d11_130716_210808 | harp-whale | 380 | 1104 | 0.0192 | +0.006 |
| CINMS18B_d06_120626_214731 | harp-whale | 194 | 566 | 0.0311 | +0.135 |
| DCPP01A_d01_121109_191242 | harp-whale | 325 | 941 | 0.0428 | +0.067 |
| DCPP01A_d01_121115_054102 | harp-whale | 52 | 150 | 0.0498 | +0.025 |
| DCPP02A_d11_130716_210808.s16 | harp-eq | 16 | 25 | 0.0624 | -0.000 |
| DCPP02A_d11_130714_035358.s16 | harp-eq | 11 | 16 | 0.0828 | +0.000 |
| DCPP01C_d01_121106_094430.s16 | harp-eq | 5 | 7 | 0.0966 | -0.000 |
| FS20B | obs | 3 | 5 | 0.2866 | +0.000 |
| CINMS18B_d06_120626_214731.s16 | harp-eq | 3 | 6 | 0.3059 | -0.000 |
| FS05B | obs | 20 | 30 | 0.3125 | +0.117 |
| G10B | obs | 15 | 24 | 0.3387 | -0.031 |
| FS13D | obs | 30 | 44 | 0.3646 | +0.040 |
| G02D | obs | 5 | 7 | 0.4010 | +0.000 |
| FS09D | obs | 32 | 49 | 0.4055 | +0.039 |
| G10D | obs | 16 | 26 | 0.4123 | +0.080 |
| FS01B | obs | 7 | 10 | 0.6145 | +0.009 |

## Decisions (fixed before computing rho_E)

- feasible: units 18
- R1 (Spearman >= 0.5, p <= 0.05): rho = 0.023, p = 0.9287 -> **not supported**
- R2 (lowest third loss <= 0.03, highest third >= 0.05; 6 units each): +0.041, +0.023 -> **not supported**
- **Overall: not supported**

## X119b (fixed after X120, before computing these rho_E)

rho_E: LA33 0.2746, LA34 0.2397, LA32 0.1846, LT13 0.1409; Cascadia median 0.3828
- Q1 (AACSE median 0.2121 > Cascadia median 0.3828): **not supported**
- Q2 (LA32 and LT13 > LA33): **not supported**
- **Overall: not supported**
