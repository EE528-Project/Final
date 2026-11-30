# xadc_log.tcl — log the Arty A7's on-board supply sensors through the FPGA's XADC over JTAG (2026-11-30).
#   vivado -mode batch -nolog -nojournal -source host/tools/xadc_log.tcl -tclargs <seconds> <out.csv>
# Channels (Arty A7 reference manual 3.1-3.2): VAUX1 = 5 V supply / 5.99, VAUX9 = 5 V current x 0.25 V/A,
# VAUX10 = FPGA core (VCCINT) current x 0.5 V/A; on-chip VCCINT and temperature. Unipolar, 12-bit, 1 V full scale
# (VCCINT: 3 V full scale). The sequencer is set to continuous mode with 256-sample averaging; the host clock
# (milliseconds) is logged with every sample so the rows can be matched to the phases of hw/sw/power_loop.c.
set secs [lindex $argv 0]
set out [lindex $argv 1]
open_hw_manager
connect_hw_server -allow_non_jtag
open_hw_target
set dev [lindex [get_hw_devices xc7a100t*] 0]
current_hw_device $dev
refresh_hw_device -update_hw_probes false $dev
set sm [lindex [get_hw_sysmons -of_objects $dev] 0]
set c1 [expr 0x[get_hw_sysmon_reg $sm 0x41]]
set_hw_sysmon_reg $sm 0x41 [format %04X [expr {$c1 & 0x0FFF}]]
set_hw_sysmon_reg $sm 0x48 0301
set_hw_sysmon_reg $sm 0x49 0602
set_hw_sysmon_reg $sm 0x4A 0300
set_hw_sysmon_reg $sm 0x4B 0602
set_hw_sysmon_reg $sm 0x4C 0000
set_hw_sysmon_reg $sm 0x4D 0000
set c0 [expr 0x[get_hw_sysmon_reg $sm 0x40]]
set_hw_sysmon_reg $sm 0x40 [format %04X [expr {($c0 & ~0x3000) | 0x3000}]]
set_hw_sysmon_reg $sm 0x41 [format %04X [expr {($c1 & 0x0FFF) | 0x2000}]]
after 300
set f [open $out w]
puts $f "t_ms,temp_raw,vccint_raw,vaux1_raw,vaux9_raw,vaux10_raw"
set t_end [expr {[clock milliseconds] + int($secs * 1000)}]
while {[clock milliseconds] < $t_end} {
  set t [clock milliseconds]
  puts $f "$t,[get_hw_sysmon_reg $sm 0x00],[get_hw_sysmon_reg $sm 0x01],[get_hw_sysmon_reg $sm 0x11],[get_hw_sysmon_reg $sm 0x19],[get_hw_sysmon_reg $sm 0x1A]"
  flush $f
  after 50
}
close $f
close_hw_target
disconnect_hw_server
