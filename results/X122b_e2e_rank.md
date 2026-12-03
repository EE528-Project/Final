# X122b: end-to-end trace simulation, daily dial-up contact (2026-12-03, confirmatory) - S' requests windows by peak within the day, the rest dropped

Share 4000000 B per daily contact; query 50 B; list entries 8 B; raw window +-60 s at 50 Hz, 16 bit (12000 B). S: stored record, GLs theta from the other stations of the deployment, list then windows by peak. F: streaming D2p fixed before deployment (theta from the other deployment), windows in time order.

| deployment | station | truth | S cand/day | S within 1 d | S within 7 d | F cand/day | F within 1 d | F within 7 d | max bytes S / F | backlog end S / F | S5 pages differing: fixed / continuous (of pages) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| X116b | FS01B | 7 | 13 | 1.00 | 1.00 | 13 | 1.00 | 1.00 | 1200850 / 1116000 | 0 / 0 | 0 / 0 (37969) |
| X116b | FS05B | 20 | 14 | 0.90 | 0.90 | 14 | 0.90 | 0.90 | 432338 / 420000 | 0 / 0 | 0 / 0 (37969) |
| X116b | FS20B | 3 | 1 | 1.00 | 1.00 | 1 | 1.00 | 1.00 | 60090 / 48000 | 0 / 0 | 0 / 0 (37969) |
| X116b | G10B | 15 | 10 | 0.73 | 0.73 | 11 | 0.93 | 0.93 | 504386 / 612000 | 0 / 0 | 0 / 0 (37969) |
| X120 | LA32 | 4 | 485 | 1.00 | 1.00 | 18 | 1.00 | 1.00 | 3999834 / 876000 | 0 / 0 | 0 / 0 (37969) |
| X120 | LA33 | 9 | 303 | 1.00 | 1.00 | 9 | 1.00 | 1.00 | 3999858 / 300000 | 0 / 0 | 0 / 0 (37969) |
| X120 | LA34 | 11 | 399 | 1.00 | 1.00 | 30 | 1.00 | 1.00 | 3999730 / 1164000 | 0 / 0 | 0 / 0 (37969) |
| X120 | LT13 | 6 | 2 | 0.83 | 0.83 | 2 | 0.83 | 0.83 | 144146 / 144000 | 0 / 0 | 0 / 0 (37969) |
| X123 | GB030 | 1 | 66 | 1.00 | 1.00 | 61 | 1.00 | 1.00 | 2713858 / 2556000 | 0 / 0 | 0 / 0 (37969) |
| X123 | GB100 | 3 | 17 | 1.00 | 1.00 | 14 | 1.00 | 1.00 | 1056754 / 1020000 | 0 / 0 | 0 / 0 (37969) |
| X123 | GB210 | 13 | 488 | 1.00 | 1.00 | 524 | 0.00 | 0.15 | 3999930 / 3996000 | 0 / 4003 | 0 / 0 (37969) |
| X123 | GB220 | 7 | 303 | 1.00 | 1.00 | 281 | 0.57 | 1.00 | 3998954 / 3996000 | 0 / 1184 | 0 / 0 (37969) |

theta: FS01B S ['GLs(Tb=128,Ts=2048)', 6.0] F ['D2p(Tb=512,Ts=2048)', 6.0]; FS05B S ['GLs(Tb=512,Ts=2048)', 6.0] F ['D2p(Tb=512,Ts=2048)', 6.0]; FS20B S ['GLs(Tb=128,Ts=2048)', 6.0] F ['D2p(Tb=512,Ts=2048)', 6.0]; G10B S ['GLs(Tb=512,Ts=512)', 6.0] F ['D2p(Tb=512,Ts=2048)', 6.0]; LA32 S ['GLs(Tb=512,Ts=512)', 3.0] F ['D2p(Tb=512,Ts=2048)', 6.0]; LA33 S ['GLs(Tb=512,Ts=512)', 3.0] F ['D2p(Tb=512,Ts=2048)', 6.0]; LA34 S ['GLs(Tb=512,Ts=512)', 3.0] F ['D2p(Tb=512,Ts=2048)', 6.0]; LT13 S ['GLs(Tb=512,Ts=2048)', 6.0] F ['D2p(Tb=512,Ts=2048)', 6.0]; GB030 S ['GLs(Tb=512,Ts=8192)', 6.0] F ['D2p(Tb=512,Ts=2048)', 6.0]; GB100 S ['GLs(Tb=512,Ts=8192)', 6.0] F ['D2p(Tb=512,Ts=2048)', 6.0]; GB210 S ['GLs(Tb=512,Ts=512)', 6.0] F ['D2p(Tb=512,Ts=2048)', 6.0]; GB220 S ['GLs(Tb=512,Ts=8192)', 6.0] F ['D2p(Tb=512,Ts=2048)', 6.0]

## Decisions (fixed before the Z5 analysis)

- H1 (S' within 1 day, median over the Z5 stations >= 0.90): 1.00 -> **supported**
- H2 (S' within 7 days >= F on >= 3 of 4 Z5 stations): 4 -> **supported**
- G3 (no day over the share): **supported**; G4 (fixed-start differing pages): 0; continuous warm-up differing pages (report): 0
- Report only (seen data, X116b + X120 with S'): within 1 day median 1.00; S' >= F within 7 days on 7 of 8
- **Overall: supported**
