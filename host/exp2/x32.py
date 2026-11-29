"""X32: warm-up pages L needed by the running-mean configurations that set its accuracy (SPEC/experiments.md X32).

Same comparison as X6b (page-scoped events, 15-sample FIR history, reference = the answer over the trial's first
min(64, pages) pages): one trial per (signal, group), the 9 running-mean structures, knob = the value most often chosen
in the per-signal rho <= 2 selection, warm-up w = 2, 4, 8, 16, 32 pages.

    cd host && python exp2/x32.py      # -> results/X32_warmup.md, X32_warmup.csv
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _jobs import JOBS  # noqa: E402  (2 processes max)

from collections import Counter
from multiprocessing import Pool

import numpy as np
import pandas as pd

import core  # noqa: E402
import dets as D  # noqa: E402
import trials as T  # noqa: E402
from x6 import P, ROOT, golden  # noqa: E402

WS = (2, 4, 8, 16, 32)
NPG = 64


def configs():
    lg = pd.read_csv(ROOT / "results" / "X2_logo_paged_R95.csv", dtype={"group": str})
    d = lg[(lg["mode"] == "rho2") & lg.feasible.astype(bool) & (lg.det == "D2")]
    kb = Counter(d.knob).most_common(1)[0][0]
    cnt = Counter(d.struct)
    out = [(D.sname(dd, kw), fn, kw, cnt.get(D.sname(dd, kw), 0)) for dd, fn, kw in D.grid() if dd == "D2"]
    return out, float(kb), len(d)


def page_events(fn, kw, y, kb, dmerge, a, pages):
    z, s, kind = fn(y, **kw)
    out = {}
    for j in pages:
        lo, hi = j * P - a, (j + 1) * P - a
        ev = core.events(z[lo:hi], s[lo:hi], kb, kb, 0, dmerge)
        out[j] = set((ev + j * P).tolist())
    return out


def trial(args):
    tr, cfgs, kb = args
    x, h = np.asarray(tr["x"], np.int64), tr["h"]
    npg = min(NPG, len(x) // P)
    yall = golden.filter_y(x, h, 0, npg).astype(float)
    rows = []
    for st, fn, kw, _ in cfgs:
        wp = page_events(fn, kw, yall, kb, tr["dmerge"], 0, range(npg))
        for w in WS:
            agree = tot = 0
            for j in range(w, npg):
                a = (j - w) * P
                xs = np.asarray(x[max(0, a - 15):(j + 1) * P], np.int64)
                acc = np.convolve(xs, np.asarray(h, np.int64))[:len(xs)] >> 15
                y = acc[min(a, 15):].astype(float)
                mine = page_events(fn, kw, y, kb, tr["dmerge"], a, [j])[j]
                agree += mine == wp[j]
                tot += 1
            rows.append((tr["sig"], tr["tid"], tr["group"], st, w, agree, tot))
    return rows


def main():
    cfgs, kb, nfold = configs()
    seen, trs = set(), []
    for t in T.all_trials():
        if not t["curve_only"] and (t["sig"], t["group"]) not in seen:
            seen.add((t["sig"], t["group"]))
            trs.append(t)
    with Pool(JOBS) as pool:
        out = pool.map(trial, [(t, cfgs, kb) for t in trs], chunksize=1)
    df = pd.DataFrame([r for o in out for r in o], columns=["signal", "trial", "group", "struct", "w", "agree", "pages"])
    df.to_csv(ROOT / "results" / "X32_warmup.csv", index=False)
    df["frac"] = df.agree / df.pages.clip(lower=1)
    g = df.groupby(["struct", "w", "signal", "group"]).frac.mean().groupby(["struct", "w", "signal"]).mean().groupby(["struct", "w"]).mean().unstack("w")
    L = ["# X32: warm-up pages L for the running-mean configurations of the accuracy comparison (2026-11-30)", "",
         f"Page-scoped events, 15-sample FIR history; reference = answer over the first min(64, pages) pages; one trial per group "
         f"({len(trs)}); knob {kb} (most chosen in the per-signal rho <= 2 selection). Folds = how often the structure was "
         f"chosen there (of {nfold}).", "",
         "| structure | folds | " + " | ".join(f"w={w}" for w in WS) + " | L for 99 % | L for 100 % |", "|---|---|" + "---|" * (len(WS) + 2)]
    for st, _, _, c in cfgs:
        r = g.loc[st]
        l99 = next((w for w in WS if r[w] >= 0.99), ">32")
        l100 = next((w for w in WS if r[w] >= 0.99995), ">32")
        L.append(f"| {st} | {c} | " + " | ".join(f"{100 * r[w]:.1f} %" for w in WS) + f" | {l99} | {l100} |")
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X32_warmup.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
