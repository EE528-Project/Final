# X94: board run of the v4 bitstream on the flash emulator (2026-12-02)

- bitstream: Vivado 2024.2 `hw/vivado/build.tcl` (built from a copy of `hw/` in a path without parentheses: Vivado
  rejects the repository path), RTL with programmable stagger no-load and recursive STA/LTA; firmware `fw/isp_fw` with
  the sa field. Programmed into the FPGA's configuration SRAM with openFPGALoader (the board flash was not written)
- implementation: 50 MHz met, WNS 1.254 ns, hold 0.028 ns; accelerator in context 5,528 LUT / 3,832 FF / 38 DSP /
  1 RAMB36 (`hw/vivado/reports_v4/`)
- E3 bit-exact (STAT, NONSTAT, every mode and extra setting incl. RUNNING, lookback, backward start and the two
  STA/LTA settings): **284 / 284 runs bit-exact** (`results/board_v3/E3_bitexact_v4.csv`, 129 s)

Decisions (fixed): (1) 50 MHz - **met**; (2) all E3 runs bit-exact - **met**. Resource prediction (accelerator LUT =
X45's 4,862 + the X92 OOC increment +- 10 % = 5,719 +- 572): 5,528 - **met**.
