# X123: autonomous OBS, Z5 (Gorda) - earthquakes within budget, page-local (2026-12-03, confirmatory)

Window 2014-02-01T00:00:00 + 21 days (reference GS150); stations GB100 (HHZ, 100 Hz, 41 km), GB210 (HHZ, 100 Hz, 47 km), GB220 (HHZ, 100 Hz, 83 km), GB030 (HHZ, 100 Hz, 84 km). Truth (SNR >= 5): 24; per station: GB100 3, GB210 13, GB220 7, GB030 1.

| detector | (a) bytes per station | (c) % of raw | (a) geo. ratio to D2p | (b) recall at 10x | (b) mean |
|---|---|---|---|---|---|
| D2p | 355728, 91644, 93101579, 1618898 | 0.196, 0.051, 51.332, 0.893 | 1.000 | 0.01, 0.11, 0.01, 0.01 | 0.036 |
| R2w | 780092, 62090, 89300365, 8664785 | 0.430, 0.034, 49.236, 4.777 | 1.662 | 0.00, 0.09, 0.01, 0.00 | 0.025 |
| GLs | 356792, 91036, 93099657, 1620120 | 0.197, 0.050, 51.331, 0.893 | 0.999 | 0.01, 0.11, 0.01, 0.01 | 0.036 |
| G2 | 349668, 96328, 93102321, 1659958 | 0.193, 0.053, 51.333, 0.915 | 1.015 | 0.01, 0.11, 0.01, 0.01 | 0.036 |
| FW2 | 289432, 211388, 93028011, 2982677 | 0.160, 0.117, 51.292, 1.645 | 1.363 | 0.01, 0.10, 0.01, 0.01 | 0.032 |

(d) D2p candidates/day at held-out recall 0.95: 66, 17, 18052, 302 (list KB/day max 144.41)

Per-station columns are in sorted order: GB030, GB100, GB210, GB220.

## Decisions (fixed before download)

- feasible: truth 24, stations with >= 3: 3, D2p reaches (a): True
- F1 (D2p (c) median <= 1 %): 0.544 % -> **supported**
- F2 (GLs reaches 0.95 wherever D2p does: True; GLs / D2p (a) <= 1.05: 0.999) -> **supported**
- F3 ((b) GLs - D2p >= -0.02): -0.000 -> **supported**
- page-local (report only): R2w / D2p (a) 1.662 over stations where both reach; (b) R2w - D2p -0.011
- S2 (list at recall 0.95 within the dial-up share, report): True
- **Overall: supported**
