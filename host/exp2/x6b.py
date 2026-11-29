"""X6b: X6 with page-scoped events (dev re-measurement, 2026-11-29).

X6 extracted whole-log events with runs and merges that cross page boundaries, so a page-local detector
could disagree at page edges (P 98.8 %). The hardware extracts events page by page. X6b uses the same
definition on both sides: events are extracted within each page (runs cut at the page boundary, merging
only inside the page). Everything else is X6: same trials, same 16-tap front-end for every detector,
same operating points (results/X2_loso_R95.csv), warm-up w pages, optional 15-sample FIR history.

Expectation written before the run: a page-local detector (P, A1) with FIR history reaches 100.0 % at w = 0.
If it does not, the difference is investigated before any "exact" claim is made.

    cd host && python exp2/x6b.py      # -> results/X6b_consistency.csv, X6b_consistency.md
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _jobs import JOBS  # noqa: E402  (2 processes max)

from multiprocessing import Pool

import numpy as np
import pandas as pd

import core  # noqa: E402
import dets as D  # noqa: E402
import trials as T  # noqa: E402
import x6  # noqa: E402
from x6 import P, ROOT, golden  # noqa: E402


def page_events(y, det, st, kb, dmerge, a, pages):
    """Detector over the whole read y (state from all of it), events extracted per page for `pages`."""
    for dd, fn, kw in D.grid():
        if dd == det and D.sname(dd, kw) == st:
            z, s, kind = fn(y, **kw)
            off = kb if kind == "k" else 1 + (kb - 1) / 2
            out = {}
            for j in pages:
                lo, hi = j * P - a, (j + 1) * P - a
                ev = core.events(z[lo:hi], s[lo:hi], kb, off, 0, dmerge)
                out[j] = set((ev + j * P).tolist())
            return out
    raise KeyError(st)


def trial(args):
    tr, ops_ = args
    x, h = tr["x"], tr["h"]
    npg = len(x) // P
    yall = golden.filter_y(x, h, 0, npg).astype(float)
    rows = []
    for det, (st, kb) in ops_.items():
        wp = page_events(yall, det, st, kb, tr["dmerge"], 0, range(npg))
        for fh in (0, 1):
            for w in (0, 1, 2):
                agree = tot = 0
                for j in range(w, npg):
                    a = (j - w) * P
                    if fh and a > 0:
                        xs = np.asarray(x[a - 15:(j + 1) * P], np.int64)
                        acc = np.convolve(xs, np.asarray(h, np.int64))[:len(xs)] >> 15
                        y = acc[15:].astype(float)
                    else:
                        y = golden.filter_y(x, h, j - w, w + 1).astype(float)
                    mine = page_events(y, det, st, kb, tr["dmerge"], a, [j])[j]
                    agree += mine == wp[j]
                    tot += 1
                rows.append((tr["sig"], tr["tid"], tr["group"], det, st, kb, fh, w, agree, tot))
    return rows


def main():
    o = x6.ops()
    trs = [t for t in T.all_trials() if not t["curve_only"]]
    with Pool(JOBS) as pool:
        out = pool.map(trial, [(t, o) for t in trs], chunksize=1)
    df = pd.DataFrame([r for x_ in out for r in x_], columns=["signal", "trial", "group", "det", "struct", "knob", "fir_hist", "w", "agree", "pages"])
    df.to_csv(ROOT / "results" / "X6b_consistency.csv", index=False)
    df["frac"] = df.agree / df.pages
    g = (df.groupby(["det", "fir_hist", "w", "signal", "group"]).frac.mean().groupby(["det", "fir_hist", "w", "signal"]).mean()
         .groupby(["det", "fir_hist", "w"]).mean().unstack(["fir_hist", "w"]))
    mn = df[(df.fir_hist == 1) & (df.w == 0)].groupby("det").frac.min()
    L = ["# X6b one-page vs whole-log consistency, page-scoped events (trial -> group -> signal mean)", "",
         "Events are extracted within each page on both sides (as the hardware does). Same front-end for all detectors.",
         "w = detector warm-up pages read before the queried page; FIR hist = 15 samples before the query.", "",
         "| detector | structure, knob | w=0 | w=1 | w=2 | w=0 + FIR hist | w=1 + FIR hist | w=2 + FIR hist | worst trial (w=0 + FIR) |",
         "|---|---|---|---|---|---|---|---|---|"]
    for det in ["D1", "D2", "D3", "D4", "D5", "D6", "P", "A1", "A2"]:
        if det in g.index:
            L.append(f"| {det} | {o[det][0]}, {o[det][1]} | " + " | ".join(f"{100 * g.loc[det, (fh, w)]:.1f} %" for fh in (0, 1) for w in (0, 1, 2))
                     + f" | {100 * mn[det]:.1f} % |")
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X6b_consistency.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
