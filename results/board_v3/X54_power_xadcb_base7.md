# X54: board power by phase from the on-board supply sensors (Arty A7-100T, XADC over JTAG; 2026-11-30)

FPGA core = VCCINT current (10 mOhm, INA199A1, 500 mV/A) x on-chip VCCINT; board = 5 V input current (5 mOhm, 250 mV/A) x 5 V input (divider 5.99); 256-sample XADC averaging, about 20 reads per second, the first and last 2 s of every phase dropped. Increase = phase minus the poll phase of the same repetition (idle: core spinning on the cycle counter; poll: core reading the accelerator STATUS). Energy per page = increase x phase time / pages answered. Mean (min-max) over the repetitions. FPGA prototype numbers, not an ASIC estimate.

| phase | FPGA core mW | core increase over poll (mW) | board mW | board increase (mW) | pages per s | core uJ per page | board uJ per page |
|---|---|---|---|---|---|---|---|
| idle | 227.6 (227.3-228.1) | 0.5 (0.2-1.1) | 1156 (1155-1157) | -0.2 (-0.9-0.8) | 0 | - | - |
| hw_pact | 243.4 (243.2-243.6) | 16.4 (16.3-16.5) | 1173 (1172-1174) | 17.1 (16.3-17.5) | 5,846 | 2.80 (2.78-2.82) | 2.92 (2.79-3.00) |
| hw_rm | 254.2 (253.8-254.5) | 27.1 (26.6-27.5) | 1184 (1184-1185) | 28.2 (28.1-28.3) | 8,299 | 3.27 (3.21-3.32) | 3.40 (3.39-3.41) |
| hw_rm_L2 | 225.5 (225.1-225.8) | -1.5 (-1.9--1.3) | 1154 (1153-1155) | -1.8 (-2.6--1.3) | 3,042 | -0.51 (-0.61--0.44) | -0.58 (-0.86--0.43) |
| fw_pact | 193.4 (193.2-193.6) | -33.6 (-33.9--33.4) | 1120 (1120-1120) | -36.2 (-36.2--36.1) | 137 | -244.73 (-246.81--243.13) | -263.27 (-263.72--262.74) |
| hw_rm_rev | 259.2 (258.9-259.5) | 32.2 (31.7-32.5) | 1190 (1190-1190) | 33.8 (33.6-33.9) | 7,050 | 4.56 (4.50-4.62) | 4.79 (4.76-4.81) |
| hw_rm_slots | 253.9 (253.7-254.1) | 26.9 (26.7-27.1) | 1184 (1184-1185) | 28.2 (28.0-28.5) | 7,958 | 3.38 (3.36-3.41) | 3.55 (3.52-3.58) |
| poll | 227.1 (227.0-227.2) | 0.0 (0.0-0.0) | 1156 (1156-1156) | 0.0 (0.0-0.0) | 0 | - | - |
