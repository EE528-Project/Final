"""S1: write the 10 real data sets of bench10.py to vectors/<NAME>/ (I8 3 layout), so that
`python -m isp.run exp S1` runs them through the repo Golden Model and the board.

    cd host && python realdata/write_vectors.py            # -> vectors/R01_ECG_00 ... R10_GW_05

The trials are exactly the ones bench10.py evaluates (same loaders, same seeds, same order):
the data is not re-cut or re-scaled here. One folder per trial:

  samples.bin  int16 LE, 64 pages. Trials shorter than 64 pages (Kepler 34-35, two seismic
               traces 35) are padded with 0; meta "npages" is the real length and S1 only
               requests those pages
  coef.txt     the trial's filter (current half-sine; Kepler: box filter of the transit length)
  truth.csv    t = pulse start = truth peak - FILTER_DELAY (I8 meaning). bench10 truth is a
               peak position, possibly x.5 for Kepler: rounded half up
  meta.json    set, group (bench10 data set name), trial, npages, n_events, match_tol (bench10
               tolerance: 8 for injected pulses, 54 = 150 ms for ECG, ceil(D/2)+1 for Kepler),
               ignore_peaks (Kepler: other planets' transits, neither TP nor FP), tau_fixed
               (round(4 std(y)), only for completeness), board (true for trial 0 of each set:
               the one exp S1 --port runs on HW_ISP)

No expected_*.csv: exp S1 computes the Golden result on the fly (golden.detect_fast).
No samples.memh (testbench input only; 66 MB more for 259 trials).
"""

import json
import math
import shutil
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "host"))
sys.path.insert(0, str(HERE))
from isp import defs, golden  # noqa: E402
import bench10 as B  # noqa: E402

# (code, loader) in bench10 order; the group name comes from the trials themselves
LOADERS = [
    ("ECG", B.ds_ecg),
    ("NSTECG", B.ds_nstdb_ecg),
    ("KEPPDC", lambda: B.ds_kepler("PDCSAP_FLUX", "3 Kepler PDCSAP")),
    ("KEPSAP", lambda: B.ds_kepler("SAP_FLUX", "4 Kepler SAP")),
    ("NSTNOISE", B.ds_nstdb_noise),
    ("EEG", B.ds_eeg),
    ("SEIS", B.ds_seis),
    ("AUDIO", B.ds_audio),
    ("VIB", B.ds_vib),
    ("GW", B.ds_gw),
]
PREFIX = "R"          # vectors/R<nn>_<code>_<ii>; exp S1 treats every non-STAT/NONSTAT set as real


class Scorer:
    """Stands in for bench10.make_scorer: keeps truth / tol / dc so they can be written."""

    def __init__(self, truth, tol, dc=()):
        self.truth, self.tol, self.dc = sorted(truth), tol, sorted(dc)
        self._f = _make_scorer(truth, tol, dc)

    def __call__(self, pos):
        return self._f(pos)


_make_scorer = B.make_scorer
B.make_scorer = Scorer


def peak_to_start(w):
    """bench10 truth (filter peak, maybe x.5) -> I8 truth t (pulse start), half up."""
    return int(math.floor(w + 0.5)) - defs.FILTER_DELAY


def write_trial(d, tr, group, trial, board):
    x = np.asarray(tr["x"], dtype=np.int64)
    npg = len(x) // defs.PAGE_SAMPLES
    assert len(x) == npg * defs.PAGE_SAMPLES and 1 <= npg <= defs.FLASH_PAGES
    assert np.all(np.abs(x) <= 32767), "bench10 data must already fit int16"
    full = np.zeros(defs.FLASH_PAGES * defs.PAGE_SAMPLES, dtype=np.int64)
    full[:len(x)] = x
    h = [int(v) for v in tr["h"]]
    assert len(h) == defs.NTAPS and sum(abs(v) for v in h) <= 32767
    sc = tr["scorer"]
    d.mkdir(parents=True, exist_ok=True)
    full.astype("<i2").tofile(d / "samples.bin")
    (d / "coef.txt").write_text("".join(f"{v}\n" for v in h))
    (d / "truth.csv").write_text("t,a\n" + "".join(f"{peak_to_start(w)},1.0\n" for w in sc.truth))
    y = golden.filter_y(x, h, 0, npg)
    meta = dict(set=d.name, group=group, trial=trial, npages=npg, n_samples=len(x),
                n_events=len(sc.truth), match_tol=int(sc.tol),
                ignore_peaks=[int(math.floor(w + 0.5)) for w in sc.dc],
                tau_fixed=int(round(4 * float(np.std(y)))), coef_sum=int(sum(h)), board=board,
                source="host/realdata/bench10.py (same loaders and seeds)")
    (d / "meta.json").write_text(json.dumps(meta, indent=1) + "\n")


def main(vdir=None):
    vdir = Path(vdir) if vdir else defs.VECTORS
    for old in vdir.glob(PREFIX + "[0-9][0-9]_*"):          # rewrite all, never mix versions
        shutil.rmtree(old)
    total = 0
    for n, (code, load) in enumerate(LOADERS, 1):
        trials = load()
        group = trials[0]["ds"]
        for i, tr in enumerate(trials):
            write_trial(vdir / f"{PREFIX}{n:02d}_{code}_{i:02d}", tr, group, i, board=(i == 0))
        pages = sorted({len(t["x"]) // defs.PAGE_SAMPLES for t in trials})
        print(f"{group:20s} {len(trials):3d} trials -> {PREFIX}{n:02d}_{code}_00 .. _{len(trials) - 1:02d}"
              f"  (pages {pages}, match_tol {trials[0]['scorer'].tol})", flush=True)
        total += len(trials)
    print(f"wrote {total} trials to {vdir}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
