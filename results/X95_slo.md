# X95: SLO analysis - re-query throughput, sessions, point queries (2026-12-02)

Night archive: 421,875 pages (10 h at 24 kHz). Scan time = pages x max(flash read, processing) (pipelined). Nodes record 10 h a day, so 14 h remain for queries. Energy per scan from the corrected X80 inputs (flash + processing + sending the detected events, 2.4 J). Daily budget 74 J.

## Flash: quad SPI 104 MHz

| design | scan time (min) | re-queries a day, time-limited | energy per scan (J) | re-queries a day, energy-limited at 10 / 20 / 40 % of the budget | sessions met (1 / 5 / 15 / 30 min) |
|---|---|---|---|---|---|
| firmware RV32IM (meas.) | 65.5 | 13 | 37.1-40.0 | 0.2-0.2 / 0.4-0.4 / 0.7-0.8 | no / no / no / no |
| firmware Cortex-M4 (est.) | 17.1-21.9 | 38-49 | 16.6-22.4 | 0.3-0.4 / 0.7-0.9 / 1.3-1.8 | no / no / no / yes |
| firmware Cortex-M4, optimized bound | 6.7-10.3 | 81-125 | 10.5-15.5 | 0.5-0.7 / 1.0-1.4 / 1.9-2.8 | no / no / yes / yes |
| datapath, 45 nm estimate | 0.9-1.4 | 600-926 | 7.0-9.8 | 0.8-1.1 / 1.5-2.1 / 3.0-4.3 | partly / yes / yes / yes |
| datapath, sky130 post-layout | 0.9-1.4 | 600-926 | 10.8-14.3 | 0.5-0.7 / 1.0-1.4 / 2.1-2.8 | partly / yes / yes / yes |

## Flash: quad SPI 32 MHz

| design | scan time (min) | re-queries a day, time-limited | energy per scan (J) | re-queries a day, energy-limited at 10 / 20 / 40 % of the budget | sessions met (1 / 5 / 15 / 30 min) |
|---|---|---|---|---|---|
| firmware RV32IM (meas.) | 65.5 | 13 | 42.7-46.1 | 0.2-0.2 / 0.3-0.3 / 0.6-0.7 | no / no / no / no |
| firmware Cortex-M4 (est.) | 17.1-21.9 | 38-49 | 22.2-28.5 | 0.3-0.3 / 0.5-0.7 / 1.0-1.3 | no / no / no / yes |
| firmware Cortex-M4, optimized bound | 6.7-10.3 | 81-125 | 16.1-21.6 | 0.3-0.5 / 0.7-0.9 / 1.4-1.8 | no / no / yes / yes |
| datapath, 45 nm estimate | 2.2-2.6 | 318-390 | 12.6-15.9 | 0.5-0.6 / 0.9-1.2 / 1.9-2.4 | no / yes / yes / yes |
| datapath, sky130 post-layout | 2.2-2.6 | 318-390 | 16.4-20.4 | 0.4-0.5 / 0.7-0.9 / 1.4-1.8 | no / yes / yes / yes |

## Point queries (one page; with two pages of lookback), quad SPI 104 MHz

| design | one page, L = 0 (ms) | one page, L = 2 (ms) |
|---|---|---|
| firmware RV32IM (meas.) | 9.51 | 28.54 |
| firmware Cortex-M4 (est.) | 3.31 | 9.93 |
| firmware Cortex-M4, optimized bound | 1.67 | 5.00 |
| datapath, 45 nm estimate | 0.38 | 0.93 |
| datapath, sky130 post-layout | 0.38 | 0.93 |

## Against the predictions (fixed in SPEC/experiments.md X95; quad SPI 104 MHz unless noted)

- re-queries a day, time-limited: RV32 13 (predicted about 13), Cortex-M4 38-49 (predicted 38-49), datapath 600-926 (predicted >= 300)
- energy-limited re-queries at 20 % of the budget, datapath (sky130) / Cortex-M4: 1.54-1.57 (predicted 1.3-1.7)
- sessions and point queries: see the tables (predicted: firmware RV32 meets no session, Cortex-M4 only 30 min, datapath 5 min and longer; every design answers a point query within 1 s)

Reading: the speed requirement comes from query-time configuration (R1) - each re-configured query rescans the night - so the service level is the number of re-queries a day and whether one fits a host session, not point-query latency, which firmware already meets. Energy bounds the number of re-queries about equally for the post-layout datapath and an optimized Cortex-M4.
