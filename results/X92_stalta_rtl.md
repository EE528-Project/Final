# X92: recursive STA/LTA mode in RTL (02 3.7), verification and area (2026-12-02)

## Verification (decision)

- golden model: slow (sample by sample) and fast (vectorised) paths agree on STA/LTA page-local, lookback, backward start
  and staggered settings; with sa = 0 both equal the pre-change golden model (backward compatible)
- accelerator unit regression, default build: **122 PASS, 0 FAIL** (`results/X92_unit_default.log`) = the 110 existing
  tests + 12 STA/LTA tests (STAT and NONSTAT x gap 0/1 x {page-local 64 pages k = 2, K = 1, staggered L = 2 with three
  slots}). One existing check was updated to the v4 register width: "RM_CTL bits" now expects the implemented bits up to
  SA [21:18] (I2 v4) instead of up to REV [17]; the first run failed exactly these 18 misc tests on that check
- folding build: the STA/LTA tests and the existing staggered test pass 8 / 8 (`results/X92_unit_fold.log`)

## Area (isp_accel out of context, m = 3, default build, against X85 m = 3)

| | LUT | FF | DSP | WNS (ns, three directives) |
|---|---|---|---|---|
| X85 (running mean only) | 4,876 | 3,649 | 38 | 4.34, 4.64, 4.28 |
| X92 (+ STA/LTA lane) | 5,733 | 3,832 | 38 | 3.76, 4.12, 4.01 |
| increment | +857 (+17.6 %) | +183 | 0 | |

Predictions (fixed): LUT increment <= 488 - **not met** (+857); FF increment 96 +- 48 - **not met** (+183); 50 MHz -
**met**. Cause of the LUT miss: the prediction counted a shift-add lane per slot but not that the shift by sa is a
variable (barrel) shift - two 34-bit variable shifts per slot, six for three slots - besides the comparator multiplexer.
