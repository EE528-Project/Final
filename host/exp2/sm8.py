"""SM8 smoke (SPEC/experiments.md SM8, rules fixed before the audio was downloaded): North Atlantic right whale upcalls,
DCLDE 2013 MARU week, first two days; native 2 kHz; in-sample budget-10x recall per detector.

    cd host && python3 -P exp2/sm8.py   # -> results/smoke/SM8_narw.md
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _jobs import JOBS  # noqa: E402  (2 processes max)

import csv
import datetime as dt
import gzip
import wave
from multiprocessing import Pool

import numpy as np
import pandas as pd
import scipy.signal

import core  # noqa: E402
import dets as D  # noqa: E402
import x52  # noqa: E402
from x52 import P, ROOT, golden  # noqa: E402

FS = 2000
NPG = 64
A0 = 16 * P
TOL = DMERGE = 2048
DATA = ROOT / "host" / "realdata" / "narw2013"
OUT = ROOT / "results" / "smoke"
CURVES = OUT / "SM8_curves.csv.gz"
DAYS = ("20090328", "20090329")
DETS = ["D2", "D2p", "R2w", "G1", "G2", "RB", "Sp"]
COLS = ["signal", "trial", "group", "det", "struct", "knob", "n_truth", "M", "tp", "tp64", "bytes", "ideal", "n"]


def front_end():
    return x52.stress.quantize(scipy.signal.firwin(16, [50, 250], pass_zero=False, fs=FS))


def labels(species="RIWH"):
    f = next(DATA.glob("*detection_log*.csv"))
    out = []
    with open(f, newline="", encoding="utf-8", errors="replace") as fh:
        for r in csv.DictReader(fh):
            if r["Species"] == species:
                t = dt.datetime.fromisoformat(r["Start_DateTime_ISO8601"]).replace(tzinfo=None)
                out.append(t + dt.timedelta(seconds=0.5))
    return np.array(sorted(out), dtype="datetime64[ms]")


def trials(days=DAYS, n=600, seed=8000, species="RIWH"):
    lab = labels(species)
    files = sorted(f for d in days for f in (DATA / "audio").glob(f"NOPP6_EST_{d}_*_CH10.wav"))
    L = NPG * P
    cand = [(f, k) for f in files for k in range(1_800_000 // L)]
    idx = np.sort(np.random.default_rng(seed).choice(len(cand), min(n, len(cand)), replace=False))
    h = list(front_end())
    out = []
    for i in idx:
        f, k = cand[i]
        stamp = f.name.split("_")[2] + f.name.split("_")[3]
        t0 = np.datetime64(dt.datetime.strptime(stamp, "%Y%m%d%H%M%S"), "ms") + np.timedelta64(int(k * L * 1000 / FS), "ms")
        with wave.open(str(f)) as w:
            w.setpos(k * L)
            x = np.frombuffer(w.readframes(L), "<i2").astype(np.int64)
        rel = ((lab[(lab >= t0) & (lab < t0 + np.timedelta64(int(L * 1000 / FS), "ms"))] - t0) / np.timedelta64(1, "ms")) * FS / 1000
        out.append(dict(sig="NARW", tid=f"{f.name}:{k}", group=f.name[10:18], x=x, h=h,
                        truth=np.sort(np.rint(rel).astype(np.int64)), tol=TOL, dmerge=DMERGE))
    return out


def grid():
    S = [(a, b) for a in (32, 128, 512) for b in (512, 2048, 8192)]
    g = [("D2", D.d2_running, dict(Tb=a, Ts=b)) for a, b in S]
    g += [("D2p", D.d2_running, dict(Tb=a, Ts=b)) for a, b in S]
    g += [("R2w", D.per_page(D.d2_running_pageinit), dict(Tb=a, Ts=b)) for a, b in S]
    g += [(f"G{L}", D.lookback(D.d2_running_pagestart, L), dict(Tb=a, Ts=b)) for L in (1, 2) for a, b in S]
    g += [("RB", D.per_page(D.d2_running_revstart), dict(Tb=a, Ts=b)) for a, b in S]
    g += [("Sp", D.d2_running_recency_pair, dict(Tb=a, Ts=b)) for a, b in S]
    return g


def run_trial(tr):
    y = golden.filter_y(tr["x"], tr["h"], 0, len(tr["x"]) // P).astype(float)
    n = len(y)
    truth = tr["truth"][tr["truth"] >= A0] - A0
    n_s = n - A0
    ideal = core.ideal_bytes(truth, n_s)
    rows = []
    for det, fn, kw in grid():
        z, s, _ = fn(y, x=tr["x"], h=tr["h"], **kw) if det == "Sp" else fn(y, **kw)
        ev = core.events if det == "D2" else core.events_paged
        for kb in D.KGRID:
            pos = ev(z, s, kb, kb, 0, tr["dmerge"])
            pos = pos[pos >= A0] - A0
            rows.append([tr["sig"], tr["tid"], tr["group"], det, D.sname("X", kw), float(kb), len(truth), len(pos),
                         core.match(pos, truth, tr["tol"]), core.match(pos, truth, 64), core.nbytes(pos, n_s), ideal, n_s])
    return rows


def best(G, det, B=10.0):
    g = G[(G.det == det) & (G.rho <= B)]
    if g.empty:
        return None
    return g.sort_values(["recall", "pct"], ascending=[False, True]).iloc[0]


def main():
    OUT.mkdir(exist_ok=True)
    trs = trials()
    with Pool(JOBS) as pool:
        out = pool.map(run_trial, trs, chunksize=4)
    with gzip.open(CURVES, "wt", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(COLS)
        for r in out:
            w.writerows(r)
    df = pd.read_csv(CURVES)
    df["signal"] = "NARW"
    df["group"] = "all"
    G = x52.group_pooled(df)
    nt = int(df[df.det == "D2"].groupby("trial").n_truth.first().sum())
    L = ["# SM8 smoke: right whale upcalls, DCLDE 2013, first two days (2026-12-01, exploratory)", "",
         f"{len(trs)} segments of 64 pages (2 kHz), scored from page 16; {nt} scored upcalls; in-sample best recall within "
         "a budget of 10x the true-event bytes (no held-out selection, as fixed for this smoke).", "",
         "| detector | best recall at rho <= 10 | rho | precision | structure, knob |", "|---|---|---|---|---|"]
    res = {}
    for d in DETS:
        r = best(G, d)
        res[d] = r.recall if r is not None else np.nan
        L.append(f"| {d} | " + ("-" if r is None else f"{r.recall:.3f} | {r.rho:.1f} | {r.prec:.3f} | {r.struct}, {r.knob}") + " |")
    feas = res["D2p"] >= 0.3
    gap = res["D2p"] - res["R2w"]
    v = ("GO" if gap >= 0.05 else "differs from prediction (no loss)") if feas else "NO-GO (not feasible)"
    L += ["", f"Feasibility (D2p >= 0.3): {res['D2p']:.3f}; D2p minus page-local: {gap:+.3f}.", "",
          f"**Go/no-go (fixed before running): {v}**"]
    txt = "\n".join(L) + "\n"
    (OUT / "SM8_narw.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
