#!/usr/bin/env bash
# X103: gate-level power of one routed build (X90 method) plus the busy window.
#   hw/asic/sim/x103_gl.sh <par4|par4cg> <orfs work dir> <scratch gl dir>
# Steps: GL bench from the P3 bench, cell models from the liberty (ICG by hand), compile, test 87 with VCD,
# OpenROAD power over the whole run and over the reference's busy window.
set -u
V=$1; O=$2; G=$3
REPO="$(cd "$(dirname "$0")/../../.." && pwd)"; cd "$REPO"
RTL=hw/EPIC_RV_FPGA/EPIC_RV_FPGA.srcs/sources_1/imports/src/isp
NET=$O/results/sky130hd/isp_accel/$V/6_final.v
DEFS="-DISP_ASIC_SRAM"; [ "$V" = par4cg ] && DEFS="$DEFS -DISP_ASIC_CG"
mkdir -p "$G"
python3 -I hw/asic/sim/make_gl_tb.py "$G" || exit 1
docker run --rm openroad/orfs:latest cat /OpenROAD-flow-scripts/flow/platforms/sky130hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib > "$G/hd.lib"
{ grep -o 'sky130_fd_sc_hd__[a-z0-9_]*' "$NET" | sort -u; echo sky130_fd_sc_hd__dlclkp_1; } | sort -u > "$G/$V.cells"
python3 -I hw/asic/sim/lib2v.py "$G/hd.lib" "$G/${V}_cells.v" "$G/$V.cells" || exit 1
iverilog -g2005 -Wno-sensitivity-entire-array -Wno-timescale $DEFS -I "$RTL" -o "$G/$V.vvp" \
  "$G/tb_isp_accel_gl.v" "$G/isp_accel_ref.v" "$NET" "$G/${V}_cells.v" hw/asic/sim/sky130_sram_1rw1r_128x256_8_sim.v || exit 1
bash hw/asic/sim/run_gl_vcd.sh "$V" "$G" "$REPO"
BT=$(grep -m1 'GLBUSY rise' "$G/$V.sim.log" | awk '{print $3}')
ET=$(grep 'GLBUSY fall' "$G/$V.sim.log" | tail -1 | awk '{print $3}')
echo "busy window $BT .. $ET ps"
for W in all busy; do
  E=""; [ $W = busy ] && E="-e BT=$BT -e ET=$ET"
  docker run --rm -u "$(id -u):$(id -g)" -v "$REPO":/work:ro -v "$O":/orfs:ro -v "$G":/gl $E -e V=$V -e O=/orfs -e G=/gl \
    openroad/orfs:latest bash -lc "source /OpenROAD-flow-scripts/env.sh >/dev/null 2>&1; openroad -exit -no_splash /work/hw/asic/orfs/vcd_power.tcl" \
    > "$G/${V}_power_$W.txt" 2>&1
  grep -A12 '== power' "$G/${V}_power_$W.txt" | head -14
done
