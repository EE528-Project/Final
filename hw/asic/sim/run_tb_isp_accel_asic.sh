#!/usr/bin/env bash
# X89: P3 unit regression on the ISP_ASIC_SRAM build (pbuf on the OpenRAM macro model, hw/asic/sim).
#   ASIC_DEFS=-DISP_ASIC_CG adds the X103 macro clock gates (ICG model hw/asic/sim/sky130_fd_sc_hd__dlclkp_1_sim.v).
#   hw/tb/isp/run_tb_isp_accel.sh            required set (Done when) + misc + gaps
#   hw/tb/isp/run_tb_isp_accel.sh all        + every standard setting for N=64 and N=8
#   hw/tb/isp/run_tb_isp_accel.sh one STAT 1 1283 64 [GAP] [MISC] [RMF]   single run (RMF: RUNNING tau field)
#                                       (MODE 1=ADAPTIVE, 0=FIXED, 2=ROBUST)
# Needs vectors: cd host && python -m isp.gen && python -m isp.golden --all
set -u
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
RTL="$ROOT/hw/EPIC_RV_FPGA/EPIC_RV_FPGA.srcs/sources_1/imports/src/isp"
TB="$ROOT/hw/tb/isp"
OUT="$(mktemp -d)"
trap 'rm -rf "$OUT"' EXIT

iverilog -g2005 -Wall -Wno-sensitivity-entire-array -DISP_ASIC_SRAM ${ASIC_DEFS:-} -I "$RTL" -o "$OUT/tb.vvp" "$TB/tb_isp_accel.v" "$RTL"/isp_accel*.v "$ROOT"/hw/asic/sim/sky130_sram_1rw1r_128x256_8_sim.v "$ROOT"/hw/asic/sim/sky130_fd_sc_hd__dlclkp_1_sim.v || exit 1

cd "$ROOT"
NPASS=0; NFAIL=0
run() {  # SET MODE P NPAGES GAP MISC SEED [RMF] [RMM]
    local line
    line="$(vvp -n "$OUT/tb.vvp" +VDIR=vectors +SET="$1" +MODE="$2" +P="$3" +NPAGES="$4" \
            +GAP="$5" +MISC="$6" +SEED="$7" +RMF="${8:-2823}" +RMM="${9:-0}" | grep -E '^(PASS|FAIL|FATAL|  MISMATCH)')"
    echo "$line"
    if echo "$line" | grep -q '^PASS'; then NPASS=$((NPASS+1)); else NFAIL=$((NFAIL+1)); fi
}

TAUF=1109   # meta.json tau_fixed (same for both sets)
case "${1:-req}" in
one)
    run "$2" "$3" "$4" "$5" "${6:-0}" "${7:-0}" 1 "${8:-2823}" "${9:-0}" ;;
*)
    for S in STAT NONSTAT; do
        TAUF="$(python3 -c "import json,sys;print(json.load(open('vectors/$S/meta.json'))['tau_fixed'])")"
        for G in 0 1; do
            run $S 1 1283 64 $G 0 11
            run $S 1 642  64 $G 0 12
            run $S 1 1604 64 $G 0 13
            run $S 0 "$TAUF" 64 $G 0 14
            run $S 0 0    4  $G 0 15
            run $S 0 0    1  $G 0 16
            run $S 1 1283 1  $G 0 17
            run $S 2 1283 64 $G 0 51        # ROBUST (V9)
            run $S 2 642  64 $G 0 52
            run $S 2 1604 64 $G 0 53
            run $S 2 1    4  $G 0 54        # ROBUST K = 1: drop path
            run $S 2 1    1  $G 0 55
            run $S 3 1283 64 $G 0 81 2823   # v3 RUNNING (02-algorithm 3.6): Tb 128, Ts 2048
            run $S 3 642  64 $G 0 82 2309   #   Tb 32, Ts 512
            run $S 3 1604 8  $G 0 83 3337   #   Tb 512, Ts 8192
            run $S 3 1    4  $G 0 84 2823   #   K = 1: drop path
            run $S 3 1283 8  $G 0 85 64263  # v3 lookback L = 15 from page 0 (3.6.1): one RM_CTL.KEEP run
            run $S 3 1    4  $G 0 86 64263  #   K = 1: drop path
            run $S 3 1283 8  $G 0 87 11015 1   # v3 staggered lookback (3.6.2), L = 2, three slots
            run $S 3 642  8  $G 0 88 6405  1   #   L = 1
            run $S 3 1    4  $G 0 89 11015 1   #   K = 1: drop path
            run $S 3 1283 8  $G 0 90 68359     # v3 backward-pass start (3.6.3, Q31): REV then KEEP per page
            run $S 3 1    4  $G 0 95 68359     #   K = 1: drop path
            run $S 3 512  64 $G 0 97 2903      # v4 recursive STA/LTA (02-algorithm 3.7): sa 5, k = 2
            run $S 3 1    4  $G 0 98 2903      #   K = 1: drop path
            run $S 3 512  8  $G 0 99 11095 1   #   staggered lookback L = 2, three slots
        done
        run $S 1 642 4 0 1 21
        run $S 1 642 4 1 1 22
        run $S 2 642 4 0 1 61
        run $S 2 642 4 1 1 62
        run $S 3 1 4 0 1 91 2823
        run $S 3 1 4 1 1 92 2823
        run $S 3 1 4 0 1 93 64263
        run $S 3 1 4 1 1 94 11015 1
        run $S 3 1 4 1 1 96 68359
        if [ "${1:-req}" = all ]; then
            for N in 64 8; do
                for K in 642 802 963 1123 1283 1444 1604; do run $S 1 $K $N 1 0 3$K; done
                for K in 642 802 963 1123 1283 1444 1604; do run $S 2 $K $N 1 0 7$K; done
                run $S 0 "$TAUF" $N 1 0 4$N
            done
        fi
    done ;;
esac
echo "TOTAL: $NPASS PASS, $NFAIL FAIL"
[ "$NFAIL" -eq 0 ]
