# SM10 smoke: Antarctic blue whale ABZ calls, casey2014 (2026-12-01, exploratory)

1164 segments of 64 pages (250 Hz, 8.7 min), scored from page 16; 4039 scored calls; in-sample best recall within 10x the true-event bytes.

| detector | best recall at rho <= 10 | rho | precision | structure, knob |
|---|---|---|---|---|
| D2 | 0.669 | 5.0 | 0.134 | X(Tb=512,Ts=2048), 3.25 |
| D2p | 0.861 | 9.0 | 0.095 | X(Tb=512,Ts=2048), 3.25 |
| R2w | 0.853 | 9.6 | 0.088 | X(Tb=512,Ts=8192), 3.25 |
| G1 | 0.868 | 9.0 | 0.096 | X(Tb=512,Ts=8192), 3.25 |
| G2 | 0.862 | 9.1 | 0.095 | X(Tb=512,Ts=2048), 3.25 |
| RB | 0.853 | 9.7 | 0.088 | X(Tb=512,Ts=8192), 3.25 |
| Sp | 0.846 | 8.8 | 0.096 | X(Tb=512,Ts=2048), 3.25 |

Feasibility (D2p >= 0.3): 0.861; D2p minus page-local: +0.008.

**Go/no-go (fixed before running): differs from prediction (no loss)**
