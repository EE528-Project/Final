"""Golden Model: bit-exact detection (SPEC/02-algorithm.md 2-5) and expected files (I8).

Two implementations that must agree:
    detect_slow  line-by-line copy of the 02-algorithm 5 pseudo-code (makes expected files)
    detect_fast  numpy, whole request at once (used by the host for HOST mode)

Modes: FIXED, ADAPTIVE, ROBUST (V9, 02-algorithm 3.5: per-page location candidates,
the one with the smallest sum |y - L| sets tau, events on d = y - L).

    cd host && python -m isp.golden --all
    cd host && python -m isp.golden --set STAT --mode ADAPTIVE --k 4 --npages 8
    cd host && python -m isp.golden --set STAT --mode ROBUST --k 4 --npages 8
"""

import argparse
import math
from dataclasses import dataclass, field

import numpy as np

from . import defs
from .gen import load_set

MODE_NAMES = {defs.MODE_FIXED: "FIXED", defs.MODE_ADAPTIVE: "ADAPTIVE",
              defs.MODE_ROBUST: "ROBUST"}
K_MODES = (defs.MODE_ADAPTIVE, defs.MODE_ROBUST)        # modes that take K (I1 3)
STD_K = [2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0]
STD_NPAGES = [64, 8, 4, 1]


def k_to_K(k):
    """02-algorithm 3.4: K = round_half_up(k * sqrt(pi/2) * 256)."""
    K = int(math.floor(k * math.sqrt(math.pi / 2) * (1 << defs.K_FRAC_BITS) + 0.5))
    assert 1 <= K <= 0xFFFF
    return K


def tau_from_sum(SUM, K, mode=defs.MODE_ADAPTIVE):
    """02-algorithm 3.3. Same formula as the firmware C function (uint32 multiply).
    ADAPTIVE: SUM = sum |y|      -> m <= 32767, K*m < 2^31
    ROBUST:   SUM = S_c* (3.5)   -> m <= 65534, K*m < 2^32"""
    assert 0 <= SUM < (1 << 27), "SUM out of range"
    m = SUM >> defs.PAGE_SAMPLES_LOG2
    assert K * m < (1 << (32 if mode == defs.MODE_ROBUST else 31)), "K*m out of range"
    return (K * m) >> defs.K_FRAC_BITS


# ---------------------------------------------------------------- ROBUST (3.5)

BLK = 1 << defs.V9_BLK_LOG2               # 128 samples per block, V9_NBLK = 16 per page
SCALES = ((4, 2), (2, 1), (1, 0))         # (r, log2 r): blocks of 512, 256, 128 samples
GUARD = (-2, -1, 1, 2)                    # neighbours used for loc_r[i]; i itself is not
PAGE_COLS = ["page", "sum", "tau", "n_events", "drop"]
ROBUST_COLS = ["cand"] + [f"s{c}" for c in range(defs.V9_NCAND)]


