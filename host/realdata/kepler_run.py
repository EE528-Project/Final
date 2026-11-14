"""Real data that MEETS the conditions: Kepler long-cadence photometry, planetary transits.

    cd host && python realdata/kepler_run.py

Pre-registered (fixed before looking at results)
  targets   : 15 stars (targets.json): confirmed planet with P 1-30 d, duration 2-7.5 h,
              per-transit SNR 5-25, no FALSE POSITIVE KOI on the star (first 15 by kepid)
  truth     : transits of the qualifying planets with >= 80 % valid in-transit cadences;
              events near any other KOI transit (or a gappy target transit) are "don't care"
  series    : SAP_FLUX (raw, has instrument / stellar nuisance) and PDCSAP_FLUX (pipeline-
              corrected). Quality != 0 or NaN -> gap, filled by linear interpolation. Per quarter
              divided by its median, negated (dips positive), scaled so the point-to-point
              robust sigma = 1000 LSB, clipped to int16. First floor(n / 2048) pages
  filter    : box of D = round(duration / 29.4 min) samples (2..16), L1-normalized, 16 taps
  detector  : V0 (current) and V6 (guarded local location, page scale), k in {3,3.5,4,4.5,5}
  match     : event within ceil(D/2) + 1 of transit centre + D/2 - 1 (filter peak)
  prediction: FP on white Gaussian noise of the same length, same filter and variant
"""

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "host"))
sys.path.insert(0, str(HERE))
from isp import defs, golden  # noqa: E402
import ablation as AB  # noqa: E402
import stress  # noqa: E402

P = defs.PAGE_SAMPLES
CAD_D = 29.4244 / 60 / 24
KS = AB.KS
VARS = ["V0", "V6"]


# ---------------------------------------------------------------- FITS (Kepler LC) reader

def _cards(raw, off):
    cards = {}
    order = []
    while True:
        block = raw[off:off + 2880].decode("ascii")
        off += 2880
        for i in range(36):
            c = block[80 * i:80 * (i + 1)]
            key = c[:8].strip()
            if key == "END":
                return cards, order, off
            if c[8:10] == "= ":
                v = c[10:].split("/")[0].strip().strip("'").strip()
                cards[key] = v
                order.append(key)


def read_lc(path):
    raw = path.read_bytes()
    _, _, off = _cards(raw, 0)                 # primary (no data)
    h, _, off = _cards(raw, off)
    nrow, rowb, nf = int(h["NAXIS2"]), int(h["NAXIS1"]), int(h["TFIELDS"])
    fmt = {"D": ">f8", "E": ">f4", "J": ">i4", "I": ">i2", "B": "u1"}
    names, dtypes = [], []
    for i in range(1, nf + 1):
        t = h[f"TFORM{i}"]
        rep = int(t[:-1]) if t[:-1] else 1
        names.append(h[f"TTYPE{i}"])
        dtypes.append((fmt[t[-1]], rep) if rep > 1 else fmt[t[-1]])
    dt = np.dtype(list(zip(names, dtypes)))
    assert dt.itemsize == rowb
    d = np.frombuffer(raw[off:off + nrow * rowb], dtype=dt)
    return d


