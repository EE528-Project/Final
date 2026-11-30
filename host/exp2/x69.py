"""X69 (SPEC/experiments.md X69, rules fixed before running; confirmatory): BirdVox with the datapath's Q.16 integer
definitions (R2h page-local, GH1 / GH2 lookback) on the X55 and X62 segments.

    cd host && python3 -P exp2/x69.py run    # curves
    cd host && python3 -P exp2/x69.py        # report -> results/X69_datapath_birdvox.md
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
import r1  # noqa: E402
import r1b  # noqa: E402
import x52  # noqa: E402
import x55  # noqa: E402
import x62  # noqa: E402
import x65  # noqa: E402
from x52 import P, UNITS, SIG, TOL, DMERGE, ROOT, golden, tint  # noqa: E402

A0 = 16 * P
CURVES = {"x55": ROOT / "results" / "X69_x55_curves.csv.gz", "x62": ROOT / "results" / "X69_x62_curves.csv.gz"}
FNS = {"R2h": D.r2h_running_hw, "GH1": D.r2h_lookback_hw(1), "GH2": D.r2h_lookback_hw(2)}


def run_trial(tr):
    y = golden.filter_y(tr["x"], tr["h"], 0, len(tr["x"]) // P).astype(float)
    n = len(y)
    truth = tr["truth"][tr["truth"] >= A0] - A0
    n_s = n - A0
    ideal = core.ideal_bytes(truth, n_s)
    acc = {}
    for det, fn in FNS.items():
        for a, b in r1.x60.S9:
            z, s, _ = fn(y, Tb=a, Ts=b)
            for kb in D.KGRID:
                pos = core.events_paged(z, s, kb, kb, 0, DMERGE)
                pos = pos[pos >= A0] - A0
                acc[(det, D.sname(det, dict(Tb=a, Ts=b)), float(kb))] = np.array(
                    [len(truth), len(pos), core.match(pos, truth, TOL), core.match(pos, truth, 64), core.nbytes(pos, n_s), ideal, n_s, 1], np.int64)
    return acc


def run(which):
    agg = defaultdict(lambda: np.zeros(8, np.int64))
    with Pool(JOBS) as pool:
        for u in UNITS:
            trs = x55.unit_trials(u) if which == "x55" else x62.unit_trials(u)
            for acc in pool.imap_unordered(run_trial, trs, chunksize=2):
                for k, v in acc.items():
                    agg[(u,) + k] += v
            print(which, u, len(trs), flush=True)
    with gzip.open(CURVES[which], "wt", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(x62.COLS)
        for (u, det, sname, kb), v in sorted(agg.items()):
            w.writerow([SIG, u, det, sname, kb, *v.tolist()])


def frames():
    new55 = r1._norm(pd.read_csv(CURVES["x55"], dtype={"group": str}))
    Ga = pd.concat([r1.load_x55(), x52.group_pooled(new55)], ignore_index=True)
    a = r1._norm(pd.read_csv(x62.CURVES, dtype={"group": str}))
    b = r1._norm(pd.read_csv(r1.D2P_X62, dtype={"group": str}))
    c = r1._norm(pd.read_csv(CURVES["x62"], dtype={"group": str}))
    Gb = x52.group_pooled(pd.concat([a, b, c], ignore_index=True))
    return [("X55 (360)", Ga), ("X62 (1,800)", Gb)]


def main():
    if len(_s.argv) > 1 and _s.argv[1] == "run":
        run("x55"); run("x62"); return
    L = ["# X69: BirdVox with the datapath's integer definitions (2026-12-01, confirmatory)", ""]
    res = {}
    for lab, G in frames():
        dets = [d for d in ("D2p", "R2w", "R2h", "G1", "GH1", "G2", "GH2", "RBh") if d in set(G.det)]
        v = {d: r1b.held_out(G, d, 10.0)[0] for d in dets}
        L += [f"## {lab}", "", "| detector | R1b recall | minus D2p (95 % t) |", "|---|---|---|"]
        for d in dets:
            m, lo, hi, _ = tint(v[d] - v["D2p"])
            L.append(f"| {d} | {np.nanmean(v[d]):.3f} | {m:+.3f} ({lo:+.3f} to {hi:+.3f}) |")
        res[lab] = {"H1": tint(v["R2h"] - v["D2p"]), "R2": tint(v["R2h"] - v["R2w"]), "G2": tint(v["GH2"] - v["G2"]),
                    "GH1": tint(v["GH1"] - v["D2p"]), "GH2": tint(v["GH2"] - v["D2p"])}
        L.append("")
    h1 = all(r["H1"][2] < 0 for r in res.values())
    h2 = all(-0.03 <= r[k][1] and r[k][2] <= 0.03 for r in res.values() for k in ("R2", "G2"))
    L += ["## Decisions (fixed before running)", "",
          f"- H1: datapath page-local minus D2p: " + "; ".join(f"{k} {r['H1'][0]:+.3f} ({r['H1'][1]:+.3f} to {r['H1'][2]:+.3f})" for k, r in res.items())
          + f" -> **{'datapath page-local loses on both samples' if h1 else 'not shown on both'}**",
          f"- H2: integer minus float (page-local; L = 2): " + "; ".join(f"{k} {r['R2'][0]:+.3f} ({r['R2'][1]:+.3f} to {r['R2'][2]:+.3f}), {r['G2'][0]:+.3f} ({r['G2'][1]:+.3f} to {r['G2'][2]:+.3f})" for k, r in res.items())
          + f" -> **{'same conclusion (margin 0.03)' if h2 else 'not shown'}**",
          f"- H3 (report): " + "; ".join(f"{k} GH1 {r['GH1'][0]:+.3f}, GH2 {r['GH2'][0]:+.3f} ({r['GH2'][1]:+.3f} to {r['GH2'][2]:+.3f})" for k, r in res.items())]
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X69_datapath_birdvox.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
