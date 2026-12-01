"""Golden Model: bit-exact detection (SPEC/02-algorithm.md 2-5) and expected files (I8).

Two implementations that must agree:
    detect_slow  line-by-line copy of the 02-algorithm 5 pseudo-code (makes expected files)
    detect_fast  numpy, whole request at once (used by the host for HOST mode)

Modes: FIXED, ADAPTIVE, ROBUST (V9, 02-algorithm 3.5: per-page location candidates,
the one with the smallest sum |y - L| sets tau, events on d = y - L), RUNNING (v3, 02-algorithm 3.6:
page-restarted running mean in Q.16, per-sample tau; the request's tau field carries sb | ss << 8 | L << 12,
L > 0: lookback, 02-algorithm 3.6.1).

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
              defs.MODE_ROBUST: "ROBUST", defs.MODE_RUNNING: "RUNNING"}
K_MODES = (defs.MODE_ADAPTIVE, defs.MODE_ROBUST, defs.MODE_RUNNING)   # modes that take K (I1 3)
RM_F = defs.RM_FRAC_BITS


def rm_fields(tau):
    """RUNNING: the request's tau field -> (sb, ss, L) (I1 3; L = lookback pages, 02-algorithm 3.6.1). The
    backward-pass bit RM_TAU_REV (3.6.3) is read by rm_rev and needs L = 0."""
    S, LL = defs.RM_TAU_SS_LSB, defs.RM_TAU_L_LSB
    rev, t = bool(tau & defs.RM_TAU_REV), tau & ~defs.RM_TAU_REV
    sb, ss, L = t & ((1 << defs.RM_TAU_SA_LSB) - 1), (t >> S) & ((1 << (LL - S)) - 1), t >> LL
    assert sb <= defs.RM_SHIFT_MAX and ss <= defs.RM_SHIFT_MAX and 0 <= L <= defs.RM_L_MAX, "bad RUNNING tau field"
    assert not (rev and L), "backward-pass start needs L = 0"
    return sb, ss, L


def rm_sa(tau):
    """RUNNING: the STA shift sa in tau field bits [7:4] (02-algorithm 3.7, v4); 0 = running mean (3.6)."""
    sa = (tau >> defs.RM_TAU_SA_LSB) & ((1 << (defs.RM_TAU_SS_LSB - defs.RM_TAU_SA_LSB)) - 1)
    assert sa <= defs.RM_SHIFT_MAX
    return sa


def rm_rev(tau):
    """RUNNING: True when the tau field asks for the backward-pass start (02-algorithm 3.6.3)."""
    return bool(tau & defs.RM_TAU_REV)


def rm_shifts(tau):
    """RUNNING: the request's tau field -> (sb, ss) (I1 3)."""
    sb, ss, _ = rm_fields(tau)
    return sb, ss


def rm_tau_field(Tb, Ts):
    """RUNNING: time constants (powers of 2) -> tau field sb | ss << 8."""
    sb, ss = int(Tb).bit_length() - 1, int(Ts).bit_length() - 1
    assert (1 << sb) == Tb and (1 << ss) == Ts
    return sb | (ss << defs.RM_TAU_SS_LSB)


def rm_page_start(ys):
    """02-algorithm 3.6: page statistics -> (Sy, S1, Bm, Sd) at the page start."""
    sh = RM_F - defs.PAGE_SAMPLES_LOG2
    Sy = int(sum(int(v) for v in ys))
    m = Sy >> defs.PAGE_SAMPLES_LOG2
    S1 = int(sum(abs(int(v) - m) for v in ys))
    return Sy, S1, Sy << sh, S1 << sh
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
RM_COLS = ["rm_sy", "rm_s1"]                          # RUNNING (3.6): page sum of y, sum |y - m|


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
        if mode == defs.MODE_RUNNING:
            assert defs.PAGE_SCOPED_EVENTS, "RUNNING is defined for page-scoped events only"
            assert tau is not None and tau >= 0
            rm_fields(tau)
    else:
        assert tau is not None and 0 <= tau < (1 << 31)
    assert 0 <= start_page and 1 <= npages and start_page + npages <= defs.FLASH_PAGES
    assert len(x) >= (start_page + npages) * defs.PAGE_SAMPLES


