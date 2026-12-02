# X89: isp_accel on sky130hd with OpenROAD-flow-scripts (docker openroad/orfs; repo mounted at /work).
#   FLOW_VARIANT=par  : default build (three parallel slots)
#   FLOW_VARIANT=fold : ISP_RM_FOLD build (three folded slots)
#   FLOW_VARIANT=par4 / par4cg : X103, current RTL without / with clock gating
# pbuf goes on one OpenRAM macro (ISP_ASIC_SRAM); the macro's liberty makes it a black box in synthesis.
export DESIGN_NAME     = isp_accel
export DESIGN_NICKNAME = isp_accel
export PLATFORM        = sky130hd

ISP_SRC = /work/hw/EPIC_RV_FPGA/EPIC_RV_FPGA.srcs/sources_1/imports/src/isp
RAM_DIR = $(PLATFORM_DIR)/../sky130ram/sky130_sram_1rw1r_128x256_8

export VERILOG_FILES        = $(ISP_SRC)/isp_accel.v
export VERILOG_INCLUDE_DIRS = $(ISP_SRC)
ifeq ($(FLOW_VARIANT),fold)
export VERILOG_DEFINES      = -D ISP_ASIC_SRAM -D ISP_RM_FOLD
else ifeq ($(FLOW_VARIANT),par4cg)
# X103: current RTL + clock gating (Yosys ICG inference for enable groups of >= 8 flops, and the macro port clocks gated in RTL)
export VERILOG_DEFINES      = -D ISP_ASIC_SRAM -D ISP_ASIC_CG
export INFER_CLKGATES              = 1
export INFER_CLKGATES_MIN_NET_SIZE = 8
export POS_CLKGATE_AND_PORTS       = sky130_fd_sc_hd__dlclkp_1 GATE:CLK:GCLK
# X103 change (12/3): the first run at the default density 0.60 did not converge in detailed routing after CTS cloned
# the clock gates (161 -> 3,187); spread the cells so the cloned gates have room (die, utilization and macro unchanged)
export PLACE_DENSITY               = 0.35
else
# par (X89, older RTL) and par4 (X103 reference, current RTL): no clock gating
export VERILOG_DEFINES      = -D ISP_ASIC_SRAM
endif
export SDC_FILE             = /work/hw/asic/orfs/constraint.sdc

export ADDITIONAL_LEFS = $(RAM_DIR)/sky130_sram_1rw1r_128x256_8.lef
export ADDITIONAL_LIBS = $(RAM_DIR)/sky130_sram_1rw1r_128x256_8_TT_1p8V_25C.lib
export ADDITIONAL_GDS  = $(RAM_DIR)/sky130_sram_1rw1r_128x256_8.gds

export SYNTH_MEMORY_MAX_BITS = 42000
export CORE_UTILIZATION      = 40
export MACRO_PLACE_HALO      = 40 40
export TNS_END_PERCENT       = 100
export GLOBAL_CONNECT_TCL = /work/hw/asic/orfs/global_connect.tcl
export PDN_TCL            = /work/hw/asic/orfs/pdn.tcl
