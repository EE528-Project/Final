# X118: 15-min blue-whale presence within the SBD share - write-time theta_s log vs query-time theta_w (2026-12-03, confirmatory)

X112 HARP files; period 15 min; present = >= 1 Bm label. theta_s: 50 Hz [3, 20] Hz stream D2p; theta_w: 500 Hz [20, 100] Hz. Presence = trigger count >= c. (structure, k, c) chosen on the other files (held-out Youden J = TPR - FPR). Answer size: 96 bits/day = 12 B/day.

| file | labels | periods (present / absent) |
|---|---|---|
| CINMS18B_d06_120626_214731.s16 | 194 | 55 / 391 |
| DCPP01A_d01_121106_083945.s16 | 0 | 0 / 259 (not eligible) |
| DCPP01A_d01_121109_191242.s16 | 325 | 79 / 180 |
| DCPP01A_d01_121115_054102.s16 | 52 | 20 / 239 |
| DCPP01C_d01_121106_094430.s16 | 86 | 29 / 417 |
| DCPP01C_d01_121116_093845.s16 | 5 | 1 / 445 (not eligible) |
| DCPP02A_d11_130714_035358.s16 | 455 | 111 / 148 |
| DCPP02A_d11_130716_210808.s16 | 380 | 95 / 164 |

| theta | start | held-out J per eligible file | mean J |
|---|---|---|---|
| s | D2p | 0.00, -0.07, -0.02, -0.03, 0.00, 0.00 | -0.020 |
| w | D2p | 0.03, 0.05, 0.08, 0.11, 0.00, 0.00 | 0.046 |
| w | R2w | 0.05, 0.04, 0.16, 0.02, 0.00, 0.00 | 0.045 |
| w | GLs | 0.03, 0.05, 0.11, 0.07, 0.00, 0.00 | 0.044 |

Choices: s/D2p: D2p(Tb=512,Ts=512) k=5.75 c=20, D2p(Tb=32,Ts=512) k=6.0 c=10, D2p(Tb=32,Ts=512) k=6.0 c=10, D2p(Tb=32,Ts=512) k=4.25 c=1, D2p(Tb=32,Ts=512) k=6.0 c=10, D2p(Tb=32,Ts=512) k=6.0 c=10; w/D2p: D2p(Tb=32,Ts=512) k=5.25 c=5, D2p(Tb=32,Ts=512) k=5.25 c=5, D2p(Tb=32,Ts=8192) k=6.0 c=10, D2p(Tb=32,Ts=8192) k=6.0 c=2, D2p(Tb=32,Ts=8192) k=5.75 c=10, D2p(Tb=32,Ts=8192) k=5.75 c=10; w/R2w: R2w(Tb=32,Ts=512) k=5.75 c=2, R2w(Tb=32,Ts=512) k=5.25 c=3, R2w(Tb=32,Ts=512) k=5.75 c=2, R2w(Tb=32,Ts=512) k=4.25 c=3, R2w(Tb=32,Ts=512) k=5.75 c=2, R2w(Tb=32,Ts=512) k=5.75 c=2; w/GLs: GLs(Tb=32,Ts=512) k=5.25 c=5, GLs(Tb=32,Ts=512) k=5.25 c=5, GLs(Tb=32,Ts=8192) k=5.75 c=10, GLs(Tb=32,Ts=8192) k=5.0 c=10, GLs(Tb=32,Ts=8192) k=5.75 c=10, GLs(Tb=32,Ts=8192) k=5.75 c=10

## Decisions (fixed before computing)

- feasible: eligible files 6 (>= 3 needed)
- V1 (J theta_w - theta_s >= 0.20): +0.066 -> **not supported**
- V2 (J theta_w >= 0.30): 0.046 -> **not supported**
- report: theta_w R2w 0.045, GLs 0.044
- **Overall: not supported**
