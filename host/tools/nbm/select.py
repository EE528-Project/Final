"""X100 file selection (SPEC/experiments.md X100): from the zip member list, train_nbm_orig wavs of 1-40 MB
that have a txt label (sorted by name), 300 drawn with numpy.random.default_rng(10000).choice; prints the wavs, then the txts.
This reproduces the selection run on 12/2 11:5x (inline command, committed here on 12/2 for the audit).

    python3 -I host/tools/nbm/select.py <nbm_list.csv from rangezip.py list>   # -> names on stdout
"""
import csv
import sys

import numpy as np


def main():
    rows = list(csv.DictReader(open(sys.argv[1])))
    names = {r["name"] for r in rows}
    wav = sorted(r["name"] for r in rows if r["name"].startswith("zenodo_nbm_db/train_nbm_orig/") and r["name"].endswith(".wav")
                 and 1e6 <= int(r["size"]) <= 40e6 and r["name"][:-4] + ".txt" in names)
    pick = [wav[i] for i in np.sort(np.random.default_rng(10000).choice(len(wav), 300, replace=False))]
    print("\n".join(pick + [n[:-4] + ".txt" for n in pick]))


if __name__ == "__main__":
    main()
