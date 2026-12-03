# X129w2: autonomous OBS, X9 (Blanco) - earthquakes within budget, page-local (2026-12-03, confirmatory)

Window 2013-03-22T00:00:00 + 21 days (reference BB290); stations BB290 (HHZ, 100 Hz, 0 km), BB230 (HHZ, 100 Hz, 22 km), BB260 (HHZ, 100 Hz, 28 km), BB300 (HHZ, 100 Hz, 28 km), BB350 (HHZ, 100 Hz, 60 km), BB320 (HHZ, 100 Hz, 62 km), BB370 (HHZ, 100 Hz, 68 km), BB510 (HHZ, 100 Hz, 101 km). Truth (SNR >= 5): 8; per station: BB290 1, BB230 1, BB260 1, BB300 1, BB350 1, BB320 1, BB370 1, BB510 1.

| detector | (a) bytes per station | (c) % of raw | (a) geo. ratio to D2p | (b) recall at 10x | (b) mean |
|---|---|---|---|---|---|
| D2p | 115730, 37570, 79950, 327774, 12493160, 429822, 259302, 193434 | 0.064, 0.021, 0.044, 0.181, 6.888, 0.237, 0.143, 0.107 | 1.000 | 0.02, 0.07, 0.03, 0.01, 0.00, 0.01, 0.01, 0.01 | 0.021 |
| R2w | 113912, 32140, 77486, 267348, 12469322, 352526, 195572, 229850 | 0.063, 0.018, 0.043, 0.147, 6.875, 0.194, 0.108, 0.127 | 0.914 | 0.02, 0.08, 0.03, 0.01, 0.00, 0.01, 0.01, 0.00 | 0.021 |
| GLs | 115730, 37570, 80214, 328080, 12498968, 429814, 259594, 193170 | 0.064, 0.021, 0.044, 0.181, 6.891, 0.237, 0.143, 0.107 | 1.001 | 0.02, 0.07, 0.03, 0.01, 0.00, 0.01, 0.01, 0.01 | 0.021 |
| G2 | 115730, 37570, 79950, 281338, 12493424, 436548, 211424, 193434 | 0.064, 0.021, 0.044, 0.155, 6.888, 0.241, 0.117, 0.107 | 0.958 | 0.02, 0.07, 0.03, 0.01, 0.00, 0.01, 0.01, 0.01 | 0.021 |
| FW2 | 120698, 56702, 94838, 307040, 12849480, 433480, 247300, 232146 | 0.067, 0.031, 0.052, 0.169, 7.085, 0.239, 0.136, 0.128 | 1.096 | 0.02, 0.06, 0.03, 0.01, 0.00, 0.01, 0.01, 0.01 | 0.018 |

(d) D2p candidates/day at held-out recall 0.95: 21, 7, 15, 61, 2259, 80, 48, 36 (list KB/day max 18.07)

Per-station columns are in sorted order: BB230, BB260, BB290, BB300, BB320, BB350, BB370, BB510.

## Decisions (fixed before download)

- feasible: truth 8, stations with >= 3: 0, D2p reaches (a): True
- F1 (D2p (c) median <= 1 %): 0.125 % -> **not judged (not feasible)**
- F2 (GLs reaches 0.95 wherever D2p does: True; GLs / D2p (a) <= 1.05: 1.001) -> **not judged (not feasible)**
- F3 ((b) GLs - D2p >= -0.02): -0.000 -> **not judged (not feasible)**
- page-local (report only): R2w / D2p (a) 0.914 over stations where both reach; (b) R2w - D2p +0.000
- S2 (list at recall 0.95 within the dial-up share, report): True
- **Overall: not judged (not feasible)**
