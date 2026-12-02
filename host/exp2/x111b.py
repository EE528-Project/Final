"""X111b (SPEC/experiments.md X111b, fixed before computing): continuous warm-up at L*, and 3-of-6 network triggers
scored against catalog events picked at >= 3 of the 6 stations. Ridgecrest, T_s = 8,192 structures.

    cd host && python3 -P exp2/x111b.py      # -> results/X111b_network_truth.md
"""
import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _jobs import JOBS  # noqa: E402

import csv
from datetime import datetime, timezone
from multiprocessing import Pool

import numpy as np
from scipy.signal import firwin

import x111  # noqa: E402
import x13  # noqa: E402
import x26  # noqa: E402
from x6 import golden  # noqa: E402
from x13 import ROOT  # noqa: E402

P, DEEP, FS, WIN = x111.P, x111.DEEP, x111.FS, x111.WIN
TS = 8192
LS = x111.lstar(TS)
CFG = [(f"RM(Tb={a},Ts=8192)", 4.0, (lambda yy, W, a=a: x111.lookback_rm(yy, W, a, TS))) for a in (32, 128, 512)] + \
      [(f"SL(Tb={a},Ta={c},Ts=8192)", 3.0, (lambda yy, W, a=a, c=c: x111.lookback_sl(yy, W, a, c, TS)))
       for a in (32, 128) for c in (8, 32)]


def station(sta):
    g, _ = x26.gain_for(sta)
    x, _, _ = x13.load(sta, g)
    h = x26.q15(firwin(16, [1, 9], pass_zero=False, fs=FS), safe=True)
    y = golden.filter_y(x, h, 0, len(x) // P).astype(float)
    npg = len(y) // P
    out = {}
    for name, k, fn in CFG:
        zA, sA = fn(y, LS)
        zB, sB = fn(y, LS + DEEP)
        out[name] = (x111.by_page(x111.page_events(zA, sA, k), npg), x111.by_page(x111.page_events(zB, sB, k), npg))
    return sta, out, npg


def triggers(lists):
    parts = [np.c_[t, np.full(len(t), i)] for i, t in enumerate(lists) if len(t)]
    if not parts:
        return np.zeros(0)
    allp = np.concatenate(parts)
    allp = allp[np.argsort(allp[:, 0], kind="stable")]
    out, i, t = [], 0, allp[:, 0]
    while i < len(t):
        jj = np.searchsorted(t, t[i] + WIN, side="right")
        if len(set(allp[i:jj, 1].astype(int))) >= x111.QUORUM:
            out.append(t[i])
            i = jj
        else:
            i += 1
    return np.array(out)


def truth(npg):
    sts = set(x26.STATIONS)
    T0 = x13.T0
    first = {}
    with open(x13.RD / "picks.csv") as fh:
        for r in csv.DictReader(fh):
            if r["sta"] not in sts:
                continue
            t = (datetime.fromisoformat(r["time"]).replace(tzinfo=timezone.utc) - T0).total_seconds()
            first.setdefault(r["event"], {})
            first[r["event"]][r["sta"]] = min(t, first[r["event"]].get(r["sta"], 1e18))
    lo, hi = (LS + DEEP) * P, npg * P
    out = []
    for e, d in first.items():
        if len(d) >= 3:
            i = int(round(min(d.values()) * FS))
            if lo <= i < hi:
                out.append(i)
    return np.array(sorted(out))


def recall(trig, tru):
    if not len(tru):
        return np.nan
    j = np.searchsorted(trig, tru - 2 * FS)
    ok = (j < len(trig)) & (trig[np.minimum(j, len(trig) - 1)] <= tru + 10 * FS) if len(trig) else np.zeros(len(tru), bool)
    return float(ok.mean())


def unmatched(a, b):
    if not len(a):
        return 0
    if not len(b):
        return len(a)
    idx = np.clip(np.searchsorted(b, a), 1, len(b) - 1)
    d = np.minimum(np.abs(a - b[idx - 1]), np.abs(a - b[idx]))
    return int((d > WIN).sum())


def main():
    jobs = int(_s.argv[_s.argv.index('--jobs') + 1]) if '--jobs' in _s.argv else JOBS
    with Pool(min(jobs, JOBS)) as pool:
        res = pool.map(station, x26.STATIONS, chunksize=1)
    npg = min(n for *_, n in res)
    tru = truth(npg)
    lo = LS + DEEP
    L = ["# X111b: continuous warm-up at L* and network triggers against catalog events (2026-12-03, confirmatory)", "",
         f"Ridgecrest, 6 stations x 48 h, T_s = 8,192, L* = {LS}. Truth: catalog events picked at >= 3 of the 6 stations, "
         f"time of the earliest pick, scored pages >= {lo}: {len(tru)} events. Trigger: 3 of 6 within 10 s; detected if a "
         "trigger lies in [truth - 2 s, truth + 10 s]. S = fixed-start schedule (W = L* on every page); D = deep (W = L* + 32); "
         "C = continuous warm-up with random query plans (20 seeds).", "",
         "| structure | k | triggers S / D | recall S | recall D | S - D | trigger count S vs D | C recall min-max | C changed fraction vs D (mean) |",
         "|---|---|---|---|---|---|---|---|---|"]
    e2, e3, e3n = [], [], []
    for name, k, _ in CFG:
        A = [np.array(sorted(p for j in range(lo, npg) for p in o[name][0][j])) for _, o, _ in res]
        B = [np.array(sorted(p for j in range(lo, npg) for p in o[name][1][j])) for _, o, _ in res]
        tS, tD = triggers(A), triggers(B)
        rS, rD = recall(tS, tru), recall(tD, tru)
        cr, ch = [], []
        for sd in range(20):
            rng = np.random.default_rng(sd)
            lists = []
            for _, o, _ in res:
                pa, pb = o[name]
                starts, j = set(), 0
                while j < npg:
                    starts.add(j)
                    j += int(rng.integers(1, 9))
                lists.append(np.array(sorted(p for j in range(lo, npg) for p in (pa[j] if j in starts else pb[j]))))
            tC = triggers(lists)
            cr.append(recall(tC, tru))
            c = unmatched(tC, tD) + unmatched(tD, tC)
            ch.append(c / max(1, len(tC) + len(tD) - c // 2))
        e2.append(np.mean(ch))
        e3.append(rS - rD)
        e3n.append(abs(len(tS) - len(tD)) / max(1, len(tD)))
        L.append(f"| {name} | {k} | {len(tS)} / {len(tD)} | {rS:.4f} | {rD:.4f} | {rS - rD:+.4f} | {100 * e3n[-1]:.2f} % | "
                 f"{min(cr):.4f}-{max(cr):.4f} | {100 * np.mean(ch):.2f} % |")
    m2, m3, m3n = float(np.mean(e2)), float(np.mean(np.abs(e3))), float(np.max(e3n))
    L += ["", "## Decisions (fixed before computing)", "",
          f"- E2* (CW at L*: changed fraction > 0.1 % and < 5.21 % (L = 2 value)): mean {100 * m2:.2f} % -> "
          f"**{'supported' if 0.001 < m2 < 0.0521 else 'not supported'}**",
          f"- E3 (|recall S - D| <= 0.01 on average and trigger counts within 2 %): mean |S - D| = {m3:.4f}, max count difference "
          f"{100 * m3n:.2f} % -> **{'supported' if (m3 <= 0.01 and m3n <= 0.02) else 'not supported'}**"]
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X111b_network_truth.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
