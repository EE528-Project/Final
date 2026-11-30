# X54: board power by phase from the on-board supply sensors (Arty A7-100T, XADC over JTAG; 2026-11-30)

FPGA core = VCCINT current (10 mOhm, INA199A1, 500 mV/A) x on-chip VCCINT; board = 5 V input current (5 mOhm, 250 mV/A) x 5 V input (divider 5.99); 256-sample XADC averaging, about 20 reads per second, the first and last 2 s of every phase dropped. Increase = phase minus the idle phase of the same repetition (core spinning on the cycle counter). Energy per page = increase x phase time / pages answered. Mean (min-max) over the repetitions. FPGA prototype numbers, not an ASIC estimate.

| phase | FPGA core mW | core increase over idle (mW) | board mW | board increase (mW) | pages per s | core uJ per page | board uJ per page |
|---|---|---|---|---|---|---|---|
| idle | 228.3 (227.9-228.8) | 0.0 (0.0-0.0) | 1156 (1156-1157) | 0.0 (0.0-0.0) | 0 | - | - |
| hw_pact | 244.7 (244.4-244.9) | 16.4 (15.5-17.0) | 1174 (1174-1175) | 17.7 (17.3-18.0) | 5,846 | 2.80 (2.66-2.91) | 3.04 (2.95-3.08) |
| hw_rm | 254.4 (254.4-254.5) | 26.1 (25.6-26.5) | 1184 (1184-1185) | 27.8 (27.4-28.1) | 8,299 | 3.15 (3.09-3.19) | 3.35 (3.30-3.39) |
| hw_rm_L2 | 226.9 (226.6-227.2) | -1.4 (-2.3--0.7) | 1155 (1155-1156) | -0.9 (-1.6--0.6) | 3,042 | -0.46 (-0.74--0.23) | -0.30 (-0.52--0.19) |
| fw_pact | 194.1 (193.8-194.6) | -34.2 (-34.9--33.3) | 1120 (1120-1121) | -35.9 (-36.7--35.5) | 137 | -248.49 (-254.19--242.12) | -261.19 (-267.21--258.04) |
| hw_rm_rev | 257.9 (257.7-258.1) | 29.6 (28.8-30.2) | 1188 (1187-1188) | 31.5 (30.5-32.4) | 7,050 | 4.20 (4.09-4.28) | 4.47 (4.32-4.60) |
| hw_rm_slots | 253.6 (253.4-253.9) | 25.3 (24.7-26.0) | 1183 (1183-1184) | 26.9 (25.9-27.4) | 7,958 | 3.18 (3.11-3.26) | 3.38 (3.26-3.44) |
