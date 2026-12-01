# X84b: full-SoC RTL verification of the programmable stagger (02-algorithm 3.6.4) on BirdVox pages (2026-12-01)

Six BirdVox segments (X74), first 63 pages, three state slots; tb_soc_console running hw/sw/build/rm_check_flash.hex with metadata word 11 = s.

| (L, s) | runs | PASS | whole request bit-exact vs reference | pages | one-page lookback L_j = whole request | events |
|---|---|---|---|---|---|---|
| (2, 2) | 6 | 6 | 6 | 378 | 378 | 2289 |
| (4, 2) | 6 | 6 | 6 | 378 | 378 | 2243 |

**Decision (fixed before running): 3.6.4 bit-exact in all runs**
