"""X111 (SPEC/experiments.md X111, fixed before running): dependence of a continuous warm-up on the query cut (E1) and its
effect on 3-of-6 network triggers (E2), Ridgecrest 6 stations x 48 h at 20 Hz.

    cd host && python3 -P exp2/x111.py      # -> results/X111_cut_dependence.md, results/X111_rows.csv

A page's answer with warm-up W = lookback(fn, W) (start from page k-W's statistics, run to page k). Continuous warm-up
CW_L answers the first page of a query with W = L and a page 32 pages into the query with W = L + 32. The staggered
schedule (s = 1) always uses W = L.
"""
import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _jobs import JOBS  # noqa: E402  (2 processes max)

import math
from multiprocessing import Pool

import numpy as np
import pandas as pd
from scipy import stats
from scipy.signal import firwin

import core  # noqa: E402
import dets as D  # noqa: E402
import x13  # noqa: E402
import x26  # noqa: E402
import x93  # noqa: E402
from x6 import golden  # noqa: E402
from x13 import ROOT  # noqa: E402

P = 2048
DEEP = 32
EPSL = 0.05
FS = x26.FS
RM = [(a, b) for a in (32, 128, 512) for b in (512, 2048, 8192)]
SL = x93.STRUCTS
KRM = [3.0, 4.0, 5.0, 6.0]
KSL = [2.0, 3.0, 4.0, 5.0]
WIN = 10 * FS                     # 10 s coincidence window
QUORUM = 3


TOLC = 20                         # E1c: +-1 s at 20 Hz


def _unm(a, b, tol):
    if not len(a):
        return 0
    if not len(b):
        return len(a)
    idx = np.clip(np.searchsorted(b, a), 1, len(b) - 1)
    d = np.minimum(np.abs(a - b[idx - 1]), np.abs(a - b[idx]))
    return int((d > tol).sum())


def lstar(T):
    return max(1, math.ceil(T / P * math.log(1 / EPSL)))


def lookback_rm(y, W, Tb, Ts):
    return D.lookback(D.d2_running_pagestart, W)(y, Tb=Tb, Ts=Ts)[:2]


def lookback_sl(y, W, Tb, Ta, Ts):
    return x93.paged(x93.stalta_start, W)(y, Tb=Tb, Ta=Ta, Ts=Ts)


def page_events(z, s, k):
    pos = core.events_paged(z, s, k, k, 0, x26.MERGE)
    return pos


