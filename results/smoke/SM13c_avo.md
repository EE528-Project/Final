# SM13c: smoke, AVO Iliamna volcano-tectonic events (2026-12-02, exploratory) - gain to ~64 counts of page noise, truth = picks with station SNR >= 5, window [P - 1 s, P + 5 s]

Stations ILNE, ILS, ILW; 7 days at 50 Hz from 2026-10-01; manual P picks of AVO earthquakes (truth per station: ILNE 33, ILS 3, ILW 18); data coverage ILNE 99.9 %, ILS 100.0 %, ILW 100.0 %. Scored from page 16. (a) bytes at held-out recall 0.95 (structure from the other stations), (b) held-out recall at 10 x the true-event bytes.

| detector | (a) bytes at recall 0.95 per station | (a) ratio to D2p (mean) | (b) recall per station | (b) mean | (b) minus D2p |
|---|---|---|---|---|---|
| D2p | 526190, 116500, 2134300 | 1.000 | 0.32, 0.05, 0.02 | 0.132 | - |
| R2w | 455910, 117553, 2267552 | 0.979 | 0.36, 0.09, 0.02 | 0.157 | +0.025 |
| G2 | 286951, 147098, 2134564 | 0.936 | 0.33, 0.05, 0.02 | 0.133 | +0.001 |
| GLs | 281597, 147054, 2134608 | 0.933 | 0.32, 0.05, 0.02 | 0.132 | +0.001 |
| FW2 | 518677, 108252, 2500910 | 1.029 | 0.30, 0.06, 0.02 | 0.125 | -0.006 |

## GO rule (fixed before the data were fetched)

- feasible (D2p reaches recall 0.95 in (a), or (b) >= 0.3): (a) yes, (b) 0.132 -> **feasible**
- S1 for G_L* ((a) ratio <= 1.05): 0.933 -> met
- page-local reference loses ((a) ratio >= 1.10 or (b) difference <= -0.03): (a) 0.979, (b) +0.025 -> no
- **NO-GO**
