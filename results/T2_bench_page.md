# T2: per-page core cycles in full SoC simulation (Verilator, 50 MHz model, 2026-11-29)

Program: `hw/sw/bench_page.c` (4 synthetic pages = soc_selftest T8 data, ROBUST k = 4, same 16-tap front-end). Run: `hw/sim/verilator/obj_tb_soc_console/sim +HEX=hw/sw/build/bench_page.hex` -> RESULT: PASS (HW events = firmware events, bit-exact). Energy column = core cycles x 156 pJ/cycle (X2 energy model; accelerator dynamic energy not included).

| path | cycles / page | of which core polls | core active | core energy / page (uJ) |
|---|---|---|---|---|
| PACT on the accelerator (3 passes, DMA from flash emulator) | 8,686 | 5,620 | 3,066 | 0.48 (active) / 1.36 (awake) |
| PACT in firmware (copy + FIR + 3 passes) | 363,776 | 0 | 363,776 | 56.7 |
| Running mean in firmware (copy + FIR + EMA) | 465,782 | 0 | 465,782 | 72.7 |

Board cross-check (E10, 64 pages, ROBUST): firmware compute 361,203 cycles/page (sim 363,776 incl. page copy); HW awake (t_dev - UART)/64 = 8,612 cycles/page (sim 8,686). The simulation reproduces the board within 1 %.

Reading:
- The 16-tap front-end dominates firmware cost: a stateful running mean with the same filter costs 465,782 cycles/page, no less than PACT firmware (363,776). Page-local statistics are not what makes firmware expensive; the FIR is (RV32IM core, multi-cycle multiply).
- The accelerator removes both: core active 3,066 cycles/page (119x less than PACT firmware); the core polls for 5,620 more (it could sleep).
- Events: PACT 8, running mean 188 (running mean not tuned here; cycle cost only).

