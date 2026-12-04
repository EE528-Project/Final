# X136b: C2 rerun on the board with transmit time and event positions (2026-12-04 10:58, registered)

Same lookups and settings as X136. J = one-to-one pairs (0.1 s) / union. Compute cycles = t_dev - t_tx (END, I1 6). R = restart reads / schedule reads (file unit: from the recording start; midnight: from 00:00, continuous recording assumed).

| k | Ts | L | st | lookups | bit-exact (req 1 / 2) | shared agree | events board / stream | J one-to-one | median reads | median compute cycles | median t_tx share | R midnight min / median | R file median |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3.0 | 512 | 1 | 1 | 60 | 60/60 | 60/60 | 2006/2013 | 0.9906 | 34 | 203,886 | 0.89 | 12,984 / 16,088 | 1,860 |
| 3.0 | 2048 | 3 | 2 | 60 | 60/60 | 60/60 | 3783/3815 | 0.9766 | 36 | 271,982 | 0.91 | 11,977 / 15,016 | 1,732 |
| 3.0 | 8192 | 12 | 6 | 60 | 60/60 | 60/60 | 7127/7160 | 0.9810 | 47 | 353,558 | 0.92 | 8,829 / 11,480 | 1,349 |
| 4.5 | 512 | 1 | 1 | 60 | 60/60 | 60/60 | 46/46 | 1.0000 | 34 | 202,287 | 0.00 | 12,984 / 16,088 | 1,860 |
| 4.5 | 2048 | 3 | 2 | 60 | 60/60 | 60/60 | 232/228 | 0.9828 | 36 | 269,134 | 0.00 | 11,977 / 15,016 | 1,732 |
| 4.5 | 8192 | 12 | 6 | 60 | 60/60 | 60/60 | 1190/1183 | 0.9858 | 47 | 350,574 | 0.22 | 8,829 / 11,480 | 1,349 |

Compute model: 13,565 + 7,710 x reads + -2,040 x start pages cycles; largest relative deviation 12.4 % (median 3.0 %). Per read at 50 MHz: 154 us.
Energy per lookup (median): schedule 0.35-1.12 mJ; midnight restart 4.9-15.7 J (6.6-21.2 % of 74 J); file-unit restart 0.54-1.72 J.

## Decisions (fixed before the rerun)

- P1' (board = reference on every request): **supported**
- P2' (shared pages agree): **supported**
- P3' (one-to-one J >= 0.99 at k = 3.0 per Ts): k 3.0 Ts 512: 0.9906, k 3.0 Ts 2048: 0.9766, k 3.0 Ts 8192: 0.9810, k 4.5 Ts 512: 1.0000, k 4.5 Ts 2048: 0.9828, k 4.5 Ts 8192: 0.9858 -> **not supported**
- P4' (compute cycles within 10 % of a + b reads + c start pages on every lookup; reads <= q + L + st + 1): **not supported**
- P5' (R midnight >= 100 on every lookup; R file median >= 10): min 8829, median 1622 -> **supported**
