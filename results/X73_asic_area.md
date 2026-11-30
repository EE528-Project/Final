# X73: ASIC area and leakage estimate, SkyWater sky130 HD (2026-12-01, analysis)

Yosys logic synthesis of the current `isp_accel.v` (unchanged; copies with `ISP_RM_SLOTS` = 1 or 3) mapped to
sky130_fd_sc_hd tt_025C_1v80 (130 nm, open PDK; liberty from OpenROAD-flow-scripts). Script: `host/tools/asic/synth_sky130.ys`.
The six memory arrays (page buffer `pbuf` 1,024 x 32 bit, event FIFO, and small tables) are kept as memory cells (SRAM
macros in an ASIC) and are not in the area. Leakage = sum of the library's cell_leakage_power over the mapped cells
(typical corner). No activity-based dynamic power (no simulation-driven power analysis available).

| variant | logic area (um^2) | flip-flops | standard cells | leakage (nW) |
|---|---|---|---|---|
| one state slot | 487,067 | 3,517 | 66,963 | 176.6 |
| three state slots (as built) | 524,736 | 3,777 | 71,468 | 188.5 |
| two extra slots | +37,669 (+7.7 %) | +260 | +4,505 | +11.9 |

Check against the FPGA build: 3,649 flip-flops for the whole datapath and +277 for the two slots (Vivado), against
3,777 and +260 here. This is a 130 nm estimate; the per-operation energies of the energy model are 45 nm (Horowitz).
