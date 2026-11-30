"""SM4 smoke (SPEC/experiments.md SM4, go/no-go fixed before running): which calls does page-local detection miss
that the stateful detector finds? Per-call SNR and page share on the X55 exploration segments, at each unit's
held-out setting (budget 10x).

    cd host && python exp2/sm4.py [x62]   # -> results/smoke/SM4_missed_calls.md (x62: the X63 confirmation data)
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _jobs import JOBS  # noqa: E402  (2 processes max)

import re
from multiprocessing import Pool

import numpy as np
import pandas as pd

import core  # noqa: E402
import dets as D  # noqa: E402
import x52  # noqa: E402
import x55  # noqa: E402
import x60  # noqa: E402
from x52 import P, UNITS, ROOT, TOL, DMERGE, golden  # noqa: E402

A0 = 16 * P
CFG = {}


def selected(curves, W=16):
    df = pd.read_csv(curves, dtype={"group": str})
    if "W" in df.columns:
        df = df[df.W == W]
    G = x52.group_pooled(df)
    out = {}
    for d in ("D2", "R2w"):
        for u, row in x55.held_out(G, d, x55.budget).items():
            tb, ts = map(int, re.search(r"Tb=(\d+),Ts=(\d+)", row.struct).groups())
            out[(d, u)] = (tb, ts, float(row.knob))
    return out


def run_trial(args):
    tr, cfg = args
    y, ext, _, _ = x60.prepare(tr)
    mask = np.zeros(len(y), bool)
    for a, b in ext:
        mask[max(0, a - x60.MARGIN):b + x60.MARGIN] = True
    e = np.sqrt(np.convolve(y * y, np.ones(x60.ENV) / x60.ENV, mode="same"))
    med = np.median(e)
    found = {}
    for d in ("D2", "R2w"):
        tb, ts, kb = cfg[(d, tr["group"])]
        if d == "D2":
            z, s, _ = D.d2_running(y, Tb=tb, Ts=ts)
            pos = core.events(z, s, kb, kb, 0, DMERGE)
        else:
            z, s, _ = D.per_page(D.d2_running_pageinit)(y, Tb=tb, Ts=ts)
            pos = core.events_paged(z, s, kb, kb, 0, DMERGE)
        found[d] = pos
    rows = []
    for t in tr["truth"]:
        if t < A0:
            continue
        lo, hi = max(0, t - x60.SEARCH), min(len(y), t + x60.SEARCH + 1)
        snr = float(e[lo:hi].max() / med)
        k = int(t) // P
        seg, m = y[k * P:(k + 1) * P], mask[k * P:(k + 1) * P]
        full = np.abs(seg - seg.mean()).mean()
        u = seg[~m]
        share = float(1 - np.abs(u - u.mean()).mean() / full) if len(u) >= 256 and full > 0 else np.nan
        f2 = bool(np.any(np.abs(found["D2"] - t) <= TOL))
        fr = bool(np.any(np.abs(found["R2w"] - t) <= TOL))
        rows.append((tr["group"], snr, share, f2, fr))
    return rows


def main():
    conf = "x62" in _s.argv
    if conf:
        import x62
        cfg = selected(x62.CURVES)
        trs = [t for u in UNITS for t in x62.unit_trials(u)]
        for t in trs:
            t.update(sig=x52.SIG, tol=TOL, dmerge=DMERGE)
    else:
        cfg = selected(x55.CURVES)
        trs = [t for u in UNITS for t in x55.unit_trials(u)]
    with Pool(JOBS) as pool:
        rows = [r for rs in pool.map(run_trial, [(t, cfg) for t in trs], chunksize=4) for r in rs]
    df = pd.DataFrame(rows, columns=["unit", "snr", "share", "d2", "r2w"])
    df["loss"] = df.d2 & ~df.r2w
    df["gain"] = ~df.d2 & df.r2w
    L = [f"# SM4: calls missed by page-local detection ({'X63 confirmation, X62 segments' if conf else 'smoke, X55 segments'}, 2026-11-30)", "",
         f"{len(df)} calls scored; found by stateful {df.d2.mean():.3f}, by page-local {df.r2w.mean():.3f}; "
         f"lost (stateful finds, page-local misses) {df.loss.mean():.3f}, gained {df.gain.mean():.3f}.", ""]
    res = {}
    for col, lab in (("snr", "SNR (5 ms RMS peak / median)"), ("share", "share of the page's absolute deviation")):
        d = df.dropna(subset=[col]).copy()
        d["bin"] = pd.qcut(d[col], 3, labels=["low", "mid", "high"])
        g = d.groupby("bin", observed=True).agg(n=("loss", "size"), lo=(col, "min"), hi=(col, "max"),
                                                 loss=("loss", "mean"), stateful=("d2", "mean"), pagelocal=("r2w", "mean"))
        res[col] = g
        L += [f"## By {lab}", "", "| tercile | calls | range | lost | found by stateful | found by page-local |",
              "|---|---|---|---|---|---|"]
        for b, r in g.iterrows():
            L.append(f"| {b} | {int(r.n)} | {r.lo:.2f}-{r.hi:.2f} | {r.loss:.3f} | {r.stateful:.3f} | {r.pagelocal:.3f} |")
        L.append("")
    s_, h_ = res["snr"], res["share"]
    go = (s_.loc["low", "loss"] >= 2 * s_.loc["high", "loss"]) and (h_.loc["high", "loss"] > h_.loc["low", "loss"])
    L.append(f"**{'Decision' if conf else 'Go/no-go'} (fixed before running): {'GO' if go and not conf else 'supported' if go else 'NO-GO' if not conf else 'not supported'}**")
    txt = "\n".join(L) + "\n"
    out = ROOT / "results" / ("X63_missed_calls.md" if conf else "smoke/SM4_missed_calls.md")
    out.write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
