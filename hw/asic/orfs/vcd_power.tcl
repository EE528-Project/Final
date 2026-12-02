# X90: activity-based power of the routed netlist from the gate-level VCD (hw/asic/sim).
#   inside the ORFS container: V=par|fold O=<orfs work dir> G=<dir with V.vcd.gz> openroad -exit vcd_power.tcl
set V $::env(V); set O $::env(O); set G $::env(G)
set P /OpenROAD-flow-scripts/flow/platforms
read_liberty $P/sky130hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib
read_liberty $P/sky130ram/sky130_sram_1rw1r_128x256_8/sky130_sram_1rw1r_128x256_8_TT_1p8V_25C.lib
read_db $O/results/sky130hd/isp_accel/$V/6_final.odb
read_sdc $O/results/sky130hd/isp_accel/$V/6_final.sdc
read_spef $O/results/sky130hd/isp_accel/$V/6_final.spef
set_propagated_clock [all_clocks]
# X103: optional window (VCD time units, ps) from the GLBUSY lines of the simulation log
if {[info exists ::env(BT)] && [info exists ::env(ET)]} {
  read_vcd -scope tb_isp_accel_gl/dut -begin_time $::env(BT) -end_time $::env(ET) $G/$V.vcd.gz
} else {
  read_vcd -scope tb_isp_accel_gl/dut $G/$V.vcd.gz
}
puts "== annotation"; report_activity_annotation
puts "== power (VCD activity)"; report_power
# (report_power -highest_power_instances fails in this OpenROAD build: "invalid command name highest_power_instances")
