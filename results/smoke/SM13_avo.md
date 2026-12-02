# SM13: smoke, AVO Iliamna volcano-tectonic events (2026-12-02, exploratory)

Stations ILNE, ILS, ILW; 7 days at 50 Hz from 2026-10-01; manual P picks of AVO earthquakes (truth per station: ILNE 59, ILS 59, ILW 59); data coverage ILNE 99.9 %, ILS 100.0 %, ILW 100.0 %. Scored from page 16. (a) bytes at held-out recall 0.95 (structure from the other stations), (b) held-out recall at 10 x the true-event bytes.

| detector | (a) bytes at recall 0.95 per station | (a) ratio to D2p (mean) | (b) recall per station | (b) mean | (b) minus D2p |
|---|---|---|---|---|---|
| D2p | -, -, - | nan | 0.18, 0.05, 0.01 | 0.077 | - |
| R2w | -, -, - | nan | 0.19, 0.05, 0.01 | 0.083 | +0.005 |
| G2 | -, -, - | nan | 0.18, 0.05, 0.01 | 0.077 | +0.000 |
| GLs | -, -, - | nan | 0.18, 0.05, 0.01 | 0.077 | +0.000 |
| FW2 | -, -, - | nan | 0.22, 0.08, 0.01 | 0.104 | +0.026 |

## GO rule (fixed before the data were fetched)

- feasible (D2p reaches recall 0.95 in (a), or (b) >= 0.3): (a) no, (b) 0.077 -> **not feasible**

## Diagnosis (after the result; not part of the rule)

- Timing is right: the four largest catalogue events (M 2.0-2.6, AEC, deep slab) stand 10-48 x above the median envelope at ILS at the expected travel time.
- The AVO volcano-tectonic events are weak at a single station: 50 Hz, 2-15 Hz FIR, peak envelope over the pre-event median about 3.9 (median over the 59 picks, minimum 1.4) on the float data; 92 % are M < 0. The survey's higher SNR (median 15) used a 0.5 s RMS envelope over a 25 s pre-event median.
- The int16 rule of the smoke (largest power of two without clipping) let one large transient set the gain: the filtered noise sits at about 4 counts (median |y|), so the weakest events are a few counts.
- Even at k = 1 (131,415 candidates in 7 days, one per 4.6 s) recall is 0.37-0.46, about the chance level of a +-1 s window at that rate: the single-channel amplitude detector does not separate these events from noise.
