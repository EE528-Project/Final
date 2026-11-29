# T2: per-page core cycles in full SoC simulation (Verilator, 50 MHz model, 2026-11-29)

Program: `hw/sw/bench_page.c` (4 synthetic pages = soc_selftest T8 data, ROBUST k = 4, same 16-tap front-end). Run: `hw/sim/verilator/obj_tb_soc_console/sim +HEX=hw/sw/build/bench_page.hex` -> RESULT: PASS (HW events = firmware events, bit-exact). Energy column = core cycles x 156 pJ/cycle (X2 energy model; accelerator dynamic energy not included).

| path | cycles / page | of which core polls | core active | core energy / page (uJ) |
|---|---|---|---|---|
| PACT on the accelerator (prototype: 3 passes, DMA from flash emulator each pass; commit 8968495) | 8,686 | 5,620 | 3,066 | 0.48 (active) / 1.36 (awake) |
| PACT on the buffered accelerator (1 DMA pass + 2 replays from the 4 KB buffer, page-scoped events; commit 1cd84ea) | 8,601 | 5,603 | 2,998 | 0.47 (active) / 1.34 (awake) |
| PACT in firmware (copy + FIR + 3 passes) | 363,776 | 0 | 363,776 | 56.7 |
| Running mean in firmware (copy + FIR + EMA) | 465,782 | 0 | 465,782 | 72.7 |

Buffered row re-run on 2026-11-29 from a clean build of commit 1cd84ea (RTL `isp_accel.v` with `PAGE_BUFFER` = 1, firmware
`isp_hw.c` with REPLAY, `make -C hw/sw CROSS=riscv64-unknown-elf-`, `hw/sim/verilator/build.sh`): raw output
`hw_cycles_per_page = 0x2199`, `hw_core_poll_cycles_per_page = 0x15e3`, `hw_core_active_cycles_per_page = 0xbb6`, RESULT: PASS.

Board cross-check (E10, 64 pages, ROBUST, prototype only; the buffered design has not run on the board): firmware compute 361,203 cycles/page (sim 363,776 incl. page copy); HW awake (t_dev - UART)/64 = 8,612 cycles/page (sim 8,686). The simulation reproduces the board within 1 %.

Reading:
- The 16-tap front-end dominates firmware cost: a stateful running mean with the same filter costs 465,782 cycles/page, no less than PACT firmware (363,776). Page-local statistics are not what makes firmware expensive; the FIR is (RV32IM core, multi-cycle multiply).
- The accelerator removes both: core active 3,066 cycles/page (119x less than PACT firmware); the core polls for 5,620 more (it could sleep).
- Events: PACT 8, running mean 188 (running mean not tuned here; cycle cost only). Event handling inflates the running-mean
  firmware count; the Cortex-M4 estimate (T3) puts running-mean firmware at 156-199 k cycles, below compiled PACT (209-268 k).

