# X116: autonomous OBS, 2012-13 deployment - earthquakes within budget, page-local (2026-12-03, confirmatory)

Window 2013-04-26T00:00:00 + 7 days (M>=2 within 150 km: 14); stations G10B (BHZ, 50 Hz, 20 km), FS20B (HHZ, 125 Hz, 42 km), FS01B (BHZ, 50 Hz, 50 km), FS05B (BHZ, 50 Hz, 52 km). Truth (SNR >= 5): 18; per station: G10B 3, FS20B 1, FS01B 2, FS05B 12.

| detector | (a) bytes per station | (c) % of raw | (a) geo. ratio to D2p | (b) recall at 10x | (b) mean |
|---|---|---|---|---|---|
| D2p | 34842, 23750, 1056, 10768 | 0.058, 0.039, 0.002, 0.018 | 1.000 | 0.15, 1.00, 1.00, 0.74 | 0.722 |
| R2w | 33952, 23770, 1056, 12644 | 0.056, 0.039, 0.002, 0.021 | 1.034 | 0.16, 1.00, 1.00, 0.63 | 0.695 |
| GLs | 35106, 23750, 1056, 10768 | 0.058, 0.039, 0.002, 0.018 | 1.002 | 0.15, 1.00, 1.00, 0.74 | 0.721 |
| G2 | 34842, 23750, 1056, 10768 | 0.058, 0.039, 0.002, 0.018 | 1.000 | 0.15, 1.00, 1.00, 0.74 | 0.722 |
| FW2 | 35134, 26498, 1056, 11296 | 0.058, 0.044, 0.002, 0.019 | 1.042 | 0.15, 1.00, 1.00, 0.70 | 0.713 |

(d) D2p candidates/day at held-out recall 0.95: 19, 13, 1, 6 (list KB/day max 0.15)

## Decisions (fixed before download)

- feasible: truth 18, stations with >= 3: 2, D2p reaches (a): True
- E1 (D2p (c) median <= 1 %): 0.029 % -> **not judged (not feasible)**
- E2 (R2w / D2p (a) <= 1.10): 1.034 -> **not judged (not feasible)**
- E3 ((b) R2w - D2p >= -0.05): -0.026 -> **not judged (not feasible)**
- E4 (GLs / D2p (a) <= 1.05): 1.002 -> **not judged (not feasible)**
- S2 (list at recall 0.95 within the dial-up share): **not judged (not feasible)**; within the SBD share (9/day): no (report only)
- **Overall: not judged (not feasible)**
