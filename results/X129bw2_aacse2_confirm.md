# X129bw2: autonomous OBS, XO (AACSE, new stations) - earthquakes within budget, page-local (2026-12-03, confirmatory)

Window 2018-08-22T00:00:00 + 21 days (reference WD73); stations WS74 (HHZ, 100 Hz, 55 km), WD52 (HHZ, 100 Hz, 68 km), LA29 (HHZ, 100 Hz, 75 km), LA30 (HHZ, 100 Hz, 76 km), LT15 (HHZ, 100 Hz, 87 km), LD45 (HHZ, 100 Hz, 96 km), LD44 (HHZ, 100 Hz, 105 km), WD61 (HHZ, 100 Hz, 109 km). Truth (SNR >= 5): 12; per station: WS74 3, WD52 3, LA29 2, LA30 2, LT15 0, LD45 0, LD44 0, WD61 2.

| detector | (a) bytes per station | (c) % of raw | (a) geo. ratio to D2p | (b) recall at 10x | (b) mean |
|---|---|---|---|---|---|
| D2p | 55960, 1403664, 5685711, 419574, 553600 | 0.031, 0.774, 3.135, 0.231, 0.305 | 1.000 | 0.12, 0.01, 0.01, 0.02, 0.02 | 0.035 |
| R2w | 28596861, 1079572, 10304081, 374734, 475856 | 15.767, 0.595, 5.681, 0.207, 0.262 | 3.528 | 0.07, 0.01, 0.01, 0.02, 0.02 | 0.024 |
| GLs | 55696, 1395764, 5737999, 419586, 547122 | 0.031, 0.770, 3.164, 0.231, 0.302 | 0.997 | 0.12, 0.01, 0.01, 0.02, 0.02 | 0.034 |
| G2 | 55034, 1371194, 5686222, 414058, 539270 | 0.030, 0.756, 3.135, 0.228, 0.297 | 0.984 | 0.12, 0.01, 0.01, 0.02, 0.02 | 0.035 |
| FW2 | 46556, 997244, 8913834, 348760, 425754 | 0.026, 0.550, 4.915, 0.192, 0.235 | 0.901 | 0.11, 0.00, 0.01, 0.02, 0.01 | 0.032 |

(d) D2p candidates/day at held-out recall 0.95: 10, 265, 1037, 80, 104 (list KB/day max 8.29)

Per-station columns are in sorted order: LA29, LA30, WD52, WD61, WS74.

## Decisions (fixed before download)

- feasible: truth 12, stations with >= 3: 2, D2p reaches (a): True
- F1 (D2p (c) median <= 1 %): 0.305 % -> **not judged (not feasible)**
- F2 (GLs reaches 0.95 wherever D2p does: True; GLs / D2p (a) <= 1.05: 0.997) -> **not judged (not feasible)**
- F3 ((b) GLs - D2p >= -0.02): -0.000 -> **not judged (not feasible)**
- page-local (report only): R2w / D2p (a) 3.528 over stations where both reach; (b) R2w - D2p -0.011
- S2 (list at recall 0.95 within the dial-up share, report): True
- **Overall: not judged (not feasible)**
