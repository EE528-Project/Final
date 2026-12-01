# X85: state slots m = 1-4, isp_accel out-of-context on XC7A100T at 50 MHz, and reads per query (2026-12-01)

| slots m | LUT | FF | DSP | BRAM | WNS (ns), three place directives | LUT per extra slot |
|---|---|---|---|---|---|---|
| 1 | 3708 | 3382 | 38 | 1.0 | 5.19, 4.49, 4.07 |  |
| 2 | 4447 | 3511 | 38 | 1.0 | 4.73, 4.69, 3.99 | +739 |
| 3 | 4876 | 3649 | 38 | 1.0 | 4.33, 4.64, 4.28 | +429 |
| 4 | 5515 | 3787 | 38 | 1.0 | 3.65, 3.59, 3.38 | +639 |

Reads for one contiguous query of q pages (worst case), programmable stagger s = max(1, ceil(L/(m-1))); m = 1 is the keep-bit path:

| L | m = 1 | m = 2 | m = 3 | m = 4 |
|---|---|---|---|---|
| 1 | 2 / 128 | 2 / 65 | 2 / 65 | 2 / 65 |
| 2 | 3 / 192 | 4 / 67 | 3 / 66 | 3 / 66 |
| 3 | 4 / 256 | 6 / 69 | 5 / 68 | 4 / 67 |
| 4 | 5 / 320 | 8 / 71 | 6 / 69 | - |
| 5 | 6 / 384 | 10 / 73 | 8 / 71 | - |
| 6 | 7 / 448 | 12 / 75 | 9 / 72 | - |

(cells: q = 1 / q = 64)

P1 (LUT nearly linear in m for m >= 2, increments within +-30 %): not met (increments [739, 429, 639]);
P2 (all builds meet 50 MHz, WNS >= 0): met;
P3 (Pareto front holds both m = 2 and m = 3): met — for L = 2 to 6, m = 2 uses 429 fewer LUTs and reads 1 to 3 more pages per query than m = 3, so neither dominates; the keep-bit path (m = 1) reads L + 1 pages for a one-page query (as few as any) but q(L + 1) for a scan.
FF grow nearly linearly (+129, +138, +138 per slot); the LUT increments vary with synthesis (429 to 739).
