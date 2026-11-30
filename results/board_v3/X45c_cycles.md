# X45c: board cycles of contiguous running-mean queries with lookback (2026-11-30)

STAT vectors, Tb 128, Ts 2,048, k = 8, start page 8; median t_dev over 3 repetitions (50 MHz cycles), per requested page in brackets. Three-slot path: history flag, one run (q + L page reads, three passes per page). Keep-bit path: one run per requested page (q (L + 1) page reads).

| L | path | q = 1 | q = 8 | q = 32 | bit-exact runs |
|---|---|---|---|---|---|
| 0 | page-local | 8,940 (8,940) | 50,814 (6,352) | 194,382 (6,074) | 9 / 9 |
| 1 | three-slot | 12,725 (12,725) | 57,282 (7,160) | 202,034 (6,314) | 9 / 9 |
| 1 | keep bit | 9,868 (9,868) | 60,807 (7,601) | 235,455 (7,358) | 9 / 9 |
| 2 | three-slot | 16,422 (16,422) | 63,285 (7,911) | 208,069 (6,502) | 9 / 9 |
| 2 | keep bit | 13,565 (13,565) | 107,883 (13,485) | 431,259 (13,477) | 9 / 9 |
