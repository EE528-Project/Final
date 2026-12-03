# X125: link-capped retrieval of right-whale hourly presence (2026-12-03, decisive for problem A)

Candidate detector fixed in the rule; tau = 347.13 (DCLDE: uncapped hourly recall >= 0.95), N = 24 items per 2-h session (DCLDE: F delivers >= 20 % of candidates). Recall = confirmed within 24 h / hours.

## N = 24 items per session

| unit | candidates | presence h | detectable h | F | R1 | D | S0 | S | S(Tr=24h) |
|---|---|---|---|---|---|---|---|---|---|
| DCLDE week (dev) | 7713 | 140 | 133 | 0.677 | 0.985 | 0.714 | 1.000 | 1.000 | 1.000 |
| GA2016 | 361 | 3 | 3 | 0.667 | 0.667 | 1.000 | 1.000 | 1.000 | 1.000 |
| MARI2016 | 326 | 13 | 11 | 0.727 | 0.909 | 1.000 | 1.000 | 1.000 | 1.000 |
| NC2018 | 112 | 4 | 4 | 0.750 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| SBNMS2008 | 109 | 11 | 10 | 0.900 | 0.900 | 1.000 | 1.000 | 1.000 | 1.000 |
| GB2018 | 60 | 1 | 1 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| NEOFF2014 | 48 | 5 | 5 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| **confirmation pooled (cap-attributable)** | | | | **0.824** | **0.912** | **1.000** | **1.000** | **1.000** | **1.000** |
| confirmation pooled (label recall) | | | | 0.757 | 0.838 | 0.919 | 0.919 | 0.919 | 0.919 |
| median delivery delay [h] (median of units) | | | | 1.0 | 0.5 | 1.8 | 0.5 | 0.5 | 0.5 |

## Decisions (fixed before computing; confirmation data, N)

- G (field failure reproduced: F miss >= 0.05): 0.176 -> **supported**
- P1 (S miss <= 0.5 x F miss): 0.000 vs 0.088 -> **supported**
- P2 (S >= R1): 1.000 vs 0.912 -> **supported** (difference +0.088)
- P3 (S with Tr = 24 h >= F): 1.000 vs 0.824 -> **supported**
- Report: D 1.000, S0 1.000

## N/2 = 12 items per session

| unit | candidates | presence h | detectable h | F | R1 | D | S0 | S | S(Tr=24h) |
|---|---|---|---|---|---|---|---|---|---|
| DCLDE week (dev) | 7713 | 140 | 133 | 0.602 | 0.955 | 0.617 | 0.910 | 1.000 | 1.000 |
| GA2016 | 361 | 3 | 3 | 0.667 | 0.667 | 1.000 | 1.000 | 1.000 | 1.000 |
| MARI2016 | 326 | 13 | 11 | 0.636 | 0.818 | 0.818 | 1.000 | 1.000 | 1.000 |
| NC2018 | 112 | 4 | 4 | 0.750 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| SBNMS2008 | 109 | 11 | 10 | 0.900 | 0.800 | 1.000 | 1.000 | 1.000 | 1.000 |
| GB2018 | 60 | 1 | 1 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| NEOFF2014 | 48 | 5 | 5 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| **confirmation pooled (cap-attributable)** | | | | **0.794** | **0.853** | **0.941** | **1.000** | **1.000** | **1.000** |
| confirmation pooled (label recall) | | | | 0.730 | 0.784 | 0.865 | 0.919 | 0.919 | 0.919 |
| median delivery delay [h] (median of units) | | | | 1.0 | 0.5 | 4.0 | 0.5 | 0.5 | 0.5 |

## 2N = 48 items per session

| unit | candidates | presence h | detectable h | F | R1 | D | S0 | S | S(Tr=24h) |
|---|---|---|---|---|---|---|---|---|---|
| DCLDE week (dev) | 7713 | 140 | 133 | 0.782 | 1.000 | 0.842 | 1.000 | 1.000 | 1.000 |
| GA2016 | 361 | 3 | 3 | 0.667 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| MARI2016 | 326 | 13 | 11 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| NC2018 | 112 | 4 | 4 | 0.750 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| SBNMS2008 | 109 | 11 | 10 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| GB2018 | 60 | 1 | 1 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| NEOFF2014 | 48 | 5 | 5 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| **confirmation pooled (cap-attributable)** | | | | **0.941** | **1.000** | **1.000** | **1.000** | **1.000** | **1.000** |
| confirmation pooled (label recall) | | | | 0.865 | 0.919 | 0.919 | 0.919 | 0.919 | 0.919 |
| median delivery delay [h] (median of units) | | | | 0.8 | 0.5 | 1.0 | 0.5 | 0.5 | 0.5 |

