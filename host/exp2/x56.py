"""X56: mechanism test, does the page-local loss shrink as pages grow relative to the calls? (SPEC/experiments.md X56,
rules and prediction fixed before running). Same 360 BirdVox segments as X55; page size P swept in the software model
only (the datapath keeps 2,048); scored from sample 32,768 for every P.

    cd host && python exp2/x56.py            # runs + report -> results/X56_page_size.md
    cd host && python exp2/x56.py --analyse  # report from the saved curves
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _jobs import JOBS  # noqa: E402  (2 processes max)

import csv
import gzip
from multiprocessing import Pool

import numpy as np
import pandas as pd

import core  # noqa: E402
import dets as D  # noqa: E402
import x52  # noqa: E402
import x55  # noqa: E402
from x52 import UNITS, ROOT, golden, tint  # noqa: E402

PS = (1024, 2048, 4096, 8192)
A0 = 32768                                        # first scored sample (16 pages of 2,048), the same for every P
FAMS = ["D2p", "R2w", "RB", "G1", "G2"]
NAMES = {"D2": "stateful", "D2p": "stateful, page-scoped events", "R2w": "page-local", "RB": "backward-pass start",
         "G1": "lookback L = 1", "G2": "lookback L = 2"}
CURVES = ROOT / "results" / "X56_page_size_curves.csv.gz"
COLS = ["P", "signal", "trial", "group", "det", "struct", "knob", "n_truth", "M", "tp", "tp64", "bytes", "ideal", "n"]
S9 = [(a, b) for a in (32, 128, 512) for b in (512, 2048, 8192)]


def fam_grid():
    g = [("D2p", D.d2_running, dict(Tb=a, Ts=b)) for a, b in S9]
    g += [("R2w", D.per_page(D.d2_running_pageinit), dict(Tb=a, Ts=b)) for a, b in S9]
    g += [("RB", D.per_page(D.d2_running_revstart), dict(Tb=a, Ts=b)) for a, b in S9]
    g += [(f"G{L}", D.lookback(D.d2_running_pagestart, L), dict(Tb=a, Ts=b)) for L in (1, 2) for a, b in S9]
    return g


def score(rows, Pv, tr, det, sname, z, s, kind, kw, truth, n_s, ideal, paged):
    knobs = D.KGRID if kind == "k" else D.RGRID
    ext = kw.get("sta", 0)
    for kb in knobs:
        off = kb if kind == "k" else 1 + (kb - 1) / 2
        pos = (core.events_paged(z, s, kb, off, ext, tr["dmerge"], P=Pv) if paged
               else core.events(z, s, kb, off, ext, tr["dmerge"]))
        pos = pos[pos >= A0] - A0
        rows.append([Pv, tr["sig"], tr["tid"], tr["group"], det, sname, float(kb), len(truth), len(pos),
                     core.match(pos, truth, tr["tol"]), core.match(pos, truth, 64), core.nbytes(pos, n_s), ideal, n_s])


def run_trial(tr):
    y = golden.filter_y(tr["x"], tr["h"], 0, len(tr["x"]) // x52.P).astype(float)
    n = len(y)
    truth = tr["truth"][tr["truth"] >= A0] - A0
    n_s = n - A0
    ideal = core.ideal_bytes(truth, n_s)
    rows = []
    for det, fn, kw in [x for x in D.grid() if x[0] == "D2"]:          # stateful: independent of P
        z, s, kind = fn(y, **kw)
        score(rows, 0, tr, det, D.sname(det, kw), z, s, kind, kw, truth, n_s, ideal, False)
    for Pv in PS:
        D.P = Pv                                                         # read at call time by per_page / lookback
        for det, fn, kw in fam_grid():
            z, s, kind = fn(y, **kw)
            score(rows, Pv, tr, det, D.sname(det, kw), z, s, kind, kw, truth, n_s, ideal, True)
    D.P = 2048
    return rows


def run():
    trs = [t for u in UNITS for t in x55.unit_trials(u)]
    with Pool(JOBS) as pool:
        out = pool.map(run_trial, trs, chunksize=1)
    with gzip.open(CURVES, "wt", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(COLS)
        for r in out:
            w.writerows(r)


def main():
    if "--analyse" not in _s.argv:
        run()
    df = pd.read_csv(CURVES, dtype={"group": str})
    ref = df[df.P == 0]
    Gr = x52.group_pooled(ref)
    rec = lambda G, d: np.array([np.nan if r is None else r.recall for r in x55.held_out(G, d, x55.budget).values()])
    r0 = rec(Gr, "D2")
    L = ["# X56: page size versus the page-local loss on BirdVox (2026-11-30, mechanism test)", "",
         "Same 360 segments as X55; page size swept in the software model; scored from sample 32,768; held-out recall at "
         "a budget of 10 x the true-event bytes, knob chosen leaving one unit out; difference to the stateful running "
         f"mean per unit (mean, 95 % t). Stateful recall (independent of P): {np.nanmean(r0):.3f}.", "",
         "| P (samples) | page (ms) | " + " | ".join(NAMES[f] for f in FAMS) + " |", "|---|---|" + "---|" * len(FAMS)]
    diffs = {}
    for Pv in PS:
        G = x52.group_pooled(df[df.P == Pv])
        cells = []
        for f in FAMS:
            d = rec(G, f) - r0
            diffs[(Pv, f)] = d
            m, lo, hi, _ = tint(d)
            cells.append(f"{m:+.3f} ({lo:+.3f} to {hi:+.3f})")
        L.append(f"| {Pv:,} | {Pv / 24:.0f} | " + " | ".join(cells) + " |")
    means = [np.nanmean(diffs[(Pv, "R2w")]) for Pv in PS]
    mono = all(b >= a for a, b in zip(means, means[1:]))
    m, lo, hi, _ = tint(diffs[(8192, "R2w")] - diffs[(1024, "R2w")])
    verdict = "mechanism supported" if (mono and lo > 0) else "mechanism contradicted" if hi < 0 else "inconclusive"
    L += ["", "## Decision (prediction fixed before running)", "",
          f"- Page-local difference by P: " + ", ".join(f"{Pv:,}: {v:+.3f}" for Pv, v in zip(PS, means))
          + f"; monotone increase: {'yes' if mono else 'no'}",
          f"- (P = 8,192) minus (P = 1,024) page-local difference: {m:+.3f} ({lo:+.3f} to {hi:+.3f}) -> **M1: {verdict}**"
          + (" (interval excludes 0 but the four means are not monotone)" if (lo > 0 and not mono) else "")]
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X56_page_size.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
