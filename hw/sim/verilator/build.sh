#!/usr/bin/env bash
# Verilator flow for the SoC-level testbenches (real core netlist).
#   hw/sim/verilator/build.sh            -> hw/sim/verilator/obj_*/sim
# Needs: yosys, verilator (>= 5, --timing). The core netlist is flattened once
# with yosys (Xilinx primitives -> plain logic, prims_vl.v) for compile speed.
# dsp48e1_stub.v: the 4 DSPs are only in the core's float multiplier, which the
# firmware never uses, so they are stubbed (P = 0).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
R="$ROOT/hw/EPIC_RV_FPGA/EPIC_RV_FPGA.srcs/sources_1/imports/src"
cd "$HERE"
if [ ! -f core_ce_flat.v ] || [ "$R/riscv_core/RISCV_TOP_netlist_ce.v" -nt core_ce_flat.v ]; then
    cat > flat_ce.ys <<YS
read_verilog -sv $HERE/prims_vl.v
read_verilog -sv $HERE/dsp48e1_stub.v
read_verilog $R/riscv_core/RISCV_TOP_netlist_ce.v
hierarchy -top RISCV_TOP_netlist_ce
proc
flatten
opt_clean -purge
opt -full
opt_clean -purge
rename -enumerate
write_verilog -noattr core_ce_flat.v
YS
    echo "flattening the core netlist (yosys) ..."
    yosys -q -l flat_ce.log flat_ce.ys
fi
RTL="$R/riscv_core/RVCORE_TOP_AHB.v $HERE/core_ce_flat.v $R/riscv_core/execution_tb_ahb_interconnect.sv \
 $R/AHB_master_wrapper.v $R/AHB_slave_wrapper.v $R/memories/memory_models.v $R/memories/bios_mem.v \
 $R/CUSTOM_COUNTER.v $R/uart.v $R/uart_AHB.v $R/uart_receiver.v $R/uart_transmitter.v $R/DFF.v \
 $R/bitonic_sorter.v $R/bitonic_sorter_ahb.v $R/DMAController.v $R/isp/flash_emu.v $R/isp/isp_accel.v"
build() {  # top tbfile objname [extra verilator options]
    echo "verilator: $3"
    verilator --binary --timing -j 4 --top-module "$1" -Wno-fatal -Wno-lint -Wno-style \
        -Wno-MULTIDRIVEN -Wno-LATCH -Wno-TIMESCALEMOD --timescale 1ns/1ps -O2 \
        -Mdir "obj_$3" -o sim -I"$R/isp" "${@:4}" "$2" $RTL > "obj_$3.log" 2>&1 || { tail -30 "obj_$3.log"; exit 1; }
}
build tb_soc_isp     "$ROOT/hw/tb/isp/tb_soc_isp.v"     tb_soc_isp
build tb_soc_isp     "$ROOT/hw/tb/isp/tb_soc_isp.v"     tb_soc_isp_pc  -DTB_BAUD=500000   # 100 clk/bit, for +PCPPM
build tb_soc_console "$ROOT/hw/tb/mine/tb_soc_console.v" tb_soc_console
build tb_soc_bios    "$ROOT/hw/tb/mine/tb_soc_bios.v"   tb_soc_bios    -DTB_BIOS_BAUD=921600
echo "built: $HERE/obj_{tb_soc_isp,tb_soc_isp_pc,tb_soc_console,tb_soc_bios}/sim"
