# X116b: autonomous OBS, 2012-13 deployment - earthquakes within budget, page-local (2026-12-03, confirmatory)

Window 2013-05-03T00:00:00 + 21 days (M>=2 within 150 km: 14); stations G10B (BHZ, 50 Hz, 20 km), FS20B (HHZ, 125 Hz, 42 km), FS01B (BHZ, 50 Hz, 50 km), FS05B (BHZ, 50 Hz, 52 km). Truth (SNR >= 5): 45; per station: G10B 15, FS20B 3, FS01B 7, FS05B 20.

| detector | (a) bytes per station | (c) % of raw | (a) geo. ratio to D2p | (b) recall at 10x | (b) mean |
|---|---|---|---|---|---|
| D2p | 64076, 78788, 4504, 220728 | 0.035, 0.043, 0.002, 0.122 | 1.000 | 0.31, 0.67, 1.00, 0.57 | 0.638 |
| R2w | 52410, 84474, 4610, 77389 | 0.029, 0.047, 0.003, 0.043 | 0.749 | 0.30, 0.55, 1.00, 0.60 | 0.614 |
| GLs | 63830, 78330, 4504, 221710 | 0.035, 0.043, 0.002, 0.122 | 0.999 | 0.29, 0.67, 1.00, 0.57 | 0.631 |
| G2 | 64120, 79052, 4504, 220689 | 0.035, 0.044, 0.002, 0.122 | 1.001 | 0.29, 0.67, 1.00, 0.57 | 0.632 |
| FW2 | 55096, 80660, 4710, 309285 | 0.030, 0.044, 0.003, 0.171 | 1.066 | 0.34, 0.63, 1.00, 0.63 | 0.650 |

(d) D2p candidates/day at held-out recall 0.95: 12, 15, 1, 40 (list KB/day max 0.32)

## Decisions (fixed before download)

- feasible: truth 45, stations with >= 3: 4, D2p reaches (a): True
- E1 (D2p (c) median <= 1 %): 0.039 % -> **supported**
- E2 (R2w / D2p (a) <= 1.10): 0.749 -> **supported**
- E3 ((b) R2w - D2p >= -0.05): -0.024 -> **supported**
- E4 (GLs / D2p (a) <= 1.05): 0.999 -> **supported**
- S2 (list at recall 0.95 within the dial-up share): **supported**; within the SBD share (9/day): no (report only)
- **Overall: supported**

Note: the "M>=2 within 150 km: 14" in the header is carried over from the X116 week (order.json), not counted for these 21 days.

Note (2026-12-03 15:05): the per-station columns of the table are in sorted station order (FS01B, FS05B, FS20B, G10B), not in the order of the header line. The page-local ratio 0.351 belongs to G10B.
