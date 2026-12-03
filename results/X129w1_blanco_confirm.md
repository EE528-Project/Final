# X129w1: autonomous OBS, X9 (Blanco) - earthquakes within budget, page-local (2026-12-03, confirmatory)

Window 2013-03-01T00:00:00 + 21 days (reference BB290); stations BB290 (HHZ, 100 Hz, 0 km), BB230 (HHZ, 100 Hz, 22 km), BB260 (HHZ, 100 Hz, 28 km), BB300 (HHZ, 100 Hz, 28 km), BB350 (HHZ, 100 Hz, 60 km), BB320 (HHZ, 100 Hz, 62 km), BB370 (HHZ, 100 Hz, 68 km), BB510 (HHZ, 100 Hz, 101 km). Truth (SNR >= 5): 16; per station: BB290 2, BB230 2, BB260 2, BB300 2, BB350 2, BB320 2, BB370 2, BB510 2.

| detector | (a) bytes per station | (c) % of raw | (a) geo. ratio to D2p | (b) recall at 10x | (b) mean |
|---|---|---|---|---|---|
| D2p | 96838, 31076, 68500, 180124, 7701008, 299180, 153340, 159160 | 0.053, 0.017, 0.038, 0.099, 4.246, 0.165, 0.085, 0.088 | 1.000 | 0.05, 0.17, 0.05, 0.03, 0.00, 0.02, 0.03, 0.03 | 0.048 |
| R2w | 159456, 18306, 65210, 174268, 8485603, 383714, 516300, 256654 | 0.088, 0.010, 0.036, 0.096, 4.679, 0.212, 0.285, 0.142 | 1.272 | 0.03, 0.15, 0.05, 0.02, 0.00, 0.00, 0.00, 0.00 | 0.031 |
| GLs | 97606, 31456, 68242, 179988, 7707258, 298200, 152436, 159160 | 0.054, 0.017, 0.038, 0.099, 4.249, 0.164, 0.084, 0.088 | 1.001 | 0.05, 0.17, 0.05, 0.03, 0.00, 0.02, 0.03, 0.03 | 0.048 |
| G2 | 97470, 31624, 68786, 180222, 7723784, 299646, 151812, 159510 | 0.054, 0.017, 0.038, 0.099, 4.259, 0.165, 0.084, 0.088 | 1.003 | 0.05, 0.17, 0.05, 0.03, 0.00, 0.02, 0.03, 0.03 | 0.048 |
| FW2 | 90486, 29062, 65862, 174904, 7489734, 301000, 146694, 158544 | 0.050, 0.016, 0.036, 0.096, 4.130, 0.166, 0.081, 0.087 | 0.966 | 0.03, 0.18, 0.08, 0.03, 0.00, 0.02, 0.04, 0.04 | 0.053 |

(d) D2p candidates/day at held-out recall 0.95: 18, 6, 13, 34, 1394, 56, 29, 30 (list KB/day max 11.15)

Per-station columns are in sorted order: BB230, BB260, BB290, BB300, BB320, BB350, BB370, BB510.

## Decisions (fixed before download)

- feasible: truth 16, stations with >= 3: 0, D2p reaches (a): True
- F1 (D2p (c) median <= 1 %): 0.086 % -> **not judged (not feasible)**
- F2 (GLs reaches 0.95 wherever D2p does: True; GLs / D2p (a) <= 1.05: 1.001) -> **not judged (not feasible)**
- F3 ((b) GLs - D2p >= -0.02): -0.000 -> **not judged (not feasible)**
- page-local (report only): R2w / D2p (a) 1.272 over stations where both reach; (b) R2w - D2p -0.017
- S2 (list at recall 0.95 within the dial-up share, report): True
- **Overall: not judged (not feasible)**
