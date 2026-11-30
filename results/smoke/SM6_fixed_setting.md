# SM6 smoke: start states at a fixed setting (2026-12-01, exploratory)

Fixed setting per unit = the own-page start's held-out selection at a budget of 10x (X60 curves): 01: Tb 32, Ts 8192, k 3.75; 02: Tb 32, Ts 8192, k 3.75; 03: Tb 32, Ts 2048, k 3.75; 05: Tb 128, Ts 2048, k 3.75; 07: Tb 32, Ts 2048, k 4.0; 10: Tb 128, Ts 2048, k 4.0.

X55 segments, scored from page 16; 252 calls; 16580 call-free pages (no annotation in the page or its neighbours).

| start | threshold ratio at calls, median (IQR) | baseline shift at calls / s, median | scale ratio on call-free pages, median (IQR) | false alarms on call-free pages / D2p | recall at the fixed setting |
|---|---|---|---|---|---|
| stateful, page-scoped events (reference) | 1 | 0 | 1 | 1 (2506 events) | 0.413 |
| own-page start (page-local) | 1.104 (1.04-1.21) | +0.000 | 1.020 (0.99-1.05) | 0.749 | 0.198 |
| median start | 1.096 (1.04-1.21) | +0.000 | 1.019 (0.99-1.06) | 0.814 | 0.250 |
| call-masked start (oracle) | 1.041 (1.00-1.10) | +0.000 | 1.020 (0.99-1.05) | 0.749 | 0.349 |
| recency-weighted sketch (147 values) | 1.002 (1.00-1.01) | +0.000 | 1.001 (1.00-1.00) | 0.975 | 0.397 |
| lookback L = 1 | 1.016 (1.00-1.04) | +0.000 | 1.008 (1.00-1.03) | 0.904 | 0.397 |

Criteria (own-page start): threshold ratio at calls 1.104 (>= 1.10), scale ratio on call-free pages 1.020 (0.95-1.05), false-alarm ratio on call-free pages 0.749 (0.8-1.25).

**Go/no-go (fixed before running): NO-GO**
