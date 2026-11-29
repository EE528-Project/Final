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

## With the RUNNING mode (X28, 2026-11-30, bitstream from commit 88b899d + 918c310 reports)

Accelerator 3,533 LUT / 3,375 FF / 38 DSP / 1 RAMB36 (+830 / +421 / +2 for the RUNNING mode), 50 MHz with WNS 1.477 ns,
vectorless 45 mW (`hw/vivado/reports_rm/`). Firmware `fw/isp_fw` from the same commit.

| test | result |
|---|---|
| E3 bit-exact (`--reps 1`, `E3_bitexact_rm.csv`): STAT, NONSTAT x FIXED / ADAPTIVE / ROBUST x SW / HW + RUNNING (HW) | 264 / 264 runs bit-exact |
| X28 board (`X28_board_running.md`): one trial per group, RUNNING with knobs cycling over Tb, Ts, k | whole requests 74 / 74 bit-exact (23,667 events); one-page + history = whole request on 4,678 / 4,678 pages |
| E10 (`E10_breakdown_rm.csv`), STAT, 64 pages, 3 reps, HW ROBUST | compute 2,997 cycles / page, awake 8,569 (simulation 2,998 / 8,621) |

## X28b: RUNNING threshold with 8 fraction bits (bitstream from commit 69a2d67)

Accelerator 3,535 LUT / 3,375 FF / 38 DSP / 1 RAMB36, 50 MHz WNS 1.600 ns, vectorless 45 mW. The rows above for the
RUNNING mode were measured with the first definition (scale floored to whole counts); this bitstream replaces them:
E3 264 / 264 bit-exact (`E3_bitexact_rm.csv`, overwritten), X28 board 74 / 74 trials bit-exact (23,624 events), one-page =
whole on 4,678 / 4,678 pages (`X28_board_running.md`, overwritten), E10 2,997 / 8,569 cycles per page.
RTL (`results/X28_rtl_running.md`): 74 / 74 trials (23,251 events), 4,606 / 4,606 pages.

## X31b: PACT on the final bitstream (2026-11-30)

`X25_board_pages.md` / `.csv` were re-run on the final bitstream (RUNNING mode with eight fraction bits): 74 / 74 trials
bit-exact with the reference model, one-page + history = whole request on 4,678 / 4,678 pages (same as the first run).
