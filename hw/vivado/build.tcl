# Synthesis + implementation + bitstream + reports (batch).
#
#   vivado -mode batch -source build.tcl                     115200 baud (default)
#   vivado -mode batch -source build.tcl -tclargs baud 921600  (T4.8 / E7 variant)
#   GUI, project open: Tcl Console -> cd <repo>/hw/vivado -> source build.tcl
#                      (for a variant first: set argv {baud 921600})
#
# Reports go to hw/vivado/reports/ (copy the numbers into hw/REPORT.md).
set here [file dirname [file normalize [info script]]]
set pdir "$here/EPIC_RV_FPGA_final"
set baud ""
if {[info exists argv] && [llength $argv] >= 2 && [lindex $argv 0] eq "baud"} { set baud [lindex $argv 1] }
if {![catch {current_project}]} {
    # GUI: the project is already open (Tcl Console: cd <repo>/hw/vivado; source build.tcl)
    set pdir [get_property DIRECTORY [current_project]]
} elseif {[file exists $pdir/EPIC_RV_FPGA_final.xpr]} {
    open_project $pdir/EPIC_RV_FPGA_final.xpr
} else {
    # create_project.tcl reads argv as <project dir>: hide "baud N" from it.
    # It leaves the new project open.
    set build_argv [expr {[info exists argv] ? $argv : {}}]
    set argv {}
    source $here/create_project.tcl
    set argv $build_argv
}
if {$baud ne ""} {
    set_property generic "BAUD_RATE=$baud" [get_filesets sources_1]
} else {
    set_property generic "" [get_filesets sources_1]
}
reset_run synth_1
launch_runs synth_1 -jobs 4
wait_on_run synth_1
launch_runs impl_1 -to_step write_bitstream -jobs 4
wait_on_run impl_1

set rdir "$here/reports"
file mkdir $rdir
if {[catch {open_run impl_1} err]} { puts "note: $err" }   ;# already open in the GUI
report_utilization    -file $rdir/utilization.rpt
report_utilization -hierarchical -hierarchical_depth 3 -file $rdir/utilization_hier.rpt
report_timing_summary -file $rdir/timing_summary.rpt
report_clock_utilization -file $rdir/clock_utilization.rpt
report_power          -file $rdir/power.rpt
set tag [expr {$baud eq "" ? "115200" : $baud}]
file copy -force [lindex [glob $pdir/*.runs/impl_1/*.bit] 0] $here/FPGA_TOP_baud$tag.bit
puts "bitstream: $here/FPGA_TOP_baud$tag.bit   reports: $rdir"
