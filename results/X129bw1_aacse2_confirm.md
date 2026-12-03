# X129bw1: autonomous OBS, XO (AACSE, new stations) - earthquakes within budget, page-local (2026-12-03, confirmatory)

Window 2018-08-01T00:00:00 + 21 days (reference WD73); stations WS74 (HHZ, 100 Hz, 55 km), WD52 (HHZ, 100 Hz, 68 km), LA29 (HHZ, 100 Hz, 75 km), LA30 (HHZ, 100 Hz, 76 km), LT15 (HHZ, 100 Hz, 87 km), LD45 (HHZ, 100 Hz, 96 km), LD44 (HHZ, 100 Hz, 105 km), WD61 (HHZ, 100 Hz, 109 km). Truth (SNR >= 5): 44; per station: WS74 10, WD52 8, LA29 9, LA30 4, LT15 4, LD45 3, LD44 3, WD61 3.

| detector | (a) bytes per station | (c) % of raw | (a) geo. ratio to D2p | (b) recall at 10x | (b) mean |
|---|---|---|---|---|---|
| D2p | 2709986, 102202, 34712, 88252, 402010, 156248, 220804, 337103 | 1.494, 0.056, 0.019, 0.049, 0.222, 0.086, 0.122, 0.186 | 1.000 | 0.01, 0.10, 0.23, 0.09, 0.03, 0.09, 0.03, 0.07 | 0.081 |
| R2w | 6480424, 82684, 32956, 99595, 412004, 160616, 245599, 491151 | 3.573, 0.046, 0.018, 0.055, 0.227, 0.089, 0.135, 0.271 | 1.171 | 0.01, 0.13, 0.25, 0.07, 0.03, 0.08, 0.03, 0.08 | 0.084 |
| GLs | 2714302, 101834, 34712, 87724, 403648, 156789, 220296, 337571 | 1.497, 0.056, 0.019, 0.048, 0.223, 0.086, 0.121, 0.186 | 1.000 | 0.01, 0.10, 0.23, 0.09, 0.03, 0.09, 0.03, 0.07 | 0.081 |
| G2 | 2735016, 102260, 34976, 88234, 416336, 156367, 222214, 340798 | 1.508, 0.056, 0.019, 0.049, 0.230, 0.086, 0.123, 0.188 | 1.009 | 0.01, 0.10, 0.23, 0.09, 0.03, 0.09, 0.03, 0.07 | 0.080 |
| FW2 | 2646688, 99384, 30070, 85620, 473074, 154315, 244459, 375463 | 1.459, 0.055, 0.017, 0.047, 0.261, 0.085, 0.135, 0.207 | 1.017 | 0.01, 0.11, 0.26, 0.09, 0.02, 0.12, 0.02, 0.10 | 0.092 |

(d) D2p candidates/day at held-out recall 0.95: 508, 19, 6, 16, 73, 29, 42, 64 (list KB/day max 4.06)

Per-station columns are in sorted order: LA29, LA30, LD44, LD45, LT15, WD52, WD61, WS74.

## Decisions (fixed before download)

- feasible: truth 44, stations with >= 3: 8, D2p reaches (a): True
- F1 (D2p (c) median <= 1 %): 0.104 % -> **supported**
- F2 (GLs reaches 0.95 wherever D2p does: True; GLs / D2p (a) <= 1.05: 1.000) -> **supported**
- F3 ((b) GLs - D2p >= -0.02): +0.000 -> **supported**
- page-local (report only): R2w / D2p (a) 1.171 over stations where both reach; (b) R2w - D2p +0.003
- S2 (list at recall 0.95 within the dial-up share, report): True
- **Overall: supported**
