# X90: activity-based power of the routed netlists (2026-12-01)

Gate-level simulation of `6_final.v` (sky130 cell models generated from the liberty, zero delay; OpenRAM model copy), unit test 87 (NONSTAT, staggered lookback L = 2, three slots, 8 pages), RTL reference in lockstep; VCD into OpenROAD `read_vcd` + `report_power` (SPEF, typical corner, 1.8 V).

| | default (parallel) | folded |
|---|---|---|
| validity: test 87 | PASS | PASS |
| validity: clocks compared, output mismatches | 25,876, 0 | 42,274, 0 |
| pins annotated from the VCD (unannotated) | 232,968 (2) | 213,255 (2) |
| workload time (us) | 517.6 | 845.6 |
| power, sequential (mW) | 22.4 | 21.3 |
| power, combinational (mW) | 15.7 | 10.0 |
| power, clock (mW) | 20.0 | 18.7 |
| power, macro (mW) | 18.0 | 18.0 |
| power, total (mW) | 76.0 | 68.0 |
| activity-independent share (sequential + clock + macro) | 79 % | 85 % |
| X89 power at default activity (mW) | 61.6 | 59.3 |
| workload energy (uJ) | 39.3 | 57.5 |

## Judgement (fixed in SPEC/experiments.md X90)

- validity gate: **passed** in both builds (power reported only because it passed)
- P1 (activity-based < 50 % of the default-activity figure, < 30.8 mW): **not met** (76.0 mW, 123 % of 61.6). Cause: no clock gating, so the clock tree, the flip-flops' clock pins and the SRAM macro's clock (79 % together) burn power every clock; the datapath logic toggles more than the default activity assumes (15.7 against 3.8 mW at default activity in X89).
- P2 (folded power <= parallel): **met** (68.0 vs 76.0 mW)
- P3 (folded workload energy >= 0.95 x parallel): **met** (57.5 vs 39.3 uJ, x1.46): folding saves area, not energy.

## Derived (not predicted)

- Per processed page at the workload table's 172 us: 76.0 mW x 172 us = **13.1 uJ**, against the 45 nm per-operation estimate of 0.25 uJ used in the manuscript's energy model and a flash page read of 9.7-31 uJ. Over a night (421,875 pages) that is 5.5 J.
- The OpenRAM macro's liberty power is compiler output, not silicon characterisation; it is 18.0 mW in both builds.
- Zero-delay simulation: no glitch power. Test 87 is a short synthetic workload; the accelerator is idle but clocked during the bench's bus phases, which an ASIC would clock-gate.
