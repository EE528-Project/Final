# SM3 smoke: forest gunshots (2026-11-30, exploratory)

40 of 40 clips used (onset within 15 pages); 34 shots scored from page 2. In-sample best recall within ten times the true-event bytes (no held-out choice).

| detector | best recall (budget 10x) | difference to stateful | setting |
|---|---|---|---|
| stateful | 0.882 | +0.000 | D2(Tb=32,Ts=512), knob 4.0, rho 2.5 |
| page-local | 0.941 | +0.059 | R2w(Tb=32,Ts=2048), knob 3.75, rho 4.9 |
| backward-pass start | 0.941 | +0.059 | RB(Tb=32,Ts=512), knob 3.5, rho 8.5 |
| stored sketch of the previous page | 0.941 | +0.059 | Sa(Tb=32,Ts=512), knob 3.5, rho 7.1 |
| lookback L = 1 | 0.941 | +0.059 | G1(Tb=32,Ts=512), knob 3.5, rho 8.0 |
| lookback L = 2 | 0.941 | +0.059 | G2(Tb=32,Ts=512), knob 3.5, rho 8.0 |

**Go/no-go (fixed before running): feasible, but the page-local loss is below 0.05 (differs from the prediction)**
