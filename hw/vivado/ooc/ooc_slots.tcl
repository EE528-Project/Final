# X85: out-of-context build of isp_accel for one slot count (and three place directives).
#   vivado -mode batch -source ooc_slots.tcl -tclargs <slots> <outdir> [fold]   (X87: fold = ISP_RM_FOLD build)
set m      [lindex $argv 0]
set outdir [lindex $argv 1]
set fold   [expr {[llength $argv] > 2 && [lindex $argv 2] eq "fold"}]
set here   [file dirname [file normalize [info script]]]
set src    [file normalize "$here/../../EPIC_RV_FPGA/EPIC_RV_FPGA.srcs/sources_1/imports/src/isp"]
file mkdir $outdir
set inc "$outdir/inc"
file mkdir $inc
set fh [open "$src/isp_defs.vh" r]; set txt [read $fh]; close $fh
regsub {`define ISP_RM_SLOTS\s+[0-9]+} $txt "`define ISP_RM_SLOTS                 $m" txt
set fh [open "$inc/isp_defs.vh" w]; puts -nonewline $fh $txt; close $fh
set_param general.maxThreads 2
read_verilog -sv [list "$src/isp_accel.v"]
if {$fold} {
    synth_design -top isp_accel -part xc7a100tcsg324-1 -mode out_of_context -include_dirs [list $inc] -verilog_define ISP_RM_FOLD
} else {
    synth_design -top isp_accel -part xc7a100tcsg324-1 -mode out_of_context -include_dirs [list $inc]
}
create_clock -period 20.000 -name clk [get_ports -filter {DIRECTION == IN && NAME =~ "*clk*"}]
report_utilization -file "$outdir/util_synth.rpt"
write_checkpoint -force "$outdir/synth.dcp"
foreach d {Default ExtraNetDelay_high AltSpreadLogic_high} {
    open_checkpoint "$outdir/synth.dcp"
    create_clock -period 20.000 -name clk [get_ports -filter {DIRECTION == IN && NAME =~ "*clk*"}]
    opt_design
    place_design -directive $d
    route_design
    report_utilization -file "$outdir/util_$d.rpt"
    report_timing_summary -file "$outdir/timing_$d.rpt"
    close_design
}
