# X112: one HARP archive, two users - earthquakes (seismic theta) and blue-whale calls (whale theta) (2026-12-03, confirmatory)

Eight DCLDE 2015 HARP files not used in SM15 or X75 (CINMS-B, DCPP-A, DCPP-C). Seismic theta: SM15 pipeline (50 Hz, [3, 20] Hz, ComCat truth with hydrophone SNR >= 5). Whale theta: X75 pipeline (500 Hz, [20, 100] Hz, Bm labels, within-unit time-split selection, recall at 10 x the true-event bytes).

## Earthquakes

Candidates 152, truth 39; per file: CINMS18B_d06_120626_214731.s16 3, DCPP01A_d01_121106_083945.s16 1, DCPP01A_d01_121109_191242.s16 2, DCPP01A_d01_121115_054102.s16 0, DCPP01C_d01_121106_094430.s16 5, DCPP01C_d01_121116_093845.s16 1, DCPP02A_d11_130714_035358.s16 11, DCPP02A_d11_130716_210808.s16 16. Files with >= 3 truth: 4.

| detector | (a) bytes at held-out recall 0.95 per file | (a) geo. mean ratio to D2p | (b) recall at 10x (mean) |
|---|---|---|---|
| D2p | 1880606, 1923069, 5023274, 11041170 | 1.000 | 0.006 |
| R2w | 1823338, 1856588, 5021172, 11079063 | 0.984 | 0.006 |
| G2 | 1880606, 1923040, 5023274, 11043880 | 1.000 | 0.006 |
| GLs | 1880472, 1921901, 5023010, 11040503 | 1.000 | 0.006 |
| FW2 | 1892350, 1673702, 5084078, 6531354 | 0.851 | 0.006 |

## Whale calls

| unit | calls A / B | D2p | R2w | G2 | excluded |
|---|---|---|---|---|---|
| CINMS-B_18n | 148 / 11 | nan | nan | nan | no configuration within budget |
| DCPP-A_01n | 122 / 169 | 0.399 | 0.272 | 0.369 | - |
| DCPP-A_02n | 339 / 296 | nan | nan | nan | no configuration within budget |
| DCPP-C_01n | 60 / 4 | nan | nan | nan | calls per half < 10 |

## Decisions (fixed before the audio was downloaded)

- E (earthquakes, R2w / D2p geometric mean of (a) <= 1.10; 4 files): 0.984 -> **supported**; S1 for G_L* (<= 1.05): 1.000
- W1 (whale, mean R2w - D2p <= -0.03; 1 units): -0.127 -> **not judged (not feasible)**
- W2 (whale, mean G2 - D2p >= -0.02): -0.030 -> **not judged (not feasible)**
- **Overall (P and A' on the same node): not supported or not judged: see items**
