# X67 exploratory description (2026-12-01 03:1x, after X67 and X67b were not evaluable; post hoc, in-sample)

Same curves as X67 (`results/X67_narw_curves.csv.gz`). For each unit and detector, the best recall over structures and
knobs whose pooled bytes stay within 10x (and 30x) the true-event bytes of that unit (in-sample oracle, the same for every
detector, as in the SM8 smoke). Not a confirmatory test: the registered metric (X67) and the fixed deviation (X67b) were
undefined because knobs chosen on other deployments do not transfer.

| unit | D2p | page-local | L = 1 | L = 2 | backward start | recency sketch |
|---|---|---|---|---|---|---|
| d0330 | 0.358 | 0.299 | 0.321 | 0.355 | 0.324 | 0.365 |
| d0331 | 0.453 | 0.365 | 0.445 | 0.453 | 0.394 | 0.516 |
| d0401 | 0.345 | 0.290 | 0.368 | 0.358 | 0.326 | 0.352 |
| d0402 | 0.108 | 0.054 | 0.135 | 0.101 | 0.088 | 0.108 |
| d0403 | 0.197 | 0.099 | 0.162 | 0.176 | 0.134 | 0.190 |
| GA2016 | - | - | - | - | - | - |
| MARI2016 | 0.273 | 0.190 | 0.291 | 0.288 | 0.160 | 0.303 |
| NC2018 | 0.048 | 0.018 | 0.048 | 0.036 | 0.024 | 0.042 |
| SBNMS2008 | 0.123 | 0.098 | 0.164 | 0.148 | 0.090 | 0.156 |
| GB2018 | 0.025 | 0.025 | 0.025 | 0.025 | 0.025 | 0.025 |
| NEOFF2014 | 0.021 | 0.021 | 0.021 | 0.021 | 0.021 | 0.021 |

GA2016: 10x not reachable at any knob. Differences to D2p over the 10 units (mean, 95 % t, exact sign-flip p):

| budget | page-local | L = 1 | L = 2 | backward start | recency sketch |
|---|---|---|---|---|---|
| 10x | -0.049 (-0.074 to -0.024), p = 0.008 | +0.003 (-0.016 to +0.021) | +0.001 (-0.009 to +0.011) | -0.037 (-0.061 to -0.012), p = 0.008 | +0.013 (-0.003 to +0.029) |
| 30x | -0.046 (-0.068 to -0.025), p = 0.004 | +0.010 (-0.012 to +0.032) | -0.002 (-0.020 to +0.017) | -0.035 (-0.068 to -0.002), p = 0.031 | -0.002 (-0.017 to +0.012) |

Page-local is lower in 8 of 10 units (ties at the floor in GB2018 and NEOFF2014); the detector is near its floor in
NC2018, GB2018 and NEOFF2014.
