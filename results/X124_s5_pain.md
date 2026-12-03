# X124: does query dependence change answers at operating points? (2026-12-03, decisive)

Lookups: one per cataloged earthquake (ComCat M >= 1 within 200 km), from the page holding P - 120 s, 600 s long; compared with the daily queries on the same pages. Continuous warm-up = field practice (page statistics L* pages before the query start, run on); fixed-start = GLs.

| deployment | station | theta | events/day | lookups | differing lookups (continuous) | differing events / union | truth flips (of truth in lookups) | differing lookups (fixed-start) |
|---|---|---|---|---|---|---|---|---|
| X116b | FS01B | GLs(Tb=128,Ts=2048) k=6.0 | 13 | 76 | 0 (0.00 %) | 0 / 49 | 0 (7) | 0 |
| X116b | FS05B | GLs(Tb=512,Ts=2048) k=6.0 | 14 | 75 | 1 (1.33 %) | 1 / 48 | 0 (20) | 0 |
| X116b | FS20B | GLs(Tb=128,Ts=2048) k=6.0 | 1 | 75 | 0 (0.00 %) | 0 / 8 | 0 (3) | 0 |
| X116b | G10B | GLs(Tb=512,Ts=512) k=6.0 | 10 | 58 | 0 (0.00 %) | 0 / 35 | 0 (15) | 0 |
| X120 | LA32 | GLs(Tb=512,Ts=512) k=3.0 | 484 | 53 | 0 (0.00 %) | 0 / 176 | 0 (4) | 0 |
| X120 | LA33 | GLs(Tb=512,Ts=512) k=3.0 | 301 | 51 | 0 (0.00 %) | 0 / 162 | 0 (9) | 0 |
| X120 | LA34 | GLs(Tb=512,Ts=512) k=3.0 | 397 | 53 | 0 (0.00 %) | 0 / 214 | 0 (11) | 0 |
| X120 | LT13 | GLs(Tb=512,Ts=2048) k=6.0 | 2 | 65 | 0 (0.00 %) | 0 / 33 | 0 (6) | 0 |
| X123 | GB030 | GLs(Tb=512,Ts=8192) k=6.0 | 66 | 3 | 0 (0.00 %) | 0 / 11 | 0 (1) | 0 |
| X123 | GB100 | GLs(Tb=512,Ts=8192) k=6.0 | 17 | 7 | 0 (0.00 %) | 0 / 18 | 0 (3) | 0 |
| X123 | GB210 | GLs(Tb=512,Ts=512) k=6.0 | 488 | 17 | 0 (0.00 %) | 0 / 75 | 0 (13) | 0 |
| X123 | GB220 | GLs(Tb=512,Ts=8192) k=6.0 | 303 | 9 | 0 (0.00 %) | 0 / 76 | 0 (7) | 0 |

## Decisions (fixed before computing)

- P1 (continuous warm-up: differing lookups, pooled >= 1 %): 1 / 542 = 0.18 % -> **not supported**
- P2 (report: truth earthquakes whose detection flips >= 1): 0 -> **not supported**
- Implementation check (fixed-start differing lookups = 0): 0
- **Direction (fixed in the rule): S5 leaves the centre; shorten to the warm-up / page-local / optimality paper**
