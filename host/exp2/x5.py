"""X5: ECG two-stage pipelines on full MIT-BIH records (SPEC/experiments.md v2.1, X5).

    cd host && python exp2/x5.py        # -> results/X5_curves.csv, X5_report.md, fig_X5.png

Records: the 43 of the PT reproduction (pt.records()), full 30 min, x16 to int16 as in S1.
Scoring from 5 min, +-150 ms (54 samples), same as pt.py.
  B / B'  PT on the raw record (accuracy identical; B' = at read time, cost differs)
  C       lossless raw: second difference + Rice code, Rice parameter chosen per 4-KB page
  A1'     PACT events (sine_zm filter) -> host adaptive threshold + 200 ms refractory on event peaks
  A2'     PACT events + 128-sample raw windows -> host PT on a zero-filled timeline, state kept,
          QRS accepted only inside received samples; received samples minus their median (host-side)
Energy is NOT computed here (needs X4 firmware cycles); bytes and accuracy only.
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _jobs import JOBS  # noqa: E402  (2 processes max)


import math
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "host"))
sys.path.insert(0, str(HERE))
from isp import golden  # noqa: E402
import core  # noqa: E402
import dets as D  # noqa: E402
import pt  # noqa: E402
import trials as T  # noqa: E402

P = 2048
FS = 360
import os as _os
START = int(float(_os.environ.get("X5_START_MIN", "5")) * 60 * FS)   # scoring start; 6.1 min = after the design samples

import os
PAGED = os.environ.get("X5_PAGED") == "1"   # X17: page-scoped events for PACT
REC44 = os.environ.get("X5_REC44") == "1"   # X20: the 44 pre-registered records (114 on its MLII channel 1)
TAG = ("_paged" if PAGED else "") + ("44" if REC44 else "") + ("_from" + _os.environ["X5_START_MIN"].replace(".", "p")
                                                                 if "X5_START_MIN" in _os.environ else "")


def load_rec(r):
    """MIT-BIH record r: MLII lead. Record 114 stores MLII on channel 1 (format 212, upper nibble of byte 1)."""
    if r != "114":
        return pt.load_full(r)
    b = np.fromfile(ROOT / "host" / "realdata" / "mitdb" / "114.dat", dtype=np.uint8, count=3 * 650000).astype(np.int32)
    b = b.reshape(-1, 3)
    s1 = b[:, 2] | ((b[:, 1] & 0xF0) << 4)
    x = np.where(s1 >= 2048, s1 - 4096, s1).astype(float)
    import run_ecg as E
    ann = np.array([t for t, a in E.read_atr(r) if a in E.BEATS], int)
    return x, ann


def host_merge(pos, peak, d=72):
    """Post hoc (X20): the host merges events on adjacent pages closer than d samples, keeping the larger peak."""
    out, pk = [], []
    for p, a in zip(pos, peak):
        if out and p // P != out[-1] // P and p - out[-1] < d:
            if a > pk[-1]:
                out[-1], pk[-1] = p, a
            continue
        out.append(p)
        pk.append(a)
    return np.array(out, np.int64)
TOL = 54
LAG = 7
KS = np.round(np.arange(1.0, 6.0001, 0.25), 2)


def rice_bits(v):
    """Bits to code integer array v with the best Rice parameter (zig-zag mapping)."""
    u = np.where(v >= 0, 2 * v, -2 * v - 1).astype(np.int64)
    best = None
    for k in range(0, 16):
        b = np.sum(u >> k) + len(u) * (1 + k)
        best = b if best is None or b < best else best
    return best + 4                                       # 4 bits for k


def host_threshold(pos, peak):
    """A1': adaptive threshold on event peaks (PT-style SPK/NPK, 0.125 update) + 200 ms refractory."""
    out = []
    spk = npk = None
    for p, a in zip(pos, peak):
        if spk is None:
            spk, npk = a, 0.0
        th = npk + 0.25 * (spk - npk)
        if a > th and (not out or p - out[-1] >= int(0.2 * FS)):
            out.append(p)
            spk = 0.125 * a + 0.875 * spk
        else:
            npk = 0.125 * a + 0.875 * npk
    return np.array(out, int)


