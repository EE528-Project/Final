# X112b: X112 whale side with file-level held-out (2026-12-03, exploratory)

New HARP files with >= 10 Bm labels; configuration chosen on the other files, recall at 10 x the true-event bytes.

| file | labels | D2p | R2w | G2 | R2w - D2p | G2 - D2p | included |
|---|---|---|---|---|---|---|---|
| CINMS18B_d06_120626_214731 | 194 | 0.215 | 0.080 | 0.349 | -0.135 | +0.135 | no (D2p < 0.3) |
| DCPP01A_d01_121109_191242 | 325 | 0.541 | 0.474 | 0.554 | -0.067 | +0.013 | yes |
| DCPP01A_d01_121115_054102 | 52 | 0.107 | 0.082 | 0.111 | -0.026 | +0.003 | no (D2p < 0.3) |
| DCPP01C_d01_121106_094430 | 86 | 0.021 | 0.014 | 0.020 | -0.007 | -0.001 | no (D2p < 0.3) |
| DCPP02A_d11_130714_035358 | 455 | 0.116 | 0.108 | 0.128 | -0.008 | +0.012 | no (D2p < 0.3) |
| DCPP02A_d11_130716_210808 | 380 | 0.099 | 0.093 | 0.106 | -0.006 | +0.007 | no (D2p < 0.3) |

## Decisions (fixed before computing)

- W1 (mean R2w - D2p <= -0.03; 1 files): -0.067 -> **not judged (fewer than 3 files)**; page-local lower in 1 of 1
- W2 (mean G2 - D2p >= -0.02): +0.013 -> **not judged (fewer than 3 files)**
