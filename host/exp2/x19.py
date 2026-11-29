"""X19: page agreement on the bit-exact reference model (SPEC/experiments.md X19, 2026-11-29).

X6b computed the one-page vs whole-log check with the float detector model. Here both sides use the integer
pipeline of host/isp/golden.py (Q1.15 filter, ROBUST baseline selection, tau, page-scoped events, FIFO cap):
  whole log : filter from the log start, events of every page
  one page  : the page plus its 15 preceding samples (the H read), filter over those, events of that page
Same trials and PACT operating point as X6b. events_from_y repeats golden.detect_fast after its filter step and is
checked against golden.detect on every trial that fits the emulated flash.

    cd host && python exp2/x19.py      # -> results/X19_golden_agreement.md
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _jobs import JOBS  # noqa: E402  (2 processes max)

from multiprocessing import Pool

import numpy as np

import trials as T  # noqa: E402
import x6  # noqa: E402
from x6 import P, ROOT, golden  # noqa: E402
from isp import defs  # noqa: E402

assert defs.PAGE_SCOPED_EVENTS == 1


def events_from_y(y, K):
    """golden.detect_fast (ROBUST) after the filter: per-page events [(page, pos, peak)] for an int64 y."""
    npages = len(y) // P
    d, _, taus, _, _ = golden._robust_fast(y.copy(), K, npages)
    above = d > np.repeat(np.array(taus, dtype=np.int64), P)
    out = []
    for j in range(npages):
        a0 = j * P
        ab = above[a0:a0 + P]
        e_ = np.diff(np.concatenate(([0], ab.astype(np.int8), [0])))
        starts, ends = np.flatnonzero(e_ == 1) + a0, np.flatnonzero(e_ == -1) + a0
        ev, flush = [], None
        for s, e in zip(starts, ends):
            p = int(s + np.argmax(d[s:e]))
            if e == a0 + P:
                flush = (p, int(d[p]))
            else:
                ev.append((p, int(d[p])))
        ev = ev[:defs.FIFO_DEPTH] + ([flush] if flush else [])
        out += [(j, p, k) for p, k in ev]
    return out


def filt(xs, h):
    acc = np.convolve(np.asarray(xs, np.int64), np.asarray(h, np.int64))[:len(xs)]
    return acc >> 15


def trial(args):
    tr, K = args
    x, h = tr["x"], tr["h"]
    npg = len(x) // P
    whole = events_from_y(filt(x[:npg * P], h), K)
    selfcheck = None
    if npg <= defs.FLASH_PAGES:
        g = golden.detect(x, h, defs.MODE_ROBUST, K=K, npages=npg)
        selfcheck = sorted(g.events) == sorted(whole)
    by = {}
    for j, p, k in whole:
        by.setdefault(j, set()).add((p, k))
    agree = 0
    for j in range(npg):
        lo = max(0, j * P - 15)
        y = filt(x[lo:(j + 1) * P], h)[j * P - lo:]
        mine = {(p + j * P, k) for _, p, k in events_from_y(y, K)}
        agree += mine == by.get(j, set())
    return tr["sig"], tr["tid"], tr["group"], agree, npg, selfcheck


def main():
    st, kb = x6.ops()["P"]
    K = golden.k_to_K(kb)
    trs = [t for t in T.all_trials() if not t["curve_only"]]
    with Pool(JOBS) as pool:
        out = pool.map(trial, [(t, K) for t in trs], chunksize=1)
    pages = sum(o[4] for o in out)
    agree = sum(o[3] for o in out)
    chk = [o[5] for o in out if o[5] is not None]
    bad = [(o[1], o[4] - o[3]) for o in out if o[3] != o[4]]
    L = ["# X19: one-page vs whole-log answers on the bit-exact reference model (2026-11-29)", "",
         f"PACT (ROBUST, k = {kb}, K = {K}), page-scoped events, FIFO cap {defs.FIFO_DEPTH}; one-page query = page + 15 preceding samples.", "",
         f"- pages that agree: **{agree:,} / {pages:,}**",
         f"- trials: {len(out)}; trials that differ: {len(bad)} {bad[:10]}",
         f"- self-check (events_from_y == golden.detect on trials within {defs.FLASH_PAGES} pages): {sum(chk)} / {len(chk)}"]
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X19_golden_agreement.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