# ---------------------------------------------------------------- (a) slow

def _filt(h, hist, xn):
    """02-algorithm 2: one filter output; hist[0] = x[n-1] ... hist[14] = x[n-15], updated in place."""
    acc = h[0] * xn
    for i in range(1, defs.NTAPS):
        acc += h[i] * hist[i - 1]
    assert -(1 << 30) < acc < (1 << 30), "acc out of range"
    hist.insert(0, xn)
    hist.pop()
    return acc >> 15


def _lookback_slow(x, h, K, tau, start_page, npages, history):
    """02-algorithm 3.6.1, one sample at a time: page a = start_page + j from a run that starts at s = max(0, a - L)
    with page s's statistics and keeps Bm, Sd up to page a; events and drops of pages s .. a - 1 are discarded."""
    P = defs.PAGE_SAMPLES
    sb, ss, L = rm_fields(tau)
    sa = rm_sa(tau)
    h = [int(v) for v in h]
    res = Result()
    for j in range(npages):
        a = start_page + j
        s = max(0, a - L)
        hist = [0] * (defs.NTAPS - 1)
        if history and s > 0:
            hist = [int(x[s * P - 1 - k]) for k in range(defs.NTAPS - 1)]
        is_open, pos, peak, ev = False, 0, 0, []
        for k in range(s, a + 1):
            xs = [int(v) for v in x[k * P:(k + 1) * P]]
            if k == s:                                  # page statistics from the filter state at page s
                h1 = list(hist)
                Sy, S1, Bm, Sd = rm_page_start([_filt(h, h1, v) for v in xs])
                As = Sd                                 # 3.7: short-average state starts with Sd
            if k == a:
                t = (K * (Sd >> 8)) >> 16               # threshold at the start of page a, for the record only
            for i, v in enumerate(xs):
                y = _filt(h, hist, v)
                Bm = Bm + (((y << RM_F) - Bm) >> sb)
                d = y - (Bm >> RM_F)
                Sd = Sd + (((abs(d) << RM_F) - Sd) >> ss)
                As = As + (((abs(d) << RM_F) - As) >> sa) if sa else As
                if k < a:                               # warm-up page: no events
                    continue
                tn = (K * (Sd >> 8)) >> 16
                n = j * P + i
                if sa:                                  # 3.7: compare v = As >> F, peak = v
                    d = As >> RM_F
                if d > tn:
                    if not is_open:
                        is_open, pos, peak = True, n, d
                    elif d > peak:
                        pos, peak = n, d
                elif is_open:
                    ev.append((pos, peak))
                    is_open = False
        drop = max(0, len(ev) - defs.FIFO_DEPTH)
        ev = ev[:defs.FIFO_DEPTH]
        if is_open:                                     # page-scoped: flushed at the page end, never dropped
            ev.append((pos, peak))
        res.events += [(j, p, k) for p, k in ev]
        res.pages.append(dict(page=j, sum=S1, tau=t, n_events=len(ev), drop=drop, rm_sy=Sy, rm_s1=S1))
    return res


