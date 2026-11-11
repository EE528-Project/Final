"""Golden Model: bit-exact detection (SPEC/02-algorithm.md 2-5) and expected files (I8).

Two implementations that must agree:
    detect_slow  line-by-line copy of the 02-algorithm 5 pseudo-code (makes expected files)
    detect_fast  numpy, whole request at once (used by the host for HOST mode)

    cd host && python -m isp.golden --all
    cd host && python -m isp.golden --set STAT --mode ADAPTIVE --k 4 --npages 8
"""

import argparse
import math
from dataclasses import dataclass, field

import numpy as np

from . import defs
from .gen import load_set

MODE_NAMES = {defs.MODE_FIXED: "FIXED", defs.MODE_ADAPTIVE: "ADAPTIVE"}
STD_K = [2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0]
STD_NPAGES = [64, 8, 4, 1]


def k_to_K(k):
    """02-algorithm 3.4: K = round_half_up(k * sqrt(pi/2) * 256)."""
    K = int(math.floor(k * math.sqrt(math.pi / 2) * (1 << defs.K_FRAC_BITS) + 0.5))
    assert 1 <= K <= 0xFFFF
    return K


def tau_from_sum(SUM, K):
    """02-algorithm 3.3. Same formula as the firmware C function."""
    assert 0 <= SUM < (1 << 27), "SUM out of range"
    m = SUM >> defs.PAGE_SAMPLES_LOG2
    assert K * m < (1 << 31), "K*m out of range"
    return (K * m) >> defs.K_FRAC_BITS


@dataclass
class Result:
    events: list = field(default_factory=list)   # (page j, pos, peak) in report order
    pages: list = field(default_factory=list)    # dict(page, sum, tau, n_events, drop)

    @property
    def drop(self):
        return sum(p["drop"] for p in self.pages)


def _check_args(x, h, mode, K, tau, start_page, npages):
    assert len(h) == defs.NTAPS and sum(abs(v) for v in h) <= 32767
    assert mode in MODE_NAMES
    if mode == defs.MODE_ADAPTIVE:
        assert K is not None and 1 <= K <= 0xFFFF
    else:
        assert tau is not None and 0 <= tau < (1 << 31)
    assert 0 <= start_page and 1 <= npages and start_page + npages <= defs.FLASH_PAGES
    assert len(x) >= (start_page + npages) * defs.PAGE_SAMPLES


# ---------------------------------------------------------------- (a) slow

def detect_slow(x, h, mode, K=None, tau=None, start_page=0, npages=64):
    """02-algorithm 5, one sample at a time."""
    _check_args(x, h, mode, K, tau, start_page, npages)
    P = defs.PAGE_SAMPLES
    base = start_page * P
    xs = [int(v) for v in x[base:base + npages * P]]
    h = [int(v) for v in h]
    hist = [0] * (defs.NTAPS - 1)          # hist[0] = x[n-1], ..., hist[14] = x[n-15]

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
        SUM = 0
        for n in range(n0, n0 + P):
            SUM += abs(filt(h1, xs[n]))
        assert SUM < (1 << 27), "SUM out of range"
        t = tau_from_sum(SUM, K) if mode == defs.MODE_ADAPTIVE else tau
        ev = []
        for n in range(n0, n0 + P):
            y = filt(hist, xs[n])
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
        if j == npages - 1 and is_open:       # flush: after the limit, never dropped
            ev.append((pos, peak))
            is_open = False
        res.events += [(j, p, k) for p, k in ev]
        res.pages.append(dict(page=j, sum=SUM, tau=t, n_events=len(ev), drop=drop))
    return res


# ---------------------------------------------------------------- (b) fast

def filter_y(x, h, start_page=0, npages=64):
    """y[n] for the request (filter reset at request start), int64 array."""
    P = defs.PAGE_SAMPLES
    base = start_page * P
    xs = np.asarray(x[base:base + npages * P], dtype=np.int64)
    acc = np.convolve(xs, np.asarray(h, dtype=np.int64))[:len(xs)]
    assert np.all(np.abs(acc) < (1 << 30)), "acc out of range"
    return acc >> 15


