# R4 / X54: board power measurement (updated 2026-11-30: no USB meter needed)

The Arty A7 measures its own supplies (reference manual 3.1-3.2): FPGA core (VCCINT) current through a 10 mOhm resistor
and an INA199A1 (500 mV/A) on XADC VAUX10, the 5 V input current through 5 mOhm (250 mV/A) on VAUX9, and the 5 V input
divided by 5.99 on VAUX1. The auxiliary inputs only reach the ADC when the XADC is instantiated with those pins, so
`FPGA_TOP.v` instantiates it (sequencer preset by INIT attributes, independent of the SoC; E3 280 / 280 bit-exact with
this bitstream) and `hw/constraints/Arty-A7-100.xdc` assigns the six pins. Reading the channels over JTAG without the
instance gave constant values (checked on 2026-11-30 before the measurement).

Procedure (about 12 minutes):

1. `openFPGALoader -b arty_a7_100t FPGA_TOP_xadc.bit` (BIOS prompt up)
2. start the logger: `vivado -mode batch -nolog -nojournal -source host/tools/xadc_log.tcl -tclargs 720 results/board_v3/X54_xadc_log.csv`
3. after about 30 s: `python3 fw/tools/power_run.py record --port <if01 port> --max-s 700` (loads `hw/sw/build/power_loop.hex`,
   timestamps the seven phases x 30 s x 3 repetitions)
4. `python3 fw/tools/power_run.py xadc --log results/board_v3/X54_xadc_log.csv` -> `results/board_v3/X54_power_xadc.md`

Wait until the logger and `hw_server` have exited before programming the board again (they hold the JTAG port).

Earlier USB-meter procedure: `power_run.py analyse --meter <csv>` still works with meter readings per phase.
