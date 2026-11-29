# Generic gate count of the page-local datapath (2026-11-30)

`yosys -p "read_verilog -I. isp_accel.v; synth -top isp_accel -flatten; stat"` on the page-local RTL (buffer, page-scoped
events, history registers), same flow as the prototype count (`X9_accel_yosys_generic.txt`). Raw: `X9_accel_yosys_generic_v3.txt`.

- Generic synthesis maps the 4 KB page buffer to flip-flops: 40,531 FF in total, of which 32,768 are the buffer bits;
  the remaining logic has 7,763 FF (prototype 7,718) and about the same gate count as the prototype (NAND2-equivalent
  weights: prototype 146 k GE; the page-local additions are a few hundred gates plus the buffer read multiplexer).
- For an ASIC the buffer would be a 4 KB SRAM macro, so the datapath is about 150-160 k GE of logic plus a 4 KB SRAM.

## With the RUNNING mode (X28, 2026-11-30)

Same flow on the RTL with the RUNNING mode (`X9_accel_yosys_generic_rm.txt`): 41,443 FF (+912: the four added stages and
the state registers; Vivado packs the delay chains into 86 SRLs, so the FPGA shows +421 FF), 414.7 k GE in total with the
buffer as flip-flops (+13.9 k GE over the page-local design without the mode, 400.8 k), logic only +9.5 k GE. Relative to
the prototype logic (146 k GE with these weights) the mode adds about 9.5 %.

Cycle counts (full-SoC Verilator, `hw/sw/bench_page.c`, 4 synthetic pages, `T2_bench_page_rm.txt`): PACT on the
accelerator 8,621 cycles per page, core active 2,998 (polling 5,623); RUNNING mode (Tb = 32, Ts = 512, K = 1283)
6,054 cycles per page, core active 431 (the firmware writes 16 table entries and 4 registers instead of computing
five candidates); PACT firmware 363,777; running-mean firmware 465,643.
