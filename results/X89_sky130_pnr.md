# X89: sky130 place and route, default (three parallel slots) and folded builds (2026-12-01)

OpenROAD-flow-scripts (docker `openroad/orfs:latest`), sky130hd, 20 ns clock, core utilization 40 %; pbuf on one OpenRAM macro (`ISP_ASIC_SRAM`, unit regression 110 / 0 with the macro model). Numbers from `6_final.odb` with `hw/asic/orfs/final_report.tcl` (typical corner, SPEF parasitics, propagated clock).

| | default (parallel) | folded | change |
|---|---|---|---|
| logic cells (um^2; seq + comb + buffers + antenna) | 771,889 | 735,419 | -4.7 % |
| SRAM macro (um^2) | 722,109 | 722,109 | +0.0 % |
| placed design incl. tap cells (um^2) | 1,542,427 | 1,504,396 | -2.5 % |
| die (um^2) | 3,645,350 | 3,560,297 | -2.3 % |
| flip-flops (incl. small arrays as flops) | 8,966 | 8,967 | +0.0 % |
| setup WNS at 20 ns (ns) | 6.17 | 3.67 | -2.50 |
| hold WNS (ns) | 0.23 | 0.23 | +0.00 |
| detailed-route DRC violations | 0 | 0 | +0.00 |
| PDN shorts at the macro's met3 ground pins (PSM-0043) | 521 | 521 | +0.00 |
| power, sequential (mW, vectorless default activity) | 19.9 | 19.9 | +0.0 % |
| power, combinational (mW, vectorless default activity) | 3.8 | 2.8 | -27.2 % |
| power, clock (mW, vectorless default activity) | 20.0 | 18.7 | -6.5 % |
| power, macro (mW, vectorless default activity) | 18.0 | 18.0 | +0.0 % |
| power, total (mW, vectorless default activity) | 61.6 | 59.3 | -3.7 % |
| leakage (uW) | 40.2 | 40.2 | +0.0 % |

## Judgement (predictions fixed in SPEC/experiments.md X89)

- Q1 (WNS >= 0 at 20 ns, routing DRC 0, both builds): **partly met**: timing and signal routing met; the layout is **not clean**: the macro straps added for the OpenRAM macro land vias next to its met3 ground pins (521 / 521 shorts reported by the IR-drop connectivity check, which stops the ORFS report step). IR drop is not analysed.
- Q2 (logic within +-30 % of X73's 524,736 um^2): **not met** (771,889 um^2, +47 %). Cause: X73 kept the small arrays (event FIFO, coefficient and location tables) out as memories; here they are flip-flops (8,966 flip-flops against 3,777 in X73), and the flow adds timing-repair and clock buffers.
- Q3 (folded logic smaller): **met** (-4.7 %, -36,470 um^2); on the FPGA the same change saved 21 % of LUTs (X87).

## Reading

- The 4 KB page buffer macro is 47 % of the placed area: the slot family and folding change the accelerator's silicon area by a few per cent, so the area cost of the state slots is small next to the page buffer that any replay design needs.
- Power here assumes the default activity on every net and is an upper-style estimate, not a measurement; an activity-based figure needs simulation activity (X90).
- Post-layout estimate in an open 130 nm PDK with a compiler-generated SRAM macro, not silicon.