def by_page(pos, npg):
    out = [set() for _ in range(npg)]
    for p in pos:
        out[p // P].add(int(p))
    return out


def station(sta):
    g, _ = x26.gain_for(sta)
    x, _, _ = x13.load(sta, g)
    h = x26.q15(firwin(16, [1, 9], pass_zero=False, fs=FS), safe=True)
    y = golden.filter_y(x, h, 0, len(x) // P).astype(float)
    npg = len(y) // P
    rows, evs = [], {}
    configs = [("RM", f"RM(Tb={a},Ts={b})", b, (lambda yy, W, a=a, b=b: lookback_rm(yy, W, a, b)), KRM) for a, b in RM]
    configs += [("SL", f"SL(Tb={a},Ta={c},Ts={b})", b, (lambda yy, W, a=a, c=c, b=b: lookback_sl(yy, W, a, c, b)), KSL)
                for a, c, b in SL]
    for fam, name, T, fn, ks in configs:
        for L in sorted({2, lstar(T)}):
            zA, sA = fn(y, L)
            zB, sB = fn(y, L + DEEP)
            for k in ks:
                pa = by_page(page_events(zA, sA, k), npg)
                pb = by_page(page_events(zB, sB, k), npg)
                lo = L + DEEP
                act = [j for j in range(lo, npg) if pa[j] or pb[j]]
                diff = sum(1 for j in act if pa[j] != pb[j])
                ea = np.array(sorted(p for j in range(lo, npg) for p in pa[j]))
                eb = np.array(sorted(p for j in range(lo, npg) for p in pb[j]))
                ua = _unm(ea, eb, TOLC)
                ub = _unm(eb, ea, TOLC)
                rows.append(dict(sta=sta, fam=fam, struct=name, T=T, L=L, k=k, pages=npg - lo, active=len(act),
                                 differ=diff, frac=diff / max(1, len(act)), ev_a=len(ea), ev_b=len(eb), only=ua + ub))
                evs[(name, L, k)] = (pa, pb)
    return sta, rows, evs, npg


def network(evs_all, name, L, k, npg, seed):
    """3-of-6 triggers from per-station answers collected with random query plans (CW_L): pages answered with W = L at a
    query start, W = L + 32 elsewhere (approximation of deep pages); reference = all pages at W = L + 32."""
    rng = np.random.default_rng(seed)
    times_plan, times_ref = [], []
    for sta, (pa, pb) in evs_all.items():
        starts = set()
        j = 0
        while j < npg:
            starts.add(j)
            j += int(rng.integers(1, 9))
        tp, tr = [], []
        for j in range(L + DEEP, npg):
            tp += list(pa[j] if j in starts else pb[j])
            tr += list(pb[j])
        times_plan.append(np.array(sorted(tp)))
        times_ref.append(np.array(sorted(tr)))

    def triggers(lists):
        parts = [np.c_[t, np.full(len(t), i)] for i, t in enumerate(lists) if len(t)]
        if not parts:
            return np.zeros(0)
        allp = np.concatenate(parts)
        allp = allp[np.argsort(allp[:, 0], kind="stable")]       # rows kept intact (time, station)
        out, i = [], 0
        t = allp[:, 0]
        while i < len(t):
            jj = np.searchsorted(t, t[i] + WIN, side="right")
            if len(set(allp[i:jj, 1].astype(int))) >= QUORUM:
                out.append(t[i])
                i = jj
            else:
                i += 1
        return np.array(out)

    def unmatched(a, b):                                          # triggers of a with no trigger of b within WIN
        if not len(a):
            return 0
        if not len(b):
            return len(a)
        idx = np.clip(np.searchsorted(b, a), 1, len(b) - 1)
        d = np.minimum(np.abs(a - b[idx - 1]), np.abs(a - b[idx]))
        return int((d > WIN).sum())

    a, b = triggers(times_plan), triggers(times_ref)
    ch = unmatched(a, b) + unmatched(b, a)
    return ch / max(1, len(a) + len(b) - ch // 2), len(b)


def main():
    jobs = int(_s.argv[_s.argv.index('--jobs') + 1]) if '--jobs' in _s.argv else JOBS
    with Pool(min(jobs, JOBS)) as pool:
        out = pool.map(station, x26.STATIONS, chunksize=1)
    rows = [r for _, rs, _, _ in out for r in rs]
    df = pd.DataFrame(rows)
    df.to_csv(ROOT / "results" / "X111_rows.csv", index=False)
    npg = min(n for *_, n in out)
    evs = {sta: e for sta, _, e, _ in out}
    # E1: per structure, pooled over stations and k (differ / active)
    g = df.groupby(["fam", "struct", "T", "L"]).agg(active=("active", "sum"), differ=("differ", "sum")).reset_index()
    g["frac"] = g.differ / g.active.clip(lower=1)
    L = ["# X111: continuous warm-up - dependence on the query cut (E1) and 3-of-6 network triggers (E2) (2026-12-02)", "",
         f"Ridgecrest, {len(x26.STATIONS)} stations x 48 h, 20 Hz, page = 102.4 s. A page answered at the start of a query "
         f"(warm-up W = L) against the same page {DEEP} pages into the query (W = L + {DEEP}); fraction of pages with an event in "
         "either answer whose page event sets differ, pooled over stations and thresholds. The staggered schedule answers "
         "every page with W = L whatever the cut (0 by construction).", "",
         "| family | structure | T_s | L | pages with events | differing | fraction |", "|---|---|---|---|---|---|---|"]
    for r in g.sort_values(["fam", "T", "struct", "L"]).itertuples():
        L.append(f"| {r.fam} | {r.struct} | {r.T} | {r.L} | {r.active} | {r.differ} | {100 * r.frac:.2f} % |")
    rm2 = g[(g.fam == "RM") & (g.L == 2)]
    rho, p = stats.spearmanr(rm2["T"], rm2["frac"])
    e1a_lo = rm2[rm2["T"] == 512].frac.max()
    e1a_hi = rm2[rm2["T"] == 8192].frac.min()
    gl = g[g.L == g["T"].map(lstar)]
    e1b = gl.frac.max()
    L += ["", "## Decisions (fixed before running)", "",
          f"- E1a (running mean, L = 2: T_s = 512 below 1 %, T_s = 8,192 above 1 %, Spearman rho > 0.5 over 9 structures): "
          f"max at 512 = {100 * e1a_lo:.2f} %, min at 8,192 = {100 * e1a_hi:.2f} %, rho = {rho:.2f} (p = {p:.3f}) -> "
          f"**{'supported' if (e1a_lo < 0.01 and e1a_hi > 0.01 and rho > 0.5) else 'not supported'}**",
          f"- E1b (L = L*: every structure <= 2 %): max = {100 * e1b:.2f} % -> **{'supported' if e1b <= 0.02 else 'not supported'}**"]
    h = df.groupby(["fam", "struct", "T", "L"]).agg(ea=("ev_a", "sum"), eb=("ev_b", "sum"), only=("only", "sum")).reset_index()
    h["frac"] = h.only / (h.ea + h.eb).clip(lower=1)
    L += ["", "## E1c (exploratory, added after E1 was seen; fixed before computing): events present in one answer only "
          "(no event of the other within +-1 s), share of all events of both answers", "",
          "| family | structure | T_s | L | events (start, deep) | present in one only | share |", "|---|---|---|---|---|---|---|"]
    for r in h.sort_values(["fam", "T", "struct", "L"]).itertuples():
        L.append(f"| {r.fam} | {r.struct} | {r.T} | {r.L} | {r.ea}, {r.eb} | {r.only} | {100 * r.frac:.2f} % |")
    # E2 on the running-mean T_s = 8,192 structures and the STA/LTA T_s = 8,192 structures, L = 2, middle threshold
    L += ["", "## E2: 3-of-6 network triggers (10 s window) with random query plans (20 seeds), L = 2", "",
          "| structure | k | reference triggers | mean changed fraction (symmetric difference / union) | max |", "|---|---|---|---|---|"]
    e2 = []
    for name, k in [(f"RM(Tb={a},Ts=8192)", 4.0) for a in (32, 128, 512)] + \
                   [(f"SL(Tb={a},Ta={c},Ts=8192)", 3.0) for a in (32, 128) for c in (8, 32)]:
        res = [network({s: evs[s][(name, 2, k)] for s in evs}, name, 2, k, npg, sd) for sd in range(20)]
        fr = [r[0] for r in res]
        e2.append(np.mean(fr))
        L.append(f"| {name} | {k} | {res[0][1]} | {100 * np.mean(fr):.2f} % | {100 * np.max(fr):.2f} % |")
    L += ["", f"- E2 (CW_L, L = 2, T_s = 8,192: mean changed fraction > 1 %; schedule 0 by construction): "
          f"mean over structures = {100 * np.mean(e2):.2f} % -> **{'supported' if np.mean(e2) > 0.01 else 'not supported'}**"]
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X111_cut_dependence.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
