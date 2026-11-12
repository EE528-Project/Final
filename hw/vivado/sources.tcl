# Source list of the final SoC (sourced by create_project.tcl).
# RTL_DIR keeps the P03 Vivado project layout (SPEC 01-conventions 2).
set RTL [file normalize "[file dirname [info script]]/../EPIC_RV_FPGA/EPIC_RV_FPGA.srcs/sources_1/imports/src"]
set TB  [file normalize "[file dirname [info script]]/../tb"]

set RTL_FILES [list \
    $RTL/FPGA_TOP.v \
    $RTL/riscv_core/RVCORE_TOP_AHB.v \
    $RTL/riscv_core/RISCV_TOP_netlist_ce.v \
    $RTL/riscv_core/execution_tb_ahb_interconnect.sv \
    $RTL/AHB_master_wrapper.v \
    $RTL/AHB_slave_wrapper.v \
    $RTL/memories/memory_models.v \
    $RTL/memories/bios_mem.v \
    $RTL/io_circuits/button_parser.v \
    $RTL/io_circuits/debouncer.v \
    $RTL/io_circuits/edge_detector.v \
    $RTL/io_circuits/synchronizer.v \
    $RTL/DFF.v \
    $RTL/CUSTOM_COUNTER.v \
    $RTL/uart.v \
    $RTL/uart_AHB.v \
    $RTL/uart_receiver.v \
    $RTL/uart_transmitter.v \
    $RTL/bitonic_sorter.v \
    $RTL/bitonic_sorter_ahb.v \
    $RTL/DMAController.v \
    $RTL/isp/flash_emu.v \
    $RTL/isp/isp_accel.v \
    $RTL/isp/isp_defs.vh \
]
set INCLUDE_DIRS [list $RTL/isp]

# simulation sources (xsim). Run from the repository root so that the testbenches
# find vectors/ and fw/ (see hw/README.md).
set SIM_FILES [list \
    $TB/isp/tb_soc_isp.v \
    $TB/isp/tb_dmac_isp.v \
    $TB/isp/tb_flash_emu.v \
    $TB/isp/tb_isp_accel.v \
    $TB/mine/tb_DMAC.v \
    $TB/mine/tb_DMA_AHB.v \
    $TB/mine/tb_soc_console.v \
    $TB/mine/tb_soc_bios.v \
]
