# SM12 smoke: DCLDE 2018 HARP WAT-OC_01 right whale upcalls (2026-12-01, feasibility)

1318 segments of 64 pages at 1 kHz; 211 labels, 211 inside a file span; 151 scored calls; in-sample best recall within 10x the true-event bytes.

| detector | best recall at rho <= 10 | rho | precision |
|---|---|---|---|
| D2 | 0.656 | 9.9 | 0.066 |
| D2p | 0.570 | 9.7 | 0.059 |
| R2w | 0.199 | 7.9 | 0.025 |
| G1 | 0.424 | 8.7 | 0.049 |
| G2 | 0.450 | 9.4 | 0.048 |
| RB | 0.212 | 8.6 | 0.025 |
| Sp | 0.550 | 8.4 | 0.065 |

Feasibility (D2p >= 0.3): 0.570; page-local minus D2p (report only): -0.371.

**Go/no-go (fixed before running): GO (HARP LF feasible)**
