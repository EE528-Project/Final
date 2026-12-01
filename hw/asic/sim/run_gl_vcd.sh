#!/usr/bin/env bash
# X90: gate-level run of test 87 with VCD through gzip (scratch gl dir holds <V>.vvp built from make_gl_tb.py outputs, the 6_final.v netlist, lib2v.py cells and the SRAM model)
# usage: run_vcd.sh <par|fold> <scratch gl dir> <repo>
set -u
V=$1; G=$2; cd "$3"
rm -f $G/$V.fifo; mkfifo $G/$V.fifo
gzip -1 < $G/$V.fifo > $G/$V.vcd.gz &
Z=$!
/usr/bin/time -f "%e s, %M KB" vvp -n $G/$V.vvp +VDIR=vectors +SET=NONSTAT +MODE=3 +P=1283 +NPAGES=8 +GAP=0 +MISC=0 +SEED=87 +RMF=11015 +RMM=1 +VCD=$G/$V.fifo > $G/$V.sim.log 2>&1
wait $Z
rm -f $G/$V.fifo
grep -E "GLCHECK|PASS|FAIL| s, " $G/$V.sim.log; ls -la $G/$V.vcd.gz
