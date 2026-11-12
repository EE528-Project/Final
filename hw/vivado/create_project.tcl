# Create the Vivado project of the Team 16 final SoC (Vivado 2024.2, Arty A7-100T).
#
#   cd <repo>/hw/vivado
#   vivado -mode batch -source create_project.tcl            (or Tools > Run Tcl Script)
#   vivado -mode batch -source create_project.tcl -tclargs <project dir>
#
# The project uses the sources in place (no copies), so edits in RTL_DIR are
# what Vivado builds. Top = FPGA_TOP, constraints = hw/constraints/Arty-A7-100.xdc.
set here   [file dirname [file normalize [info script]]]
set pdir   "$here/EPIC_RV_FPGA_final"
if {[info exists argv] && [llength $argv] > 0} { set pdir [file normalize [lindex $argv 0]] }
set pname  EPIC_RV_FPGA_final
source $here/sources.tcl

create_project $pname $pdir -part xc7a100tcsg324-1 -force
set_property target_language Verilog [current_project]
set_property simulator_language Mixed [current_project]

# design sources
add_files -norecurse -fileset sources_1 $RTL_FILES
set_property file_type {Verilog Header} [get_files $RTL/isp/isp_defs.vh]
set_property file_type SystemVerilog [get_files $RTL/riscv_core/execution_tb_ahb_interconnect.sv]
set_property include_dirs $INCLUDE_DIRS [get_filesets sources_1]
set_property top FPGA_TOP [get_filesets sources_1]

# constraints
add_files -norecurse -fileset constrs_1 [file normalize "$here/../constraints/Arty-A7-100.xdc"]

# simulation (xsim): default top = end-to-end SoC test
add_files -norecurse -fileset sim_1 $SIM_FILES
set_property include_dirs $INCLUDE_DIRS [get_filesets sim_1]
set_property top tb_soc_isp [get_filesets sim_1]
set_property top_lib xil_defaultlib [get_filesets sim_1]
set_property -name {xsim.simulate.runtime} -value {-all} -objects [get_filesets sim_1]
# testbench file paths are relative to the repository root
set root [file normalize "$here/../.."]
set_property -name {xsim.simulate.xsim.more_options} \
    -value "-testplusarg VDIR=$root/vectors -testplusarg HEX=$root/fw/isp_fw/build/isp_fw.hex -testplusarg TAUF=1109" \
    -objects [get_filesets sim_1]

update_compile_order -fileset sources_1
update_compile_order -fileset sim_1
puts "Created $pdir/$pname.xpr (top FPGA_TOP, sim top tb_soc_isp)"