def detect_fast(x, h, mode, K=None, tau=None, start_page=0, npages=64):
    _check_args(x, h, mode, K, tau, start_page, npages)
    P = defs.PAGE_SAMPLES
    y = filter_y(x, h, start_page, npages)
    sums = np.abs(y).reshape(npages, P).sum(axis=1)
    if mode == defs.MODE_ADAPTIVE:
        taus = [tau_from_sum(int(s), K) for s in sums]
    else:
        taus = [tau] * npages
    above = y > np.repeat(np.array(taus, dtype=np.int64), P)

    # runs of consecutive "above" samples: [start, end) ; end == len -> flush
    d = np.diff(np.concatenate(([0], above.astype(np.int8), [0])))
    starts = np.flatnonzero(d == 1)
    ends = np.flatnonzero(d == -1)
    L = len(y)
    per_page = [[] for _ in range(npages)]
    flush = None
    for s, e in zip(starts, ends):
        seg = y[s:e]
        p = int(s + np.argmax(seg))              # argmax = first max
        rec = (p, int(y[p]))
        if e == L:
            flush = rec
        else:
            per_page[e // P].append(rec)         # closes at sample e, in page e // P

    res = Result()
    for j in range(npages):
        ev = per_page[j]
        drop = max(0, len(ev) - defs.FIFO_DEPTH)
        ev = ev[:defs.FIFO_DEPTH]
        if j == npages - 1 and flush is not None:
            ev = ev + [flush]
        res.events += [(j, p, k) for p, k in ev]
        res.pages.append(dict(page=j, sum=int(sums[j]), tau=int(taus[j]),
                              n_events=len(ev), drop=drop))
    return res


detect = detect_fast


# ---------------------------------------------------------------- files (I8 3)

def param_tag(mode, K=None, tau=None):
    return f"K{K}" if mode == defs.MODE_ADAPTIVE else f"T{tau}"


def expected_name(mode, K=None, tau=None, start_page=0, npages=64):
    return f"expected_{MODE_NAMES[mode]}_{param_tag(mode, K, tau)}_{start_page}_{npages}"


def write_expected(d, res, stem):
    (d / f"{stem}.csv").write_text(
        "page,pos,peak\n" + "".join(f"{j},{p},{k}\n" for j, p, k in res.events))
    (d / f"{stem}_pages.csv").write_text(
        "page,sum,tau,n_events,drop\n" + "".join(
            f"{r['page']},{r['sum']},{r['tau']},{r['n_events']},{r['drop']}\n"
            for r in res.pages))


def read_expected(path):
    """Read expected_*.csv -> list of (page, pos, peak)."""
    lines = path.read_text().strip().splitlines()[1:]
    return [tuple(int(v) for v in l.split(",")) for l in lines]


def standard_settings(meta):
    """I8 2: list of (mode, K, tau, start_page, npages)."""
    out = []
    for npg in STD_NPAGES:
        for k in STD_K:
            out.append((defs.MODE_ADAPTIVE, k_to_K(k), None, 0, npg))
        out.append((defs.MODE_FIXED, None, meta["tau_fixed"], 0, npg))
    return out


# Extra vectors outside I8 2: FIXED tau = 0 gives hundreds of events per page,
# so the FIFO limit and drop count (02-algorithm 4.3) get exercised.
EXTRA_SETTINGS = [(defs.MODE_FIXED, None, 0, 0, 1), (defs.MODE_FIXED, None, 0, 0, 4)]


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
    ap.add_argument("--mode", choices=["FIXED", "ADAPTIVE"], default="ADAPTIVE")
    ap.add_argument("--k", type=float, default=4.0)
    ap.add_argument("--tau", type=int, help="FIXED tau (default: meta tau_fixed)")
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--npages", type=int, default=64)
    a = ap.parse_args()
    if a.all:
        write_all()
        return
    x, h, _, meta = load_set(a.set)
    if a.mode == "ADAPTIVE":
        res = detect_slow(x, h, defs.MODE_ADAPTIVE, K=k_to_K(a.k), start_page=a.start, npages=a.npages)
    else:
        t = meta["tau_fixed"] if a.tau is None else a.tau
        res = detect_slow(x, h, defs.MODE_FIXED, tau=t, start_page=a.start, npages=a.npages)
    print("page,pos,peak")
    for e in res.events:
        print(*e, sep=",")
    print(f"# events {len(res.events)}, drop {res.drop}")


if __name__ == "__main__":
    main()
