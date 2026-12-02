# X105: the SoC's RV32IM core + integer register file (hw/asic/core/core_asic.v) on sky130hd, same flow as X103.
#   FLOW_VARIANT=core    : no clock gating
#   FLOW_VARIANT=core_cg : Yosys ICG inference as X103 par4cg
# core_ce_flat.v is produced by hw/sim/verilator/build.sh (Xilinx primitives -> plain logic, DSPs stubbed).
export DESIGN_NAME     = core_asic
export DESIGN_NICKNAME = core_asic
export PLATFORM        = sky130hd

SRC = /work/hw/EPIC_RV_FPGA/EPIC_RV_FPGA.srcs/sources_1/imports/src
export VERILOG_FILES = /work/hw/asic/core/core_asic.v /work/hw/sim/verilator/core_ce_flat.v $(SRC)/memories/memory_models.v
export SDC_FILE      = /work/hw/asic/orfs/constraint_core.sdc
ifeq ($(FLOW_VARIANT),core_cg)
export INFER_CLKGATES              = 1
export INFER_CLKGATES_MIN_NET_SIZE = 8
export POS_CLKGATE_AND_PORTS       = sky130_fd_sc_hd__dlclkp_1 GATE:CLK:GCLK
endif
export CORE_UTILIZATION = 40
export TNS_END_PERCENT  = 100
