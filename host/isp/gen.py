"""Data sets STAT and NONSTAT (SPEC/02-algorithm.md 8, 9; I7; I8 3).

    cd host && python -m isp.gen            # vectors/STAT, vectors/NONSTAT

Random draw order (fixed, so a seed always gives the same files):
    1. pulse start positions   2. Gaussian noise
"""

import argparse
import json
import math

import numpy as np

from . import defs

N_SAMPLES = defs.FLASH_PAGES * defs.PAGE_SAMPLES        # 131072
SIGMA_IN = 1000.0
SEG_PAGES = 16                                           # NONSTAT segment length
SETS = {
    "STAT":    dict(seed=20261110, n_events=50, scales=[1.0, 1.0, 1.0, 1.0]),
    "NONSTAT": dict(seed=20261111, n_events=52, scales=[1.0, 2.0, 0.5, 1.0]),
}
MIN_SEP = 64          # min distance between pulse starts, and from segment edges
T_LO = 64             # t in [T_LO, seg_end - T_HI_MARGIN]
T_HI_MARGIN = 80      # N - 80 for the whole record


def pulse_shape():
    """s[i] = sin(pi (i + 0.5) / 16), i = 0..15 (02-algorithm 8)."""
    return np.array([math.sin(math.pi * (i + 0.5) / 16) for i in range(defs.NTAPS)])


def _round_half_away(v):
    return int(math.floor(abs(v) + 0.5)) * (1 if v >= 0 else -1)


def quantize_coef():
    """02-algorithm 9: time-reversed pulse, L1 = 1, Q1.15, sum|h| <= 32767."""
    s = pulse_shape()
    h_real = [s[15 - i] / s.sum() for i in range(defs.NTAPS)]
    h = [_round_half_away(v * 32767) for v in h_real]
    while sum(abs(v) for v in h) > 32767:
        i = max(range(len(h)), key=lambda k: (abs(h[k]), -k))   # first index on tie
        h[i] -= 1 if h[i] > 0 else -1
    return h


def round_half_up(v):
    return int(math.floor(v + 0.5))


def sigma_y_of(h, sigma_in=SIGMA_IN):
    """02-algorithm 8.1: analytic noise std of y."""
    return sigma_in * math.sqrt(sum(v * v for v in h)) / 32768


def tau_fixed_of(h):
    return round_half_up(4 * sigma_y_of(h))


def input_amplitude(h, A):
    """Input pulse amplitude a so that the filter peak y[t+15] equals A."""
    s = pulse_shape()
    gain = sum(h[i] * s[15 - i] for i in range(defs.NTAPS)) / 32768
    return float(A / gain)


def _draw_positions(rng, n, lo, hi, taken):
    """n starts in [lo, hi], each >= MIN_SEP from every other start."""
    out = []
    while len(out) < n:
        t = int(rng.integers(lo, hi + 1))
        if all(abs(t - u) >= MIN_SEP for u in taken + out):
            out.append(t)
    return out


def positions(name, rng):
    cfg = SETS[name]
    if name == "STAT":
        ts = _draw_positions(rng, cfg["n_events"], T_LO, N_SAMPLES - T_HI_MARGIN, [])
    else:
        seg = SEG_PAGES * defs.PAGE_SAMPLES
        per = cfg["n_events"] // len(cfg["scales"])
        ts = []
        for g in range(len(cfg["scales"])):
            ts += _draw_positions(rng, per, g * seg + T_LO,
                                  (g + 1) * seg - T_HI_MARGIN, ts)
    return sorted(ts)


def noise_scale_per_page(name):
    return [float(sc) for sc in SETS[name]["scales"] for _ in range(SEG_PAGES)]


def make(name, seed=None, with_pulses=True):
    """Return (x int16 array, truth list of (t, a), meta dict). No files."""
    cfg = SETS[name]
    seed = cfg["seed"] if seed is None else seed
    rng = np.random.default_rng(seed)
    h = quantize_coef()
    sy = sigma_y_of(h)
    A = 5 * sy
    a = input_amplitude(h, A)
    ts = positions(name, rng)
    scale = np.repeat(np.array(noise_scale_per_page(name)), defs.PAGE_SAMPLES)
    sig = rng.normal(0.0, 1.0, N_SAMPLES) * SIGMA_IN * scale
    if with_pulses:
        s = pulse_shape()
        for t in ts:
            sig[t:t + defs.NTAPS] += a * s
    x = np.clip(np.rint(sig), -32768, 32767).astype(np.int16)
    meta = dict(set=name, seed=seed, sigma_in=SIGMA_IN, a=a, sigma_y=sy, A=A,
                tau_fixed=tau_fixed_of(h), n_samples=N_SAMPLES,
                n_events=len(ts) if with_pulses else 0,
                noise_scale_per_page=noise_scale_per_page(name))
    truth = [(t, a) for t in ts] if with_pulses else []
    return x, truth, meta, h


def words_of(x):
    """I7 1: word m = x[2m] in bits[15:0], x[2m+1] in bits[31:16]."""
    u = x.astype("<i2").view("<u4")
    return u


def write_set(name, outdir=None):
    x, truth, meta, h = make(name)
    d = (outdir or defs.VECTORS) / name
    d.mkdir(parents=True, exist_ok=True)
    x.astype("<i2").tofile(d / "samples.bin")
    (d / "samples.memh").write_text("".join(f"{w:08x}\n" for w in words_of(x)))
    (d / "coef.txt").write_text("".join(f"{v}\n" for v in h))
    (d / "truth.csv").write_text("t,a\n" + "".join(f"{t},{a!r}\n" for t, a in truth))
    (d / "meta.json").write_text(json.dumps(meta, indent=2) + "\n")
    return d


def load_set(name, vdir=None):
    """Read a generated set: (x, h, truth, meta)."""
    d = (vdir or defs.VECTORS) / name
    x = np.fromfile(d / "samples.bin", dtype="<i2")
    h = [int(v) for v in (d / "coef.txt").read_text().split()]
    lines = (d / "truth.csv").read_text().strip().splitlines()[1:]
    truth = [(int(l.split(",")[0]), float(l.split(",")[1])) for l in lines]
    meta = json.loads((d / "meta.json").read_text())
    return x, h, truth, meta


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--set", choices=list(SETS), action="append")
    args = ap.parse_args()
    for name in args.set or list(SETS):
        d = write_set(name)
        print(f"wrote {d.relative_to(defs.ROOT)}")


if __name__ == "__main__":
    main()
