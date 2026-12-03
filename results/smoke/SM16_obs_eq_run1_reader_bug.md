# SM16: smoke, earthquakes on autonomous OBS (Cascadia Initiative 7D) (2026-12-03, exploratory)

Window 2015-01-27T00:00:00 + 7 days (M>=2 within 150 km of 40.5N 125.5W: 38); stations G10D (BHZ, 50 Hz, 32 km, fill 0.000), G02D (HHZ, 125 Hz, 41 km, fill 0.001), FS13D (BHZ, 50 Hz, 59 km, fill 1.000), FS09D (BHZ, 50 Hz, 59 km, fill 1.000). ComCat M>=1 within 200 km: 241 station-event pairs; truth (SNR >= 5): 62; per station: G10D 0, G02D 0, FS13D 30, FS09D 32.

Groups: FS09D, FS13D. (a) bytes at held-out recall 0.95, (c) (a) / raw bytes, (b) held-out recall at 10 x.

| detector | (a) per station | (c) per station | (a) geo. ratio to D2p | (b) per station | (b) mean |
|---|---|---|---|---|---|
| D2p | 80980, 75848 | 0.13 %, 0.13 % | 1.000 | 0.97, 1.00 | 0.984 |
| R2w | 86528, 78590 | 0.14 %, 0.13 % | 1.052 | 0.94, 0.96 | 0.948 |
| G2 | 80980, 75848 | 0.13 %, 0.13 % | 1.000 | 0.97, 1.00 | 0.984 |
| GLs | 81244, 75848 | 0.13 %, 0.13 % | 1.002 | 0.97, 1.00 | 0.984 |
| FW2 | 84002, 80588 | 0.14 %, 0.13 % | 1.050 | 1.00, 1.00 | 0.999 |

## GO rule (fixed before download)

- feasible (truth >= 15, >= 3 stations with >= 3, D2p reaches (a)): 62, 2 stations -> no
- within budget (D2p (c) median <= 5 %): 0.13 % -> no
- **NO-GO**
