#!/usr/bin/env bash
# X1b held-out data (SPEC/experiments.md 1.1b). Run from host/realdata.
#   svdb/     PhysioNet MIT-BIH Supraventricular Arrhythmia DB (128 Hz ambulatory ECG), 78 records
#   spikesim/ Leicester simulated extracellular recordings (Quiroga 2004 / Martinez 2009), 24 kHz
set -euo pipefail
UA="Mozilla/5.0 (research data client)"
mkdir -p svdb spikesim
for r in $(curl -sL -A "$UA" https://physionet.org/files/svdb/1.0.0/RECORDS); do
  for e in hea dat atr; do
    [ -s "svdb/$r.$e" ] && ! head -c 200 "svdb/$r.$e" | grep -q "<html>" && continue
    curl -sL -A "$UA" -o "svdb/$r.$e" "https://physionet.org/files/svdb/1.0.0/$r.$e"
  done
done
if [ ! -d spikesim/Simulator ]; then
  curl -sL -A "$UA" -o spikesim/Simulator.zip https://ndownloader.figshare.com/files/21819066
  (cd spikesim && unzip -q Simulator.zip && rm Simulator.zip)
fi
