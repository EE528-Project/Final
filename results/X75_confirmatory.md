# X75: independent confirmatory on new battery-recorder units, within-unit time-split selection (2026-12-01, confirmatory)

Units: 16 defined, 7 included. Excluded: WAT-BP_01 (D2p held-out < 0.3); WAT-HZ_01 (no configuration within budget); HAT-A_02 (D2p held-out < 0.3); HAT-A_03 (D2p held-out < 0.3); CINMS-B_19 (no configuration within budget); DCPP-A_02 (no configuration within budget); DCPP-C_01 (D2p held-out < 0.3); CI01_05 (no configuration within budget); kerguelen2005 (D2p held-out < 0.3).

**Primary decision (fixed before the audio was downloaded): not judged: power insufficient (7 units included)** (page-local minus page-scoped stateful -0.075, 95 % t -0.154 to +0.004, exact sign-flip p = 0.0469, 6 of 7 units negative)

## Secondary (report; G2 equivalence within +-0.05)

| detector | recall (mean) | minus D2p (95 % t; sign-flip p) |
|---|---|---|
| D2p | 0.696 | - |
| D2 | 0.647 | -0.049 (-0.151 to +0.053; p = 0.4375) |
| R2w | 0.621 | -0.075 (-0.154 to +0.004; p = 0.0469) |
| G1 | 0.692 | -0.004 (-0.019 to +0.011; p = 0.5625) |
| G2 | 0.696 | +0.000 (-0.012 to +0.012; p = 1.0000) |
| RB | 0.603 | -0.093 (-0.206 to +0.020; p = 0.0938) |
| Sp | 0.692 | -0.004 (-0.030 to +0.021; p = 0.6875) |

G2 equivalence (95 % interval within +-0.05): shown (-0.012 to +0.012); units needed for a +-0.05 half-width at the observed SD: about 1.

## Sensitivity (does not change the decision)

- (a) site clusters: -0.087 (-0.177 to +0.002; p = 0.0312; 6 clusters)
- (b) label span only: -0.058 (-0.149 to +0.034; p = 0.2031; 7 units)
- (c) by data kind: abz: -0.039 (1 units); cod: -0.001 (2 units); harp: -0.155 (2 units); ssb: -0.087 (2 units)

## Predictors (fixed in advance; supported if |rho| >= 0.4, p <= 0.05, direction as stated)

- (a) D2p recall slope 5x to 20x (steeper -> larger loss): Spearman rho = +0.14, p = 0.787, 6 units -> not supported
- (b) event density (sparser -> larger loss): Spearman rho = -0.07, p = 0.879, 7 units -> not supported
- (c) label length / page: Spearman rho = -0.50, p = 0.391, 5 units -> not supported

## Per unit

| unit | kind | hours | labels in files | calls A / B | D2p | R2w | G2 | Sp | slope | density | length/page | excluded |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| WAT-BP_01 | harp | 72.0 | 1131 / 1131 | 504 / 346 | 0.259 | 0.231 | 0.261 | 0.285 | +0.39 | 0.0179 | 1.20 | D2p held-out < 0.3 |
| WAT-HZ_01 | harp | 120.0 | 750 / 750 | 248 / 329 | nan | nan | nan | nan | +nan | 0.0073 | 1.39 | no configuration within budget |
| HAT-A_02 | harp | 167.9 | 389 / 503 | 153 / 140 | 0.045 | 0.065 | 0.045 | 0.048 | +0.09 | 0.0026 | 0.98 | D2p held-out < 0.3 |
| HAT-A_03 | harp | 149.9 | 68 / 503 | 36 / 15 | 0.000 | 0.000 | 0.000 | 0.000 | +0.04 | 0.0005 | 1.32 | D2p held-out < 0.3 |
| CINMS-B_18 | harp | 111.8 | 917 / 1433 | 573 / 125 | 0.393 | 0.195 | 0.375 | 0.358 | +0.34 | 0.0095 | 0.63 | - |
| CINMS-B_19 | harp | 223.7 | 86 / 1433 | 34 / 33 | nan | nan | nan | nan | +nan | 0.0005 | 0.68 | no configuration within budget |
| DCPP-A_01 | harp | 65.2 | 557 / 3602 | 275 / 140 | 0.372 | 0.260 | 0.365 | 0.397 | +0.28 | 0.0097 | 0.76 | - |
| DCPP-A_02 | harp | 65.2 | 1319 / 3602 | 755 / 228 | nan | nan | nan | nan | +nan | 0.0229 | 0.56 | no configuration within budget |
| DCPP-C_01 | harp | 111.8 | 501 / 680 | 203 / 174 | 0.230 | 0.124 | 0.210 | 0.243 | +0.30 | 0.0051 | 0.68 | D2p held-out < 0.3 |
| CI03_04 | ssb | 5.8 | 176 / 512 | 36 / 101 | 0.763 | 0.758 | 0.768 | 0.739 | +0.49 | 0.0732 | nan | - |
| MB01_02 | ssb | 6.0 | 122 / 331 | 21 / 77 | 0.931 | 0.762 | 0.955 | 0.905 | +0.10 | 0.0498 | nan | - |
| CI01_05 | ssb | 11.8 | 86 / 123 | 37 / 28 | nan | nan | nan | nan | +nan | 0.0169 | nan | no configuration within budget |
| SB01_01 | cod | 12.0 | 84 / 491 | 33 / 28 | 0.790 | 0.813 | 0.790 | 0.825 | +0.15 | 0.0019 | 0.19 | - |
| SB01_12 | cod | 16.0 | 83 / 296 | 19 / 40 | 0.771 | 0.746 | 0.771 | 0.759 | +nan | 0.0014 | 0.18 | - |
| greenwich2015 | abz | 31.8 | 1013 / 1013 | 332 / 328 | 0.851 | 0.812 | 0.848 | 0.859 | +0.58 | 0.0724 | 0.82 | - |
| kerguelen2005 | abz | 200.0 | 1215 / 1215 | 584 / 188 | 0.145 | 0.146 | 0.146 | 0.138 | +0.24 | 0.0134 | 0.90 | D2p held-out < 0.3 |
