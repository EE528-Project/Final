#!/usr/bin/env bash
# Run the SoC-level tests (after build.sh), from the repository root.
#   hw/sim/verilator/run.sh            P4 Done when (HW_ISP npages 1, 4) + full I1 suite
#                                      + T5.0 baseline + on-target test programs
#                                      + board path: real BIOS loads p03_dmasort at 921600 baud
#                                      + PC UART 0.2 % fast / 2 % slow, bytes back to back
#   hw/sim/verilator/run.sh quick      only the P4 Done-when set (+ the PC UART 0.2 % fast run)
# Needs: vectors (cd host && python -m isp.gen && python -m isp.golden --all),
#        fw/isp_fw/build/isp_fw.hex, fw/baseline_sw/build/baseline_sw.hex,
#        hw/sw/build/*.hex  (make in each folder).
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
cd "$ROOT"
FAIL=0
for S in STAT NONSTAT; do
    TAUF="$(python3 -c "import json;print(json.load(open('vectors/$S/meta.json'))['tau_fixed'])")"
    if [ "${1:-all}" = quick ]; then ARGS=""; else ARGS="+FULL=1"; fi
    echo "== tb_soc_isp $S $ARGS"
    "$HERE/obj_tb_soc_isp/sim" +VDIR=vectors +SET=$S +TAUF=$TAUF $ARGS | grep -E "^(PASS|FAIL|ALL|FATAL|  MISMATCH)" | tee /tmp/tb_soc_isp.$$.log
    grep -q "^ALL tb_soc_isp CHECKS PASSED" /tmp/tb_soc_isp.$$.log || FAIL=1
done
# PC UART a hair off the FPGA's bit rate, bytes back to back (the board case of
# 11/12: FTDI 0.15 % fast; the old receiver mis-framed a5 01 00 00 as a5 40 00)
for P in 2000 -20000; do
    if [ "${1:-all}" = quick ] && [ "$P" != 2000 ]; then continue; fi
    echo "== tb_soc_isp STAT, 500 kbaud, PC UART $P ppm"
    "$HERE/obj_tb_soc_isp_pc/sim" +VDIR=vectors +SET=STAT +TAUF=1109 +PCPPM=$P | grep -E "^(PC UART|FAIL|ALL|FATAL|  MISMATCH)" | tee /tmp/tb_soc_isp.$$.log
    grep -q "^ALL tb_soc_isp CHECKS PASSED" /tmp/tb_soc_isp.$$.log || FAIL=1
done
if [ "${1:-all}" != quick ]; then
    echo "== tb_soc_isp T5.0 baseline"
    "$HERE/obj_tb_soc_isp/sim" +VDIR=vectors +SET=STAT +TAUF=1109 +BASELINE=1 \
        +HEX=fw/baseline_sw/build/baseline_sw.hex | grep -E "^(PASS|FAIL|ALL|FATAL)" | tee /tmp/tb_soc_isp.$$.log
    grep -q "^ALL tb_soc_isp CHECKS PASSED" /tmp/tb_soc_isp.$$.log || FAIL=1
    for P in p03_dmasort soc_selftest; do
        echo "== tb_soc_console $P"
        "$HERE/obj_tb_soc_console/sim" +HEX=hw/sw/build/$P.hex | grep -E "^(PASS|FAIL|RESULT|CONSOLE)" | tee /tmp/tb_soc_isp.$$.log
        grep -q "^CONSOLE PASS" /tmp/tb_soc_isp.$$.log || FAIL=1
    done
    # real BIOS (TEST_BIOS = 0) at 921600 baud: fw/tools/load_hex.py stream with --word-gap-ms
    echo "== tb_soc_bios p03_dmasort, 921600 baud, word gap"
    python3 fw/tools/load_hex.py --dump "$HERE/bios_stream_gap.memh" hw/sw/build/p03_dmasort.hex --run --word-gap-ms 1 > /dev/null
    "$HERE/obj_tb_soc_bios/sim" +STREAM="$HERE/bios_stream_gap.memh" +HEX=hw/sw/build/p03_dmasort.hex \
        | grep -E "^(LOAD|RESULT|BIOS)" | tee /tmp/tb_soc_isp.$$.log
    grep -q "^BIOS LOAD + RUN PASS" /tmp/tb_soc_isp.$$.log || FAIL=1
fi
rm -f /tmp/tb_soc_isp.$$.log
[ $FAIL -eq 0 ] && echo "ALL SoC-LEVEL TESTS PASSED" || { echo "SoC-LEVEL TESTS FAILED"; exit 1; }
