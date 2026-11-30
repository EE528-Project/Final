"""SM6 smoke (SPEC/experiments.md SM6, go/no-go fixed before running): at each unit's fixed setting (the own-page
start's held-out selection at a budget of 10x), compare the threshold at the call positions and the scale and false
alarms on call-free pages across start states (D2p reference, R2w, Rm, M, Sp, G1) on the X55 exploration segments.

    cd host && python exp2/sm6.py   # -> results/smoke/SM6_fixed_setting.md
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
from x52 import P, UNITS, TOL, DMERGE, ROOT, golden  # noqa: E402

A0 = 16 * P
STARTS = ["R2w", "Rm", "M", "Sp", "G1"]
NAMES = {"R2w": "own-page start (page-local)", "Rm": "median start", "M": "call-masked start (oracle)",
         "Sp": "recency-weighted sketch (147 values)", "G1": "lookback L = 1"}
OUT = ROOT / "results" / "smoke"


def settings():
    df = pd.read_csv(x60.CURVES, dtype={"group": str})
    G = x52.group_pooled(df[df.det == "R2w"])
    out = {}
    for u, r in x55.held_out(G, "R2w", x55.budget).items():
        tb, ts = map(int, re.findall(r"Tb=(\d+),Ts=(\d+)", r.struct)[0])
        out[u] = (tb, ts, float(r.knob))
    return out


def run_from(y, Tb, Ts, st):
    """Page-local runs from start states st[k] = (m, s0): baseline b and scale s (with C) per sample."""
    bs, ss = [], []
    for k in range(len(y) // P):
        seg = y[k * P:(k + 1) * P]
        m, s0 = st[k]
        b = D.ema(seg, Tb, m)
        s = D.ema(np.abs(seg - b), Ts, s0) * D.C + D.EPS
        bs.append(b)
        ss.append(s)
    return np.concatenate(bs), np.concatenate(ss)


def lookback1(y, Tb, Ts):
    bs, ss = [], []
    for k in range(len(y) // P):
        lo = max(0, k - 1) * P
        seg = y[lo:(k + 1) * P]
        m = seg[:P].mean()
        b = D.ema(seg, Tb, m)
        s = D.ema(np.abs(seg - b), Ts, np.abs(seg[:P] - m).mean()) * D.C + D.EPS
        bs.append(b[k * P - lo:])
        ss.append(s[k * P - lo:])
    return np.concatenate(bs), np.concatenate(ss)


def run_trial(args):
    tr, (Tb, Ts, k) = args
    y, ext, st, _ = x60.prepare(tr)
    n = len(y)
    b0 = D.ema(y, Tb, y[:D.BLK].mean())
    s0 = D.ema(np.abs(y - b0), Ts, np.abs(y - b0)[:D.BLK].mean()) * D.C + D.EPS
    runs = {"D2p": (b0, s0)}
    for f in ("R2w", "Rm", "M"):
        runs[f] = run_from(y, Tb, Ts, st[f])
    runs["Sp"] = run_from(y, Tb, Ts, D.recency_starts(y, tr["x"], tr["h"], Tb, Ts, True))
    runs["G1"] = lookback1(y, Tb, Ts)
    truth = tr["truth"]
    sc = truth[truth >= A0]
    calls = []
    for t in sc:
        lo, hi = max(0, t - TOL), min(n, t + TOL + 1)
        i = lo + int(np.argmax(y[lo:hi] - b0[lo:hi]))
        calls.append({f: (runs[f][1][i] / s0[i], (runs[f][0][i] - b0[i]) / s0[i]) for f in STARTS})
    ann_pages = set((truth // P).tolist())
    free = [j for j in range(16, n // P) if not ({j - 1, j, j + 1} & ann_pages)]
    pages = {f: [float(np.median(runs[f][1][j * P:(j + 1) * P] / s0[j * P:(j + 1) * P])) for j in free] for f in STARTS}
    ev, tp = {}, {}
    for f, (b, s) in runs.items():
        z = (y - b) / s
        pos = core.events_paged(z, y - b, k, k, 0, DMERGE)
        ev[f] = sum(int(((pos >= j * P) & (pos < (j + 1) * P)).sum()) for j in free)
        p16 = pos[pos >= A0]
        tp[f] = core.match(p16, sc, TOL)
    return dict(group=tr["group"], calls=calls, pages=pages, ev=ev, tp=tp, nt=len(sc), nfree=len(free))


def main():
    OUT.mkdir(exist_ok=True)
    cfg = settings()
    trs = [t for u in UNITS for t in x55.unit_trials(u)]
    with Pool(JOBS) as pool:
        out = pool.map(run_trial, [(t, cfg[t["group"]]) for t in trs], chunksize=2)
    calls = [c for o in out for c in o["calls"]]
    L = ["# SM6 smoke: start states at a fixed setting (2026-12-01, exploratory)", "",
         "Fixed setting per unit = the own-page start's held-out selection at a budget of 10x (X60 curves): " +
         "; ".join(f"{u}: Tb {cfg[u][0]}, Ts {cfg[u][1]}, k {cfg[u][2]}" for u in UNITS) + ".", "",
         f"X55 segments, scored from page 16; {len(calls)} calls; "
         f"{sum(o['nfree'] for o in out)} call-free pages (no annotation in the page or its neighbours).", "",
         "| start | threshold ratio at calls, median (IQR) | baseline shift at calls / s, median | scale ratio on "
         "call-free pages, median (IQR) | false alarms on call-free pages / D2p | recall at the fixed setting |",
         "|---|---|---|---|---|---|"]
    ev0 = sum(o["ev"]["D2p"] for o in out)
    nt = sum(o["nt"] for o in out)
    rec0 = sum(o["tp"]["D2p"] for o in out) / max(1, nt)
    L.append(f"| stateful, page-scoped events (reference) | 1 | 0 | 1 | 1 ({ev0} events) | {rec0:.3f} |")
    res = {}
    for f in STARTS:
        r = np.array([c[f][0] for c in calls])
        bsh = np.array([c[f][1] for c in calls])
        pg = np.array([v for o in out for v in o["pages"][f]])
        ev = sum(o["ev"][f] for o in out)
        rec = sum(o["tp"][f] for o in out) / max(1, nt)
        res[f] = (np.median(r), np.median(pg), ev / max(1, ev0))
        L.append(f"| {NAMES[f]} | {np.median(r):.3f} ({np.quantile(r, 0.25):.2f}-{np.quantile(r, 0.75):.2f}) | "
                 f"{np.median(bsh):+.3f} | {np.median(pg):.3f} ({np.quantile(pg, 0.25):.2f}-{np.quantile(pg, 0.75):.2f}) | "
                 f"{ev / max(1, ev0):.3f} | {rec:.3f} |")
    a, b, c = res["R2w"]
    go = a >= 1.10 and 0.95 <= b <= 1.05 and 0.8 <= c <= 1.25
    L += ["", f"Criteria (own-page start): threshold ratio at calls {a:.3f} (>= 1.10), scale ratio on call-free pages "
          f"{b:.3f} (0.95-1.05), false-alarm ratio on call-free pages {c:.3f} (0.8-1.25).", "",
          f"**Go/no-go (fixed before running): {'GO' if go else 'NO-GO'}**"]
    txt = "\n".join(L) + "\n"
    (OUT / "SM6_fixed_setting.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
