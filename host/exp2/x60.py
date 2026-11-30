"""X60: mechanism test on the X55 segments (SPEC/experiments.md X60, rules fixed before running). Page-local running
mean with different start states: own page (R2w), robust median start (Rm), PACT (P), call-masked oracle (M), exact
previous-page statistics (Sk, upper bound for any stored sketch) and a write-time 17-value autocovariance sketch (Sa),
against the stateful detector (D2) and lookback (G1, G2).

    cd host && python exp2/x60.py            # runs + report -> results/X60_mechanism_starts.md
    cd host && python exp2/x60.py --analyse  # report from the saved curves
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _jobs import JOBS  # noqa: E402  (2 processes max)

import csv
import gzip
import json
from multiprocessing import Pool

import numpy as np
import pandas as pd

import core  # noqa: E402
import dets as D  # noqa: E402
import x52  # noqa: E402
import x55  # noqa: E402
from x52 import P, UNITS, ROOT, golden, tint  # noqa: E402

A0 = 32768                                        # first scored sample (page 16)
K_MAD = np.sqrt(2 / np.pi) / 0.6745               # mean / median absolute deviation for a normal distribution
ENV = 120                                         # 5 ms RMS window at 24 kHz
SEARCH = 1800                                     # +-75 ms around the annotation for the envelope maximum
MARGIN = 240                                      # 10 ms added on both sides of a call extent
S9 = [(a, b) for a in (32, 128, 512) for b in (512, 2048, 8192)]
STARTS = ["R2w", "Rm", "M", "Sk", "Sa"]
FAMS = ["R2w", "Rm", "P", "M", "Sk", "Sa", "G1", "G2"]
NAMES = {"D2": "stateful", "R2w": "page-local, own-page start", "Rm": "page-local, robust median start",
         "P": "PACT (robust page detector)", "M": "page-local, call-masked start (oracle)",
         "Sk": "page-local, previous-page statistics (oracle sketch)", "Sa": "page-local, stored 17-value sketch",
         "G1": "lookback L = 1", "G2": "lookback L = 2"}
CURVES = ROOT / "results" / "X60_mechanism_curves.csv.gz"
EXTRA = ROOT / "results" / "X60_mechanism_extents.json"
COLS = ["signal", "trial", "group", "det", "struct", "knob", "n_truth", "M", "tp", "tp64", "bytes", "ideal", "n"]


def call_extents(y, truth):
    e = np.sqrt(np.convolve(y * y, np.ones(ENV) / ENV, mode="same"))
    floor = np.median(e)
    out = []
    for t in truth:
        lo, hi = max(0, t - SEARCH), min(len(y), t + SEARCH + 1)
        if hi <= lo:
            continue
        pk = lo + int(np.argmax(e[lo:hi]))
        thr = max(e[pk] / 10, 1.413 * floor)
        left = np.nonzero(e[:pk] <= thr)[0]
        right = np.nonzero(e[pk + 1:] <= thr)[0]
        a = left[-1] + 1 if len(left) else 0
        b = pk + 1 + right[0] if len(right) else len(y)
        out.append((int(a), int(b)))
    return out


def starts(y, x, h, mask):
    n = len(y) // P
    hs = np.asarray(h, float)
    lag = np.abs(np.subtract.outer(np.arange(16), np.arange(16)))
    own = []
    for k in range(n):
        seg = y[k * P:(k + 1) * P]
        m = seg.mean()
        own.append((m, np.abs(seg - m).mean()))
    st = {f: [] for f in STARTS}
    fb = 0
    for k in range(n):
        seg = y[k * P:(k + 1) * P]
        st["R2w"].append(own[k])
        md = np.median(seg)
        st["Rm"].append((md, K_MAD * np.median(np.abs(seg - md))))
        u = seg[~mask[k * P:(k + 1) * P]]
        if len(u) < 256 and k > 0:
            fb += 1
            u = np.concatenate([y[(k - 1) * P:k * P][~mask[(k - 1) * P:k * P]], u])
        st["M"].append((u.mean(), np.abs(u - u.mean()).mean()) if len(u) >= 256 else own[k])
        st["Sk"].append(own[k - 1] if k > 0 else own[k])
        if k > 0:
            xp = np.asarray(x[(k - 1) * P:k * P], float)
            mx = xp.mean()
            d = xp - mx
            c = np.array([d[j:] @ d[:P - j] / P for j in range(16)])
            var = hs @ c[lag] @ hs / 2.0 ** 30
            st["Sa"].append((hs.sum() * mx / 2.0 ** 15, np.sqrt(2 / np.pi) * np.sqrt(max(var, 0.0))))
        else:
            st["Sa"].append(own[k])
    return st, fb


def run_start(y, Tb, Ts, st):
    zs, ss = [], []
    for k in range(len(y) // P):
        seg = y[k * P:(k + 1) * P]
        m, s0 = st[k]
        b = D.ema(seg, Tb, m)
        s = D.ema(np.abs(seg - b), Ts, s0) * D.C + D.EPS
        zs.append((seg - b) / s)
        ss.append(seg - b)
    return np.concatenate(zs), np.concatenate(ss), "k"


def prepare(tr):
    y = golden.filter_y(tr["x"], tr["h"], 0, len(tr["x"]) // P).astype(float)
    ext = call_extents(y, tr["truth"])
    mask = np.zeros(len(y), bool)
    for a, b in ext:
        mask[max(0, a - MARGIN):b + MARGIN] = True
    st, fb = starts(y, tr["x"], tr["h"], mask)
    return y, ext, st, fb


def run_trial(tr):
    y, ext, st, fb = prepare(tr)
    n = len(y)
    truth = tr["truth"][tr["truth"] >= A0] - A0
    n_s = n - A0
    ideal = core.ideal_bytes(truth, n_s)
    rows = []

    def score(det, sname, z, s, kind, paged):
        for kb in (D.KGRID if kind == "k" else D.RGRID):
            off = kb if kind == "k" else 1 + (kb - 1) / 2
            pos = (core.events_paged if paged else core.events)(z, s, kb, off, 0, tr["dmerge"])
            pos = pos[pos >= A0] - A0
            rows.append([tr["sig"], tr["tid"], tr["group"], det, sname, float(kb), len(truth), len(pos),
                         core.match(pos, truth, tr["tol"]), core.match(pos, truth, 64), core.nbytes(pos, n_s), ideal, n_s])

    for det, fn, kw in [g for g in D.grid() if g[0] == "D2"]:
        z, s, kind = fn(y, **kw)
        score("D2", D.sname(det, kw), z, s, kind, False)
    z, s, kind = D.pact(y)
    score("P", "pact", z, s, kind, True)
    for a, b in S9:
        kw = dict(Tb=a, Ts=b)
        sname = D.sname("R2w", kw)
        for f in STARTS:
            z, s, kind = run_start(y, a, b, st[f])
            score(f, sname, z, s, kind, True)
        for L in (1, 2):
            z, s, kind = D.lookback(D.d2_running_pagestart, L)(y, **kw)
            score(f"G{L}", sname, z, s, kind, True)
    return rows, [(b - a) / x52.FS for a, b in ext], fb, n // P


def run():
    trs = [t for u in UNITS for t in x55.unit_trials(u)]
    y, _, st, _ = prepare(trs[0])                                           # own-page start == R2w definition
    for a, b in ((32, 512), (512, 8192)):
        z0 = D.per_page(D.d2_running_pageinit)(y, Tb=a, Ts=b)[0]
        assert np.allclose(run_start(y, a, b, st["R2w"])[0], z0)
    with Pool(JOBS) as pool:
        out = pool.map(run_trial, trs, chunksize=1)
    with gzip.open(CURVES, "wt", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(COLS)
        for rows, *_ in out:
            w.writerows(rows)
    durs = [d for _, ds, _, _ in out for d in ds]
    EXTRA.write_text(json.dumps(dict(durations=durs, fallback_pages=sum(o[2] for o in out),
                                     pages=sum(o[3] for o in out))))


def main():
    if "--analyse" not in _s.argv:
        run()
    df = pd.read_csv(CURVES, dtype={"group": str})
    G = x52.group_pooled(df)
    rec = {d: np.array([np.nan if r is None else r.recall for r in x55.held_out(G, d, x55.budget).values()])
           for d in ["D2"] + FAMS}
    ex = json.loads(EXTRA.read_text())
    du = np.array(ex["durations"])
    L = ["# X60: start states of the page-local detector on the X55 segments (2026-11-30, mechanism test)", "",
         "Same 360 BirdVox segments as X55 and X56; scored from page 16; held-out recall at a budget of 10 x the "
         "true-event bytes, knob chosen leaving one unit out; difference to the stateful running mean per unit "
         f"(mean, 95 % t over {len(UNITS)} units). Stateful recall: {np.nanmean(rec['D2']):.3f}.", "",
         "| detector | budget-10x recall (mean) | difference to stateful (95 % t) |", "|---|---|---|"]
    res = {}
    for f in FAMS:
        m, lo, hi, _ = tint(rec[f] - rec["D2"])
        res[f] = (m, lo, hi)
        L.append(f"| {NAMES[f]} | {np.nanmean(rec[f]):.3f} | {m:+.3f} ({lo:+.3f} to {hi:+.3f}) |")
    eq = lambda r: r[1] >= -0.05 and r[2] <= 0.05
    m1 = tint(rec["M"] - rec["R2w"])
    v1 = ("masking the calls recovers part of the loss (contamination supported)" if m1[1] > 0 else
          "masking does not recover the loss" if m1[2] < 0 else "inconclusive")
    v1 += "; masking removes the loss (within 0.05)" if eq(res["M"]) else ""
    v = lambda r: "does not remove the cost" if r[2] < 0 else "equivalent (margin 0.05)" if eq(r) else "inconclusive"
    v3 = lambda r: ("not recovered even with exact previous-page statistics: lookback needed" if r[2] < 0 else
                    "previous-page statistics suffice (margin 0.05)" if eq(r) else "inconclusive")
    L += ["", "## Decisions (fixed before running)", "",
          f"- M1, call contamination: masked minus own-page start {m1[0]:+.3f} ({m1[1]:+.3f} to {m1[2]:+.3f}) -> **{v1}**",
          f"- M2, zero-read robust starts: median start **{v(res['Rm'])}**; PACT **{v(res['P'])}**",
          f"- M3, exact previous-page statistics (upper bound for any stored sketch): **{v3(res['Sk'])}**",
          f"- M4, stored 17-value sketch: **{v3(res['Sa'])}**", "",
          f"Measured call extents (envelope above max(peak - 20 dB, floor + 3 dB) around each annotation): median "
          f"{np.median(du) * 1000:.0f} ms, IQR {np.quantile(du, 0.25) * 1000:.0f}-{np.quantile(du, 0.75) * 1000:.0f} ms "
          f"(r = extent / 85 ms: median {np.median(du) / (P / x52.FS):.2f}); {len(du)} calls. Pages where the masked "
          f"start borrowed the previous page: {ex['fallback_pages']} of {ex['pages']}."]
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X60_mechanism_starts.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
