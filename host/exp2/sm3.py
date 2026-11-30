"""SM3 smoke (SPEC/experiments.md SM3, go/no-go fixed before running): forest gunshots (40 Belize AudioMoth clips)
as a prediction test of the start-state principle. In-sample best recall within the 10x budget, no held-out choice.

    cd host && python -P exp2/sm3.py CLIP_DIR    # -> results/smoke/SM3_gunshot.md
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _jobs import JOBS  # noqa: E402  (2 processes max)

import wave
from multiprocessing import Pool

import numpy as np
import scipy.signal

import core  # noqa: E402
import dets as D  # noqa: E402
from x52 import P, ROOT, stress  # noqa: E402
from isp import golden  # noqa: E402

FS = 8000
NPG = 15
A0 = 2 * P
TOL = 400
S9 = [(a, b) for a in (32, 128, 512) for b in (512, 2048, 8192)]
FAMS = ["D2", "R2w", "RB", "Sa", "G1", "G2"]
NAMES = {"D2": "stateful", "R2w": "page-local", "RB": "backward-pass start", "Sa": "stored sketch of the previous page",
         "G1": "lookback L = 1", "G2": "lookback L = 2"}


def read(path):
    with wave.open(str(path), "rb") as w:
        assert w.getframerate() == FS and w.getsampwidth() == 2 and w.getnchannels() == 1
        return np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(np.int64)


def onset(x):
    v = x.astype(float) - x.mean()
    e = np.sqrt(np.convolve(v * v, np.ones(80) / 80, mode="same"))
    pk = int(np.argmax(e))
    thr = max(e[pk] / 10, 1.413 * np.median(e))
    left = np.nonzero(e[:pk] <= thr)[0]
    return int(left[-1] + 1) if len(left) else 0


def grid():
    g = [x for x in D.grid() if x[0] == "D2"]
    g += [("R2w", D.per_page(D.d2_running_pageinit), dict(Tb=a, Ts=b)) for a, b in S9]
    g += [("RB", D.per_page(D.d2_running_revstart), dict(Tb=a, Ts=b)) for a, b in S9]
    g += [("Sa", D.d2_running_sketch, dict(Tb=a, Ts=b)) for a, b in S9]
    g += [(f"G{L}", D.lookback(D.d2_running_pagestart, L), dict(Tb=a, Ts=b)) for L in (1, 2) for a, b in S9]
    return g


def run_clip(path):
    x0 = read(path)
    t = onset(x0)
    n = NPG * P
    if t >= n:
        return None
    x = x0[:n]
    h = stress.quantize(scipy.signal.firwin(16, [300, 3000], pass_zero=False, fs=FS))
    y = golden.filter_y(x, h, 0, NPG).astype(float)
    truth = np.array([t - A0]) if t >= A0 else np.zeros(0, np.int64)
    n_s = n - A0
    ideal = core.ideal_bytes(truth, n_s)
    out = {}
    for det, fn, kw in grid():
        z, s, kind = fn(y, x=x, h=h, **kw) if det == "Sa" else fn(y, **kw)
        ev = core.events if det == "D2" else core.events_paged
        for kb in (D.KGRID if kind == "k" else D.RGRID):
            off = kb if kind == "k" else 1 + (kb - 1) / 2
            pos = ev(z, s, kb, off, 0, TOL)
            pos = pos[pos >= A0] - A0
            out[(det, D.sname(det, kw), float(kb))] = np.array([len(truth), core.match(pos, truth, TOL),
                                                               core.nbytes(pos, n_s), ideal])
    return out


def main():
    clips = sorted(_p.Path(_s.argv[1]).glob("*.wav"))
    with Pool(JOBS) as pool:
        res = [r for r in pool.map(run_clip, clips, chunksize=2) if r is not None]
    tot = {}
    for r in res:
        for k, v in r.items():
            tot[k] = tot.get(k, 0) + v
    best = {}
    for (det, sname, kb), (nt, tp, by, ideal) in tot.items():
        rho = by / max(ideal, 1)
        rec = tp / max(nt, 1)
        if rho <= 10 and rec > best.get(det, (-1,))[0]:
            best[det] = (rec, sname, kb, rho)
    nt = tot[next(iter(tot))][0]
    L = ["# SM3 smoke: forest gunshots (2026-11-30, exploratory)", "",
         f"{len(res)} of {len(clips)} clips used (onset within 15 pages); {int(nt)} shots scored from page 2. "
         "In-sample best recall within ten times the true-event bytes (no held-out choice).", "",
         "| detector | best recall (budget 10x) | difference to stateful | setting |", "|---|---|---|---|"]
    r0 = best["D2"][0]
    for f in FAMS:
        rec, sname, kb, rho = best.get(f, (np.nan, "-", np.nan, np.nan))
        L.append(f"| {NAMES[f]} | {rec:.3f} | {rec - r0:+.3f} | {sname}, knob {kb}, rho {rho:.1f} |")
    feas = r0 >= 0.3
    go = feas and (r0 - best["R2w"][0] >= 0.05)
    verdict = "GO" if go else ("feasible, but the page-local loss is below 0.05 (differs from the prediction)" if feas
                               else "NO-GO (not feasible)")
    L += ["", f"**Go/no-go (fixed before running): {verdict}**"]
    txt = "\n".join(L) + "\n"
    out = ROOT / "results" / "smoke"
    out.mkdir(exist_ok=True)
    (out / "SM3_gunshot.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
