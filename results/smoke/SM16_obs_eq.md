# SM16: smoke, earthquakes on autonomous OBS (Cascadia Initiative 7D) (2026-12-03, exploratory)

Window 2015-01-27T00:00:00 + 7 days (M>=2 within 150 km of 40.5N 125.5W: 38); stations G10D (BHZ, 50 Hz, 32 km, fill 1.000), G02D (HHZ, 125 Hz, 41 km, fill 1.000), FS13D (BHZ, 50 Hz, 59 km, fill 1.000), FS09D (BHZ, 50 Hz, 59 km, fill 1.000). ComCat M>=1 within 200 km: 241 station-event pairs; truth (SNR >= 5): 83; per station: G10D 16, G02D 5, FS13D 30, FS09D 32.

Groups: FS09D, FS13D, G02D, G10D. (a) bytes at held-out recall 0.95, (c) (a) / raw bytes, (b) held-out recall at 10 x.

| detector | (a) per station | (c) per station | (a) geo. ratio to D2p | (b) per station | (b) mean |
|---|---|---|---|---|---|
| D2p | 80980, 75848, 9427, 50445 | 0.13 %, 0.13 %, 0.02 %, 0.08 % | 1.000 | 0.98, 1.00, 1.00, 0.83 | 0.951 |
| R2w | 85154, 78590, 7853, 51041 | 0.14 %, 0.13 %, 0.01 %, 0.08 % | 0.979 | 0.94, 0.96, 1.00, 0.75 | 0.911 |
| G2 | 80980, 75848, 9427, 50445 | 0.13 %, 0.13 %, 0.02 %, 0.08 % | 1.000 | 0.97, 1.00, 1.00, 0.77 | 0.933 |
| GLs | 81244, 75848, 9427, 50445 | 0.13 %, 0.13 %, 0.02 %, 0.08 % | 1.001 | 0.98, 1.00, 1.00, 0.82 | 0.952 |
| FW2 | 83668, 79414, 7588, 51334 | 0.14 %, 0.13 %, 0.01 %, 0.08 % | 0.970 | 1.00, 1.00, 1.00, 0.82 | 0.955 |

## GO rule (fixed before download)

- feasible (truth >= 15, >= 3 stations with >= 3, D2p reaches (a)): 83, 4 stations -> yes
- within budget (D2p (c) median <= 5 %): 0.10 % -> yes
- **GO**