def detect_slow(x, h, mode, K=None, tau=None, start_page=0, npages=64, history=False):
    """02-algorithm 5, one sample at a time. history=True (v3, request flag DETECT_FLAG_HISTORY): the filter starts
    from the NTAPS - 1 samples before start_page instead of zeros (exact one-page answers)."""
    _check_args(x, h, mode, K, tau, start_page, npages)
    if mode == defs.MODE_RUNNING and rm_fields(tau)[2]:
        return _lookback_slow(x, h, K, tau, start_page, npages, history)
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
        elif mode == defs.MODE_RUNNING:
            sb, ss = rm_shifts(tau)
            sa = rm_sa(tau)
            Sy, S1, Bm, Sd = rm_page_start(ys)
            As = Sd                                     # 3.7
            SUM = S1
            t = (K * (Sd >> 8)) >> 16                   # page-start value, for the record only
            extra = dict(rm_sy=Sy, rm_s1=S1)
            if rm_rev(tau):                             # 3.6.3: backward pass over the page, filter history 0
                hr = [0] * (defs.NTAPS - 1)
                for xn in reversed(xs[n0:n0 + P]):
                    yr = filt(hr, xn)
                    Bm = Bm + (((yr << RM_F) - Bm) >> sb)
                    dr = yr - (Bm >> RM_F)
                    Sd = Sd + (((abs(dr) << RM_F) - Sd) >> ss)
                    As = As + (((abs(dr) << RM_F) - As) >> sa) if sa else As
        else:
            t = tau
        ev = []
        for n in range(n0, n0 + P):
            y = filt(hist, xs[n]) - L[(n - n0) >> defs.V9_BLK_LOG2]   # ROBUST: d[n]
            if mode == defs.MODE_RUNNING:               # 3.6, line by line
                Bm = Bm + (((y << RM_F) - Bm) >> sb)
                d = y - (Bm >> RM_F)
                Sd = Sd + (((abs(d) << RM_F) - Sd) >> ss)
                tn = (K * (Sd >> 8)) >> 16              # X28b: the scale keeps 8 fraction bits
                if sa:                                  # 3.7: v = As >> F
                    As = As + (((abs(d) << RM_F) - As) >> sa)
                    d = As >> RM_F
                y, t_cmp = d, tn
            else:
                t_cmp = t
            if y > t_cmp:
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


def _reverse_pages(x, h, start_page, npages):
    """3.6.3: every requested page's raw samples reversed and filtered from a zero history -> (npages, P) int64."""
    P = defs.PAGE_SAMPLES
    xs = np.asarray(x[start_page * P:(start_page + npages) * P], np.int64).reshape(npages, P)[:, ::-1]
    hh = np.asarray(h, np.int64)
    out = np.empty((npages, P), np.int64)
    for j in range(npages):
        acc = np.convolve(xs[j], hh)[:P]
        assert np.all(np.abs(acc) < (1 << 30)), "acc out of range"
        out[j] = acc >> 15
    return out


def _running_fast(y, K, tau, npages, yrev=None):
    """RUNNING (3.6) for all pages at once: the recursion runs over the 2,048 positions, vectorised across pages.
    yrev (3.6.3): the reversed, zero-history filter output of every page; the backward pass runs before detection."""
    P = defs.PAGE_SAMPLES
    sb, ss = rm_shifts(tau)
    sa = rm_sa(tau)
    yp = y.reshape(npages, P).astype(np.int64)
    sh = RM_F - defs.PAGE_SAMPLES_LOG2
    Sy = yp.sum(axis=1)
    m = Sy >> defs.PAGE_SAMPLES_LOG2
    S1 = np.abs(yp - m[:, None]).sum(axis=1)
    Bm, Sd = Sy << sh, S1 << sh
    As = Sd.copy()                                      # 3.7
    d = np.empty_like(yp)
    th = np.empty_like(yp)
    taus = [int(v) for v in (K * (Sd >> 8)) >> 16]
    if yrev is not None:                                # 3.6.3: backward pass from the page statistics
        for i in range(P):
            Bm = Bm + (((yrev[:, i] << RM_F) - Bm) >> sb)
            ar = np.abs(yrev[:, i] - (Bm >> RM_F))
            Sd = Sd + (((ar << RM_F) - Sd) >> ss)
            if sa:
                As = As + (((ar << RM_F) - As) >> sa)
    for i in range(P):
        Bm = Bm + (((yp[:, i] << RM_F) - Bm) >> sb)
        d[:, i] = yp[:, i] - (Bm >> RM_F)
        Sd = Sd + (((np.abs(d[:, i]) << RM_F) - Sd) >> ss)
        th[:, i] = (K * (Sd >> 8)) >> 16
        if sa:                                          # 3.7: v = As >> F replaces d
            As = As + (((np.abs(d[:, i]) << RM_F) - As) >> sa)
            d[:, i] = As >> RM_F
    extras = [dict(rm_sy=int(a), rm_s1=int(b)) for a, b in zip(Sy, S1)]
    return d.reshape(-1), th.reshape(-1), [int(v) for v in S1], taus, extras


