"""X55: BirdVox confirmatory test at a reachable operating point on a fresh draw of segments disjoint from X52
(SPEC/experiments.md X55, rules and decision criteria fixed before the segments were drawn; confirmatory).

    cd host && python exp2/x55.py            # trials + runs + report -> results/X55_birdvox_confirm.md
    cd host && python exp2/x55.py --analyse  # report from the saved curves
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
from x52 import P, FS, UNITS, NTR, NPG, TOL, DMERGE, WS, SIG, BV, ROOT, golden, tint  # noqa: E402

DETS = ["D2", "D2p", "R2w", "G1", "G2", "RB", "RBh"]
NAMES = {"D2": "stateful", "D2p": "stateful, page-scoped events (control)", "R2w": "page-local (L = 0)",
         "G1": "lookback L = 1", "G2": "lookback L = 2", "RB": "backward-pass start, float model",
         "RBh": "backward-pass start, datapath definition"}
PAGED = ("D2p", "R2w", "G1", "G2", "RB", "RBh")
CFG = ["det", "struct", "knob"]
RHO = 10.0                                         # primary: budget of 10 x the true-event bytes
RT = [round(0.40 + 0.02 * i, 2) for i in range(11)]  # secondary: selection targets around recall 0.5
CURVES = ROOT / "results" / "X55_birdvox_curves.csv.gz"


def grid():
    S = [(a, b) for a in (32, 128, 512) for b in (512, 2048, 8192)]
    return x52.grid() + [("D2p", D.d2_running, dict(Tb=a, Ts=b)) for a, b in S]


def unit_trials(u):
    f = BV / f"BirdVox-full-night_flac-audio_unit{u}.flac"
    ann = pd.read_csv(BV / f"BirdVox-full-night_csv-annotations_unit{u}.csv", skipinitialspace=True)
    t_ann = ann.iloc[:, 0].to_numpy(float)
    n = NPG * P
    nseg = int(x52.duration(f) * FS) // n
    used = set(np.random.default_rng(5200 + int(u)).choice(nseg, NTR, replace=False).tolist())   # X52 segments
    cand = np.array(sorted(set(range(nseg)) - used))
    idx = np.sort(np.random.default_rng(5500 + int(u)).choice(cand, NTR, replace=False))
    assert not (set(idx.tolist()) & used)
    h = x52.front_end()
    out = []
    for i in idx:
        x = x52.segment(f, int(i))
        if len(x) < n:
            continue
        x = x[:n]
        t0 = i * n / FS
        tr = np.rint((t_ann[(t_ann >= t0) & (t_ann < t0 + n / FS)] - t0) * FS).astype(np.int64)
        tr = tr[(tr >= 0) & (tr < n)]
        out.append(dict(sig=SIG, tid=f"unit{u}:{int(i)}", group=u, x=x, h=list(h), truth=np.sort(tr), tol=TOL,
                        dmerge=DMERGE, curve_only=False))
    return out


def run_trial(tr):
    y = golden.filter_y(tr["x"], tr["h"], 0, len(tr["x"]) // P).astype(float)
    n = len(y)
    outs = []
    for det, fn, kw in grid():
        z, s, kind = fn(y, x=tr["x"], h=tr["h"], **kw) if det == "RBh" else fn(y, **kw)
        outs.append((det, D.sname(det, kw), z, s, kind, kw))
    rows = []
    for W in WS:
        a0 = W * P
        truth = tr["truth"][tr["truth"] >= a0] - a0
        n_s = n - a0
        ideal = core.ideal_bytes(truth, n_s)
        for det, sname, z, s, kind, kw in outs:
            knobs = D.KGRID if kind == "k" else D.RGRID
            ext = kw.get("sta", 0)
            ev = core.events_paged if det in PAGED else core.events
            for kb in knobs:
                off = kb if kind == "k" else 1 + (kb - 1) / 2
                pos = ev(z, s, kb, off, ext, tr["dmerge"])
                pos = pos[pos >= a0] - a0
                rows.append([W, tr["sig"], tr["tid"], tr["group"], det, sname, float(kb), len(truth), len(pos),
                             core.match(pos, truth, tr["tol"]), core.match(pos, truth, 64), core.nbytes(pos, n_s),
                             ideal, n_s])
    return rows


def run():
    trs = [t for u in UNITS for t in unit_trials(u)]
    with Pool(JOBS) as pool:
        out = pool.map(run_trial, trs, chunksize=1)
    with gzip.open(CURVES, "wt", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(x52.COLS)
        for r in out:
            w.writerows(r)
    return trs


def held_out(G, det, pick):
    """Leave one unit out: choose (struct, knob) on the other units with pick(sel) -> row; held-out row of the unit."""
    out = {}
    gd = G[G.det == det]
    for g in UNITS:
        sel = gd[gd.group != g].groupby(CFG)[["recall", "pct", "rho"]].mean().reset_index()
        ch = pick(sel)
        if ch is None:
            out[g] = None
            continue
        h = gd[(gd.group == g) & (gd.struct == ch.struct) & (gd.knob == ch.knob)]
        out[g] = h.iloc[0] if len(h) else None
    return out


def budget(sel):
    ok = sel[sel.rho <= RHO]
    return None if ok.empty else ok.sort_values(["recall", "pct"], ascending=[False, True]).iloc[0]


def target(R):
    def f(sel):
        ok = sel[sel.recall >= R]
        return None if ok.empty else ok.sort_values(["pct", "recall"], ascending=[True, False]).iloc[0]
    return f


def at_r(rec, pct, r=0.5):
    o = np.argsort(rec)
    rec, pct = np.asarray(rec)[o], np.maximum.accumulate(np.asarray(pct)[o])
    if len(rec) < 2 or rec.min() > r or rec.max() < r:
        return np.nan
    return float(np.exp(np.interp(r, rec, np.log(pct))))


def analyse(W):
    df = pd.read_csv(CURVES, dtype={"group": str})
    G = x52.group_pooled(df[df.W == W])
    rec = {d: held_out(G, d, budget) for d in DETS}
    rb = {d: np.array([np.nan if rec[d][g] is None else rec[d][g].recall for g in UNITS]) for d in DETS}
    byt = {}
    for d in DETS:
        curves = {g: [] for g in UNITS}
        for R in RT:
            for g, row in held_out(G, d, target(R)).items():
                if row is not None:
                    curves[g].append((row.recall, row.pct))
        byt[d] = np.array([at_r([c[0] for c in curves[g]], [c[1] for c in curves[g]]) if len(curves[g]) > 1 else np.nan
                           for g in UNITS])
    return rb, byt


def main():
    if "--analyse" not in _s.argv:
        run()
    c = pd.read_csv(CURVES, usecols=["W", "trial", "group", "det", "n_truth"], dtype={"group": str})
    c0 = c[(c.W == 0) & (c.det == "D2")].drop_duplicates("trial")
    c16 = c[(c.W == 16) & (c.det == "D2")].drop_duplicates("trial")
    L = ["# X55: BirdVox confirmatory test at a reachable operating point, fresh segments (2026-11-30)", "",
         "Segments disjoint from X52 (same recordings and night), 60 per unit; recall, bytes and rho pooled over each "
         "unit's trials; knob chosen leaving one unit out. Primary: held-out recall at a budget of 10 x the true-event "
         "bytes, difference to the stateful running mean per unit (mean, 95 % t). Secondary: bytes at matched held-out "
         "recall 0.5 (selection targets 0.40-0.60), ratio per unit (geometric mean, 95 % t).", "",
         f"Trials: {len(c0)}; calls per trial: mean {c0.n_truth.mean():.2f}, trials without calls "
         f"{int((c0.n_truth == 0).sum())}; calls scored from page 16: {int(c16.n_truth.sum())}.", ""]
    dec = {}
    for W in (16, 0):
        rb, byt = analyse(W)
        L += [f"## Scored from page {W}", "",
              "| detector | budget-10x recall (mean) | difference to stateful (95 % t) | bytes at recall 0.5, ratio (95 % t) |",
              "|---|---|---|---|"]
        res = {}
        for d in DETS:
            m, lo, hi, k = tint(rb[d] - rb["D2"])
            bm, blo, bhi, bk = tint(np.log(byt[d] / byt["D2"]))
            res[d] = (m, lo, hi)
            L.append(f"| {NAMES[d]} | {np.nanmean(rb[d]):.3f} | {m:+.3f} ({lo:+.3f} to {hi:+.3f}) | "
                     + (f"{np.exp(bm):.3f} ({np.exp(blo):.2f}-{np.exp(bhi):.2f}), {bk} units" if bk >= 2 else "-") + " |")
        L.append("")
        if W == 16:
            feas = np.nanmean(rb["D2"]) >= 0.3
            m, lo, hi = res["R2w"]
            c2 = ("cost confirmed" if hi < 0 else "no cost (within 0.03)" if lo > -0.03 else "inconclusive") if feas else "not testable"
            g = res["G2"]
            c1 = ("equivalent (margin 0.05)" if (g[1] >= -0.05 and g[2] <= 0.05) else "equivalence not shown") if feas else "not testable"
            r = res["RBh"]
            c3 = ("does not remove the cost" if r[2] < 0 else "equivalent (margin 0.05)" if (r[1] >= -0.05 and r[2] <= 0.05)
                  else "inconclusive") if feas else "not testable"
            p = res["D2p"]
            ctl = ("page-end event closing is not the cause" if (p[1] >= -0.03 and p[2] <= 0.03) else "control differs") if feas else "not testable"
            dec = dict(feas=feas, c2=c2, c1=c1, c3=c3, ctl=ctl, d2=np.nanmean(rb["D2"]))
    L += ["## Decisions (criteria fixed before the segments were drawn; scored from page 16)", "",
          f"- Feasibility (stateful budget-10x recall >= 0.3): **{'met' if dec['feas'] else 'not met'}** ({dec['d2']:.3f})",
          f"- C2'', page-local cost: **{dec['c2']}**",
          f"- C1', two pages of lookback equivalent to the stateful detector (margin 0.05): **{dec['c1']}**",
          f"- C3', backward-pass start (datapath definition): **{dec['c3']}**",
          f"- Control, stateful with page-scoped events: **{dec['ctl']}**"]
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X55_birdvox_confirm.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
