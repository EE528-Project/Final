"""First-stage detectors of SPEC/experiments.md v2.1, 1.3 (float, read-time, one query = one trial).

Every detector returns (z, s, kind):
  z     statistic compared with the knob (z > knob opens an event)
  s     y - b (location of the event = argmax s inside the run)
  kind  "k" (z = (y - b) / sigma, knob = k) or "ratio" (STA/LTA with hysteresis)
Common rules (events, merging, bytes, scoring) are in core.py.
"""

import math
import sys
from pathlib import Path

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view as swv
from scipy.signal import lfilter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "host" / "realdata"))
import local_cfar as LC  # noqa: E402

P = 2048
BLK = 128
C = math.sqrt(math.pi / 2)
EPS = 1e-9


# ---------------------------------------------------------------- helpers

def ema(v, T, init):
    a = 1.0 / T
    out, _ = lfilter([a], [1, -(1 - a)], v, zi=[(1 - a) * init])
    return out


def centered_blocks(y, W, step, stat):
    """stat over a W-sample window centred on each step-block, folded inward at the query edges.
    Returns one value per sample (repeated over the block)."""
    n = len(y)
    nb = n // step
    W = min(W, n)
    starts = np.clip(np.arange(nb) * step + step // 2 - W // 2, 0, n - W)
    win = swv(y, W)[starts]                          # nb x W (view)
    v = stat(win)
    return np.repeat(v, step)[:n] if v.ndim == 1 else v


def guarded_ref(y, R, G, step=16):
    """Reference cells on both sides (R each), guard G, every `step` samples, folded at edges.
    Returns the (nb x 2R) reference matrix and the block index per sample."""
    n = len(y)
    span = 2 * (R + G) + 1
    if span > n:
        R = (n - 1) // 2 - G
        span = 2 * (R + G) + 1
    nb = math.ceil(n / step)
    c = np.arange(nb) * step + step // 2
    st = np.clip(c - (R + G), 0, n - span)
    win = swv(y, span)[st]
    ref = np.concatenate([win[:, :R], win[:, R + 2 * G + 1:]], axis=1)
    return ref


# ---------------------------------------------------------------- detectors

def d1_fixed(y, **_):
    b = y[:P].mean()
    sd = y[:P].std() + EPS
    return (y - b) / sd, y - b, "k"


def d2_running(y, Tb, Ts, w=0, **_):
    """Causal EMA location and mean-absolute scale. State initialised from the first block
    (w = 0) or from w warm-up pages (the caller prepends them and cuts afterwards)."""
    b = ema(y, Tb, y[:BLK].mean())
    dev = np.abs(y - b)
    s = ema(dev, Ts, dev[:BLK].mean()) * C + EPS
    return (y - b) / s, y - b, "k"


def d3_stalta(y, sta, lta, **_):
    b = ema(y, 128, y[:BLK].mean())
    c = (y - b) ** 2
    cs = np.concatenate(([0.0], np.cumsum(c)))
    n = len(y)
    i = np.arange(n)
    s_lo = np.maximum(i - sta + 1, 0)
    STA = (cs[i + 1] - cs[s_lo]) / (i + 1 - s_lo)
    l_hi = s_lo                                  # LTA ends where STA begins (lagged)
    l_lo = np.maximum(l_hi - lta, 0)
    cnt = l_hi - l_lo
    LTA = np.where(cnt > 0, (cs[l_hi] - cs[l_lo]) / np.maximum(cnt, 1), np.inf)
    r = STA / (LTA + EPS)
    r[:sta + min(lta, 64)] = 0.0                 # no decision before any LTA exists
    return r, y - b, "ratio"


def d4_mad(y, Wm, **_):
    nb = len(y) // BLK
    W = min(Wm, len(y))
    starts = np.clip(np.arange(nb) * BLK + BLK // 2 - W // 2, 0, len(y) - W)
    win = swv(y, W)[starts]
    bb = np.median(win, axis=1)
    mad = np.median(np.abs(win - bb[:, None]), axis=1) / 0.6745 + EPS
    s = np.repeat(mad, BLK)[:len(y)]
    b = np.repeat(bb, BLK)[:len(y)]
    return (y - b) / s, y - b, "k"


def d5_cacfar(y, R, G, **_):
    ref = guarded_ref(y, R, G)
    b = ref.mean(1)
    sd = ref.std(1) + EPS
    rep = lambda v: np.repeat(v, 16)[:len(y)]
    b, sd = rep(b), rep(sd)
    return (y - b) / sd, y - b, "k"


def d6_oscfar(y, R, G, **_):
    ref = guarded_ref(y, R, G)
    b = np.median(ref, axis=1)
    sd = np.quantile(np.abs(ref - b[:, None]), 0.75, axis=1) / 1.1503 + EPS
    rep = lambda v: np.repeat(v, 16)[:len(y)]
    b, sd = rep(b), rep(sd)
    return (y - b) / sd, y - b, "k"


def _v9_rows(rows):
    """PACT location / scale (02 3.5, float) on a matrix of 2,048-sample windows: returns (loc rows, scale per row)."""
    def loc_blocks(L):
        Bn = P // L
        mu = LC.nbr_median(rows.reshape(rows.shape[0], Bn, L).mean(2))
        return np.repeat(mu, L, axis=1)
    bm = rows.reshape(rows.shape[0], P // BLK, BLK).mean(2)        # 16 block means (02 3.5: P = med(M))
    cands = [np.zeros_like(rows), np.repeat(np.median(bm, axis=1, keepdims=True), P, axis=1),
             loc_blocks(512), loc_blocks(256), loc_blocks(128)]
    res = np.stack([np.abs(rows - c).mean(1) for c in cands])     # 5 x rows
    pick = res.argmin(0)
    loc = np.stack([cands[pick[j]][j] for j in range(rows.shape[0])])
    return loc, C * res.min(0) + EPS


def pact(y, **_):
    """PACT = ROBUST (02 3.5) in float, window = page. Candidate 1 is the median of the 16 block means."""
    n = (len(y) // P) * P
    rows = y[:n].reshape(-1, P)
    loc, sc = _v9_rows(rows)
    b = loc.reshape(-1)
    s = np.repeat(sc, P)
    return (y[:n] - b) / s, y[:n] - b, "k"


def a1_page_mad(y, **_):
    n = (len(y) // P) * P
    rows = y[:n].reshape(-1, P)
    b = np.median(rows, axis=1, keepdims=True)
    mad = np.median(np.abs(rows - b), axis=1) / 0.6745 + EPS
    bb = np.repeat(b[:, 0], P)
    return (y[:n] - bb) / np.repeat(mad, P), y[:n] - bb, "k"


def a2_sliding_pact(y, **_):
    """PACT estimator on a centred 2,048 window, applied to the central 128-block (folded at edges)."""
    n = (len(y) // BLK) * BLK
    nb = n // BLK
    starts = np.clip(np.arange(nb) * BLK + BLK // 2 - P // 2, 0, n - P)
    rows = swv(y[:n], P)[starts]
    loc, sc = _v9_rows(np.ascontiguousarray(rows))
    off = np.arange(nb) * BLK - starts                       # where the block sits in its window
    idx = off[:, None] + np.arange(BLK)[None, :]
    b = np.take_along_axis(loc, idx, axis=1).reshape(-1)
    s = np.repeat(sc, BLK)
    return (y[:n] - b) / s, y[:n] - b, "k"


# ---------------------------------------------------------------- registry (structure grids, 1.3)

def grid():
    g = [("D1", d1_fixed, {})]
    g += [("D2", d2_running, dict(Tb=a, Ts=b)) for a in (32, 128, 512) for b in (512, 2048, 8192)]
    g += [("D3", d3_stalta, dict(sta=a, lta=b)) for a in (8, 16, 32) for b in (256, 1024, 4096)]
    g += [("D4", d4_mad, dict(Wm=a)) for a in (512, 2048, 8192)]
    g += [("D5", d5_cacfar, dict(R=a, G=b)) for a in (64, 256, 1024) for b in (16, 32)]
    g += [("D6", d6_oscfar, dict(R=a, G=b)) for a in (64, 256, 1024) for b in (16, 32)]
    g += [("P", pact, {}), ("A1", a1_page_mad, {}), ("A2", a2_sliding_pact, {})]
    return g


# ---------------------------------------------------------------- X18 page-reset baselines (2026-11-29, rules fixed before results)

def per_page(fn):
    """Page-local variant of a detector: computed on each 2,048-sample page alone (state reset at the page start,
    windows folded inside the page). The filter output y already carries the 15-sample history, as for PACT."""
    def g(y, **kw):
        zs, ss, kind = [], [], "k"
        for a in range(0, len(y), P):
            z, s, kind = fn(y[a:a + P], **kw)
            zs.append(z)
            ss.append(s)
        return np.concatenate(zs), np.concatenate(ss), kind
    return g


def grid_pagereset():
    g = [("P", pact, {}), ("A1", a1_page_mad, {})]
    g += [("R2", per_page(d2_running), dict(Tb=a, Ts=b)) for a in (32, 128, 512) for b in (512, 2048, 8192)]
    g += [("R3", per_page(d3_stalta), dict(sta=a, lta=b)) for a in (8, 16, 32) for b in (256, 1024, 4096)]
    g += [("R4", per_page(d4_mad), dict(Wm=a)) for a in (512, 2048)]
    g += [("R5", per_page(d5_cacfar), dict(R=a, G=b)) for a in (64, 256, 1024) for b in (16, 32)]
    g += [("R6", per_page(d6_oscfar), dict(R=a, G=b)) for a in (64, 256, 1024) for b in (16, 32)]
    return g


# ---------------------------------------------------------------- X23 (2026-11-30, rules fixed before results)

def pact_onecand(y, **_):
    """C1: PACT with one baseline candidate (median of the 16 block means); same scale (mean absolute residual)."""
    n = (len(y) // P) * P
    rows = y[:n].reshape(-1, P)
    bm = rows.reshape(rows.shape[0], P // BLK, BLK).mean(2)
    loc = np.median(bm, axis=1, keepdims=True)
    sc = C * np.abs(rows - loc).mean(1) + EPS
    b = np.repeat(loc[:, 0], P)
    return (y[:n] - b) / np.repeat(sc, P), y[:n] - b, "k"


def d2_running_pageinit(y, Tb, Ts, **_):
    """R2w (one page at a time via per_page): running mean whose state starts from whole-page statistics
    (baseline = page mean, scale = page mean absolute deviation), i.e. a two-pass page reset."""
    m = y.mean()
    b = ema(y, Tb, m)
    dev = np.abs(y - b)
    s = ema(dev, Ts, np.abs(y - m).mean()) * C + EPS
    return (y - b) / s, y - b, "k"


def d3_stalta_pageinit(y, sta, lta, **_):
    """R3w (via per_page): STA/LTA on one page whose missing LTA is filled with the page's mean characteristic value
    (two-pass); no blind start."""
    b = ema(y, 128, y[:BLK].mean())
    c = (y - b) ** 2
    cs = np.concatenate(([0.0], np.cumsum(c)))
    n = len(y)
    i = np.arange(n)
    s_lo = np.maximum(i - sta + 1, 0)
    STA = (cs[i + 1] - cs[s_lo]) / (i + 1 - s_lo)
    l_hi = s_lo
    l_lo = np.maximum(l_hi - lta, 0)
    cnt = l_hi - l_lo
    mc = c.mean()
    LTA = np.where(cnt > 0, (cs[l_hi] - cs[l_lo] + (lta - cnt) * mc) / lta, mc)   # missing history = page mean
    return STA / (LTA + EPS), y - b, "ratio"


def grid_x26c():
    g = [("R3", per_page(d3_stalta), dict(sta=a, lta=b)) for a in (8, 16, 32) for b in (256, 1024, 4096)]
    g += [("R3w", per_page(d3_stalta_pageinit), dict(sta=a, lta=b)) for a in (8, 16, 32) for b in (256, 1024, 4096)]
    return g


def grid_x27():
    g = [("P", pact, {}), ("C1", pact_onecand, {})]
    g += [x for x in grid() if x[0] == "D2"]
    g += [("R2", per_page(d2_running), dict(Tb=a, Ts=b)) for a in (32, 128, 512) for b in (512, 2048, 8192)]
    g += [("R2w", per_page(d2_running_pageinit), dict(Tb=a, Ts=b)) for a in (32, 128, 512) for b in (512, 2048, 8192)]
    return g


def r2h_running_hw(y, Tb, Ts, **_):
    """R2h (X28): the accelerator's RUNNING mode (SPEC/02-algorithm 3.6), the page-restarted running mean in Q.16
    integer arithmetic, all pages at once (page-local). Event rule (X28b): d > (K * (Sd >> 8)) >> 16 with
    K = k * C * 256; here z = d / (C * (Sd >> 8) / 256) against k (equal up to the 1/256 rounding of K)."""
    F, L2 = 16, 11
    sb, ss = int(Tb).bit_length() - 1, int(Ts).bit_length() - 1
    n = (len(y) // P) * P
    yp = np.asarray(y[:n]).astype(np.int64).reshape(-1, P)
    Sy = yp.sum(axis=1)
    S1 = np.abs(yp - (Sy >> L2)[:, None]).sum(axis=1)
    Bm, Sd = Sy << (F - L2), S1 << (F - L2)
    d = np.empty_like(yp)
    si = np.empty_like(yp)
    for i in range(P):
        Bm = Bm + (((yp[:, i] << F) - Bm) >> sb)
        d[:, i] = yp[:, i] - (Bm >> F)
        Sd = Sd + (((np.abs(d[:, i]) << F) - Sd) >> ss)
        si[:, i] = Sd >> 8                              # scale with 8 fraction bits (X28b)
    d, si = d.reshape(-1).astype(float), si.reshape(-1).astype(float) / 256.0
    return d / (C * si + EPS), d, "k"


def pact_hw(y, **_):
    """PH (X29): the datapath's PACT, integer like golden ROBUST (02 3.5): per page block sums, the five candidates
    (golden.robust_locations), S_c, c*, d = y - L_c*, threshold (K * (S_c* >> 11)) >> 8. For integer d,
    d > (K m) >> 8 iff d > K m / 256, so z = d / (C m) against k (equal up to the 1/256 rounding of K), m = S_c* >> 11."""
    from isp import golden, defs
    n = (len(y) // P) * P
    yi = np.asarray(y[:n]).astype(np.int64).reshape(-1, P)
    nb, bl = defs.V9_NBLK, P // defs.V9_NBLK
    d = np.empty_like(yi)
    m = np.empty(len(yi))
    for j, row in enumerate(yi):
        Lc = np.array(golden.robust_locations([int(v) for v in row.reshape(nb, bl).sum(1)]), dtype=np.int64)
        S = [int(np.abs(row - np.repeat(Lc[c], bl)).sum()) for c in range(defs.V9_NCAND)]
        c = golden.robust_select(S)
        d[j] = row - np.repeat(Lc[c], bl)
        m[j] = S[c] >> defs.PAGE_SAMPLES_LOG2
    d = d.reshape(-1).astype(float)
    return d / (C * np.repeat(m, P) + EPS), d, "k"


def lookback(fn, L):
    """X35: fixed warm-up. Each page's answer comes from fn run on that page and the L pages before it (fresh state
    there): deterministic for every query, but not the whole-log answer."""
    def g(y, **kw):
        n = (len(y) // P) * P
        zs, ss, kind = [], [], "k"
        for a in range(0, n, P):
            lo = max(0, a - L * P)
            z, s, kind = fn(y[lo:a + P], **kw)
            zs.append(z[a - lo:].copy())     # copy: a view would keep the (L+1)-page array alive
            ss.append(s[a - lo:].copy())
        return np.concatenate(zs), np.concatenate(ss), kind
    return g


def grid_x35():
    g = [("P", pact, {})]
    g += [x for x in grid() if x[0] == "D2"]
    g += [("R2w", per_page(d2_running_pageinit), dict(Tb=a, Ts=b)) for a in (32, 128, 512) for b in (512, 2048, 8192)]
    for Lw in (1, 2, 4):
        g += [(f"F{Lw}", lookback(d2_running, Lw), dict(Tb=a, Ts=b)) for a in (32, 128, 512) for b in (512, 2048, 8192)]
    return g


# ---------------------------------------------------------------- X37 (2026-11-30, rules fixed before results)

def _page_slices(n):
    return [(a, min(a + P, n)) for a in range(0, n, P)]


def d2_hyb_sb(y, Tb, Ts, **_):
    """HB (X37): stateful baseline (from the trial start), scale restarted on every page from that page's mean
    |y - b|. Diagnostic only (not page-local)."""
    b = ema(y, Tb, y[:BLK].mean())
    dev = np.abs(y - b)
    s = np.empty_like(dev)
    for a, e in _page_slices(len(y)):
        s[a:e] = ema(dev[a:e], Ts, dev[a:e].mean())
    s = s * C + EPS
    return (y - b) / s, y - b, "k"


def d2_hyb_ss(y, Tb, Ts, **_):
    """HS (X37): baseline restarted on every page from the page mean, stateful scale (EMA of |y - b| carried across
    pages, started from the trial's first block). Diagnostic only (not page-local)."""
    b = np.empty_like(y)
    for a, e in _page_slices(len(y)):
        b[a:e] = ema(y[a:e], Tb, y[a:e].mean())
    dev = np.abs(y - b)
    s = ema(dev, Ts, dev[:BLK].mean()) * C + EPS
    return (y - b) / s, y - b, "k"


def d2_running_pagestart(y, Tb, Ts, **_):
    """G_L building block (X37): running mean started from the first page's whole-page statistics (mean m, mean
    |y - m|) and run on over the following pages: the datapath's RUNNING mode with the keep bit (R3). On one page it
    equals d2_running_pageinit (G0 = R2w)."""
    m = y[:P].mean()
    b = ema(y, Tb, m)
    dev = np.abs(y - b)
    s = ema(dev, Ts, np.abs(y[:P] - m).mean()) * C + EPS
    return (y - b) / s, y - b, "k"


def r2h_lookback_hw(L):
    """GH_L (X37): Q.16 integer model of G_L (02 3.6, X28b). Page j - L starts from its page statistics
    (RM_B0 = Sy << 5, RM_S0 = S1 << 5), the pages after it keep the state; only page j's answer is used."""
    def g(y, Tb, Ts, **_):
        F, L2 = 16, 11
        sb, ss = int(Tb).bit_length() - 1, int(Ts).bit_length() - 1
        n = (len(y) // P) * P
        yp = np.asarray(y[:n]).astype(np.int64).reshape(-1, P)
        npg = len(yp)
        j = np.arange(npg)
        Sy = yp.sum(axis=1)
        S1 = np.abs(yp - (Sy >> L2)[:, None]).sum(axis=1)
        start = np.maximum(j - L, 0)
        Bm, Sd = Sy[start] << (F - L2), S1[start] << (F - L2)
        for k in range(L):                                  # warm-up pages start .. j - 1 (no output)
            idx = start + k
            act = idx < j
            if not act.any():
                break
            rows = yp[np.minimum(idx, npg - 1)]
            for i in range(P):
                yy = rows[:, i]
                Bn = Bm + (((yy << F) - Bm) >> sb)
                Sn = Sd + (((np.abs(yy - (Bn >> F)) << F) - Sd) >> ss)
                Bm = np.where(act, Bn, Bm)
                Sd = np.where(act, Sn, Sd)
        d = np.empty_like(yp)
        si = np.empty_like(yp)
        for i in range(P):
            Bm = Bm + (((yp[:, i] << F) - Bm) >> sb)
            d[:, i] = yp[:, i] - (Bm >> F)
            Sd = Sd + (((np.abs(d[:, i]) << F) - Sd) >> ss)
            si[:, i] = Sd >> 8
        d, si = d.reshape(-1).astype(float), si.reshape(-1).astype(float) / 256.0
        return d / (C * si + EPS), d, "k"
    return g


def r2h_revstart_hw(y, x, h, Tb, Ts, **_):
    """RBh (X50): Q.16 integer model of the datapath's backward-pass start (02 3.6.3). Page statistics start Bm, Sd;
    a backward pass runs over the page's raw samples reversed and filtered from a zero history; detection runs
    forward from there. y = forward filter output of the whole trial (filter from zeros at the trial start)."""
    F, L2 = 16, 11
    sb, ss = int(Tb).bit_length() - 1, int(Ts).bit_length() - 1
    n = (len(y) // P) * P
    yp = np.asarray(y[:n]).astype(np.int64).reshape(-1, P)
    npg = len(yp)
    Sy = yp.sum(axis=1)
    S1 = np.abs(yp - (Sy >> L2)[:, None]).sum(axis=1)
    Bm, Sd = Sy << (F - L2), S1 << (F - L2)
    xr = np.asarray(x[:n], np.int64).reshape(-1, P)[:, ::-1]
    hh = np.asarray(h, np.int64)
    yr = np.stack([np.convolve(xr[j], hh)[:P] >> 15 for j in range(npg)])
    for i in range(P):                                  # backward pass: state only
        Bm = Bm + (((yr[:, i] << F) - Bm) >> sb)
        Sd = Sd + (((np.abs(yr[:, i] - (Bm >> F)) << F) - Sd) >> ss)
    d = np.empty_like(yp)
    si = np.empty_like(yp)
    for i in range(P):
        Bm = Bm + (((yp[:, i] << F) - Bm) >> sb)
        d[:, i] = yp[:, i] - (Bm >> F)
        Sd = Sd + (((np.abs(d[:, i]) << F) - Sd) >> ss)
        si[:, i] = Sd >> 8
    d, si = d.reshape(-1).astype(float), si.reshape(-1).astype(float) / 256.0
    return d / (C * si + EPS), d, "k"


def grid_x50():
    """X50: the datapath's backward-pass start (RBh) against the float model (RB), with D2, R2w and G2."""
    S = [(a, b) for a in (32, 128, 512) for b in (512, 2048, 8192)]
    g = [x for x in grid() if x[0] == "D2"]
    g += [("R2w", per_page(d2_running_pageinit), dict(Tb=a, Ts=b)) for a, b in S]
    g += [("G2", lookback(d2_running_pagestart, 2), dict(Tb=a, Ts=b)) for a, b in S]
    g += [("RB", per_page(d2_running_revstart), dict(Tb=a, Ts=b)) for a, b in S]
    g += [("RBh", r2h_revstart_hw, dict(Tb=a, Ts=b)) for a, b in S]
    return g


def grid_x37():
    S = [(a, b) for a in (32, 128, 512) for b in (512, 2048, 8192)]
    g = [("P", pact, {})]
    g += [x for x in grid() if x[0] == "D2"]
    g += [("D2p", d2_running, dict(Tb=a, Ts=b)) for a, b in S]
    g += [("HB", d2_hyb_sb, dict(Tb=a, Ts=b)) for a, b in S]
    g += [("HS", d2_hyb_ss, dict(Tb=a, Ts=b)) for a, b in S]
    g += [("R2w", per_page(d2_running_pageinit), dict(Tb=a, Ts=b)) for a, b in S]
    for Lw in (1, 2, 4):
        g += [(f"G{Lw}", lookback(d2_running_pagestart, Lw), dict(Tb=a, Ts=b)) for a, b in S]
    for Lw in (1, 2):
        g += [(f"GH{Lw}", r2h_lookback_hw(Lw), dict(Tb=a, Ts=b)) for a, b in S]
    return g


# ---------------------------------------------------------------- X39 (2026-11-30, rules fixed before results)

def periodic(fn, K):
    """X39: periodic restart. Page j's answer comes from fn started at page K * floor(j / K) (fresh state from that
    page) and run to page j: deterministic for every query, the datapath keep bit with a different firmware loop."""
    def g(y, **kw):
        n = (len(y) // P) * P
        zs, ss, kind = [], [], "k"
        for a in range(0, n, K * P):
            z, s, kind = fn(y[a:min(n, a + K * P)], **kw)
            zs.append(z)
            ss.append(s)
        return np.concatenate(zs), np.concatenate(ss), kind
    return g


def grid_x39():
    S = [(a, b) for a in (32, 128, 512) for b in (512, 2048, 8192)]
    g = [("R2w", per_page(d2_running_pageinit), dict(Tb=a, Ts=b)) for a, b in S]
    g += [("G2", lookback(d2_running_pagestart, 2), dict(Tb=a, Ts=b)) for a, b in S]
    for K in (2, 3, 5):
        g += [(f"K{K}", periodic(d2_running_pagestart, K), dict(Tb=a, Ts=b)) for a, b in S]
    return g


def grid_x40():
    """X40: seed repeats of the lookback family (X37) and periodic restart (X39)."""
    S = [(a, b) for a in (32, 128, 512) for b in (512, 2048, 8192)]
    g = [x for x in grid() if x[0] == "D2"]
    g += [("R2w", per_page(d2_running_pageinit), dict(Tb=a, Ts=b)) for a, b in S]
    for Lw in (1, 2, 4):
        g += [(f"G{Lw}", lookback(d2_running_pagestart, Lw), dict(Tb=a, Ts=b)) for a, b in S]
    g += [("K3", periodic(d2_running_pagestart, 3), dict(Tb=a, Ts=b)) for a, b in S]
    return g


# ---------------------------------------------------------------- X42 / X43 (2026-11-30, rules fixed before results)

def grid_x42():
    S = [(a, b) for a in (32, 128, 512) for b in (512, 2048, 8192)]
    g = [x for x in grid() if x[0] == "D2"]
    g += [("D2s", d2_running_pagestart, dict(Tb=a, Ts=b)) for a, b in S]          # stateful, page-statistics start
    g += [("R2w", per_page(d2_running_pageinit), dict(Tb=a, Ts=b)) for a, b in S]
    g += [("G2", lookback(d2_running_pagestart, 2), dict(Tb=a, Ts=b)) for a, b in S]
    return g


def d3_stalta_pagestart(y, sta, lta, **_):
    """X43 building block: STA/LTA whose missing LTA history at the start is filled with the first page's mean
    characteristic value, then run on over the following pages. On one page it equals d3_stalta_pageinit (R3w)."""
    b = ema(y, 128, y[:BLK].mean())
    c = (y - b) ** 2
    cs = np.concatenate(([0.0], np.cumsum(c)))
    n = len(y)
    i = np.arange(n)
    s_lo = np.maximum(i - sta + 1, 0)
    STA = (cs[i + 1] - cs[s_lo]) / (i + 1 - s_lo)
    l_hi = s_lo
    l_lo = np.maximum(l_hi - lta, 0)
    cnt = l_hi - l_lo
    mc = c[:P].mean()
    LTA = np.where(cnt > 0, (cs[l_hi] - cs[l_lo] + (lta - cnt) * mc) / lta, mc)
    return STA / (LTA + EPS), y - b, "ratio"


def grid_x43():
    S3 = [(a, b) for a in (8, 16, 32) for b in (256, 1024, 4096)]
    S2 = [(a, b) for a in (32, 128, 512) for b in (512, 2048, 8192)]
    g = [x for x in grid() if x[0] in ("D3", "D2")]
    g += [("R3w", per_page(d3_stalta_pageinit), dict(sta=a, lta=b)) for a, b in S3]
    g += [(f"R3L{Lw}", lookback(d3_stalta_pagestart, Lw), dict(sta=a, lta=b)) for Lw in (1, 2) for a, b in S3]
    g += [("R2w", per_page(d2_running_pageinit), dict(Tb=a, Ts=b)) for a, b in S2]
    g += [("G2", lookback(d2_running_pagestart, 2), dict(Tb=a, Ts=b)) for a, b in S2]
    return g


# ---------------------------------------------------------------- X44 (2026-11-30, rules fixed before results)

def page_sketch(x, P=P, lags=16):
    """X44: write-time, filter-independent page sketch: raw mean and in-page autocovariance at lags 0..15."""
    xs = np.asarray(x, float)
    npg = len(xs) // P
    rows = xs[:npg * P].reshape(npg, P)
    m = rows.mean(1)
    d = rows - m[:, None]
    R = np.stack([(d[:, l:] * d[:, :P - l]).mean(1) for l in range(lags)], axis=1)
    return m, R


def sketch_start(m, R, h):
    """start values for any 16-tap Q1.15 filter h: baseline = sum(h) m / 2^15, scale = sqrt(2/pi) sigma_y (Gaussian MAD)."""
    h = np.asarray(h, float)
    idx = np.abs(np.subtract.outer(np.arange(len(h)), np.arange(len(h))))
    var = np.einsum("i,k,pik->p", h, h, R[:, idx])
    return h.sum() * m / 2 ** 15, np.sqrt(2 / np.pi) * np.sqrt(np.maximum(var, 0.0)) / 2 ** 15


def d2_running_sketch(shift):
    """S0 (shift 0) / S1 (shift 1): page j runs alone from the sketch of page j - shift (no statistics passes)."""
    def g(y, Tb, Ts, x=None, h=None, **_):
        m, R = page_sketch(x)
        b0, s0 = sketch_start(m, R, h)
        n = (len(y) // P) * P
        zs, ss = [], []
        for j, a in enumerate(range(0, n, P)):
            k = max(0, j - shift)
            yy = y[a:a + P]
            b = ema(yy, Tb, b0[k])
            dev = np.abs(yy - b)
            sc = ema(dev, Ts, s0[k]) * C + EPS
            zs.append((yy - b) / sc)
            ss.append(yy - b)
        return np.concatenate(zs), np.concatenate(ss), "k"
    return g


def grid_x44():
    S = [(a, b) for a in (32, 128, 512) for b in (512, 2048, 8192)]
    g = [x for x in grid() if x[0] == "D2"]
    g += [("R2w", per_page(d2_running_pageinit), dict(Tb=a, Ts=b)) for a, b in S]
    g += [(f"G{Lw}", lookback(d2_running_pagestart, Lw), dict(Tb=a, Ts=b)) for Lw in (1, 2) for a, b in S]
    g += [(f"S{k}", d2_running_sketch(k), dict(Tb=a, Ts=b)) for k in (0, 1) for a, b in S]
    return g


# ---------------------------------------------------------------- X46 (2026-11-30, rules fixed before results)

def d2_running_revstart(y, Tb, Ts, **_):
    """RB (X46a, via per_page): zero-read page-local start. The recursion runs backward over the buffered page from its
    page statistics, giving start values at the page beginning, then runs forward as usual."""
    m = y.mean()
    br = ema(y[::-1], Tb, m)[::-1]
    sr = ema(np.abs(y - br)[::-1], Ts, np.abs(y - m).mean())[::-1]
    b0, s0 = br[0], sr[0]
    b = ema(y, Tb, b0)
    dev = np.abs(y - b)
    s = ema(dev, Ts, s0) * C + EPS
    return (y - b) / s, y - b, "k"


def grid_x46():
    S = [(a, b) for a in (32, 128, 512) for b in (512, 2048, 8192)]
    g = [x for x in grid() if x[0] == "D2"]
    g += [("R2w", per_page(d2_running_pageinit), dict(Tb=a, Ts=b)) for a, b in S]
    g += [(f"G{Lw}", lookback(d2_running_pagestart, Lw), dict(Tb=a, Ts=b)) for Lw in (1, 2) for a, b in S]
    g += [("RB", per_page(d2_running_revstart), dict(Tb=a, Ts=b)) for a, b in S]
    return g


def grid_x48():
    """X48: the figure families of the letter, scored from page 16 (run_x2 variant x48)."""
    S = [(a, b) for a in (32, 128, 512) for b in (512, 2048, 8192)]
    g = [x for x in grid() if x[0] == "D2"]
    g += [("R2w", per_page(d2_running_pageinit), dict(Tb=a, Ts=b)) for a, b in S]
    for Lw in (1, 2, 4):
        g += [(f"G{Lw}", lookback(d2_running_pagestart, Lw), dict(Tb=a, Ts=b)) for a, b in S]
        g += [(f"F{Lw}", lookback(d2_running, Lw), dict(Tb=a, Ts=b)) for a, b in S]
    for K in (2, 3, 5):
        g += [(f"K{K}", periodic(d2_running_pagestart, K), dict(Tb=a, Ts=b)) for a, b in S]
    g += [("RB", per_page(d2_running_revstart), dict(Tb=a, Ts=b)) for a, b in S]
    return g


def _causal_mean(v, W):
    """Mean of the last W samples (fewer at the start), via a cumulative sum in float64."""
    cs = np.concatenate(([0.0], np.cumsum(v, dtype=np.float64)))
    i = np.arange(len(v))
    lo = np.maximum(i - W + 1, 0)
    return (cs[i + 1] - cs[lo]) / (i + 1 - lo)


def fw_window(y, W, **_):
    """X109: finite-window (boxcar) counterpart of D2: b = mean of the last W samples, s = C x mean of the last W values
    of |y - b|. With lookback L and 2W - 1 <= L * P its page answers equal the stream answers exactly."""
    b = _causal_mean(y, W)
    s = _causal_mean(np.abs(y - b), W) * C + EPS
    return (y - b) / s, y - b, "k"


def grid_x109():
    """X109: finite-window baseline against stateful D2, page-local R2w and recursive lookback G2 (run_x2 variant x109)."""
    S = [(a, b) for a in (32, 128, 512) for b in (512, 2048, 8192)]
    g = [x for x in grid() if x[0] == "D2"]
    g += [("R2w", per_page(d2_running_pageinit), dict(Tb=a, Ts=b)) for a, b in S]
    g += [("G2", lookback(d2_running_pagestart, 2), dict(Tb=a, Ts=b)) for a, b in S]
    for W in (256, 512, 1024, 2048):
        g += [("FW2", lookback(fw_window, 2), dict(W=W)), ("FWs", fw_window, dict(W=W))]
    return g


def d2_running_blocktrim(y, Tb, Ts, k=2, **_):
    """X61 (one page via per_page): own-page start without the k of the 16 blocks (128 samples) with the largest mean
    absolute deviation about the page mean; m and s0 from the remaining samples, same statistic as R2w. A label-free
    version of the call-masked start (X60 M)."""
    if len(y) % BLK or len(y) // BLK <= k:
        return d2_running_pageinit(y, Tb, Ts)
    rows = y.reshape(-1, BLK)
    d = np.abs(rows - y.mean()).mean(1)
    keep = np.ones(len(d), bool)
    keep[np.argsort(d, kind="stable")[len(d) - k:]] = False
    yk = rows[keep].reshape(-1)
    m = yk.mean()
    b = ema(y, Tb, m)
    s = ema(np.abs(y - b), Ts, np.abs(yk - m).mean()) * C + EPS
    return (y - b) / s, y - b, "k"


def d2_running_sampletrim(y, Tb, Ts, q=0.10, **_):
    """X61 control: own-page start from the samples left after dropping the fraction q with the largest |y - mean|
    (the tail is cut, so the statistic changes)."""
    a = np.abs(y - y.mean())
    yk = y[a <= np.quantile(a, 1 - q)]
    m = yk.mean()
    b = ema(y, Tb, m)
    s = ema(np.abs(y - b), Ts, np.abs(yk - m).mean()) * C + EPS
    return (y - b) / s, y - b, "k"


def grid_x61():
    """X61: block-trimmed and sample-trimmed own-page starts against D2, R2w and G2 (run_x2 variant x61)."""
    S = [(a, b) for a in (32, 128, 512) for b in (512, 2048, 8192)]
    g = [x for x in grid() if x[0] == "D2"]
    g += [("R2w", per_page(d2_running_pageinit), dict(Tb=a, Ts=b)) for a, b in S]
    for k in (1, 2, 4):
        g += [(f"B{k}", per_page(d2_running_blocktrim), dict(Tb=a, Ts=b, k=k)) for a, b in S]
    g += [("Rt", per_page(d2_running_sampletrim), dict(Tb=a, Ts=b, q=0.10)) for a, b in S]
    g += [("G2", lookback(d2_running_pagestart, 2), dict(Tb=a, Ts=b)) for a, b in S]
    return g


def _start_run(y, st):
    """Page-local running mean with a given start state (m, s0) for every page (X60 / X62)."""
    def g(Tb, Ts):
        zs, ss = [], []
        for k in range(len(y) // P):
            seg = y[k * P:(k + 1) * P]
            m, s0 = st[k]
            b = ema(seg, Tb, m)
            s = ema(np.abs(seg - b), Ts, s0) * C + EPS
            zs.append((seg - b) / s)
            ss.append(seg - b)
        return np.concatenate(zs), np.concatenate(ss), "k"
    return g


def sketch_starts(y, x, h):
    """X62: start of page k from page k-1's write-time sketch (raw mean and 16-lag autocovariance, 17 values) and the
    query filter h (Q15): m = sum(h) mean / 2^15, s0 = sqrt(2/pi) sqrt(h' C h) / 2^15. Page 0: own statistics."""
    hs = np.asarray(h, float)
    lag = np.abs(np.subtract.outer(np.arange(len(hs)), np.arange(len(hs))))
    st = []
    for k in range(len(y) // P):
        if k == 0:
            seg = y[:P]
            st.append((seg.mean(), np.abs(seg - seg.mean()).mean()))
            continue
        xp = np.asarray(x[(k - 1) * P:k * P], float)
        d = xp - xp.mean()
        c = np.array([d[j:] @ d[:P - j] / P for j in range(len(hs))])
        var = hs @ c[lag] @ hs / 2.0 ** 30
        st.append((hs.sum() * xp.mean() / 2.0 ** 15, math.sqrt(2 / math.pi) * math.sqrt(max(var, 0.0))))
    return st


def prevpage_starts(y):
    """X62 reference: start of page k from page k-1's filter-output statistics (oracle sketch). Page 0: own."""
    own = [(y[k * P:(k + 1) * P].mean(), np.abs(y[k * P:(k + 1) * P] - y[k * P:(k + 1) * P].mean()).mean())
           for k in range(len(y) // P)]
    return [own[0]] + own[:-1]


def d2_running_sketch(y, Tb, Ts, x=None, h=None, **_):
    """X62 Sa: page-local running mean started from the previous page's stored 17-value sketch."""
    return _start_run(y, sketch_starts(y, x, h))(Tb, Ts)


def d2_running_prevpage(y, Tb, Ts, **_):
    """X62 Sk: page-local running mean started from the previous page's statistics (oracle)."""
    return _start_run(y, prevpage_starts(y))(Tb, Ts)


def grid_x62():
    """X62: stored-sketch start (Sa) and previous-page statistics (Sk) against D2, R2w, G1, G2 (run_x2 variant x62)."""
    S = [(a, b) for a in (32, 128, 512) for b in (512, 2048, 8192)]
    g = [x for x in grid() if x[0] == "D2"]
    g += [("R2w", per_page(d2_running_pageinit), dict(Tb=a, Ts=b)) for a, b in S]
    g += [(f"G{L}", lookback(d2_running_pagestart, L), dict(Tb=a, Ts=b)) for L in (1, 2) for a, b in S]
    g += [("Sk", d2_running_prevpage, dict(Tb=a, Ts=b)) for a, b in S]
    g += [("Sa", d2_running_sketch, dict(Tb=a, Ts=b)) for a, b in S]
    return g


def half_sketch_ratio(x, h):
    """SM2: for page k, ratio (>= 1) of the query-filter output variances of page k-1's two stored half-page sketches
    (raw mean removed, 16-lag autocovariance each): h' C h for each half, larger over smaller. Page 0: infinity."""
    hs = np.asarray(h, float)
    lag = np.abs(np.subtract.outer(np.arange(len(hs)), np.arange(len(hs))))
    H = P // 2
    out = [np.inf]
    for k in range(1, len(x) // P):
        v = []
        for a in ((k - 1) * P, (k - 1) * P + H):
            d = np.asarray(x[a:a + H], float)
            d = d - d.mean()
            c = np.array([d[j:] @ d[:H - j] / H for j in range(len(hs))])
            v.append(max(hs @ c[lag] @ hs, 1e-12))
        out.append(max(v) / min(v))
    return np.array(out)


def d2_running_adaptive(y, Tb, Ts, x=None, h=None, tau=1.5, **_):
    """SM2 A(tau): page k takes lookback L = 1 when page k-1's half-page sketches differ by more than tau (one read),
    otherwise the stored-sketch start (no read)."""
    za, sa, _ = d2_running_sketch(y, Tb, Ts, x=x, h=h)
    zg, sg, _ = lookback(d2_running_pagestart, 1)(y, Tb=Tb, Ts=Ts)
    r = half_sketch_ratio(x, h)
    z, s = za.copy(), sa.copy()
    for k in range(len(y) // P):
        if r[k] > tau:
            z[k * P:(k + 1) * P] = zg[k * P:(k + 1) * P]
            s[k * P:(k + 1) * P] = sg[k * P:(k + 1) * P]
    return z, s, "k"


def grid_sm2():
    """SM2 smoke: adaptive lookback A(tau) against D2, G1 and the stored sketch (run_x2 variant sm2)."""
    S = [(a, b) for a in (32, 128, 512) for b in (512, 2048, 8192)]
    g = [x for x in grid() if x[0] == "D2"]
    g += [("G1", lookback(d2_running_pagestart, 1), dict(Tb=a, Ts=b)) for a, b in S]
    g += [("Sa", d2_running_sketch, dict(Tb=a, Ts=b)) for a, b in S]
    for tau, lab in ((1.2, "A12"), (1.5, "A15"), (2.0, "A20")):
        g += [(lab, d2_running_adaptive, dict(Tb=a, Ts=b, tau=tau)) for a, b in S]
    return g


# ---------------------------------------------------------------- SM5 (2026-12-01, go/no-go fixed before running)

def _ema_lag_cov(d, Ts, ends, lags=16):
    """SM5: R[k, j] = EMA_Ts(d[t] d[t - j]) at t = ends[k], j = 0..lags-1 (products before the trial start are 0),
    started from the first block's mean lag products."""
    out = np.empty((len(ends), lags))
    for j in range(lags):
        p = np.zeros_like(d)
        p[j:] = d[j:] * d[:len(d) - j]
        out[:, j] = ema(p, Ts, p[j:BLK].mean())[ends]
    return out


def recency_starts(y, x, h, Tb, Ts, pair):
    """SM5: start of page k from write-time EMAs stored at the end of page k-1.
    Baseline m0 = sum_i h_i mu[t0-1-i] / 2^15 with mu = EMA_Tb(x): the stateful baseline for any filter (FIR and EMA are
    linear and time-invariant). Scale s0 = sqrt(2/pi) sqrt(h' R h) / 2^15 with R the EMA_Ts-weighted 16-lag
    autocovariance of d = x - mu (pair = True, Sp, 147 values per page) or of e = x - EMA_Ts(x) (pair = False, Sr,
    54 values per page, J3-meth M6). Page 0: own-page statistics."""
    xs = np.asarray(x, float)
    hs = np.asarray(h, float)
    n = len(y) // P
    lag = np.abs(np.subtract.outer(np.arange(len(hs)), np.arange(len(hs))))
    mu = ema(xs, Tb, xs[:BLK].mean())
    c = mu if pair else ema(xs, Ts, xs[:BLK].mean())
    ends = np.arange(1, n) * P - 1
    R = _ema_lag_cov(xs - c, Ts, ends, len(hs))
    seg = y[:P]
    st = [(seg.mean(), np.abs(seg - seg.mean()).mean())]
    back = np.arange(len(hs))
    for k, t in enumerate(ends):
        m0 = hs @ mu[t - back] / 2.0 ** 15
        var = hs @ R[k][lag] @ hs / 2.0 ** 30
        st.append((m0, math.sqrt(2 / math.pi) * math.sqrt(max(var, 0.0))))
    return st


def d2_running_recency(y, Tb, Ts, x=None, h=None, **_):
    """SM5 Sr: page-local running mean started from the 54-value recency-weighted write-time sketch."""
    return _start_run(y, recency_starts(y, x, h, Tb, Ts, False))(Tb, Ts)


def d2_running_recency_pair(y, Tb, Ts, x=None, h=None, **_):
    """SM5 Sp: as Sr, with the scale autocovariance centred on the detector's own baseline EMA (147 values)."""
    return _start_run(y, recency_starts(y, x, h, Tb, Ts, True))(Tb, Ts)


def grid_sm5():
    """SM5 smoke: recency-weighted write-time sketches (Sr, Sp) against D2, D2p, G1 and the stored sketch Sa."""
    S = [(a, b) for a in (32, 128, 512) for b in (512, 2048, 8192)]
    g = [x for x in grid() if x[0] == "D2"]
    g += [("D2p", d2_running, dict(Tb=a, Ts=b)) for a, b in S]
    g += [("G1", lookback(d2_running_pagestart, 1), dict(Tb=a, Ts=b)) for a, b in S]
    g += [("Sa", d2_running_sketch, dict(Tb=a, Ts=b)) for a, b in S]
    g += [("Sr", d2_running_recency, dict(Tb=a, Ts=b)) for a, b in S]
    g += [("Sp", d2_running_recency_pair, dict(Tb=a, Ts=b)) for a, b in S]
    return g


def grid_x65():
    """X65 confirmatory: Sp (and Sr) against D2, D2p, R2w, G1 and G2 on a fresh injection seed (run_x2 variant x65)."""
    S = [(a, b) for a in (32, 128, 512) for b in (512, 2048, 8192)]
    g = [x for x in grid() if x[0] == "D2"]
    g += [("D2p", d2_running, dict(Tb=a, Ts=b)) for a, b in S]
    g += [("R2w", per_page(d2_running_pageinit), dict(Tb=a, Ts=b)) for a, b in S]
    g += [(f"G{L}", lookback(d2_running_pagestart, L), dict(Tb=a, Ts=b)) for L in (1, 2) for a, b in S]
    g += [("Sr", d2_running_recency, dict(Tb=a, Ts=b)) for a, b in S]
    g += [("Sp", d2_running_recency_pair, dict(Tb=a, Ts=b)) for a, b in S]
    return g


def grid_x28():
    g = [("P", pact, {})]
    g += [x for x in grid() if x[0] == "D2"]
    g += [("R2w", per_page(d2_running_pageinit), dict(Tb=a, Ts=b)) for a in (32, 128, 512) for b in (512, 2048, 8192)]
    g += [("R2h", r2h_running_hw, dict(Tb=a, Ts=b)) for a in (32, 128, 512) for b in (512, 2048, 8192)]
    return g


def grid_x23():
    g = [("P", pact, {}), ("C1", pact_onecand, {})]
    g += [("R2w", per_page(d2_running_pageinit), dict(Tb=a, Ts=b)) for a in (32, 128, 512) for b in (512, 2048, 8192)]
    return g


# ---------------------------------------------------------------- X16 domain detectors (2026-11-29, rules fixed before results)

def _trail_mean(v, W):
    cs = np.concatenate(([0.0], np.cumsum(v)))
    i = np.arange(len(v))
    lo = np.maximum(i - W + 1, 0)
    return (cs[i + 1] - cs[lo]) / (i + 1 - lo)


def d7_linelength(y, W, Tb, **_):
    """EEG line-length: mean |dy| over W, divided by its EMA background (time constant Tb)."""
    ll = _trail_mean(np.abs(np.diff(y, prepend=y[0])), W)
    bg = ema(ll, Tb, ll[:BLK].mean())
    return ll / (bg + EPS), ll, "ratio"


def d8_ste(y, W, Tb, **_):
    """Audio short-time energy over W against a noise-floor tracker (fast down, 1/Tb up)."""
    e = _trail_mean((y - y[:BLK].mean()) ** 2, W)
    fl = np.empty_like(e)
    f = e[:BLK].mean()
    a = 1.0 / Tb
    for n, v in enumerate(e):
        f = v if v < f else f + a * (v - f)
        fl[n] = f
    return e / (fl + EPS), e, "ratio"


def d9_kurtosis(y, W, **_):
    """Vibration impact: kurtosis of y over a trailing window W, divided by 3 (Gaussian = 1)."""
    m1 = _trail_mean(y, W)
    d = y - m1
    m2 = _trail_mean(d ** 2, W)
    m4 = _trail_mean(d ** 4, W)
    k = m4 / (m2 ** 2 + EPS) / 3.0
    return k, np.abs(d), "ratio"


def grid_domain():
    g = grid()
    g += [("D7", d7_linelength, dict(W=w, Tb=t)) for w in (16, 64, 256) for t in (512, 4096)]
    g += [("D8", d8_ste, dict(W=w, Tb=t)) for w in (16, 64, 256) for t in (512, 4096)]
    g += [("D9", d9_kurtosis, dict(W=w)) for w in (64, 256, 1024)]
    return g


KGRID = np.round(np.arange(1.0, 6.0001, 0.25), 2)
RGRID = np.round(np.concatenate(([1.1], np.arange(1.25, 8.0001, 0.25))), 2)


def sname(det, kw):
    return det + ("(" + ",".join(f"{k}={v}" for k, v in kw.items()) + ")" if kw else "")


# ---------------------------------------------------------------- design pilots (11/26, post-hoc, not pre-registered)

def _block_moments_select(rows, scale="median"):
    """Per page: block moments (sum y, sum y^2) -> PACT baseline candidates, choose c* by the exact
    squared residual (computable from moments in one pass), robust scale = median of block stds."""
    npg = rows.shape[0]
    nb = P // BLK
    yb = rows.reshape(npg, nb, BLK)
    s1 = yb.sum(2)
    s2 = (yb * yb).sum(2)
    bm = s1 / BLK
    cands = [np.zeros_like(bm), np.repeat(np.median(bm, axis=1, keepdims=True), nb, axis=1)]
    for L in (4, 2, 1):                                     # groups of 512, 256, 128 samples
        g = bm.reshape(npg, nb // L, L).mean(2)
        mu = LC.nbr_median(g)
        cands.append(np.repeat(mu, L, axis=1))
    res = np.stack([(s2 - 2 * c * s1 + BLK * c * c) for c in cands])     # 5 x pages x blocks
    pick = res.sum(2).argmin(0)
    Lb = np.stack([cands[pick[j]][j] for j in range(npg)])               # pages x blocks
    rb = np.stack([res[pick[j], j] for j in range(npg)]) / BLK
    agg = np.median(rb, axis=1) if scale == "median" else rb.mean(1)
    sig = np.sqrt(np.maximum(agg, 0)) + EPS
    return Lb, sig


def pact_robust(y, **_):
    """PR: PACT 3-pass structure, scale = median of 16 block stds (robust to events)."""
    n = (len(y) // P) * P
    Lb, sig = _block_moments_select(y[:n].reshape(-1, P))
    b = np.repeat(Lb.reshape(-1), BLK)
    s = np.repeat(sig, P)
    return (y[:n] - b) / s, y[:n] - b, "k"


def pact_1pass(y, K=4, scale="median", **_):
    """P1: one pass over the page register. Kept during the pass: block moments and the K largest
    local maxima of y per block (16 x K candidates = FIFO of 64). After the page: PR baseline/scale,
    candidates with (y - L) / sigma above the knob become events. No page buffer, no state."""
    n = (len(y) // P) * P
    yy = y[:n]
    Lb, sig = _block_moments_select(yy.reshape(-1, P), scale)
    b = np.repeat(Lb.reshape(-1), BLK)
    s = np.repeat(sig, P)
    lm = np.zeros(n, bool)
    lm[1:-1] = (yy[1:-1] >= yy[:-2]) & (yy[1:-1] > yy[2:])
    v = np.where(lm, yy, -np.inf).reshape(-1, BLK)
    keep = np.zeros_like(v, bool)
    top = np.argsort(-v, axis=1)[:, :K]
    np.put_along_axis(keep, top, True, axis=1)
    keep &= np.isfinite(v)
    z = np.full(n, -np.inf)
    kk = keep.reshape(-1)
    z[kk] = ((yy - b) / s)[kk]
    return z, yy - b, "k"


def grid_pilot():
    return [("PR", pact_robust, {}), ("P1", pact_1pass, dict(K=4)), ("P1k8", pact_1pass, dict(K=8)),
            ("P1m", pact_1pass, dict(K=4, scale="mean"))]
