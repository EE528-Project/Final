# X152: coincidence catalogs from stitched lists, pressure channels (registered)

gate G1 (n_diff reproduces X149 for every station-day and method): mismatches 0

| M | deployment-days | median triggers/day | CW stitched catalog differs | GLs differs | CW triggers differing median / max (when differ) |
|---|---|---|---|---|---|
| 2 | 84 | 6 | 0.107 (9 of 84) | 0 | 3 / 6 |
| 3 | 84 | 0 | 0.095 (8 of 84) | 0 | 2 / 5 |
- M=3 X116b: 0 of 21 days differ; median triggers/day 0
- M=3 X120: 0 of 21 days differ; median triggers/day 0
- M=3 X123: 0 of 21 days differ; median triggers/day 0
- M=3 X129bw1: 8 of 21 days differ; median triggers/day 403

## Decisions (fixed before computing)

- gates: G1 = 0, P2 (GLs differs, M=3) = 0 -> met
- P1 (CW stitched catalog differs on >= 5 % of deployment-days, M=3): 0.095 -> **supported**
- P3 (visible earthquakes whose catalog detection changes <= 1, M=3): 0 -> **supported** (M=2: 0, no decision)