def series(kid, col):
    files = sorted((HERE / "kepler" / kid).glob("*_llc.fits"))
    cad, tim, val = [], [], []
    for f in files:
        d = read_lc(f)
        flux = d[col].astype(float)
        ok = np.isfinite(flux) & (d["SAP_QUALITY"] == 0) & np.isfinite(d["TIME"])
        if ok.sum() < 100:
            continue
        rel = -(flux[ok] / np.median(flux[ok]) - 1.0)          # dips -> positive
        cad.append(d["CADENCENO"][ok].astype(int))
        tim.append(d["TIME"][ok].astype(float))
        val.append(rel)
    cad, tim, val = np.concatenate(cad), np.concatenate(tim), np.concatenate(val)
    o = np.argsort(cad)
    cad, tim, val = cad[o], tim[o], val[o]
    grid = np.arange(cad[0], cad[-1] + 1)
    valid = np.zeros(len(grid), bool)
    valid[cad - cad[0]] = True
    v = np.interp(grid, cad, val)
    t = np.interp(grid, cad, tim)
    sw = 1.4826 * np.median(np.abs(np.diff(val))) / math.sqrt(2)
    n = (len(v) // P) * P
    v, t, valid = v[:n], t[:n], valid[:n]
    # point-to-point sigma = 1000 LSB, but never clip (a real sensor sets its gain to avoid saturation)
    scale = min(1000.0 / sw, 32767.0 / np.abs(v).max())
    x = np.rint(v * scale).astype(np.int64)
    return x, t, valid


# ---------------------------------------------------------------- truth

def transits(k, t):
    n0 = math.ceil((t[0] - k["t0"]) / k["P"])
    n1 = math.floor((t[-1] - k["t0"]) / k["P"])
    return [k["t0"] + i * k["P"] for i in range(n0, n1 + 1)]


def idx_of(tc, t):
    return float(np.interp(tc, t, np.arange(len(t))))


def qualifies(k):
    snr1 = k["snr"] / math.sqrt(1400 / k["P"])
    return k["disp"] == "CONFIRMED" and 1 <= k["P"] <= 30 and 2 <= k["dur_h"] <= 7.5 and 5 <= snr1 <= 25


def box_filter(D):
    return stress.quantize(np.r_[np.ones(D), np.zeros(16 - D)])


def evaluate(pos, truth_idx, dc_idx, D):
    lag, tol = D / 2 - 1, math.ceil(D / 2) + 1
    free = sorted(pos)
    tp = 0
    for c in truth_idx:
        w = c + lag
        cand = [p for p in free if abs(p - w) <= tol]
        if cand:
            free.remove(min(cand, key=lambda p: abs(p - w)))
            tp += 1
    fp = sum(1 for p in free if not any(abs(p - (c + lag)) <= tol for c in dc_idx))
    pd = tp / len(truth_idx) if truth_idx else 0.0
    pr = tp / (tp + fp) if tp + fp else 1.0
    return dict(tp=tp, fp=fp, n=len(truth_idx), pd=pd, f1=(2 * pd * pr / (pd + pr) if pd + pr else 0.0))


def gauss_fp(h, n, v, k, seeds=(1, 2, 3)):
    out = []
    for s in seeds:
        xn = np.rint(np.random.default_rng(s).normal(0, 1000, n)).astype(np.int64)
        y = golden.filter_y(xn, h, 0, n // P)
        out.append(len(AB.detect(y, v, k)))
    return float(np.mean(out))


def surrogate_fp(x, h, v, k, seeds=(11, 12)):
    """Prediction from the data's own spectrum: Gaussian noise with the same power spectrum
    (phase-randomized surrogate), same filter and variant."""
    n = len(x)
    X = np.fft.rfft(x.astype(float) - x.mean())
    out = []
    for s in seeds:
        ph = np.exp(2j * np.pi * np.random.default_rng(s).random(len(X)))
        ph[0] = 1
        z = np.fft.irfft(np.abs(X) * ph, n)
        z = np.clip(np.rint(z), -32768, 32767).astype(np.int64)
        y = golden.filter_y(z, h, 0, n // P)
        out.append(len(AB.detect(y, v, k)))
    return float(np.mean(out))


def main():
    AB.GAMMA = 1.475
    tg = json.load(open(HERE / "kepler" / "targets.json"))
    res = []
    gcache = {}
    for kid, kois in tg.items():
        for col in ("SAP_FLUX", "PDCSAP_FLUX"):
            x, t, valid = series(kid, col)
            for k in kois:
                if not qualifies(k):
                    continue
                D = int(min(16, max(2, round(k["dur_h"] / 24 / CAD_D))))
                h = box_filter(D)
                truth, dc = [], []
                for kk in kois:
                    for tc in transits(kk, t):
                        c = idx_of(tc, t)
                        lo, hi = int(c - D / 2), int(c + D / 2) + 1
                        if lo < 0 or hi > len(x):
                            continue
                        good = valid[lo:hi].mean() >= 0.8
                        (truth if (kk is k and good) else dc).append(c)
                y = golden.filter_y(x, h, 0, len(x) // P)
                for v in VARS:
                    for kv in KS:
                        e = evaluate(AB.detect(y, v, kv), truth, dc, D)
                        key = (D, len(x), v, kv)
                        if key not in gcache:
                            gcache[key] = gauss_fp(h, len(x), v, kv)
                        res.append(dict(kid=kid, koi=k["name"], col=col, D=D, npages=len(x) // P,
                                        v=v, k=kv, fp_gauss=gcache[key], fp_surr=surrogate_fp(x, h, v, kv), **e))
        print(f"{kid} done", flush=True)
    json.dump(res, open(HERE / "kepler_results.json", "w"))
    report(res)


def report(res):
    for col in ("SAP_FLUX", "PDCSAP_FLUX"):
        print(f"\n== {col}: pooled over targets ==")
        for v in VARS:
            line = []
            for kv in KS:
                rs = [r for r in res if r["col"] == col and r["v"] == v and r["k"] == kv]
                f1 = np.mean([r["f1"] for r in rs])
                tp, n = sum(r["tp"] for r in rs), sum(r["n"] for r in rs)
                fp, fg = sum(r["fp"] for r in rs), sum(r["fp_gauss"] for r in rs)
                fs = sum(r["fp_surr"] for r in rs)
                line.append(f"k{kv:g}: F1 {f1:.2f} Pd {tp / n:.2f} FP {fp} (white {fg:.0f}, spectrum {fs:.0f})")
            print(f"  {v}  " + "\n      ".join(line))


if __name__ == "__main__":
    main()
