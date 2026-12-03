# X103: clock gating on the sky130 post-layout datapath (current RTL) (2026-12-03, confirmatory)

Rule: SPEC/experiments.md X103 (fixed 12/2 16:30; change 12/3 08:40 before par4cg results: par4cg at PLACE_DENSITY 0.35).
Both builds: ORFS sky130hd, 20 ns, utilization 40 %, 3 parallel slots, pbuf on one OpenRAM macro. Power from the routed
netlist with test 87 activity (gate-level sim, compared with the RTL copy every clock: par4 25,876 clocks 0 mismatches,
par4cg 25,876 clocks 0 mismatches; both PASS). Reports: `hw/asic/reports/par4`, `hw/asic/reports/par4cg`.

| | par4 (no gating) | par4cg (ICG inference >= 8 flops + gated macro port clocks) | ratio |
|---|---|---|---|
| placement density | 0.60 | 0.35 | |
| setup WNS / hold WNS | +5.11 / +0.24 ns | +5.05 / +0.25 ns | |
| routing DRC | 0 | 0 | |
| std-cell area (design area minus macro) | 853,186 um2 | 878,303 um2 | 1.029 |
| clock gate cells | 0 | 3,690 (161 inferred, cloned by CTS) | |
| total wire length | 3.04 m | 3.65 m | 1.20 |
| power, whole test 87 | 78.3 mW | 66.0 mW | 0.843 |
| power, busy window (1.61-516.95 us) | 78.4 mW | 66.1 mW | 0.843 |
| - sequential | 22.8 | 11.6 | 0.51 |
| - combinational | 17.0 | 18.0 | 1.06 |
| - clock network | 20.6 | 27.9 | 1.35 |
| - macro | 18.0 | 8.59 | 0.48 |
| energy per page = busy power x 122-143 us + waiting core 0.94 uJ | 10.5-12.2 uJ | 9.0-10.4 uJ | |

## Decisions (fixed before the runs)

- G1 (both builds WNS >= 0 at 20 ns, routing DRC 0): **supported** (the PDN short at the macro from X89 remains in both; not signoff)
- G2 (par4cg std-cell area <= 1.05 x par4): 1.029 -> **supported**
- G3 (par4cg whole-test power <= 0.6 x par4): 0.843 -> **not supported**
- G4 (par4cg macro power <= 0.5 x par4): 0.476 -> **supported**
- G5 (par4cg per-page energy upper bound < 9.5 uJ, the optimized Cortex-M4 bound's lower end): 10.4 uJ -> **not supported** (range 9.0-10.4 overlaps the M4 bound)

## Notes

- Gating halved the flop and macro power as intended, but the clock network grew by 7.3 mW: CTS cloned the 161 inferred
  gates into 3,690 (one per sink cluster, 1,292 upsized to clkbuf_16 drive) and the spread placement lengthened the wiring
  by 20 %. Test 87 keeps the datapath busy for the whole run (busy window = 99.7 % of it), so idle-time gating of the
  whole block is not measured here; the waiting-core term stays the X80 assumption (clock gated while waiting).
- The first par4cg run at the default density 0.60 did not converge in detailed routing (56.6k violations after 11
  iterations, ~13 h); log kept in the scratch work dir as par4cg_d060_aborted.log.
- Zero-delay simulation (no glitch power), one test, compiler macro model, post-layout estimate, not silicon.
