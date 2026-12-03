# X120: autonomous OBS, AACSE (XO, Alaska) - earthquakes within budget, page-local (2026-12-03, confirmatory)

Window 2018-07-01T00:00:00 + 21 days (reference WD73); stations LA33 (HHZ, 100 Hz, 39 km), LA34 (HHZ, 100 Hz, 42 km), LA32 (HHZ, 100 Hz, 44 km), LT13 (HHZ, 100 Hz, 48 km). Truth (SNR >= 5): 30; per station: LA33 9, LA34 11, LA32 4, LT13 6.

| detector | (a) bytes per station | (c) % of raw | (a) geo. ratio to D2p | (b) recall at 10x | (b) mean |
|---|---|---|---|---|---|
| D2p | 81122, 39636, 161487, 2264395 | 0.045, 0.022, 0.089, 1.248 | 1.000 | 0.13, 0.52, 0.15, 0.83 | 0.407 |
| R2w | 1256178, 38444, 226147, - | 0.693, 0.021, 0.125, - | 2.760 | 0.10, 0.42, 0.15, 0.83 | 0.374 |
| GLs | 81122, 39595, 161784, 946118 | 0.045, 0.022, 0.089, 0.522 | 0.804 | 0.13, 0.53, 0.17, 0.83 | 0.415 |
| G2 | 197754, 71388, 211770, 2264682 | 0.109, 0.039, 0.117, 1.249 | 1.549 | 0.13, 0.52, 0.15, 0.83 | 0.407 |
| FW2 | 104422, 48060, 160368, 462660 | 0.058, 0.026, 0.088, 0.255 | 0.750 | 0.11, 0.54, 0.19, 0.83 | 0.418 |

(d) D2p candidates/day at held-out recall 0.95: 15, 7, 30, 413 (list KB/day max 3.30)

## Decisions (fixed before download)

- feasible: truth 30, stations with >= 3: 4, D2p reaches (a): True
- E1 (D2p (c) median <= 1 %): 0.067 % -> **supported**
- E2 (R2w / D2p (a) <= 1.10): 2.760 -> **not supported**
- E3 ((b) R2w - D2p >= -0.05): -0.032 -> **supported**
- E4 (GLs / D2p (a) <= 1.05): 0.804 -> **supported**
- S2 (list at recall 0.95 within the dial-up share): **supported**; within the SBD share (9/day): no (report only)
- **Overall: not supported**

Note (added after the result): per-station columns are in sorted order (LA32, LA33, LA34, LT13). Page-local / streaming bytes
at held-out recall 0.95: LA32 15.5x, LA33 0.97x, LA34 1.40x, LT13 page-local never reached 0.95; warm-up / streaming 1.0, 1.0,
1.0, 0.42. Visible earthquakes: median M 3.7-5.5 at 150-190 km, median SNR 14-27 (Cascadia X116b: weaker events).
