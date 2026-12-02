# X113: one pre-deployment theta for two users of one hydrophone archive (2026-12-03, confirmatory)

X112 files; stream D2p; theta_s = 50 Hz [3, 20] Hz, theta_w = 500 Hz [20, 100] Hz. (a) bytes at held-out recall 0.95, (b) held-out recall at 10 x the true-event bytes; structure chosen on the other files.

| user | theta | files | (a) per file | (b) per file | (b) mean |
|---|---|---|---|---|---|
| eq | s | 4 | 1880606, 1923069, 5023274, 11041170 | 0.004, 0.007, 0.006, 0.007 | 0.006 |
| eq | w | 4 | 2624490, 1616236, 7760830, 12617340 | 0.007, 0.010, 0.003, 0.005 | 0.006 |
| wh | s | 6 | -, -, -, -, -, - | 0.037, 0.087, 0.000, 0.024, 0.114, 0.095 | 0.060 |
| wh | w | 6 | 126161433, 31259236, 58784242, 33614625, 18147103, 18468172 | 0.157, 0.444, 0.065, 0.015, 0.091, 0.075 | 0.141 |

## Decisions (fixed before computing)

- Q1 (whale user: (b) under theta_s <= half of (b) under theta_w): 0.060 vs 0.141 -> **supported**
- Q2 (earthquake user: (a) under theta_w >= 2 x theta_s, or theta_w does not reach 0.95): reached in 4 of 4 files, geometric ratio 1.20 -> **not supported**
- **Overall: not supported**