def _running_lookback_fast(x, h, K, tau, start_page, npages, history):
    """RUNNING with lookback L > 0 (3.6.1), vectorised across the requested pages: row j holds pages s_j .. a_j
    (right-aligned, own filter start), warm-up slots advance Bm, Sd only where the row has started."""
    P = defs.PAGE_SAMPLES
    sb, ss, L = rm_fields(tau)
    sa = rm_sa(tau)
    sh = RM_F - defs.PAGE_SAMPLES_LOG2
    a = start_page + np.arange(npages)
    s = np.maximum(a - L, 0)
    nw = a - s
    W = int(nw.max())
    Y = np.zeros((npages, (W + 1) * P), np.int64)
    for j in range(npages):
        Y[j, (W - nw[j]) * P:] = filter_y(x, h, int(s[j]), int(nw[j]) + 1, history)
    first = np.stack([Y[j, (W - nw[j]) * P:(W - nw[j] + 1) * P] for j in range(npages)])
    Sy = first.sum(axis=1)
    m = Sy >> defs.PAGE_SAMPLES_LOG2
    S1 = np.abs(first - m[:, None]).sum(axis=1)
    Bm, Sd = Sy << sh, S1 << sh
    As = Sd.copy()                                      # 3.7
    for k in range(W):
        act = k >= (W - nw)
        if not act.any():
            continue
        for i in range(P):
            yy = Y[:, k * P + i]
            Bn = Bm + (((yy << RM_F) - Bm) >> sb)
            dd = np.abs(yy - (Bn >> RM_F))
            Sn = Sd + (((dd << RM_F) - Sd) >> ss)
            if sa:
                As = np.where(act, As + (((dd << RM_F) - As) >> sa), As)
            Bm = np.where(act, Bn, Bm)
            Sd = np.where(act, Sn, Sd)
    taus = [int(v) for v in (K * (Sd >> 8)) >> 16]
    yp = Y[:, W * P:]
    d = np.empty_like(yp)
    th = np.empty_like(yp)
    for i in range(P):
        Bm = Bm + (((yp[:, i] << RM_F) - Bm) >> sb)
        d[:, i] = yp[:, i] - (Bm >> RM_F)
        Sd = Sd + (((np.abs(d[:, i]) << RM_F) - Sd) >> ss)
        th[:, i] = (K * (Sd >> 8)) >> 16
        if sa:                                          # 3.7
            As = As + (((np.abs(d[:, i]) << RM_F) - As) >> sa)
            d[:, i] = As >> RM_F
    extras = [dict(rm_sy=int(u), rm_s1=int(v)) for u, v in zip(Sy, S1)]
    return d.reshape(-1), th.reshape(-1), [int(v) for v in S1], taus, extras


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
    thr = None
    if mode == defs.MODE_ROBUST:
        y, sums, taus, extras, blocks = _robust_fast(y, K, npages)       # y -> d
    elif mode == defs.MODE_ADAPTIVE:
        taus = [tau_from_sum(s, K) for s in sums]
    elif mode == defs.MODE_RUNNING and rm_fields(tau)[2]:               # 3.6.1 lookback: own filter runs
        y, thr, sums, taus, extras = _running_lookback_fast(x, h, K, tau, start_page, npages, history)
    elif mode == defs.MODE_RUNNING:
        yrev = _reverse_pages(x, h, start_page, npages) if rm_rev(tau) else None   # 3.6.3
        y, thr, sums, taus, extras = _running_fast(y, K, tau, npages, yrev)       # y -> d, per-sample tau
    else:
        taus = [tau] * npages
    if thr is None:
        thr = np.repeat(np.array(taus, dtype=np.int64), P)
    above = y > thr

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
    if mode == defs.MODE_RUNNING:
        return f"K{K}S{tau}"
    return f"K{K}" if mode in K_MODES else f"T{tau}"


def expected_name(mode, K=None, tau=None, start_page=0, npages=64, history=False):
    return f"expected_{MODE_NAMES[mode]}_{param_tag(mode, K, tau)}{'H' if history else ''}_{start_page}_{npages}"