def med(v):
    """Middle value (odd count), the two middle values summed >> 1 (even count)."""
    s = sorted(v)
    m = len(s)
    return s[m // 2] if m % 2 else (s[m // 2 - 1] + s[m // 2]) >> 1


def robust_locations(B):
    """16 block sums B[b] of one page -> L[c][b], c = 0 .. 4 (3.5)."""
    nb = defs.V9_NBLK
    assert len(B) == nb
    loc = {}
    for r, q in SCALES:
        n = nb // r
        M = [sum(B[r * i:r * i + r]) >> (defs.V9_BLK_LOG2 + q) for i in range(n)]
        loc[r] = [med([M[i + d] for d in GUARD if 0 <= i + d < n]) for i in range(n)]
        if r == 1:
            P = med(M)
    return [[0] * nb,
            [P] * nb,
            [loc[4][b >> 2] for b in range(nb)],
            [loc[2][b >> 1] for b in range(nb)],
            [loc[1][b] for b in range(nb)]]


def robust_select(S):
    """c* = the smallest c with S[c] = min(S)."""
    best = 0
    for c in range(1, defs.V9_NCAND):
        if S[c] < S[best]:
            best = c
    return best


@dataclass
class Result:
    events: list = field(default_factory=list)   # (page j, pos, peak) in report order
    pages: list = field(default_factory=list)    # dict(page, sum, tau, n_events, drop
                                                 #      [, cand, s0 .. s4 for ROBUST])
    blocks: list = field(default_factory=list)   # ROBUST: B[0..15] per page

    @property
    def drop(self):
        return sum(p["drop"] for p in self.pages)


def _check_args(x, h, mode, K, tau, start_page, npages):
    assert len(h) == defs.NTAPS and sum(abs(v) for v in h) <= 32767
    assert mode in MODE_NAMES
    if mode in K_MODES:
        assert K is not None and 1 <= K <= 0xFFFF
    else:
        assert tau is not None and 0 <= tau < (1 << 31)
    assert 0 <= start_page and 1 <= npages and start_page + npages <= defs.FLASH_PAGES
    assert len(x) >= (start_page + npages) * defs.PAGE_SAMPLES


# ---------------------------------------------------------------- (a) slow

def detect_slow(x, h, mode, K=None, tau=None, start_page=0, npages=64, history=False):
    """02-algorithm 5, one sample at a time. history=True (v3, request flag DETECT_FLAG_HISTORY): the filter starts
    from the NTAPS - 1 samples before start_page instead of zeros (exact one-page answers)."""
    _check_args(x, h, mode, K, tau, start_page, npages)
    P = defs.PAGE_SAMPLES
    base = start_page * P
    xs = [int(v) for v in x[base:base + npages * P]]
    h = [int(v) for v in h]
    hist = [0] * (defs.NTAPS - 1)          # hist[0] = x[n-1], ..., hist[14] = x[n-15]
    if history and base > 0:
        hist = [int(x[base - 1 - k]) for k in range(defs.NTAPS - 1)]

    def filt(hist, xn):
        acc = h[0] * xn
        for i in range(1, defs.NTAPS):
            acc += h[i] * hist[i - 1]
        assert -(1 << 30) < acc < (1 << 30), "acc out of range"
        hist.insert(0, xn)
        hist.pop()
        return acc >> 15

    res = Result()
    is_open, pos, peak = False, 0, 0
    for j in range(npages):
        n0 = j * P
        # pass 1 statistics from the filter state at the start of page j
        h1 = list(hist)
        ys = [filt(h1, xs[n]) for n in range(n0, n0 + P)]
        SUM = sum(abs(v) for v in ys)
        assert SUM < (1 << 27), "SUM out of range"
        L = [0] * defs.V9_NBLK                  # location per block: 0 unless ROBUST
        extra = {}
        if mode == defs.MODE_ROBUST:
            B = [sum(ys[b * BLK:(b + 1) * BLK]) for b in range(defs.V9_NBLK)]
            Lc = robust_locations(B)
            S = [sum(abs(ys[k] - Lc[c][k >> defs.V9_BLK_LOG2]) for k in range(P))
                 for c in range(defs.V9_NCAND)]
            c = robust_select(S)
            L = Lc[c]
            t = tau_from_sum(S[c], K, mode)
            res.blocks.append(B)
            extra = dict(zip(ROBUST_COLS, [c] + S))
            SUM = S[c]                          # the sum tau came from (I8 3)
        elif mode == defs.MODE_ADAPTIVE:
            t = tau_from_sum(SUM, K)
        else:
            t = tau
        ev = []
        for n in range(n0, n0 + P):
            y = filt(hist, xs[n]) - L[(n - n0) >> defs.V9_BLK_LOG2]   # ROBUST: d[n]
            if y > t:
                if not is_open:
                    is_open, pos, peak = True, n, y
                elif y > peak:
                    pos, peak = n, y
            elif is_open:
                ev.append((pos, peak))
                is_open = False
        drop = max(0, len(ev) - defs.FIFO_DEPTH)
        ev = ev[:defs.FIFO_DEPTH]
        if (defs.PAGE_SCOPED_EVENTS or j == npages - 1) and is_open:   # flush: after the limit, never dropped
            ev.append((pos, peak))
            is_open = False
        res.events += [(j, p, k) for p, k in ev]
        res.pages.append(dict(page=j, sum=SUM, tau=t, n_events=len(ev), drop=drop, **extra))
    return res


# ---------------------------------------------------------------- (b) fast

def filter_y(x, h, start_page=0, npages=64, history=False):
    """y[n] for the request, int64 array. Filter reset at request start, or (history=True, v3) started from the
    NTAPS - 1 samples before start_page."""
    P = defs.PAGE_SAMPLES
    base = start_page * P
    pre = min(base, defs.NTAPS - 1) if history else 0
    xs = np.asarray(x[base - pre:base + npages * P], dtype=np.int64)
    acc = np.convolve(xs, np.asarray(h, dtype=np.int64))[pre:len(xs)]
    assert np.all(np.abs(acc) < (1 << 30)), "acc out of range"
    return acc >> 15


def _robust_fast(y, K, npages):
    """ROBUST per page with numpy: d = y - L_c*[b], tau, page extras, block sums."""
    P = defs.PAGE_SAMPLES
    yb = y.reshape(npages, defs.V9_NBLK, BLK)
    Bs = yb.sum(axis=2)
    d = np.empty_like(y)
    sums, taus, extras, blocks = [], [], [], []
    for j in range(npages):
        B = [int(v) for v in Bs[j]]
        Lc = np.array(robust_locations(B), dtype=np.int64)              # 5 x 16
        S = [int(np.abs(yb[j] - Lc[c][:, None]).sum()) for c in range(defs.V9_NCAND)]
        c = robust_select(S)
        d[j * P:(j + 1) * P] = (yb[j] - Lc[c][:, None]).reshape(-1)
        sums.append(S[c])
        taus.append(tau_from_sum(S[c], K, defs.MODE_ROBUST))
        extras.append(dict(zip(ROBUST_COLS, [c] + S)))
        blocks.append(B)
    return d, sums, taus, extras, blocks


def detect_fast(x, h, mode, K=None, tau=None, start_page=0, npages=64, history=False):
    _check_args(x, h, mode, K, tau, start_page, npages)
    P = defs.PAGE_SAMPLES
    y = filter_y(x, h, start_page, npages, history)
    sums = [int(s) for s in np.abs(y).reshape(npages, P).sum(axis=1)]
    extras, blocks = [{}] * npages, []
    if mode == defs.MODE_ROBUST:
        y, sums, taus, extras, blocks = _robust_fast(y, K, npages)       # y -> d
    elif mode == defs.MODE_ADAPTIVE:
        taus = [tau_from_sum(s, K) for s in sums]
    else:
        taus = [tau] * npages
    above = y > np.repeat(np.array(taus, dtype=np.int64), P)

    # runs of consecutive "above" samples: [start, end) ; end == segment end -> flush.
    # PAGE_SCOPED_EVENTS: every page is its own segment (an open event closes at the page end);
    # otherwise the whole request is one segment (only the last page flushes).
    seg_len = P if defs.PAGE_SCOPED_EVENTS else len(y)
    per_page = [[] for _ in range(npages)]
    flushes = [None] * npages
    for a0 in range(0, len(y), seg_len):
        ab = above[a0:a0 + seg_len]
        d = np.diff(np.concatenate(([0], ab.astype(np.int8), [0])))
        starts = np.flatnonzero(d == 1) + a0
        ends = np.flatnonzero(d == -1) + a0
        for s, e in zip(starts, ends):
            seg = y[s:e]
            p = int(s + np.argmax(seg))          # argmax = first max
            rec = (p, int(y[p]))
            if e == a0 + len(ab):
                flushes[(e - 1) // P] = rec      # flushed at the end of the segment's last page
            else:
                per_page[e // P].append(rec)     # closes at sample e, in page e // P

    res = Result(blocks=blocks)
    for j in range(npages):
        ev = per_page[j]
        drop = max(0, len(ev) - defs.FIFO_DEPTH)
        ev = ev[:defs.FIFO_DEPTH]
        if flushes[j] is not None:
            ev = ev + [flushes[j]]
        res.events += [(j, p, k) for p, k in ev]
        res.pages.append(dict(page=j, sum=sums[j], tau=int(taus[j]),
                              n_events=len(ev), drop=drop, **extras[j]))
    return res


detect = detect_fast


# ---------------------------------------------------------------- files (I8 3)

def param_tag(mode, K=None, tau=None):
    return f"K{K}" if mode in K_MODES else f"T{tau}"


def expected_name(mode, K=None, tau=None, start_page=0, npages=64):
    return f"expected_{MODE_NAMES[mode]}_{param_tag(mode, K, tau)}_{start_page}_{npages}"


def write_expected(d, res, stem):
    (d / f"{stem}.csv").write_text(
        "page,pos,peak\n" + "".join(f"{j},{p},{k}\n" for j, p, k in res.events))
    cols = PAGE_COLS + (ROBUST_COLS if res.blocks else [])
    (d / f"{stem}_pages.csv").write_text(
        ",".join(cols) + "\n" + "".join(
            ",".join(str(r[c]) for c in cols) + "\n" for r in res.pages))
    if res.blocks:                                     # ROBUST: BSUM check for P3
        (d / f"{stem}_blocks.csv").write_text(
            "page," + ",".join(f"b{b}" for b in range(defs.V9_NBLK)) + "\n" + "".join(
                f"{j}," + ",".join(str(v) for v in B) + "\n"
                for j, B in enumerate(res.blocks)))


def read_expected(path):
    """Read expected_*.csv -> list of (page, pos, peak)."""
    lines = path.read_text().strip().splitlines()[1:]
    return [tuple(int(v) for v in l.split(",")) for l in lines]


def read_pages(path):
    """Read expected_*_pages.csv -> list of dicts (int values)."""
    head, *lines = path.read_text().strip().splitlines()
    cols = head.split(",")
    return [dict(zip(cols, (int(v) for v in l.split(",")))) for l in lines]


def standard_settings(meta):
    """I8 2: list of (mode, K, tau, start_page, npages)."""
    out = []
    for npg in STD_NPAGES:
        for k in STD_K:
            out.append((defs.MODE_ADAPTIVE, k_to_K(k), None, 0, npg))
        out.append((defs.MODE_FIXED, None, meta["tau_fixed"], 0, npg))
        for k in STD_K:
            out.append((defs.MODE_ROBUST, k_to_K(k), None, 0, npg))
    return out


# Extra vectors outside I8 2: FIXED tau = 0 and ROBUST K = 1 (tau about 0) give
# hundreds of events per page, so the FIFO limit and drop count (02-algorithm 4.3)
# get exercised.
EXTRA_SETTINGS = [(defs.MODE_FIXED, None, 0, 0, 1), (defs.MODE_FIXED, None, 0, 0, 4),
                  (defs.MODE_ROBUST, 1, None, 0, 1), (defs.MODE_ROBUST, 1, None, 0, 4)]


def write_all(sets=("STAT", "NONSTAT"), vdir=None):
    for name in sets:
        x, h, _, meta = load_set(name, vdir)
        d = (vdir or defs.VECTORS) / name
        for mode, K, tau, s, n in standard_settings(meta) + EXTRA_SETTINGS:
            stem = expected_name(mode, K, tau, s, n)
            res = detect_slow(x, h, mode, K, tau, s, n)
            write_expected(d, res, stem)
            print(f"{name}/{stem}: {len(res.events)} events, drop {res.drop}")


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--all", action="store_true", help="expected files for I8 standard settings")
    ap.add_argument("--set", default="STAT")
    ap.add_argument("--mode", choices=list(MODE_NAMES.values()), default="ADAPTIVE")
    ap.add_argument("--k", type=float, default=4.0)
    ap.add_argument("--tau", type=int, help="FIXED tau (default: meta tau_fixed)")
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--npages", type=int, default=64)
    a = ap.parse_args()
    if a.all:
        write_all()
        return
    x, h, _, meta = load_set(a.set)
    mode = {v: k for k, v in MODE_NAMES.items()}[a.mode]
    if mode in K_MODES:
        res = detect_slow(x, h, mode, K=k_to_K(a.k), start_page=a.start, npages=a.npages)
    else:
        t = meta["tau_fixed"] if a.tau is None else a.tau
        res = detect_slow(x, h, mode, tau=t, start_page=a.start, npages=a.npages)
    print("page,pos,peak")
    for e in res.events:
        print(*e, sep=",")
    print(f"# events {len(res.events)}, drop {res.drop}")


if __name__ == "__main__":
    main()
