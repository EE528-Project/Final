# X12 retrospective re-selection on an ECG patch (rules 552f7d7)

## MITDB: 23 records, V beats 6931, before probe 751

| L | method | V recall | V recall before probe | candidate precision | candidates / beats | bytes % raw (no strips) | bytes % raw (with strips) | energy % of U |
|---|---|---|---|---|---|---|---|---|
| 32 | O | 0.912 | 0.928 | 0.604 | 0.186 | 9.97 | 14.96 | 21.6 |
| 32 | F | 0.962 | 0.928 | 0.506 | 0.234 | 12.41 | 22.40 | 28.9 |
| 32 | R | 0.968 | 0.976 | 0.499 | 0.238 | 12.65 | 22.63 | 36.1 |
| 16 | O | 0.850 | 0.847 | 0.585 | 0.179 | 9.61 | 14.60 | 21.3 |
| 16 | F | 0.952 | 0.847 | 0.472 | 0.248 | 13.14 | 23.12 | 29.6 |
| 16 | R | 0.964 | 0.959 | 0.463 | 0.256 | 13.53 | 23.51 | 37.0 |
| 64 | O | 0.940 | 0.947 | 0.598 | 0.193 | 10.35 | 15.34 | 22.0 |
| 64 | F | 0.964 | 0.947 | 0.550 | 0.216 | 11.52 | 21.50 | 28.0 |
| 64 | R | 0.967 | 0.975 | 0.547 | 0.217 | 11.60 | 21.59 | 35.1 |
| - | U | 1.000 | 1.000 | 0.000 | 0.000 | 100.00 | 100.00 | 100.0 |
| - | Lz | 1.000 | 1.000 | 0.000 | 0.000 | 51.55 | 51.55 | 52.7 |

## SVDB: 52 records, V beats 9819, before probe 1214

| L | method | V recall | V recall before probe | candidate precision | candidates / beats | bytes % raw (no strips) | bytes % raw (with strips) | energy % of U |
|---|---|---|---|---|---|---|---|---|
| 32 | O | 0.903 | 0.901 | 0.194 | 0.362 | 20.72 | 25.74 | 32.1 |
| 32 | F | 0.937 | 0.901 | 0.130 | 0.563 | 31.36 | 41.40 | 47.4 |
| 32 | R | 0.944 | 0.960 | 0.120 | 0.611 | 33.92 | 43.97 | 57.0 |
| 16 | O | 0.899 | 0.901 | 0.196 | 0.357 | 20.46 | 25.49 | 31.9 |
| 16 | F | 0.944 | 0.901 | 0.117 | 0.628 | 34.77 | 44.81 | 50.8 |
| 16 | R | 0.951 | 0.959 | 0.105 | 0.704 | 38.81 | 48.85 | 61.7 |
| 64 | O | 0.923 | 0.923 | 0.186 | 0.387 | 22.02 | 27.05 | 33.4 |
| 64 | F | 0.938 | 0.923 | 0.140 | 0.523 | 29.30 | 39.35 | 45.4 |
| 64 | R | 0.942 | 0.960 | 0.129 | 0.568 | 31.71 | 41.76 | 54.8 |
| - | U | 1.000 | 1.000 | 0.000 | 0.000 | 100.00 | 100.00 | 100.0 |
| - | Lz | 1.000 | 1.000 | 0.000 | 0.000 | 72.77 | 72.77 | 73.4 |

## Verdict (criteria 552f7d7)

- MITDB (L = 32): R V recall 0.968 (>= 0.95: pass), before probe 0.976 vs F 0.928 (>= 0.90 and +0.10: fail), bytes 12.65 % raw without strips (<= 5 %: fail)
- SVDB (L = 32): R V recall 0.944 (>= 0.95: fail), before probe 0.960 vs F 0.901 (>= 0.90 and +0.10: fail), bytes 33.92 % raw without strips (<= 5 %: fail)

## Reading (after the run)

- The open loop (default threshold 0.8 + prematurity) already flags 85-94 % of V beats before the probe; re-searching the past adds only +0.05 (MITDB) / +0.06 (SVDB). V beats are easy to flag generically, so the learned bank has little left to recover.
- Bytes are 12-34 % of raw because ECG beats are dense and many records with >= 10 V beats have a high V burden (candidates are 24-61 % of beats; a candidate window costs about as much as the beat's raw samples).
- Contrast with X8 (implant spikes): there the open loop reached 0.15-0.34 and the learned template 0.95. Retrospective re-search pays off when events are subtle for a generic first stage, not for ECG PVCs.
