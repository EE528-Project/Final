# X115: SBD-share operating point (<= 9 candidates/day/stream) on Iliamna (2026-12-03, confirmatory, small)

SM13c pipeline with k up to 30. Held-out: (structure, k) with <= 9 candidates/day on the other two stations and the highest mean recall there, applied to the held-out station.

| detector | held-out recall per station | candidates/day per station | mean recall |
|---|---|---|---|
| D2p | ILNE nan, ILS nan, ILW 0.44 | nan, nan, 91.1 | 0.444 |
| R2w | ILNE nan, ILS nan, ILW 0.00 | nan, nan, 45.5 | 0.000 |
| GLs | ILNE nan, ILS nan, ILW 0.44 | nan, nan, 93.5 | 0.444 |
| G2 | ILNE nan, ILS nan, ILW 0.44 | nan, nan, 99.3 | 0.444 |
| FW2 | ILNE nan, ILS nan, ILW 0.22 | nan, nan, 67.1 | 0.222 |

## Decisions (fixed before computing)

- B1 (D2p held-out SBD recall >= 0.3): 0.444 -> **supported**
- B2 (R2w - D2p >= -0.05 and GLs - D2p >= -0.05): -0.444, +0.000 -> **not supported**

## Reading (added after the result; the rule fixed no feasibility condition)

- Only ILW could be held out: on ILW no (structure, k <= 30) gives <= 9 candidates/day (fewest 36/day), so for ILNE and ILS
  the selection set is empty, and ILW's own held-out point sits at 45-99 candidates/day, outside the SBD share.
  The verdicts above are what the rule computes, but they rest on one station that is not at the SBD share; we treat X115
  as not informative about the SBD operating point.
- In-sample (best point with <= 9 candidates/day on the station itself): ILNE D2p 0.21, R2w 0.24, GLs 0.21; ILS 0.33 for
  all (1 of 3 events). Page-local was not below stream at this budget.
