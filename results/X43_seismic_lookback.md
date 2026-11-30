# X43: lookback on natural seismic events (Ridgecrest 1-9 Hz, gain for ~64 counts; 2026-11-30)

Held-out recall (leave one station out, mean over 6 stations) at byte budgets 2 and 3; differences are paired per station (mean, min to max).

## planned +-20 samples, all segments

| detector | recall, bytes <= 2x | recall, bytes <= 3x |
|---|---|---|
| STA/LTA, stateful | 0.347 (10.0 % of raw) | 0.472 (14.2 % of raw) |
| STA/LTA, page-local (L = 0) | 0.334 (9.9 % of raw) | 0.474 (14.4 % of raw) |
| STA/LTA, lookback L = 1 | 0.351 (10.0 % of raw) | 0.472 (14.1 % of raw) |
| STA/LTA, lookback L = 2 | 0.351 (10.0 % of raw) | 0.472 (14.1 % of raw) |
| running mean, stateful | 0.322 (9.6 % of raw) | 0.360 (13.9 % of raw) |
| running mean, page-local (L = 0) | 0.330 (9.8 % of raw) | 0.371 (14.4 % of raw) |
| running mean, lookback L = 2 | 0.328 (9.7 % of raw) | 0.366 (13.6 % of raw) |

| difference | bytes <= 2x | bytes <= 3x |
|---|---|---|
| STA/LTA, page-local (L = 0) - STA/LTA, stateful | -0.014 (-0.025 to -0.001) | +0.002 (-0.024 to +0.093) |
| STA/LTA, lookback L = 1 - STA/LTA, stateful | +0.004 (+0.001 to +0.007) | +0.000 (-0.006 to +0.005) |
| STA/LTA, lookback L = 2 - STA/LTA, stateful | +0.004 (+0.001 to +0.007) | +0.000 (-0.006 to +0.005) |
| running mean, page-local (L = 0) - running mean, stateful | +0.008 (-0.006 to +0.018) | +0.011 (-0.014 to +0.047) |
| running mean, lookback L = 2 - running mean, stateful | +0.006 (+0.001 to +0.011) | +0.006 (+0.002 to +0.018) |

## auxiliary +-64 samples, segments with picks

| detector | recall, bytes <= 2x | recall, bytes <= 3x |
|---|---|---|
| STA/LTA, stateful | 0.584 (10.8 % of raw) | 0.690 (15.4 % of raw) |
| STA/LTA, page-local (L = 0) | 0.559 (10.8 % of raw) | 0.674 (15.6 % of raw) |
| STA/LTA, lookback L = 1 | 0.585 (10.9 % of raw) | 0.689 (15.3 % of raw) |
| STA/LTA, lookback L = 2 | 0.585 (10.9 % of raw) | 0.689 (15.3 % of raw) |
| running mean, stateful | 0.517 (10.6 % of raw) | 0.583 (15.0 % of raw) |
| running mean, page-local (L = 0) | 0.523 (10.7 % of raw) | 0.595 (15.5 % of raw) |
| running mean, lookback L = 2 | 0.517 (10.4 % of raw) | 0.586 (14.8 % of raw) |

| difference | bytes <= 2x | bytes <= 3x |
|---|---|---|
| STA/LTA, page-local (L = 0) - STA/LTA, stateful | -0.025 (-0.041 to -0.017) | -0.015 (-0.026 to +0.013) |
| STA/LTA, lookback L = 1 - STA/LTA, stateful | +0.001 (+0.000 to +0.002) | -0.001 (-0.007 to +0.002) |
| STA/LTA, lookback L = 2 - STA/LTA, stateful | +0.001 (+0.000 to +0.002) | -0.001 (-0.007 to +0.002) |
| running mean, page-local (L = 0) - running mean, stateful | +0.005 (-0.013 to +0.027) | +0.013 (-0.022 to +0.067) |
| running mean, lookback L = 2 - running mean, stateful | -0.000 (-0.010 to +0.010) | +0.003 (-0.001 to +0.008) |

