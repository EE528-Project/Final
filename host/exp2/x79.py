"""X79 (SPEC/experiments.md X79, exploratory, fixed before computing): which calls does page-local detection miss on
independent recordings, among those the page-scoped stateful detector finds?

    cd host && python3 -P exp2/x79.py   # -> results/X79_missed_calls_independent.md
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _jobs import JOBS  # noqa: E402  (2 processes max)

import math
import re
from multiprocessing import Pool

import numpy as np
import pandas as pd
import scipy.signal
import scipy.stats

import core  # noqa: E402
import dets as D  # noqa: E402
import x52  # noqa: E402
import x67c  # noqa: E402
import x75  # noqa: E402
from x52 import P, ROOT, golden  # noqa: E402

C = math.sqrt(math.pi / 2)
KAP = 2 / math.pi
UNITS = ["CINMS-B_18", "DCPP-A_01", "greenwich2015", "SB01_01", "SB01_12"]


def chosen(df, u, det):
    p = x67c.pooled(df[df.unit == u])
    q = p[(p.det == det) & (p.rho <= 10)].sort_values(["recall", "bytes"], ascending=[False, True]).iloc[0]
    tb, ts = map(int, re.findall(r"Tb=(\d+),Ts=(\d+)", q.struct)[0])
    return tb, ts, float(q.knob)


def work(task):
    u, items, cfg = task
    kind = x75.UNITS[u][0]
    fw, band = x75.KIND[kind]
    h = list(x52.stress.quantize(scipy.signal.firwin(16, band, pass_zero=False, fs=fw)))
    lab, dur = x75.labels(u)
    seglen = np.timedelta64(int(round(x75.L * 1000 / fw)), "ms")
    (tbs, tss, ks), (tbp, tsp, kp) = cfg["D2p"], cfg["R2w"]
    out = []
    for f, k, s0 in items:
        s0 = np.datetime64(s0, "ms")
        sel = (lab >= s0) & (lab < s0 + seglen)
        if not sel.any():
            continue
        x = x75.read_seg(u, _p.Path(f), k)
        y = golden.filter_y(x, h, 0, len(x) // P).astype(float)
        c = np.rint((lab[sel] - s0) / np.timedelta64(1, "ms") * fw / 1000).astype(np.int64)
        d = np.nan_to_num(dur[sel]) * fw
        st, en = np.maximum(0, c - d / 2).astype(int), np.minimum(len(y), c + d / 2 + 1).astype(int)
        zs, rs, _ = D.d2_running(y, Tb=tbs, Ts=tss)
        es = core.events_paged(zs, rs, ks, ks, 0, x75.DMERGE)
        zp, rp, _ = D.per_page(D.d2_running_pageinit)(y, Tb=tbp, Ts=tsp)
        ep = core.events_paged(zp, rp, kp, kp, 0, x75.DMERGE)
        occ = np.zeros(len(y))
        for a, b in zip(st, en):
            occ[a:b] = 1
        for ci, a, b in zip(c, st, en):
            if ci < x75.A0:
                continue
            hs = es.size and np.abs(es - ci).min() <= x75.TOL
            if not hs:
                continue
            hp = bool(ep.size and np.abs(ep - ci).min() <= x75.TOL)
            pg = a // P
            n_on = a - pg * P
            share_call = (min(b, (pg + 1) * P) - a) / P
            share_page = occ[pg * P:(pg + 1) * P].mean()
            rho_star = 1 / (kp * C * KAP * (1 - 1 / tsp) ** n_on)
            strength = zs[a:max(b, a + 1)].max() / ks
            out.append((u, int(not hp), share_page / rho_star, share_call, strength))
    return out


def main():
    df = pd.concat([pd.read_csv(f) for f in sorted((ROOT / "results").glob("X75_sums_*.csv.gz"))])
    T = []
    for u in UNITS:
        cfg = {d: chosen(df, u, d) for d in ("D2p", "R2w")}
        segs = x75.segments(u)
        items = [(str(f), k, str(s0)) for f, k, s0 in segs]
        T += [(u, items[i:i + 24], cfg) for i in range(0, len(items), 24)]
    with Pool(JOBS) as pool:
        rows = [r for o in pool.imap_unordered(work, T) for r in o]
    R = pd.DataFrame(rows, columns=["unit", "miss", "page_share_over_rho", "call_share", "strength"])
    R.to_csv(ROOT / "results" / "X79_calls.csv", index=False)
    L = ["# X79: calls missed by page-local detection among those the page-scoped stateful detector finds (2026-12-01, exploratory)", "",
         "Configurations: in-sample best at 10x per detector and unit (X75 sums). Variables fixed before computing; predicted signs: "
         "miss rises with page event share / rho*(n_on) and with call share, and falls with call strength.", "",
         "| unit | calls found by D2p | missed by page-local | rho(miss, page share / rho*) | rho(miss, call share) | rho(miss, strength) |",
         "|---|---|---|---|---|---|"]
    def sp(g, v):
        return scipy.stats.spearmanr(g[v], g.miss) if g.miss.std() > 0 and g[v].std() > 0 else (np.nan, np.nan)
    for u, g in list(R.groupby("unit")) + [("all", R)]:
        cells = []
        for v in ("page_share_over_rho", "call_share", "strength"):
            r, p = sp(g, v)
            cells.append(f"{r:+.2f} (p = {p:.3g})")
        L.append(f"| {u} | {len(g)} | {g.miss.mean():.3f} | " + " | ".join(cells) + " |")
    L += ["", "Miss rate by quartile of each variable (all units):", ""]
    for v in ("page_share_over_rho", "call_share", "strength"):
        q = pd.qcut(R[v].rank(method="first"), 4, labels=["Q1", "Q2", "Q3", "Q4"])
        rates = R.groupby(q, observed=True).miss.mean()
        rngs = R.groupby(q, observed=True)[v].agg(["min", "max"])
        L.append(f"- {v}: " + "; ".join(f"{i} [{rngs.loc[i, 'min']:.2f}, {rngs.loc[i, 'max']:.2f}] {rates[i]:.3f}" for i in rates.index))
    L.append(f"- calls with page share above rho*(n_on): {int((R.page_share_over_rho > 1).sum())} of {len(R)}, "
             f"miss rate {R[R.page_share_over_rho > 1].miss.mean() if (R.page_share_over_rho > 1).any() else float('nan'):.3f} "
             f"vs {R[R.page_share_over_rho <= 1].miss.mean():.3f} below")
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X79_missed_calls_independent.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
