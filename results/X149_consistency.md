# X149: pick-time reproduction and stitching on pressure channels (registered)

A: visible earthquakes with a lookup: 28; with streaming and fixed-start picks: 27.

| quantity | value |
|---|---|
| A1 fixed-start pick = streaming pick (same sample) | 1.000 |
| A2 continuous warm-up: overlapping requests give different picks | 0.0000 (0 of 27) |
| A2 abs pick difference when different (ms): median / max | nan / nan |
| A3 fixed start: overlapping requests differ (gate) | 0 |
| B CW: station-days whose stitched list differs | 0.079 (33 of 420); events differing median / max 1 / 5.0 |
| B GLs: station-days whose stitched list differs | 0.000 (0 of 420); events differing median / max 0 / 0.0 |

## Decisions (fixed before computing)

- gates: A3 = 0, B2 = 0 -> met
- A1 (>= 0.95): 1.000 -> **supported**
- A2 (<= 0.02): 0.0000 -> **supported**
- B1 (CW stitched differs on >= 5 % of station-days): 0.079 -> **supported**
