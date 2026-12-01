# X87: folding variant (02 3.6.5), verification, area and cycles (2026-12-01)

## Verification

- default build, accelerator unit regression: 110 PASS, 0 FAIL (`results/X87_unit_default.log`)
- folding build (RM_SLOTS = 3), full-SoC RTL on BirdVox: stagger X84 12 / 12, X84b 12 / 12, X74 four modes 24 / 24 bit-exact, same event counts as the parallel build (`results/X87_fold_*.log`)

## Area and timing (isp_accel out of context, XC7A100T, 50 MHz)

| slots m | parallel LUT / FF | folded LUT / FF | LUT saved | folded WNS (ns) |
|---|---|---|---|---|
| 2 | 4447 / 3511 | 3782 / 3582 | +665 | 3.36, 3.33, 2.82 |
| 3 | 4876 / 3649 | 3838 / 3650 | +1038 | 1.97, 2.22, 1.90 |
| 4 | 5515 / 3787 | 3949 / 3718 | +1566 | 2.96, 2.84, 1.74 |
| 1 (reference) | 3708 / 3382 | - | - | - |

## Cycles (bench_page, staggered lookback L = 2, three slots, full-SoC Verilator)

- parallel: 6844 cycles per page read (137 us at 50 MHz); folded: 8894 (178 us); +2050 = the detect pass from 1,024 to 3,072 clocks
- flash read of a 4 KB page: quad SPI 104 MHz 129-199 us, 32 MHz 306-376 us

F1 (folded m = 3 smaller than parallel m = 3): met;
F2 (50 MHz): met;
F3: detect pass about m times longer - met (+2,050 cycles); page time below the fastest flash read (129 us) - not met (178 us): folding keeps R5 only for slower reads (tR 60 us, 199 us; 32 MHz QSPI).