def write_expected(d, res, stem):
    (d / f"{stem}.csv").write_text(
        "page,pos,peak\n" + "".join(f"{j},{p},{k}\n" for j, p, k in res.events))
    cols = PAGE_COLS + (ROBUST_COLS if res.blocks else []) + (RM_COLS if res.pages and "rm_sy" in res.pages[0] else [])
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
                  (defs.MODE_ROBUST, 1, None, 0, 1), (defs.MODE_ROBUST, 1, None, 0, 4),
                  # v3 RUNNING (3.6): the knob grid's corners and the middle, K = 1 for the drop path
                  (defs.MODE_RUNNING, 1283, 7 | (11 << 8), 0, 64), (defs.MODE_RUNNING, 642, 5 | (9 << 8), 0, 64),
                  (defs.MODE_RUNNING, 1604, 9 | (13 << 8), 0, 8), (defs.MODE_RUNNING, 1, 7 | (11 << 8), 0, 4),
                  # v3 RUNNING lookback (3.6.1, Q29): L = 1, 2 from inside the log, K = 1 near the log start (drops),
                  # and L = 15 from page 0 (one KEEP run: the accelerator testbench's case)
                  (defs.MODE_RUNNING, 1283, 7 | (11 << 8) | (1 << 12), 8, 8),
                  (defs.MODE_RUNNING, 642, 5 | (9 << 8) | (2 << 12), 4, 8),
                  (defs.MODE_RUNNING, 1, 7 | (11 << 8) | (2 << 12), 1, 4),
                  (defs.MODE_RUNNING, 1283, 7 | (11 << 8) | (15 << 12), 0, 8),
                  (defs.MODE_RUNNING, 1, 7 | (11 << 8) | (15 << 12), 0, 4),
                  # v3 RUNNING backward-pass start (3.6.3, Q31): from page 0 (accelerator testbench), from inside the
                  # log, K = 1 from page 0 (drops)
                  (defs.MODE_RUNNING, 1283, 7 | (11 << 8) | defs.RM_TAU_REV, 0, 8),
                  (defs.MODE_RUNNING, 642, 5 | (9 << 8) | defs.RM_TAU_REV, 4, 8),
                  (defs.MODE_RUNNING, 1, 7 | (11 << 8) | defs.RM_TAU_REV, 0, 4),
                  # v4 recursive STA/LTA (3.7): sa = 5, K = 512 (k = 2), and K = 1 for the drop path
                  (defs.MODE_RUNNING, 512, 7 | (5 << 4) | (11 << 8), 0, 64),
                  (defs.MODE_RUNNING, 1, 7 | (5 << 4) | (11 << 8), 0, 4)]


# Settings written with the history flag (expected names end in "H"): the staggered lookback (3.6.2) runs one filter
# from the request start, so the accelerator testbench checks it against lookback answers with history = True.
HIST_SETTINGS = [(defs.MODE_RUNNING, 1283, 7 | (11 << 8) | (2 << 12), 0, 8),
                 (defs.MODE_RUNNING, 642, 5 | (9 << 8) | (1 << 12), 0, 8),
                 (defs.MODE_RUNNING, 1, 7 | (11 << 8) | (2 << 12), 0, 4),
                 (defs.MODE_RUNNING, 1283, 7 | (11 << 8) | defs.RM_TAU_REV, 4, 4),   # 3.6.3 with the history flag
                 (defs.MODE_RUNNING, 512, 7 | (5 << 4) | (11 << 8) | (2 << 12), 0, 8)]   # v4 3.7 staggered L = 2


def write_all(sets=("STAT", "NONSTAT"), vdir=None):
    for name in sets:
        x, h, _, meta = load_set(name, vdir)
        d = (vdir or defs.VECTORS) / name
        for mode, K, tau, s, n in standard_settings(meta) + EXTRA_SETTINGS:
            stem = expected_name(mode, K, tau, s, n)
            res = detect_slow(x, h, mode, K, tau, s, n)
            write_expected(d, res, stem)
            print(f"{name}/{stem}: {len(res.events)} events, drop {res.drop}")
        for mode, K, tau, s, n in HIST_SETTINGS:
            stem = expected_name(mode, K, tau, s, n, history=True)
            res = detect_slow(x, h, mode, K, tau, s, n, history=True)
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
