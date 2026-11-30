"""X62: start every page from the previous page's 17-value write-time sketch (SPEC/experiments.md X62, rules fixed
before running; confirmatory).

A. BirdVox: 300 fresh 64-page segments per unit, disjoint from X52 and X55 (1,800 trials), same pipeline as X55.
B. Seven design signals: `python exp2/run_x2.py --variant x62` -> results/X2_curves_x62.csv.gz.

    cd host && python exp2/x62.py birdvox   # part A curves (unit by unit, sums per unit)
    cd host && python exp2/x62.py           # report -> results/X62_sketch_start.md
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _jobs import JOBS  # noqa: E402  (2 processes max)

import csv
import gzip
from collections import defaultdict
from multiprocessing import Pool

import numpy as np
import pandas as pd

import core  # noqa: E402
import dets as D  # noqa: E402
import x52  # noqa: E402
import x55  # noqa: E402
from x52 import P, FS, UNITS, NTR, NPG, TOL, DMERGE, SIG, BV, ROOT, golden, tint  # noqa: E402

A0 = 16 * P
NEW = 300
FAMS = ["R2w", "G1", "G2", "Sk", "Sa"]
NAMES = {"D2": "stateful", "R2w": "page-local, own-page start", "G1": "lookback L = 1", "G2": "lookback L = 2",
         "Sk": "page-local, previous-page statistics (oracle)", "Sa": "page-local, stored 17-value sketch"}
CURVES = ROOT / "results" / "X62_birdvox_curves.csv.gz"
COLS = ["signal", "group", "det", "struct", "knob", "n_truth", "M", "tp", "tp64", "bytes", "ideal", "n", "trials"]


def unit_trials(u):
    f = BV / f"BirdVox-full-night_flac-audio_unit{u}.flac"
    ann = pd.read_csv(BV / f"BirdVox-full-night_csv-annotations_unit{u}.csv", skipinitialspace=True)
    t_ann = ann.iloc[:, 0].to_numpy(float)
    n = NPG * P
    nseg = int(x52.duration(f) * FS) // n
    used52 = set(np.random.default_rng(5200 + int(u)).choice(nseg, NTR, replace=False).tolist())
    cand55 = np.array(sorted(set(range(nseg)) - used52))
    used55 = set(np.random.default_rng(5500 + int(u)).choice(cand55, NTR, replace=False).tolist())
    cand = np.array(sorted(set(range(nseg)) - used52 - used55))
    idx = np.sort(np.random.default_rng(6200 + int(u)).choice(cand, NEW, replace=False))
    assert not (set(idx.tolist()) & (used52 | used55))
    h = x52.front_end()
    out = []
    for i in idx:
        x = x52.segment(f, int(i))
        if len(x) < n:
            continue
        x = x[:n]
        t0 = i * n / FS
        tr = np.rint((t_ann[(t_ann >= t0) & (t_ann < t0 + n / FS)] - t0) * FS).astype(np.int64)
        out.append(dict(tid=f"unit{u}:{int(i)}", group=u, x=x, h=list(h), truth=np.sort(tr[(tr >= 0) & (tr < n)])))
    return out


def run_trial(tr):
    y = golden.filter_y(tr["x"], tr["h"], 0, len(tr["x"]) // P).astype(float)
    n = len(y)
    truth = tr["truth"][tr["truth"] >= A0] - A0
    n_s = n - A0
    ideal = core.ideal_bytes(truth, n_s)
    acc = {}
    for det, fn, kw in D.grid_x62():
        z, s, kind = fn(y, x=tr["x"], h=tr["h"], **kw) if det == "Sa" else fn(y, **kw)
        ev = core.events if det == "D2" else core.events_paged
        sname = D.sname(det, kw)
        for kb in (D.KGRID if kind == "k" else D.RGRID):
            off = kb if kind == "k" else 1 + (kb - 1) / 2
            pos = ev(z, s, kb, off, 0, DMERGE)
            pos = pos[pos >= A0] - A0
            acc[(det, sname, float(kb))] = np.array([len(truth), len(pos), core.match(pos, truth, TOL),
                                                     core.match(pos, truth, 64), core.nbytes(pos, n_s), ideal, n_s, 1],
                                                    np.int64)
    return acc


def run_birdvox():
    agg = defaultdict(lambda: np.zeros(8, np.int64))
    with Pool(JOBS) as pool:
        for u in UNITS:
            trs = unit_trials(u)                        # decoded in the parent, before the pool works on them
            for acc in pool.imap_unordered(run_trial, trs, chunksize=2):
                for k, v in acc.items():
                    agg[(u,) + k] += v
            print(f"unit {u}: {len(trs)} trials", flush=True)
            del trs
    with gzip.open(CURVES, "wt", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(COLS)
        for (u, det, sname, kb), v in sorted(agg.items()):
            w.writerow([SIG, u, det, sname, kb, *v.tolist()])


def part_a():
    df = pd.read_csv(CURVES, dtype={"group": str})
    G = x52.group_pooled(df)
    rec = {d: np.array([np.nan if r is None else r.recall for r in x55.held_out(G, d, x55.budget).values()])
           for d in ["D2"] + FAMS}
    feas = np.nanmean(rec["D2"]) >= 0.3
    calls = df[(df.det == "D2")].groupby("group").apply(lambda g: g.n_truth.iloc[0] if len(g) else 0)
    L = ["## A. BirdVox, 1,800 fresh segments (disjoint from X52 and X55), scored from page 16", "",
         f"Calls scored per unit: {', '.join(f'{u}: {int(calls[u])}' for u in UNITS)}; stateful recall "
         f"{np.nanmean(rec['D2']):.3f}.", "",
         "| detector | budget-10x recall (mean) | difference to stateful (95 % t) |", "|---|---|---|"]
    res = {}
    for f in FAMS:
        m, lo, hi, _ = tint(rec[f] - rec["D2"])
        res[f] = (m, lo, hi)
        L.append(f"| {NAMES[f]} | {np.nanmean(rec[f]):.3f} | {m:+.3f} ({lo:+.3f} to {hi:+.3f}) |")
    return L + [""], res, feas, np.nanmean(rec["D2"])


def part_b():
    import x2_report as XR
    import x41
    import x48
    from x36 import LIMITS
    from x37 import SIGS
    if not (ROOT / "results" / "X2_curves_x62.csv.gz").exists():
        return ["## B. Seven design signals", "", "Not run.", ""], None
    df, _ = XR.load("x62")
    df = df[df.curve_only == 0]
    _, ts, _ = [lim for lim in LIMITS if lim[0] == "SE33"][0]
    d = df[(df.det == "D2") & df.struct.str.contains("|".join(f"Ts={t}\\)" for t in ts), regex=True)].copy()
    d["det"] = "SE"
    df = pd.concat([df[df.det != "D2"], d], ignore_index=True)
    dets = ["SE", "R2w", "G1", "G2", "Sk", "Sa"]
    pts = x48.curves(df, dets)
    B = {dd: pd.Series([x41.at95(pts[(pts.det == dd) & (pts.signal == s)])[0] for s in SIGS], index=SIGS) for dd in dets}
    L = ["## B. Seven design signals (bytes at matched held-out recall 0.95, scored from page 16)", "",
         "| family | " + " | ".join(SIGS) + " | / stateful (95 % t) | / own-page start (95 % t) |",
         "|---|" + "---|" * (len(SIGS) + 2)]
    res = {}
    for dd in dets:
        a = B[dd]
        ok = a.notna() & B["SE"].notna()
        m, lo, hi, _ = tint(np.log(a[ok] / B["SE"][ok]))
        ok2 = a.notna() & B["R2w"].notna()
        m2, lo2, hi2, _ = tint(np.log(a[ok2] / B["R2w"][ok2]))
        res[dd] = ((np.exp(m), np.exp(lo), np.exp(hi)), (np.exp(m2), np.exp(lo2), np.exp(hi2)))
        L.append(f"| {NAMES.get(dd, 'stateful (reference)')} | " + " | ".join("-" if np.isnan(v) else f"{v:.2f}" for v in a)
                 + f" | {np.exp(m):.3f} ({np.exp(lo):.2f}-{np.exp(hi):.2f}) | {np.exp(m2):.3f} ({np.exp(lo2):.2f}-{np.exp(hi2):.2f}) |")
    return L + [""], res


def main():
    if len(_s.argv) > 1 and _s.argv[1] == "birdvox":
        return run_birdvox()
    La, ra, feas, r0 = part_a()
    Lb, rb = part_b()
    NT = "not testable (feasibility not met)"
    e1 = ("page-local cost replicated on fresh segments" if ra["R2w"][2] < 0 else "not replicated") if feas else NT
    s = ra["Sa"]
    e2 = (("stored sketch at the stateful level (margin 0.05)" if (s[1] >= -0.05 and s[2] <= 0.05) else
           "stored sketch does not recover the loss" if s[2] < 0 else "inconclusive") if feas else NT)
    if rb:
        (q, ql, qh), (w, wl, wh) = rb["Sa"]
        e3 = (f"Sa / stateful {q:.3f} ({ql:.2f}-{qh:.2f}) -> **" + ("stateful level" if qh <= 1.05 else "not shown")
              + f"**; Sa / own-page start {w:.3f} ({wl:.2f}-{wh:.2f}) -> **" + ("better" if wh < 1.0 else "not shown") + "**")
    else:
        e3 = "**not run yet**"
    L = ["# X62: stored 17-value sketch start (2026-11-30/12-01, confirmatory)", ""] + La + Lb + [
        "## Decisions (fixed before running)", "",
        f"- Feasibility (A, stateful recall >= 0.3): **{'met' if feas else 'not met'}** ({r0:.3f})",
        f"- E1, page-local cost on fresh segments: R2w {ra['R2w'][0]:+.3f} ({ra['R2w'][1]:+.3f} to {ra['R2w'][2]:+.3f}) -> **{e1}**",
        f"- E2, stored sketch: Sa {s[0]:+.3f} ({s[1]:+.3f} to {s[2]:+.3f}) -> **{e2}**",
        f"- E3, seven design signals: {e3}"]
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X62_sketch_start.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
