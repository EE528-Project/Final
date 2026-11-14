#!/usr/bin/env bash
# P4 T4.5 runner (iverilog / vvp): DMAC + flash_emu + isp_accel vs Golden vectors.
#   hw/tb/isp/run_tb_dmac_isp.sh          standard set (both data sets)
#   hw/tb/isp/run_tb_dmac_isp.sh one STAT 1 1283 4      single run (MODE 1=ADAPTIVE, 0=FIXED, 2=ROBUST)
# Needs vectors: cd host && python -m isp.gen && python -m isp.golden --all
set -u
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
RTL="$ROOT/hw/EPIC_RV_FPGA/EPIC_RV_FPGA.srcs/sources_1/imports/src"
OUT="$(mktemp -d)"
trap 'rm -rf "$OUT"' EXIT
iverilog -g2005 -Wall -Wno-timescale -Wno-sensitivity-entire-array -I "$RTL/isp" -s tb_dmac_isp \
    -o "$OUT/tb.vvp" "$ROOT/hw/tb/isp/tb_dmac_isp.v" "$RTL/DMAController.v" \
    "$RTL/isp/flash_emu.v" "$RTL"/isp/isp_accel*.v || exit 1
cd "$ROOT"
NPASS=0; NFAIL=0
run() {  # SET MODE P NPAGES
    local line
    line="$(vvp -n "$OUT/tb.vvp" +VDIR=vectors +SET="$1" +MODE="$2" +P="$3" +NPAGES="$4" \
            | grep -E '^(PASS|FAIL|FATAL|  MISMATCH)')"
    echo "$line"
    if echo "$line" | grep -q '^PASS'; then NPASS=$((NPASS+1)); else NFAIL=$((NFAIL+1)); fi
}
case "${1:-std}" in
one) run "$2" "$3" "$4" "$5" ;;
*)
    for S in STAT NONSTAT; do
        TAUF="$(python3 -c "import json;print(json.load(open('vectors/$S/meta.json'))['tau_fixed'])")"
        run $S 1 1283 64
        run $S 1 642  64
        run $S 1 1604 64
        run $S 0 "$TAUF" 64
        run $S 0 0    4
        run $S 0 0    1
        run $S 1 1283 1
        run $S 1 642  4
        run $S 2 1283 64        # ROBUST (V9): 3 transfers per page, tR only on the first
        run $S 2 642  4
        run $S 2 1    4         # ROBUST K = 1: drop path
    done ;;
esac
echo "TOTAL: $NPASS PASS, $NFAIL FAIL"
[ "$NFAIL" -eq 0 ]
