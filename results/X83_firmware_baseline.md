# X83: optimized firmware baseline (N1), running-mean detector per 4 KB page (2026-12-01, measurement)

Full-SoC Verilator (RV32IM 50 MHz SoC, `hw/sw/bench_page.c`, 4 pages, RESULT: PASS), same 16-tap front-end:

| implementation | cycles / page | time / page at 50 MHz | events (same input) |
|---|---|---|---|
| firmware, compiled C -O2 (T2 baseline) | 465,643 | 9.31 ms | 188 |
| **firmware, FIR fully unrolled, coefficients as locals, O3** | **303,132** | **6.06 ms** | 188 |
| datapath (running-mean mode, awake) | 6,068 | 0.121 ms | 8 (different k, cycle cost only) |

Cortex-M4 (not measurable here; static bound from ARM Cortex-M4 TRM instruction timings, estimate): per sample, unrolled FIR with
16 LDRSH (pipelined, about 17 cycles) + 16 MLA (16) + EMA, abs, compare and loop (about 13) = about 46 cycles -> 94 k cycles /
page (1.47 ms at 64 MHz); with SIMD (8 LDR of sample pairs + 8 SMLAD + about 14) about 30 cycles -> 61 k cycles / page (0.96 ms).

Flash read of a 4 KB page (X64 sources): quad SPI 104 MHz 129-199 us, 32 MHz 306-376 us (6,450-18,800 cycles at 50 MHz).

Ratio of firmware time to flash read time: optimized RV32IM 16-47x (measured); Cortex-M4 static bound 2.6-11x (SIMD best case
0.96 ms against the slowest read 376 us = 2.6x).

**Criterion (fixed before running): firmware >= 2x the flash read time -> met in every case (smallest 2.6x, Cortex-M4 with SIMD, static bound).** The read path stays compute-bound in firmware; the margin is small only for a SIMD Cortex-M4 at a 32 MHz QSPI.