def run_rec(r):
    raw, ann = load_rec(r)
    n = (len(raw) // P) * P
    raw, ann = raw[:n], ann[ann < n]
    x = (raw * 16).astype(np.int64)
    rows = []
    nraw = 2 * n
    scored = lambda det: pt.score(np.asarray(det, int), ann, START, TOL)
    # B / B'
    q = pt.detect(raw)
    tp, fn, fp = scored(q)
    rows.append((r, "B (PT on node)", np.nan, tp, fn, fp, 8 * len(q), nraw))
    # C: lossless
    bits = sum(rice_bits(np.diff(x[j:j + P].astype(np.int64), 2)) + 2 * 16 for j in range(0, n, P))
    rows.append((r, "C (lossless raw)", np.nan, len(ann[ann >= START]), 0, 0, int(math.ceil(bits / 8)), nraw))
    # PACT
    y = golden.filter_y(x, T.H_ZM, 0, n // P).astype(float)
    z, s, _ = D.pact(y)
    for k in KS:
        pos = (core.events_paged if PAGED else core.events)(z, s, k, k, 0, 72)
        det1 = pos - LAG
        tp, fn, fp = scored(det1)
        rows.append((r, "PACT only", k, tp, fn, fp, core.nbytes(pos, n), nraw))
        if PAGED:
            hm = host_merge(pos, s[pos])
            tp, fn, fp = scored(hm - LAG)
            rows.append((r, "PACT + host merge (post hoc)", k, tp, fn, fp, core.nbytes(hm, n), nraw))
        a1 = host_threshold(det1, s[pos])
        tp, fn, fp = scored(a1)
        rows.append((r, "A1' (events -> host threshold)", k, tp, fn, fp, core.REC * len(pos), nraw))
        valid = np.zeros(n, bool)
        for p in pos:
            valid[max(0, p - 64):min(n, p + 64)] = True
        xr = np.where(valid, raw - np.median(raw[valid]), 0.0)   # host knows only received samples
        a2 = pt.detect(xr, valid=valid)
        tp, fn, fp = scored(a2)
        rows.append((r, "A2' (events + windows -> host PT)", k, tp, fn, fp, core.nbytes(pos, n), nraw))
    return rows


def main():
    recs = sorted(pt.records() + (["114"] if REC44 else []))
    with Pool(JOBS) as pool:
        out = pool.map(run_rec, recs, chunksize=1)
    df = pd.DataFrame([x for o in out for x in o], columns=["record", "method", "k", "tp", "fn", "fp", "bytes", "raw_bytes"])
    df.to_csv(ROOT / "results" / f"X5_curves{TAG}.csv", index=False)
    g = df.groupby(["method", "k"], dropna=False)[["tp", "fn", "fp", "bytes", "raw_bytes"]].sum().reset_index()
    g["se"] = g.tp / (g.tp + g.fn)
    g["ppv"] = g.tp / (g.tp + g.fp)
    g["pct"] = 100 * g.bytes / g.raw_bytes
    L = [f"# X5 ECG pipelines ({len(recs)} MIT-BIH records, 30 min, scored from 5 min, gross)", "",
         "| method | k | Se % | +P % | bytes % of raw |", "|---|---|---|---|---|"]
    for m in ["B (PT on node)", "C (lossless raw)"]:
        r = g[g.method == m].iloc[0]
        L.append(f"| {m} | - | {100 * r.se:.2f} | {100 * r.ppv:.2f} | {r.pct:.2f} |")
    for m in ["PACT only"] + (["PACT + host merge (post hoc)"] if PAGED else []) + ["A1' (events -> host threshold)", "A2' (events + windows -> host PT)"]:
        for k in (1.5, 2.0, 2.5, 3.0, 3.5, 4.0):
            r = g[(g.method == m) & (g.k == k)].iloc[0]
            L.append(f"| {m} | {k} | {100 * r.se:.2f} | {100 * r.ppv:.2f} | {r.pct:.2f} |")
    L.append("\nNote: PT in 'B' gives the beat list only (8 B/beat); C is the raw itself (any question later). "
             "Bytes for A2' include 8 B per event and the union of 128-sample windows (Q21).")
    # record-averaged statistics and worst records (EC57 asks for both)
    df["se"] = df.tp / (df.tp + df.fn)
    df["ppv"] = df.tp / (df.tp + df.fp).clip(lower=1)
    L += ["", "## Record-averaged Se / +P (%) and the three worst records by Se", "",
          "| method | k | record-avg Se | record-avg +P | worst Se (record) |", "|---|---|---|---|---|"]
    for m, k in [("B (PT on node)", None), ("PACT only", 4.0), ("PACT only", 2.5)] + ([("PACT + host merge (post hoc)", 4.0), ("PACT + host merge (post hoc)", 2.5)] if PAGED else []):
        q = df[(df.method == m) & ((df.k == k) if k is not None else df.k.isna())]
        w = q.nsmallest(3, "se")
        L.append(f"| {m} | {k if k is not None else '-'} | {100 * q.se.mean():.2f} | {100 * q.ppv.mean():.2f} | "
                 + ", ".join(f"{100 * a:.1f} ({b})" for a, b in zip(w.se, w.record)) + " |")
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / f"X5_report{TAG}.md").write_text(txt)
    print(txt)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(3.5, 2.4), dpi=200)
    for m, c in [("A1' (events -> host threshold)", "tab:blue"), ("A2' (events + windows -> host PT)", "k"), ("PACT only", "0.6")]:
        d = g[g.method == m].sort_values("pct")
        ax.plot(d.pct, 100 * d.se, color=c, marker=".", ms=3, lw=1, label=m)
    for m, mk in [("B (PT on node)", "s"), ("C (lossless raw)", "^")]:
        r = g[g.method == m].iloc[0]
        ax.plot(r.pct, 100 * r.se, mk, color="tab:red", ms=4, label=m)
    ax.set_xscale("log")
    ax.set_xlabel("bytes sent (% of raw)", fontsize=7)
    ax.set_ylabel("final Se (%)", fontsize=7)
    ax.set_ylim(80, 100.5)
    ax.tick_params(labelsize=6)
    ax.grid(alpha=0.3, lw=0.4)
    ax.legend(fontsize=5, loc="lower right")
    fig.tight_layout()
    fig.savefig(ROOT / "results" / f"fig_X5{TAG}.png")


if __name__ == "__main__":
    main()
