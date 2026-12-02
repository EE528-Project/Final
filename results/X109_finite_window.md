# X109: finite-window baseline (2026-12-02, rules fixed before results)

Seven design signals, scored from page 16, structure and knob chosen leaving one group out; bytes (% of raw) at held-out recall 0.95 (X41). FW: b = mean of the last W samples, s = C x mean of the last W values of |y - b|, W in {256, 512, 1,024, 2,048}.

Q1 gate (FW2 events equal FWs events on the scored pages, columns M, tp, tp64, bytes): 17556 trial x structure x knob rows compared, 0 differing values -> **passed**

| detector | ECG | NSTDB-ECG | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj | geo. mean |
|---|---|---|---|---|---|---|---|---|
| stateful D2, all T_s (reference) | 44.88 | 41.51 | 5.32 | 16.86 | 5.95 | 6.98 | 6.52 | 12.40 |
| page-local R2w | 44.89 | 41.52 | 9.83 | 20.51 | 7.87 | 8.60 | 6.42 | 14.90 |
| recursive lookback L = 2 (G2) | 44.90 | 41.53 | 5.20 | 17.63 | 5.89 | 6.55 | 6.40 | 12.28 |
| finite window, lookback L = 2 (FW2) | 44.85 | - | 11.30 | 21.79 | 10.40 | 30.87 | 6.76 | 16.98 |
| finite window, stream (FWs) | 44.85 | - | 11.30 | 21.79 | 10.40 | 30.87 | 6.76 | 16.98 |

| ratio | geo. mean (95 % t) | worst signal | signals |
|---|---|---|---|
| PL / SE33 | 1.201 (0.98-1.48) | 1.85 | 7 |
| G2 / SE33 | 0.990 (0.96-1.02) | 1.05 | 7 |
| FW2 / SE33 | 1.674 (0.93-3.01) | 4.42 | 6 |
| FWs / SE33 | 1.674 (0.93-3.01) | 4.42 | 6 |
| G2 / FW2 | 0.590 (0.32-1.09) | 1.00 | 6 |

Out of interpolation range: FW2 NSTDB-ECG: out of range; FWs NSTDB-ECG: out of range.

## Decisions (fixed before the results)

- Q2 (FW2 / SE33 geometric mean in [0.90, 1.10]): 1.674 -> **outside 0.90-1.10**
- Q3 (G2 / FW2: upper 95 % <= 1.05 not worse; lower > 1.05 finite window better): 0.590 (0.32-1.09) -> **inconclusive**

## State and reads (analysis, fixed in the rule)

- reads per query: q + L for both (L = 2)
- state per stream: recursive = two registers (b, s); finite window = W samples of y and W values of |y - b| (2W x 16 bit = 8 KB at W = 2,048) plus the subtract path for the samples leaving the window

## Reading (after the results; not part of the decisions)

- G2 / FW2 is at most 1.00 on every one of the six signals where both reach recall 0.95 (worst-signal column), and FW2 does not reach 0.95 on NSTDB-ECG at all; the interval is wide because the gap varies (Audio+inj 30.87 against 6.55).
- A finite window that is exact within L = 2 pages must satisfy 2W - 1 <= 2P, so its scale averages over at most one page; the recursive detector reaches the stream answer with long time constants (T_s up to 8,192 samples, four pages) from two pages of warm-up and two registers of state. The exactness of the finite window is bought with a short memory, and that short memory costs bytes.
