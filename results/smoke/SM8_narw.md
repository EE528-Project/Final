# SM8 smoke: right whale upcalls, DCLDE 2013, first two days (2026-12-01, exploratory)

600 segments of 64 pages (2 kHz), scored from page 16; 407 scored upcalls; in-sample best recall within a budget of 10x the true-event bytes (no held-out selection, as fixed for this smoke).

| detector | best recall at rho <= 10 | rho | precision | structure, knob |
|---|---|---|---|---|
| D2 | 0.354 | 9.1 | 0.039 | X(Tb=32,Ts=8192), 1.75 |
| D2p | 0.334 | 9.7 | 0.034 | X(Tb=32,Ts=2048), 3.75 |
| R2w | 0.209 | 7.2 | 0.029 | X(Tb=32,Ts=512), 3.25 |
| G1 | 0.283 | 8.3 | 0.034 | X(Tb=32,Ts=512), 3.5 |
| G2 | 0.290 | 8.4 | 0.034 | X(Tb=32,Ts=512), 3.5 |
| RB | 0.238 | 9.4 | 0.025 | X(Tb=128,Ts=512), 3.25 |
| Sp | 0.317 | 8.7 | 0.036 | X(Tb=32,Ts=2048), 3.75 |

Feasibility (D2p >= 0.3): 0.334; D2p minus page-local: +0.125.

**Go/no-go (fixed before running): GO**
