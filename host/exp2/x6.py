"""X6: one-page query vs whole-log query consistency, with warm-up w pages (SPEC v2.1, X6).

    cd host && python exp2/x6.py

Operating point per detector: the (structure, knob) chosen most often by the shared-knob byte-budget
selection (results/X2_loso_R95.csv, mode rho2). A one-page query of page j reads pages j-w .. j
(filter and detector state start at page j-w) and keeps the events inside page j. A page agrees when
its event positions equal those of the whole-log query. Pages with j < w are skipped for that w.
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _jobs import JOBS  # noqa: E402  (2 processes max)


import sys
from collections import Counter
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "host"))
sys.path.insert(0, str(HERE))
from isp import defs, golden  # noqa: E402
import core  # noqa: E402
import dets as D  # noqa: E402
import trials as T  # noqa: E402

P = defs.PAGE_SAMPLES
OPS = {}


def ops():
    lo = pd.read_csv(ROOT / "results" / "X2_loso_R95.csv", dtype={"group": str})
    lo = lo[(lo["mode"] == "rho2") & lo.feasible]
    out = {}
    for det, d in lo.groupby("det"):
        (st, kb), _ = Counter(zip(d.struct, d.knob)).most_common(1)[0]
        out[det] = (st, float(kb))
    return out


def run_det(y, det, st, kb, dmerge):
    for dd, fn, kw in D.grid():
        if dd == det and D.sname(dd, kw) == st:
            z, s, kind = fn(y, **kw)
            off = kb if kind == "k" else 1 + (kb - 1) / 2
            return core.events(z, s, kb, off, kw.get("sta", 0), dmerge)
    raise KeyError(st)


def trial(args):
    tr, ops_ = args
    x, h = tr["x"], tr["h"]
    npg = len(x) // P
    yall = golden.filter_y(x, h, 0, npg).astype(float)
    rows = []
    for det, (st, kb) in ops_.items():
        whole = run_det(yall, det, st, kb, tr["dmerge"])
        wp = [set(whole[(whole >= j * P) & (whole < (j + 1) * P)].tolist()) for j in range(npg)]
        for fh in (0, 1):
            for w in (0, 1, 2):
                agree = tot = 0
                for j in range(w, npg):
                    a = (j - w) * P
                    if fh and a > 0:                     # 15 samples of filter history before the query
                        xs = np.asarray(x[a - 15:(j + 1) * P], np.int64)
                        acc = np.convolve(xs, np.asarray(h, np.int64))[:len(xs)] >> 15
                        y = acc[15:].astype(float)
                    else:
                        y = golden.filter_y(x, h, j - w, w + 1).astype(float)
                    ev = run_det(y, det, st, kb, tr["dmerge"]) + a
                    mine = set(ev[ev >= j * P].tolist())
                    agree += mine == wp[j]
                    tot += 1
                rows.append((tr["sig"], tr["tid"], tr["group"], det, st, kb, fh, w, agree, tot))
    return rows


def main():
    o = ops()
    trs = [t for t in T.all_trials() if not t["curve_only"]]
    with Pool(JOBS) as pool:
        out = pool.map(trial, [(t, o) for t in trs], chunksize=1)
    df = pd.DataFrame([r for x in out for r in x], columns=["signal", "trial", "group", "det", "struct", "knob", "fir_hist", "w", "agree", "pages"])
    df.to_csv(ROOT / "results" / "X6_consistency.csv", index=False)
    df["frac"] = df.agree / df.pages
    g = (df.groupby(["det", "fir_hist", "w", "signal", "group"]).frac.mean().groupby(["det", "fir_hist", "w", "signal"]).mean()
         .groupby(["det", "fir_hist", "w"]).mean().unstack(["fir_hist", "w"]))
    L = ["# X6 one-page vs whole-log consistency (fraction of pages with identical events; trial -> group -> signal mean)", "",
         "fir_hist = 1: the query also reads the 15 samples before it so the shared 16-tap filter starts warm (30 bytes);",
         "w = detector warm-up pages read before the queried page.", "",
         "| detector | structure, knob | w=0 | w=1 | w=2 | w=0 + FIR hist | w=1 + FIR hist | w=2 + FIR hist |", "|---|---|---|---|---|---|---|---|"]
    for det in ["D1", "D2", "D3", "D4", "D5", "D6", "P", "A1", "A2"]:
        if det in g.index:
            L.append(f"| {det} | {o[det][0]}, {o[det][1]} | " + " | ".join(f"{100 * g.loc[det, (fh, w)]:.1f} %" for fh in (0, 1) for w in (0, 1, 2)) + " |")
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X6_consistency.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
