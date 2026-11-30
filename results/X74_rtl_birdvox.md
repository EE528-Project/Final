# X74: full-SoC RTL verification on BirdVox pages (2026-12-01)

Six BirdVox segments (one per unit, the X55 segment with the most annotations), first 63 pages, knobs cycling as in X28; tb_soc_console running hw/sw/build/rm_check_flash.hex.

| mode | trials | PASS | whole request bit-exact | pages | one-page = whole request | events |
|---|---|---|---|---|---|---|
| L = 0 | 6 | 6 | 6 | 378 | 378 | 1522 |
| L = 1 | 6 | 6 | 6 | 378 | 378 | 1658 |
| L = 2 | 6 | 6 | 6 | 378 | 378 | 1670 |
| backward start | 6 | 6 | 6 | 378 | 378 | 1589 |

**Decision (fixed before running): bit-exact on BirdVox in every trial and mode**
