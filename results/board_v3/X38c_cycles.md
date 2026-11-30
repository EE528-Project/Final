# X38c: board cycles of a one-page running-mean query versus lookback L (2026-11-30)

STAT vectors, Tb 128, Ts 2,048, k = 8, history flag; t_dev from the command to END (50 MHz), median over pages 4-63 without events. Extra = cycles added per lookback page.

| L | pages without events | median cycles | extra per lookback page | events bit-exact (all pages) |
|---|---|---|---|---|
| 0 | 60 | 8,943 | - | 60 / 60 |
| 1 | 60 | 12,723 | 3,780 | 60 / 60 |
| 2 | 60 | 16,419 | 3,738 | 60 / 60 |
| 4 | 60 | 23,811 | 3,717 | 60 / 60 |
