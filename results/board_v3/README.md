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

## X38: lookback L with RM_CTL.KEEP (2026-11-30, bitstream from commit 20427bd)

Accelerator 3,509 LUT / 3,372 FF / 38 DSP / 1 RAMB36 (keep bit: no measurable logic; 3,535 / 3,375 before), 50 MHz
with WNS 1.762 ns, vectorless 45 mW (`hw/vivado/reports_lookback/`). Firmware `fw/isp_fw` from the same commit.

| test | result |
|---|---|
| E3 bit-exact (`E3_bitexact_lookback.csv`): all modes and settings, incl. RUNNING lookback L = 1, 2, 15 (10 runs) | 274 / 274 runs bit-exact |
| X38b (`X38_board_lookback_L2.md`): one trial per group, RUNNING L = 2 with the history flag, knobs cycling | whole requests 74 / 74 bit-exact (24,208 events); one-page lookback request = whole request on 4,678 / 4,678 pages |
| X38b (`X38_board_lookback_L1.md`): the same, L = 1 | whole requests 74 / 74 bit-exact (24,110 events); 4,678 / 4,678 pages |
| X38c (`X38c_cycles.md`): one-page query cycles, STAT, k = 8 | L = 0 / 1 / 2 / 4: 8,943 / 12,723 / 16,419 / 23,811 (about 3,740 per lookback page); 240 / 240 bit-exact |
| R4 power program (`hw/sw/power_loop.hex`, check run, no meter) | phases print as designed; accelerator PACT 175,424 pages in 30 s (8,553 cycles per page) |

## X45: staggered lookback with three state slots (2026-11-30, bitstream from commit c6b59a2)

Accelerator 4,862 LUT / 3,649 FF / 38 DSP / 1 RAMB36 (two extra slots: +1,353 LUT, +277 FF, no DSP), 50 MHz with
WNS 0.763 ns, vectorless 57 mW (`hw/vivado/reports_slots/`). Firmware: multi-page RUNNING requests with the history flag
and L <= 2 take the three-slot path (02-algorithm 3.6.2); one-page requests and requests without the history flag take
the keep-bit path (3.6.1).

| test | result |
|---|---|
| E3 bit-exact (`E3_bitexact_slots.csv`): all modes and settings (lookback via the keep-bit path) | 274 / 274 runs bit-exact |
| X45b (`X45_board_staggered_L2.md`): one trial per group, L = 2, whole requests on the three-slot path, one-page requests on the keep-bit path | whole requests 74 / 74 bit-exact (24,208 events, as the keep-bit path); one-page = whole on 4,678 / 4,678 pages |
| X45b (`X45_board_staggered_L1.md`): the same, L = 1 | whole requests 74 / 74 bit-exact (24,110 events); 4,678 / 4,678 pages |
| X45c (`X45c_cycles.md`): contiguous queries from page 8, k = 8 | per page at q = 32: L = 0 6,074, three slots L = 1 / 2: 6,314 / 6,502, keep bit L = 1 / 2: 7,358 / 13,477 cycles (q = 1 always takes the keep-bit path); 45 / 45 runs bit-exact |

## X51: backward-pass start (Q31, 2026-11-30, bitstream rebuilt without incremental synthesis)

Accelerator 4,670 LUT / 3,649 FF / 38 DSP / 1 RAMB36, 50 MHz with WNS 1.205 ns, vectorless 57 mW (`hw/vivado/reports_rev/`).
The first build (16:43) reused the pre-Q31 netlist through Vivado's automatic incremental synthesis (no `rev_reg`,
no `rm_ctl_reg[17]` in the routed design) and failed the six backward-pass E3 vectors; the rebuild was checked in the
routed design before programming.

| test | result |
|---|---|
| E3 bit-exact (`E3_bitexact_rev.csv`): all modes and settings, incl. six backward-pass runs | 280 / 280 runs bit-exact |
| X51b (`X51_board_backward.md`): one trial per group, backward-pass start, knobs cycling | whole requests 74 / 74 bit-exact (23,800 events); one-page = whole on 4,678 / 4,678 pages |
| X51c (`X51c_cycles.md`): STAT, k = 8, history flag | one-page query: page-local 8,951, backward-pass start 10,018, L = 2 16,430 cycles; 32-page query per page: 6,079 / 7,146 / 6,506 (L = 2 on the three slots); 186 / 186 runs bit-exact |

