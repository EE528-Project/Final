"""Break one assumption at a time on synthetic data, where the noise part is known exactly.

    cd host && python realdata/stress.py

Detector = repo golden model path (filter_y, y > tau, run = event), threshold from page stats.
Variants
  filter    : sine (current, DC gain 1) | zm (same shape minus its mean, DC gain 0)
  estimator : mean  (current: m = mean|y| of the page)
              bmed  (median over 32 blocks of 64 samples of mean|y|; same K mapping)
Metric
  k_eff = median_j tau_j / sigma_noise,j  (sigma from filtering the noise part alone)
          CFAR guarantee holds when k_eff ~ k
  F1 (TP if |pos - (t + 15)| <= 8), FP
"""

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "host"))
from isp import defs, gen, golden  # noqa: E402

P = defs.PAGE_SAMPLES
NPG = 64
N = NPG * P
K4 = golden.k_to_K(4.0)
S = gen.pulse_shape()


def quantize(h_real):
    h_real = np.asarray(h_real, float) / np.abs(h_real).sum()
    h = [int(math.floor(abs(v) * 32767 + 0.5)) * (1 if v >= 0 else -1) for v in h_real]
    while sum(abs(v) for v in h) > 32767:
        i = max(range(16), key=lambda k: (abs(h[k]), -k))
        h[i] -= 1 if h[i] > 0 else -1
    return h


H = {"sine": gen.quantize_coef(), "zm": quantize((S - S.mean())[::-1])}


def make(rng, per_page=0.8, a_over_sigma=5.0, drift=0.0, noise="gauss", h=None):
    """Noise sigma_in = 1000. Pulse amplitude set so that the filter peak = A for filter h."""
    n_ev = int(round(per_page * NPG))
    ts = np.sort(rng.choice(np.arange(64, N - 80, 64), n_ev, replace=False)) + rng.integers(0, 32, n_ev)
    if noise == "gauss":
        nz = rng.normal(0, 1000, N)
    elif noise == "t3":                                  # heavy tail, same variance
        nz = rng.standard_t(3, N) * 1000 / math.sqrt(3)
    elif noise == "ar1":                                 # colored (low-frequency heavy)
        e = rng.normal(0, 1000 * math.sqrt(1 - 0.9 ** 2), N)
        nz = np.zeros(N)
        for i in range(1, N):
            nz[i] = 0.9 * nz[i - 1] + e[i]
    base = drift * 1000 * np.sin(2 * np.pi * np.arange(N) / 3000.0)   # slow wander
    sy = float(np.std(golden.filter_y(np.rint(nz).astype(np.int64), h, 0, NPG)))
    gain = sum(h[i] * S[15 - i] for i in range(16)) / 32768
    a = a_over_sigma * sy / gain
    sig = np.zeros(N)
    for t in ts:
        sig[t:t + 16] += a * S
    x = np.clip(np.rint(nz + base + sig), -32768, 32767).astype(np.int64)
    xn = np.rint(nz).astype(np.int64)
    return x, xn, ts


def taus(y, est, K):
    a = np.abs(y).reshape(NPG, P)
    if est == "mean":
        m = a.sum(1) >> 11
    else:
        m = np.median(a.reshape(NPG, 32, 64).sum(2) >> 6, axis=1).astype(np.int64)
    return (K * m) >> 8


def detect(y, tau):
    above = y > np.repeat(tau, P)
    d = np.diff(np.concatenate(([0], above.astype(np.int8), [0])))
    st, en = np.flatnonzero(d == 1), np.flatnonzero(d == -1)
    return [int(s + np.argmax(y[s:e])) for s, e in zip(st, en)]


def score(pos, ts):
    free = sorted(pos)
    tp = 0
    for t in ts:
        w = t + 15
        c = [p for p in free if abs(p - w) <= 8]
        if c:
            free.remove(min(c, key=lambda p: abs(p - w)))
            tp += 1
    fp = len(pos) - tp
    pd = tp / len(ts) if len(ts) else 0
    pr = tp / len(pos) if pos else 1
    return (2 * pd * pr / (pd + pr) if pd + pr else 0), fp


def cell(seed, filt, est, **kw):
    rng = np.random.default_rng(seed)
    h = H[filt]
    x, xn, ts = make(rng, h=h, **kw)
    y = golden.filter_y(x, h, 0, NPG)
    yn = golden.filter_y(xn, h, 0, NPG)
    tau = taus(y, est, K4)
    sn = yn.reshape(NPG, P).std(1)
    f1, fp = score(detect(y, tau), ts)
    return float(np.median(tau / sn)), f1, fp


def sweep(title, key, values, base):
    print(f"\n== {title} (k = 4; cells: k_eff / F1 / FP, 3 seeds) ==")
    print(f"{key:>10s} | " + " | ".join(f"{f}+{e:4s}" .ljust(18) for f in H for e in ("mean", "bmed")))
    for v in values:
        kw = dict(base, **{key: v})
        out = []
        for f in H:
            for e in ("mean", "bmed"):
                r = np.array([cell(s, f, e, **kw) for s in (1, 2, 3)]).mean(0)
                out.append(f"{r[0]:5.2f} / {r[1]:.2f} / {r[2]:4.0f}".ljust(18))
        print(f"{str(v):>10s} | " + " | ".join(out))


if __name__ == "__main__":
    nominal = dict(per_page=0.8, a_over_sigma=5.0, drift=0.0, noise="gauss")
    sweep("A. event density (events / page)", "per_page", [0.8, 3, 7, 15], nominal)
    sweep("A'. density at A/sigma = 20", "per_page", [0.8, 3, 7, 15], dict(nominal, a_over_sigma=20.0))
    sweep("B. amplitude A/sigma (density 0.8)", "a_over_sigma", [5, 10, 20, 50], nominal)
    sweep("C. slow baseline wander (x sigma_in)", "drift", [0, 1, 5, 20], nominal)
    sweep("D. noise type", "noise", ["gauss", "t3", "ar1"], nominal)
