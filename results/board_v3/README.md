# Board results: page-local datapath on the Arty A7-100T (2026-11-30, branch tmp)

Bitstream: Vivado 2024.2, `hw/vivado/build.tcl` from commit 2e4227d hardware (page buffer, page-scoped events,
history registers), 115200 baud; programmed with openFPGALoader (SRAM). Firmware: `fw/isp_fw` (and `hw/sw/page_agree`)
built from the same commit. Reports: `hw/vivado/reports/` (accelerator 2,703 LUT / 2,954 FF / 36 DSP / 1 RAMB36,
50 MHz met with WNS 0.864 ns, vectorless power: accelerator 35 mW, chip 0.372 W).

| test | result |
|---|---|
| `hw/sw/page_agree.hex` (8 synthetic pages, BIOS console) | RESULT: PASS: HW one-page + history = whole request 8 / 8, SW 8 / 8, without history 4 / 7 differ (same as RTL simulation, 34 events) |
| E11 (`python -m isp.run exp E11`): STAT, NONSTAT, 64 pages each | HW 64 / 64 and SW 64 / 64 on both sets; without history 3 / 63 differ on both |
| E3 bit-exact (`--reps 3`): STAT, NONSTAT x FIXED / ADAPTIVE / ROBUST x SW / HW (+ drop vectors) | 768 / 768 runs bit-exact with the reference model |
| E10 cycle breakdown, STAT, 64 pages, 3 reps | HW ROBUST compute 2,975 cycles / page (derived: t_dev - tR - stream - UART), awake 8,547 / page; simulation 2,998 / 8,601 (within 1 %); prototype board 3,040 / 8,612 |
