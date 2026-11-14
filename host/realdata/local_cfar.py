"""Principle test: normalize the decision by LOCAL, ROBUST location and scale.

    cd host && python realdata/local_cfar.py

Variants (same filter = current sine coefficients, same y as the golden model)
  V0  page    : tau_j = k * sqrt(pi/2) * mean|y| over the page            (current design)
  V1  local   : per block of L samples, d_b = mean|y|                       (tracks change)
  V2  +robust : d~_b = median(d_{b-1}, d_b, d_{b+1}) inside the page        (bounded influence)
  V3  +center : mu~_b = median of block means, d_b = mean|y - mu_b|, decide y - mu~_b > tau_b
                (removes slow nuisance at the block time scale, not the pulse time scale)
Data
  synthetic : STAT (no regression allowed), NONSTAT, STAT + wander, dense events
  real noise: NSTDB bw / em / ma / MIX + injected pulses (layer 1)
  real ECG  : MIT-BIH 12 records (real events), sine and zero-sum filters
Metrics: F1, FP, spread of tau / sigma_noise per block (p10-p90), FP spread across windows.
"""

import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "host"))
sys.path.insert(0, str(HERE))
from isp import defs, gen, golden  # noqa: E402
import l1_injection as L1  # noqa: E402
import run_ecg as E  # noqa: E402
import stress  # noqa: E402

P = defs.PAGE_SAMPLES
C = math.sqrt(math.pi / 2)


LBLK = 128


def thresholds(y, variant, k, L=None):
    L = L or LBLK
    """Per-sample (location, tau) arrays."""
    n = len(y)
    yf = y.astype(float)
    if variant == "V0":
        d = np.abs(yf).reshape(-1, P).mean(1)
        return np.zeros(n), np.repeat(k * C * d, P)
    if variant == "V6":                               # local guarded LOCATION, page-level SCALE
        B = P // L
        blk = yf.reshape(-1, B, L)
        mu_r = nbr_median(blk.mean(2))
        loc = np.repeat(mu_r.reshape(-1), L)
        d = np.abs(yf - loc).reshape(-1, P).mean(1)
        return loc, np.repeat(k * C * d, P)
    B = P // L
    blk = yf.reshape(-1, B, L)                         # pages x blocks x L
    if variant == "V3":
        mu = blk.mean(2)
        mu_r = med3(mu)
        d = np.abs(blk - mu_r[:, :, None]).mean(2)
    elif variant == "V5":                             # guarded location + guarded scale
        mu_r = nbr_median(blk.mean(2))
        d = np.abs(blk - mu_r[:, :, None]).mean(2)
    else:
        mu_r = np.zeros(blk.shape[:2])
        d = np.abs(blk).mean(2)
    if variant in ("V2", "V3"):
        d = med3(d)
    if variant in ("V4", "V5"):                       # guard: block b is NOT in its own estimate
        d = nbr_median(np.abs(blk).mean(2) if variant == "V4" else d)
    loc = np.repeat(mu_r.reshape(-1), L)
    return loc, np.repeat(k * C * d.reshape(-1), L)


def nbr_median(a, r=2):
    """Median of the up-to-2r neighbours (b-r..b+r, b excluded) inside the page."""
    B = a.shape[1]
    out = np.empty_like(a)
    for b in range(B):
        idx = [j for j in range(b - r, b + r + 1) if j != b and 0 <= j < B]
        out[:, b] = np.median(a[:, idx], axis=1)
    return out


def med3(a):
    """Median of (b-1, b, b+1) inside each page; edges use the nearest two + itself."""
    left = np.concatenate([a[:, 1:2], a[:, :-1]], axis=1)
    right = np.concatenate([a[:, 1:], a[:, -2:-1]], axis=1)
    return np.median(np.stack([left, a, right]), axis=0)


def detect(y, variant, k, L=None):
    loc, tau = thresholds(y, variant, k, L)
    above = (y - loc) > tau
    d = np.diff(np.concatenate(([0], above.astype(np.int8), [0])))
    st, en = np.flatnonzero(d == 1), np.flatnonzero(d == -1)
    return [int(s + np.argmax(y[s:e] - loc[s:e])) for s, e in zip(st, en)], loc, tau


def score(pos, ts, lag=15, tol=8):
    free = sorted(pos)
    tp = 0
    for t in ts:
        w = t + lag
        c = [p for p in free if abs(p - w) <= tol]
        if c:
            free.remove(min(c, key=lambda p: abs(p - w)))
            tp += 1
    fp = len(pos) - tp
    pd = tp / len(ts) if len(ts) else 0
    pr = tp / len(pos) if pos else 1
    return (2 * pd * pr / (pd + pr) if pd + pr else 0.0), fp, pd


