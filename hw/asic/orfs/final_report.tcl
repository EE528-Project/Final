# X89: final metrics from 6_final.odb (the ORFS 6_report step stops at the IR-drop connectivity check, see results/X89).
#   inside the ORFS container: openroad -exit final_report.tcl   (env: V = par|fold, O = work dir)
set V $::env(V); set O $::env(O)
set P /OpenROAD-flow-scripts/flow/platforms
foreach l [glob $P/sky130hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib] { read_liberty $l }
read_liberty $P/sky130ram/sky130_sram_1rw1r_128x256_8/sky130_sram_1rw1r_128x256_8_TT_1p8V_25C.lib
read_db $O/results/sky130hd/isp_accel/$V/6_final.odb
read_sdc $O/results/sky130hd/isp_accel/$V/6_final.sdc
read_spef $O/results/sky130hd/isp_accel/$V/6_final.spef
set_propagated_clock [all_clocks]
puts "== design area"; report_design_area
puts "== core area"; set c [[ord::get_db_block] getCoreArea]; puts "core_um2 [expr {[$c dx]/1000.0 * [$c dy]/1000.0}]"
set d [[ord::get_db_block] getDieArea]; puts "die_um2 [expr {[$d dx]/1000.0 * [$d dy]/1000.0}]"
puts "== timing"; report_worst_slack -max; report_worst_slack -min; report_tns
puts "== cells"; report_cell_usage
puts "== power (vectorless, default activity)"; report_power
