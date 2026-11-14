"""Layer 1 pilot: real noise (MIT-BIH NSTDB) + injected pulses with known positions.

    cd host && python realdata/l1_injection.py

Noise: bw (baseline wander), em (electrode motion), ma (muscle artifact), 360 Hz, 12-bit.
Each 64-page window (131072 samples) of either channel is one trial (4 windows x 2 channels).
MIX: 16 pages each of ma, em, bw, em (a real noise whose type and level change).
Injection: 50 STAT pulses (half-sine, 16 samples), spacing >= 64, the SAME input for
both filters; amplitude so that the current filter's peak = 5 x median page sigma_y.
Detector: repo golden model (bit-exact). FIXED tau = round(k * sigma_y over the window)
(one-time oracle calibration), ADAPTIVE K = k_to_K(k).
Gaussian reference: same filter, white Gaussian noise -> FP count expected under A4.
"""

import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "host"))
sys.path.insert(0, str(HERE))
from isp import defs, gen, golden  # noqa: E402
import run_ecg  # noqa: E402  (format 212 reader)
import stress  # noqa: E402   (filters)

P = defs.PAGE_SAMPLES
N = 64 * P
SCALE = 8
S = gen.pulse_shape()
H = stress.H                                     # sine (current), zm (sum 0)
KS = [3.0, 4.0, 5.0]


def read_noise(name, ch):
    b = np.fromfile(HERE / "nstdb" / f"{name}.dat", dtype=np.uint8).astype(np.int32).reshape(-1, 3)
    if ch == 0:
        v = b[:, 0] | ((b[:, 1] & 0x0F) << 8)
    else:
        v = b[:, 2] | ((b[:, 1] & 0xF0) << 4)
    return np.where(v >= 2048, v - 4096, v) * SCALE


def windows():
    out = []
    for name in ("bw", "em", "ma"):
        for ch in (0, 1):
            v = read_noise(name, ch)
            for w in range(len(v) // N):
                out.append((name, v[w * N:(w + 1) * N].astype(np.int64)))
    seg = 16 * P
    parts = []
    for i, name in enumerate(("ma", "em", "bw", "em")):
        v = read_noise(name, 0)
        parts.append(v[(i + 1) * seg:(i + 2) * seg])
    out.append(("MIX", np.concatenate(parts).astype(np.int64)))
    return out


def positions(rng, n=50):
    ts = []
    while len(ts) < n:
        t = int(rng.integers(64, N - 80))
        if all(abs(t - u) >= 64 for u in ts):
            ts.append(t)
    return sorted(ts)


def match(pos, ts):
    free = sorted(pos)
    tp = 0
    for t in ts:
        c = [p for p in free if abs(p - (t + 15)) <= defs.MATCH_TOL]
        if c:
            free.remove(min(c, key=lambda p: abs(p - (t + 15))))
            tp += 1
    return tp


def page_sigma(y):
    return y.reshape(64, P).std(1)


def run_one(x, xn, ts, h, mode, k, sig_glob):
    if mode == "ADAPTIVE":
        res = golden.detect(x, h, defs.MODE_ADAPTIVE, K=golden.k_to_K(k))
    else:
        res = golden.detect(x, h, defs.MODE_FIXED, tau=int(round(k * sig_glob)))
    pos = [p for _, p, _ in res.events]
    tp = match(pos, ts)
    fp = len(pos) - tp
    pd = tp / len(ts)
    pr = tp / len(pos) if pos else 1.0
    f1 = 2 * pd * pr / (pd + pr) if pd + pr else 0.0
    tau = np.array([pg["tau"] for pg in res.pages])
    return fp, pd, f1, tau


def gauss_fp(h, k, seeds=(1, 2, 3)):
    fps = []
    for s in seeds:
        xn = np.rint(np.random.default_rng(s).normal(0, 1000, N)).astype(np.int64)
        res = golden.detect(xn, h, defs.MODE_ADAPTIVE, K=golden.k_to_K(k))
        fps.append(len(res.events))
    return float(np.mean(fps))


def main():
    rng = np.random.default_rng(20261113)
    gref = {(f, k): gauss_fp(H[f], k) for f in H for k in KS}
    rows = []
    for wi, (name, xn) in enumerate(windows()):
        ts = positions(rng)
        yn = {f: golden.filter_y(xn, H[f]) for f in H}
        sp = {f: page_sigma(yn[f]) for f in H}
        gain = {f: sum(H[f][i] * S[15 - i] for i in range(16)) / 32768 for f in H}
        a = 5 * float(np.median(sp["sine"])) / gain["sine"]        # same input for both filters
        x = xn.copy()
        for t in ts:
            x[t:t + 16] += np.rint(a * S).astype(np.int64)
        x = np.clip(x, -32768, 32767)
        # diagnostics (noise only here; on real use they come from the data)
        y0 = yn["sine"].astype(float)
        kurt = float(((y0 - y0.mean()) ** 4).mean() / y0.var() ** 2 - 3)
        white = math.sqrt(sum(v * v for v in H["sine"]) / sum(v * v for v in H["zm"]))
        nuis = float(yn["sine"].std() / yn["zm"].std()) / white          # 1 = white
        swing = float(sp["sine"].max() / sp["sine"].min())
        snr = {f: gain[f] * a / float(np.median(sp[f])) for f in H}    # effective A/sigma
        pick = max(H, key=lambda f: gain[f] / float(np.median(sp[f])))  # G_h / sigma_h rule
        for f in H:
            for mode in ("FIXED", "ADAPTIVE"):
                for k in KS:
                    fp, pd, f1, tau = run_one(x, xn, ts, H[f], mode, k, float(yn[f].std()))
                    keff = tau / sp[f]
                    rows.append(dict(win=wi, noise=name, filt=f, mode=mode, k=k, fp=fp, pd=pd, f1=f1,
                                     keff_p10=float(np.percentile(keff, 10)),
                                     keff_p50=float(np.median(keff)),
                                     keff_p90=float(np.percentile(keff, 90)),
                                     fp_gauss=gref[(f, k)], kurt=kurt, nuis=nuis, swing=swing,
                                     snr=snr[f], pick=pick))
    import csv
    with open(HERE / "l1_results.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print("gaussian reference FP (adaptive):", {f"{f},k={k}": v for (f, k), v in gref.items()})
    return rows


if __name__ == "__main__":
    main()
