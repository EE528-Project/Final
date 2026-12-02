# X105 (core, as X89): 50 MHz (20 ns), as on the FPGA; I/O delay 20 % of the period
current_design core_asic
set clk_period 20.0
set clk_io_pct 0.2
create_clock -name core_clock -period $clk_period [get_ports CLK]
set non_clock_inputs [all_inputs -no_clocks]
set_input_delay  [expr $clk_period * $clk_io_pct] -clock core_clock $non_clock_inputs
set_output_delay [expr $clk_period * $clk_io_pct] -clock core_clock [all_outputs]
