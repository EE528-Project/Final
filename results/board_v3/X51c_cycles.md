# X51c: board cycles of the backward-pass start (2026-11-30)

STAT vectors, Tb 128, Ts 2,048, k = 8, history flag; t_dev from the command to END (50 MHz cycles). One-page: median over pages 4-63 without events. 32-page: contiguous query from page 8, median of 3 repetitions, per requested page in brackets (L = 2 takes the three-slot path).

| family | one-page query: median cycles | bit-exact one-page | 32-page query: cycles (per page) | bit-exact 32-page |
|---|---|---|---|---|
| page-local (L = 0) | 8,951 | 60 / 60 | 194,517 (6,079) | 3 / 3 |
| backward-pass start | 10,018 | 60 / 60 | 228,661 (7,146) | 3 / 3 |
| lookback L = 2 | 16,430 | 60 / 60 | 208,179 (6,506) | 3 / 3 |