def keff_spread(tau, yn, L=128):  # spread measured on 128-sample blocks
    s = yn.astype(float).reshape(-1, L).std(1)
    t = tau.reshape(-1, L)[:, 0]
    r = t / s
    return np.percentile(r, 10), np.percentile(r, 50), np.percentile(r, 90)


VARS = ["V0", "V5", "V6"]


def synth_cases():
    h = stress.H["sine"]
    out = []
    x, truth, _, _ = gen.make("STAT")
    xn, _, _, _ = gen.make("STAT", with_pulses=False)
    out.append(("STAT", x, xn, [t for t, _ in truth]))
    x, truth, _, _ = gen.make("NONSTAT")
    xn, _, _, _ = gen.make("NONSTAT", with_pulses=False)
    out.append(("NONSTAT", x, xn, [t for t, _ in truth]))
    rng = np.random.default_rng(3)
    for name, kw in [("wander5", dict(drift=5.0)), ("dense7", dict(per_page=7.0)),
                     ("dense7_A20", dict(per_page=7.0, a_over_sigma=20.0))]:
        xs, xns, ts = stress.make(rng, h=h, **kw)
        base = kw.get("drift", 0) * 1000 * np.sin(2 * np.pi * np.arange(len(xs)) / 3000.0)
        out.append((name, xs, np.rint(xns + base).astype(np.int64) if "drift" in kw else xns, list(ts)))
    return out, h


def run_synth(k=4.0):
    cases, h = synth_cases()
    print(f"\n== synthetic, k = {k} (F1 / FP / tau-sigma p10-p50-p90) ==")
    for name, x, xn, ts in cases:
        y = golden.filter_y(np.asarray(x, np.int64), h)
        yn = golden.filter_y(np.asarray(xn, np.int64), h)
        cells = []
        for v in VARS:
            pos, loc, tau = detect(y, v, k)
            f1, fp, _ = score(pos, ts)
            a, b, c = keff_spread(tau, yn - (loc if v == "V3" else 0).astype(np.int64) if v == "V3" else yn)
            cells.append(f"{v} {f1:.2f}/{fp:4d}/{a:.1f}-{b:.1f}-{c:.1f}")
        print(f"{name:11s} " + " | ".join(cells))


def run_l1(k=4.0):
    print(f"\n== real noise + injected pulses (NSTDB), k = {k}: F1 mean / FP mean (range over windows) ==")
    h = stress.H["sine"]
    rng = np.random.default_rng(20261113)
    res = {}
    for name, xn in L1.windows():
        ts = L1.positions(rng)
        yn = golden.filter_y(xn, h)
        sp = yn.reshape(64, P).std(1)
        gain = sum(h[i] * L1.S[15 - i] for i in range(16)) / 32768
        a = 5 * float(np.median(sp)) / gain
        x = xn.copy()
        for t in ts:
            x[t:t + 16] += np.rint(a * L1.S).astype(np.int64)
        y = golden.filter_y(np.clip(x, -32768, 32767), h)
        for v in VARS:
            pos, loc, tau = detect(y, v, k)
            f1, fp, pd = score(pos, ts)
            res.setdefault((name, v), []).append((f1, fp, pd))
    for name in ("bw", "em", "ma", "MIX"):
        cells = []
        for v in VARS:
            r = np.array(res[(name, v)])
            cells.append(f"{v} F1 {r[:, 0].mean():.2f} Pd {r[:, 2].mean():.2f} FP {r[:, 1].mean():5.1f} ({r[:, 1].min():.0f}-{r[:, 1].max():.0f})")
        print(f"{name:4s} " + " | ".join(cells))
    return res


def run_ecg(k=4.0):
    print(f"\n== real ECG (12 records, +-150 ms), k = {k}: F1 mean (min) / FP mean ==")
    for fname in ("sine", "zm"):
        h = stress.H[fname]
        out = {v: [] for v in VARS}
        for rec in E.RECS:
            x, beats = E.load(rec)
            y = golden.filter_y(x, h)
            for v in VARS:
                pos, _, _ = detect(y, v, k)
                tp = E.match(pos, beats)
                pd = tp / len(beats)
                pr = tp / len(pos) if pos else 1
                out[v].append((2 * pd * pr / (pd + pr) if pd + pr else 0, len(pos) - tp))
        print(f"{fname:4s} " + " | ".join(
            f"{v} {np.mean([a for a, _ in out[v]]):.2f} ({np.min([a for a, _ in out[v]]):.2f}) FP {np.mean([b for _, b in out[v]]):.0f}"
            for v in VARS))


if __name__ == "__main__":
    run_synth()
    run_l1()
    run_ecg()
