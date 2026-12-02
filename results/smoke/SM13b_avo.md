# SM13b: smoke, AVO Iliamna volcano-tectonic events (2026-12-02, exploratory) - gain to ~64 counts of page noise, truth = picks with station SNR >= 5

Stations ILNE, ILS, ILW; 7 days at 50 Hz from 2026-10-01; manual P picks of AVO earthquakes (truth per station: ILNE 33, ILS 3, ILW 18); data coverage ILNE 99.9 %, ILS 100.0 %, ILW 100.0 %. Scored from page 16. (a) bytes at held-out recall 0.95 (structure from the other stations), (b) held-out recall at 10 x the true-event bytes.

| detector | (a) bytes at recall 0.95 per station | (a) ratio to D2p (mean) | (b) recall per station | (b) mean | (b) minus D2p |
|---|---|---|---|---|---|
| D2p | -, -, - | nan | 0.17, 0.03, 0.00 | 0.069 | - |
| R2w | -, -, - | nan | 0.18, 0.03, 0.00 | 0.070 | +0.001 |
| G2 | -, -, - | nan | 0.17, 0.03, 0.00 | 0.069 | -0.000 |
| GLs | -, -, - | nan | 0.17, 0.03, 0.00 | 0.069 | -0.000 |
| FW2 | -, -, - | nan | 0.20, 0.04, 0.01 | 0.081 | +0.013 |

## GO rule (fixed before the data were fetched)

- feasible (D2p reaches recall 0.95 in (a), or (b) >= 0.3): (a) no, (b) 0.069 -> **not feasible**

## Diagnosis (after the result; not part of the rule)

- With the gain and the SNR >= 5 truth (ILNE 33, ILS 3, ILW 18), the stream detector still reaches only 0.61 (ILNE) and 0.17 (ILW) at its most sensitive threshold.
- The nearest detection lags the analyst P pick by 0.5-2.6 s at ILNE (median about 1 s) and 1.0-4.5 s at ILW (k = 3, running mean (128, 2048)): the +-1 s window around the P pick misses detections that sit on the event's first seconds. The Ridgecrest tests used a lag correction and an auxiliary +-3.2 s window; SM13 and SM13b did not.
