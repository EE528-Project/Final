"""Ablation of literature-backed steps, each fixing one cause (README 6th section).

    cd host && python realdata/ablation.py

  V0  current          : tau = k * C * mean_page |y|
  V6  + location (C1)  : loc_b = median of neighbour block means (guard = own block),
                         tau = k * C * mean_page |y - loc|          [two-parameter CFAR, ECG baseline]
  V7  + winsor   (C2)  : s0 = C * mean_page |y - loc| ; tau = k * mean_page min(|y - loc|, a s0) / w(a)
                         a = 3 (robust-statistics convention), w(a) = E min(|Z|, a)   [censored / TM CFAR]
  V8  + homogeneity (A3): per block d_b = mean |y - loc|; block "elevated" if d_b > gamma * median_b d_b;
                         page non-homogeneous if two ADJACENT blocks are elevated (bursts are wide,
                         targets are narrow). Then tau_b = k * C * median of neighbour d (guard);
                         else V7.  gamma: 1 % false switch on homogeneous Gaussian noise  [VI-CFAR]
Constants are fixed from principles / Gaussian simulation, never from the real data.
"""

import math
import sys
from pathlib import Path

import numpy as np
from scipy.stats import norm

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "host"))
sys.path.insert(0, str(HERE))
from isp import defs, golden  # noqa: E402
import l1_injection as L1  # noqa: E402
import local_cfar as LC  # noqa: E402
import run_ecg as E  # noqa: E402
import stress  # noqa: E402

P = defs.PAGE_SAMPLES
C = math.sqrt(math.pi / 2)
L = 128
B = P // L
A_W = 3.0
W_A = math.sqrt(2 / math.pi) * (1 - math.exp(-A_W ** 2 / 2)) + 2 * A_W * norm.sf(A_W)   # E min(|Z|, a)
KS = [3.0, 3.5, 4.0, 4.5, 5.0]
VARS = ["V0", "V6", "V7", "V8"]


def location(blk):
    return LC.nbr_median(blk.mean(2))


def block_d(y, loc):
    return np.abs(y - loc).reshape(-1, B, L).mean(2)


def elevated_pairs(d, gamma):
    med = np.median(d, axis=1, keepdims=True)
    el = d > gamma * med
    return np.any(el[:, 1:] & el[:, :-1], axis=1)


GAMMA = None


def calibrate_gamma(h, trials=40, target=0.01):
    """gamma so that only 1 % of homogeneous Gaussian pages are called non-homogeneous."""
    stats = []
    for s in range(trials):
        xn = np.rint(np.random.default_rng(1000 + s).normal(0, 1000, 64 * P)).astype(np.int64)
        y = golden.filter_y(xn, h).astype(float)
        blk = y.reshape(-1, B, L)
        loc = np.repeat(location(blk).reshape(-1), L)
        d = block_d(y, loc)
        med = np.median(d, axis=1, keepdims=True)
        r = d / med
        pair = np.minimum(r[:, 1:], r[:, :-1]).max(1)     # largest adjacent-pair minimum ratio
        stats += list(pair)
    return float(np.quantile(stats, 1 - target))


def thresholds(y, v, k):
    yf = y.astype(float)
    n = len(yf)
    if v == "V0":
        return np.zeros(n), np.repeat(k * C * np.abs(yf).reshape(-1, P).mean(1), P)
    blk = yf.reshape(-1, B, L)
    loc = np.repeat(location(blk).reshape(-1), L)
    r = np.abs(yf - loc)
    d_page = r.reshape(-1, P).mean(1)
    if v == "V6":
        return loc, np.repeat(k * C * d_page, P)
    s0 = C * d_page
    clip = np.minimum(r.reshape(-1, P), A_W * s0[:, None])
    tau_page = k * clip.mean(1) / W_A
    if v == "V7":
        return loc, np.repeat(tau_page, P)
    d = block_d(yf, loc)
    nonhom = elevated_pairs(d, GAMMA)
    tau_loc = k * C * LC.nbr_median(d)                         # pages x blocks
    tau = np.where(nonhom[:, None], tau_loc, tau_page[:, None])
    return loc, np.repeat(tau.reshape(-1), L)


def detect(y, v, k):
    loc, tau = thresholds(y, v, k)
    above = (y - loc) > tau
    d = np.diff(np.concatenate(([0], above.astype(np.int8), [0])))
    st, en = np.flatnonzero(d == 1), np.flatnonzero(d == -1)
    return [int(s + np.argmax(y[s:e] - loc[s:e])) for s, e in zip(st, en)]


def best_k(rows):
    """rows: {k: [(f1, fp), ...]} -> (k*, mean f1, mean fp, fp min, fp max)"""
    k = max(rows, key=lambda q: np.mean([a for a, _ in rows[q]]))
    f = np.array(rows[k])
    return k, f[:, 0].mean(), f[:, 1].mean(), f[:, 1].min(), f[:, 1].max()


def main():
    global GAMMA
    h = stress.H["sine"]
    GAMMA = calibrate_gamma(h)
    print(f"constants: a = {A_W}, w(a) = {W_A:.4f}, gamma (1 % false switch, Gaussian) = {GAMMA:.3f}")
    table = {}

    # synthetic
    cases, _ = LC.synth_cases()
    for name, x, xn, ts in cases:
        y = golden.filter_y(np.asarray(x, np.int64), h)
        for v in VARS:
            table[(name, v)] = {k: [LC.score(detect(y, v, k), ts)[:2]] for k in KS}
    # real noise + injection
    rng = np.random.default_rng(20261113)
    for name, xn in L1.windows():
        ts = L1.positions(rng)
        yn = golden.filter_y(xn, h)
        a = 5 * float(np.median(yn.reshape(64, P).std(1))) / (sum(h[i] * L1.S[15 - i] for i in range(16)) / 32768)
        x = xn.copy()
        for t in ts:
            x[t:t + 16] += np.rint(a * L1.S).astype(np.int64)
        y = golden.filter_y(np.clip(x, -32768, 32767), h)
        for v in VARS:
            for k in KS:
                table.setdefault((name, v), {}).setdefault(k, []).append(LC.score(detect(y, v, k), ts)[:2])
    # real ECG, current coefficients
    for rec in E.RECS:
        x, beats = E.load(rec)
        y = golden.filter_y(x, h)
        for v in VARS:
            for k in KS:
                pos = detect(y, v, k)
                tp = E.match(pos, beats)
                pd, pr = tp / len(beats), (tp / len(pos) if pos else 1)
                table.setdefault(("ECG", v), {}).setdefault(k, []).append(
                    (2 * pd * pr / (pd + pr) if pd + pr else 0, len(pos) - tp))

    order = ["STAT", "NONSTAT", "dense7", "dense7_A20", "wander5", "bw", "em", "ma", "MIX", "ECG"]
    print("\nbest-k F1 (k*) / FP mean [min-max over windows]")
    print(f"{'data':11s} " + " | ".join(f"{v:^26s}" for v in VARS))
    for name in order:
        cells = []
        for v in VARS:
            k, f1, fp, lo, hi = best_k(table[(name, v)])
            cells.append(f"{f1:.2f} (k{k:g}) FP {fp:5.1f} [{lo:.0f}-{hi:.0f}]".ljust(26))
        print(f"{name:11s} " + " | ".join(cells))
    # predictability on STAT: FP at k = 3 vs the model (only V0 is calibrated)
    print("\nSTAT FP at k = 3 (model for V0: 38.5):",
          {v: table[("STAT", v)][3.0][0][1] for v in VARS})


if __name__ == "__main__":
    main()
