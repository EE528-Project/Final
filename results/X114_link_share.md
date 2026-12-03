# X114: S2 link share of the event list on C1 curves (2026-12-03, confirmatory)

Link shares (20 % of the daily budget, 8 B per list entry): Iridium SBD 9 entries/day/stream, Iridium dial-up 500000. (a) candidates/day at held-out recall 0.95 (structure from the other groups); (b) best recall with <= 9 candidates/day (in-sample upper bound, group mean).

| data | detector | groups | (a) candidates/day per group | (a) list KB/day max | (a) fits dial-up | (b) recall at SBD share |
|---|---|---|---|---|---|---|
| Iliamna VT | D2p | 3 | 291, 66, 1185 | 9.5 | yes | not reached (fewest candidates/day on the k grid: 110, 45, 1179) |
| Iliamna VT | R2w | 3 | 251, 66, 1262 | 10.1 | yes | not reached (fewest candidates/day on the k grid: 107, 43, 1127) |
| Iliamna VT | GLs | 3 | 155, 82, 1185 | 9.5 | yes | not reached (fewest candidates/day on the k grid: 110, 45, 1179) |
| HARP earthquakes | D2p | 4 | 1559, 1588, 7129, 16905 | 135.2 | yes | not reached (fewest candidates/day on the k grid: 1533, 1243, 7118, 7168) |
| HARP earthquakes | R2w | 4 | 1507, 1533, 7126, 16971 | 135.8 | yes | not reached (fewest candidates/day on the k grid: 1492, 1197, 7108, 7159) |
| HARP earthquakes | GLs | 4 | 1559, 1587, 7128, 16902 | 135.2 | yes | not reached (fewest candidates/day on the k grid: 1534, 1243, 7118, 7166) |
| HARP blue whale | D2p | 6 | 108587, 45571, 86945, 28607, 26328, 26523 | 868.7 | yes | not reached (fewest candidates/day on the k grid: 297, 354, 208, 434, 10953, 10888) |

## Decisions (fixed before computing)

- P1 (every reached recall-0.95 point fits the dial-up share): **supported**
- P2 (recall at the SBD share >= 0.5 on Iliamna, < 0.5 on HARP): Iliamna nan, HARP max nan -> **not judged (the SBD share lies outside the measured k range, k <= 6; no extrapolation)**
