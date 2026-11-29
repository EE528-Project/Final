# T1: accelerator resources, yosys 0.33 synth_xilinx -family xc7 (post-synthesis estimate, not Vivado; 2026-11-29)

| design | LUT (LUT2-6) | LUTRAM (RAM64M) | FF (FDRE) | DSP48E1 | RAMB36E1 | CARRY4 |
|---|---|---|---|---|---|---|
| v2.1 3-pass (commit 8968495) | 2,861 | 17 | 2,966 | 32 | 0 | 214 |
| v3 page buffer (this commit) | 2,905 | 17 | 2,979 | 32 | 1 | 217 |
| difference | +44 (+1.5 %) | 0 | +13 | 0 | +1 | +3 |

Vivado (board bitstream, v2.1): 2,432 LUT, 2,939 FF, 36 DSP, 0 BRAM. yosys overestimates LUTs by about 20 % and maps 4 fewer DSPs; use the
difference row, not the absolute values. Estimated v3 in Vivado terms: about 2,480 LUT, 2,950 FF, 36 DSP, 1 BRAM (XC7A100T: 3.9 %, 2.3 %, 15 %, 0.7 %).
