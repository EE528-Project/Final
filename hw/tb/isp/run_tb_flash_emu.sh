#!/usr/bin/env bash
# Build and run tb_flash_emu (P2) with iverilog. Usage: hw/tb/isp/run_tb_flash_emu.sh
# Needs vectors/STAT/samples.memh (cd host && python -m isp.gen).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
RTL="$ROOT/hw/EPIC_RV_FPGA/EPIC_RV_FPGA.srcs/sources_1/imports/src"
OUT="${TMPDIR:-/tmp}/tb_flash_emu.$$"
mkdir -p "$OUT"
trap 'rm -rf "$OUT"' EXIT
cd "$ROOT"
iverilog -g2005 -Wall -Wno-timescale -I "$RTL/isp" -s tb_flash_emu -o "$OUT/sim.vvp" \
    "$RTL/isp/flash_emu.v" "$ROOT/hw/tb/isp/tb_flash_emu.v"
vvp -n "$OUT/sim.vvp" +MEMH=vectors/STAT/samples.memh | tee "$OUT/log.txt"
grep -q "^ALL .* CHECKS PASSED" "$OUT/log.txt"
