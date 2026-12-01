"""X97 (SPEC/experiments.md X97, fixed before running): self-censored page start (detect, excise, re-estimate) on the
X55 segments, against the stateful detector, page-local detection and two pages of lookback.

    cd host && python3 -P exp2/x97.py            # trials + report -> results/X97_censored_start.md
    cd host && python3 -P exp2/x97.py --analyse
"""
import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _jobs import JOBS  # noqa: E402  (2 processes max)

import csv
import gzip
from multiprocessing import Pool

import numpy as np
import pandas as pd

import core  # noqa: E402
import dets as D  # noqa: E402
import x52  # noqa: E402
import x55  # noqa: E402
from x52 import P, UNITS, golden, tint, ROOT  # noqa: E402

W = 16
MARGIN = 128
S = [(a, b) for a in (32, 128, 512) for b in (512, 2048, 8192)]
DETS = ["D2", "R2w", "G2", "R2c", "R2c3"]
NAMES = {"D2": "stateful", "R2w": "page-local (L = 0)", "G2": "lookback L = 2",
         "R2c": "self-censored start (censor at k)", "R2c3": "self-censored start (censor at 3)"}
PAGED = ("R2w", "G2", "R2c", "R2c3")
CURVES = ROOT / "results" / "X97_curves.csv.gz"


def censored(y, Tb, Ts, zc, kc):
    """Page-local running mean whose start comes from the page's samples outside detected runs (z > kc) +- MARGIN."""
    zs, ss = [], []
    for a in range(0, len(y), P):
        yp, zp = y[a:a + P], zc[a:a + P]
        hit = zp > kc
        if hit.any():
            idx = np.flatnonzero(hit)
            keep = np.ones(P, bool)
            for i in idx:                                    # dilate by MARGIN
                keep[max(0, i - MARGIN):i + MARGIN + 1] = False
            if keep.sum() < P // 4:
                keep[:] = True
        else:
            keep = np.ones(P, bool)
        m = yp[keep].mean()
        s0 = np.abs(yp[keep] - m).mean()
        b = D.ema(yp, Tb, m)
        dev = np.abs(yp - b)
        s = D.ema(dev, Ts, s0) * D.C + D.EPS
        zs.append((yp - b) / s)
        ss.append(yp - b)
    return np.concatenate(zs), np.concatenate(ss)


def run_trial(tr):
    y = golden.filter_y(tr["x"], tr["h"], 0, len(tr["x"]) // P).astype(float)
    a0 = W * P
    truth = tr["truth"][tr["truth"] >= a0] - a0
    n_s = len(y) - a0
    ideal = core.ideal_bytes(truth, n_s)
    rows = []

    def emit(det, sname, kb, pos):
        pos = pos[pos >= a0] - a0
        rows.append([W, tr["sig"], tr["tid"], tr["group"], det, sname, float(kb), len(truth), len(pos),
                     core.match(pos, truth, tr["tol"]), core.match(pos, truth, 64), core.nbytes(pos, n_s), ideal, n_s])
    fns = {"D2": D.d2_running, "R2w": D.per_page(D.d2_running_pageinit),
           "G2": D.lookback(D.d2_running_pagestart, 2)}
    for tb, ts in S:
        kw = dict(Tb=tb, Ts=ts)
        zr = None
        for det in ("D2", "R2w", "G2"):
            z, s, _ = fns[det](y, **kw)
            if det == "R2w":
                zr = z
            ev = core.events_paged if det in PAGED else core.events
            for kb in D.KGRID:
                emit(det, D.sname(det, kw), kb, ev(z, s, kb, kb, 0, tr["dmerge"]))
        z3, s3 = censored(y, tb, ts, zr, 3.0)
        for kb in D.KGRID:
            emit("R2c3", D.sname("R2c3", kw), kb, core.events_paged(z3, s3, kb, kb, 0, tr["dmerge"]))
            zc, sc = censored(y, tb, ts, zr, kb)
            emit("R2c", D.sname("R2c", kw), kb, core.events_paged(zc, sc, kb, kb, 0, tr["dmerge"]))
    return rows


def run():
    trs = [t for u in UNITS for t in x55.unit_trials(u)]
    with Pool(JOBS) as pool:
        out = pool.map(run_trial, trs, chunksize=1)
    with gzip.open(CURVES, "wt", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(x52.COLS)
        for r in out:
            w.writerows(r)


def main():
    if "--analyse" not in _s.argv:
        run()
    df = pd.read_csv(CURVES, dtype={"group": str})
    G = x52.group_pooled(df[df.W == W])
    rec = {d: x55.held_out(G, d, x55.budget) for d in DETS}
    rb = {d: np.array([np.nan if rec[d][g] is None else rec[d][g].recall for g in UNITS]) for d in DETS}
    L = ["# X97: self-censored page start against stateful, page-local and lookback (2026-12-02)", "",
         "X55's 360 segments, same front-end, matching, merging, scoring from page 16, held-out knob at a budget of 10 x "
         f"the true-event bytes. R2c: page-local running mean started from the page's samples outside runs with z > k "
         f"(+- {MARGIN} samples) of a first page-local pass at the same structure and knob; R2c3: censoring at 3.", "",
         "| detector | held-out recall per unit | mean | difference to stateful (95 % t) |", "|---|---|---|---|"]
    for d in DETS:
        line = f"| {NAMES[d]} | " + ", ".join(f"{x:.2f}" for x in rb[d]) + f" | {np.nanmean(rb[d]):.3f} |"
        if d != "D2":
            m, lo, hi, _ = tint(rb[d] - rb["D2"])
            line += f" {m:+.3f} ({lo:+.3f} to {hi:+.3f}) |"
        else:
            line += " - |"
        L.append(line)
    m, lo, hi, _ = tint(rb["R2c"] - rb["D2"])
    c1 = ("censoring does not remove the loss" if hi < 0 else
          "censoring suffices (within 0.05)" if (lo > -0.05 and hi < 0.05) else "inconclusive")
    mw, low, hiw, _ = tint(rb["R2c"] - rb["R2w"])
    L += ["", "## Judgement (fixed in SPEC/experiments.md X97)", "",
          f"- C-1 R2c - stateful: {m:+.3f} ({lo:+.3f} to {hi:+.3f}) -> **{c1}**",
          f"- report: R2c - page-local {mw:+.3f} ({low:+.3f} to {hiw:+.3f})",
          "- check against X55 (same pipeline): stateful, page-local and L = 2 means should equal X55's 0.41 / 0.22 / 0.45"]
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X97_censored_start.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
