# M4 firmware, accelerator energy and break-even estimates (2026-11-29, estimates, not measurements)

## 1. PACT in firmware on a Cortex-M4 (single-cycle MAC), per 4 KB page

Method: `fw/isp_fw/isp_sw.c` + `isp_v9.c` compiled with arm-none-eabi-gcc -O2 -mcpu=cortex-m4 -mthumb; hot-loop instruction counts from the
disassembly (FIR 50 instr / sample with 16 MLA and 25 loads; residual sums 23; block sums 4; event scan 9-19); cycles = instructions
plus load / branch stalls (M4: ALU and MLA 1 cycle, pipelined loads 1-2 cycles, taken branch 2-3). No cycle-accurate simulator.

| firmware | cycles / page | core energy / page at 156 pJ/cycle |
|---|---|---|
| PACT, compiled C (no SIMD) | 209-268 k | 33-42 µJ |
| PACT, FIR hand-written with SMLAD | 121-160 k | 19-25 µJ |
| Running mean, compiled C (same filter) | 156-199 k | 24-31 µJ |
| RV32IM SoC, measured in simulation (reference) | 364 k | 56.7 µJ |
| Accelerator, core share (measured in simulation) | 3.0 k | 0.47 µJ |

## 2. Accelerator dynamic energy per page (ASIC-style order of magnitude)

160 k NAND2-equivalent gates (Yosys generic estimate of the prototype), 3122 active cycles per page (3 passes x 1,024 words + latency),
activity 0.1-0.2, 0.5-2 fJ per gate toggle (28-40 nm class): 0.02-0.20 µJ per page; 4 KB buffer SRAM 15 nJ.
An FPGA implementation would cost far more (static power); the energy model targets integration next to the flash controller.

## 3. Break-even query frequency (360 Hz ECG node)

15,188 pages / day x 45.1 µJ to write a 4 KB page = 0.68 J / day of flash writes.
The 19.8 µJ saved per exact 1-page query equals 1 % of that at 346 queries / day.

