# X136: read-bound reference deployment C2 on the FPGA (AudioMoth lookups, programmable stagger) (2026-12-04 10:02, registered)

Arty A7-100T, v4 bitstream (SRAM), flash emulator; firmware dispatch of 02-algorithm 3.6.4 (tau bits [23:20] = st). Powdermill AudioMoth (44.1 kHz files), 60 analyst-box lookups, Tb = 128, k = (3.0, 4.5), m = 3 slots. Reference: fixed-point model with page warm-up W(k) = k - c(k); streaming: one fixed-point run over the 30-min unit. Energy: flash 9.7-31 uJ per page, budget 74 J/day; link 2.4 kbit/s, SBD 72 B/day, dial-up 4 MB/day.

| k | Ts | L | st | lookups | bit-exact (req 1 / req 2) | shared pages agree | board / stream events | J vs streaming | reads max - (q+L+st+1) | median reads | median t_dev (cycles) | sched. energy median (uJ, 31 uJ/page) | file-restart median (% budget, 9.7 uJ) | midnight median (% budget, 9.7 uJ) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3.0 | 512 | 1 | 1 | 60 | 60/60 | 60/60 | 2006/2013 | 0.9965 | -1 | 34 | 1,753,024 | 1054 | 0.73 | 6.6 |
| 3.0 | 2048 | 3 | 2 | 60 | 60/60 | 60/60 | 3783/3815 | 0.9906 | -1 | 36 | 2,701,026 | 1116 | 0.73 | 6.6 |
| 3.0 | 8192 | 12 | 6 | 60 | 60/60 | 60/60 | 7127/7160 | 0.9954 | -1 | 47 | 4,028,266 | 1457 | 0.73 | 6.6 |
| 4.5 | 512 | 1 | 1 | 60 | 60/60 | 60/60 | 46/46 | 1.0000 | -1 | 34 | 202,287 | 1054 | 0.73 | 6.6 |
| 4.5 | 2048 | 3 | 2 | 60 | 60/60 | 60/60 | 232/228 | 1.0175 | -1 | 36 | 276,706 | 1116 | 0.73 | 6.6 |
| 4.5 | 8192 | 12 | 6 | 60 | 60/60 | 60/60 | 1190/1183 | 1.0059 | -1 | 47 | 446,350 | 1457 | 0.73 | 6.6 |

t_dev model (least squares, fixed with the rule): 112,957 + 6,573 x reads + 3,496 x start pages + 37,903 x events cycles; largest relative deviation 181.7 %.
Link: answer median 3,460 B (11.5 s at 2.4 kbit/s, 0.086 % of dial-up, 48x the SBD day); raw window median 131,072 B (437 s, 3.28 % of dial-up).

## Decisions (fixed before running)

- P1 (board = reference on every request): **supported**
- P2 (shared pages of the two requests agree): **supported**
- P3 (J vs streaming >= 0.99 per Ts): k 3.0 Ts 512: 0.9965, k 3.0 Ts 2048: 0.9906, k 3.0 Ts 8192: 0.9954, k 4.5 Ts 512: 1.0000, k 4.5 Ts 2048: 1.0175, k 4.5 Ts 8192: 1.0059 (judged on k = 3.0) -> **supported**
- P4 (reads <= q + L + st (+1 history) on every lookup; t_dev within 10 % of the linear model): reads yes, t_dev no -> **not supported**
- P5 (median energy: schedule <= 0.01 % of 74 J at 31 uJ; file-unit restart >= 1 % at 9.7 uJ): **not supported**
- P6 (answer <= 1 % of dial-up and <= 60 s at 2.4 kbit/s; raw window above one of them): **supported**
