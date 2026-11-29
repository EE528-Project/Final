# Generic gate count of the page-local datapath (2026-11-30)

`yosys -p "read_verilog -I. isp_accel.v; synth -top isp_accel -flatten; stat"` on the page-local RTL (buffer, page-scoped
events, history registers), same flow as the prototype count (`X9_accel_yosys_generic.txt`). Raw: `X9_accel_yosys_generic_v3.txt`.

- Generic synthesis maps the 4 KB page buffer to flip-flops: 40,531 FF in total, of which 32,768 are the buffer bits;
  the remaining logic has 7,763 FF (prototype 7,718) and about the same gate count as the prototype (NAND2-equivalent
  weights: prototype 146 k GE; the page-local additions are a few hundred gates plus the buffer read multiplexer).
- For an ASIC the buffer would be a 4 KB SRAM macro, so the datapath is about 150-160 k GE of logic plus a 4 KB SRAM.
