#!/usr/bin/env bash
# P03 regression on the final SoC blocks (P4 T4.4), iverilog / vvp.
#   hw/tb/mine/run_p03.sh
set -u
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
R="$ROOT/hw/EPIC_RV_FPGA/EPIC_RV_FPGA.srcs/sources_1/imports/src"
T="$ROOT/hw/tb/mine"
OUT="$(mktemp -d)"
trap 'rm -rf "$OUT"' EXIT
FAIL=0
iverilog -g2005 -Wall -Wno-timescale -I "$R/isp" -s tb_DMAC -o "$OUT/dmac.vvp" \
    "$T/tb_DMAC.v" "$R/DMAController.v" "$R/isp/flash_emu.v" || exit 1
iverilog -g2012 -Wno-timescale -I "$R/isp" -s tb_DMA_AHB -o "$OUT/ahb.vvp" \
    "$T/tb_DMA_AHB.v" "$R/DMAController.v" "$R/isp/flash_emu.v" "$R/bitonic_sorter.v" \
    "$R/bitonic_sorter_ahb.v" "$R/AHB_slave_wrapper.v" "$R/riscv_core/execution_tb_ahb_interconnect.sv" \
    "$R/memories/memory_models.v" 2> "$OUT/ahb.log" || { cat "$OUT/ahb.log"; exit 1; }
cd "$OUT"
vvp -n dmac.vvp | grep -vE "finish called" | tee dmac.txt
grep -q "^ALL DMAC TESTS PASSED" dmac.txt || FAIL=1
vvp -n ahb.vvp  | grep -vE "finish called" | tee ahb.txt
grep -q "^ALL DMA AHB TESTS PASSED" ahb.txt || FAIL=1
[ $FAIL -eq 0 ] && echo "P03 REGRESSION PASSED" || { echo "P03 REGRESSION FAILED"; exit 1; }
