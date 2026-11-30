"""X66 (SPEC/experiments.md X66, rules fixed before running; confirmatory): call-masked start (M) against the matched
random-position mask (Mr) on the X62 fresh segments; R1b metric with the D2p reference.

    cd host && python exp2/x66.py run   # curves (sums per unit)
    cd host && python exp2/x66.py       # report -> results/X66_mask_control.md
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
import sm7  # noqa: E402
import x52  # noqa: E402
import x55  # noqa: E402
import x60  # noqa: E402
import x62  # noqa: E402
from x52 import P, UNITS, SIG, TOL, DMERGE, ROOT, golden, tint  # noqa: E402

A0 = 16 * P
CURVES = ROOT / "results" / "X66_mask_curves.csv.gz"


def run_trial(args):
    i, tr = args
    y = golden.filter_y(tr["x"], tr["h"], 0, len(tr["x"]) // P).astype(float)
    ext = x60.call_extents(y, tr["truth"])
    mask = np.zeros(len(y), bool)
    for a, b in ext:
        mask[max(0, a - x60.MARGIN):b + x60.MARGIN] = True
    mr = sm7.random_mask(len(y), ext, np.random.default_rng(6600 + i))
    stm, _ = x60.starts(y, tr["x"], tr["h"], mask)
    str_, _ = x60.starts(y, tr["x"], tr["h"], mr)
    n = len(y)
    truth = tr["truth"][tr["truth"] >= A0] - A0
    n_s = n - A0
    ideal = core.ideal_bytes(truth, n_s)
    acc = {}
    for det, st in (("M", stm["M"]), ("Mr", str_["M"])):
        for a, b in x60.S9:
            z, s, _ = x60.run_start(y, a, b, st)
            for kb in D.KGRID:
                pos = core.events_paged(z, s, kb, kb, 0, DMERGE)
                pos = pos[pos >= A0] - A0
                acc[(det, D.sname(det, dict(Tb=a, Ts=b)), float(kb))] = np.array(
                    [len(truth), len(pos), core.match(pos, truth, TOL), core.match(pos, truth, 64),
                     core.nbytes(pos, n_s), ideal, n_s, 1], np.int64)
    return acc


def run():
    agg = defaultdict(lambda: np.zeros(8, np.int64))
    k = 0
    with Pool(JOBS) as pool:
        for u in UNITS:
            trs = x62.unit_trials(u)
            for acc in pool.imap_unordered(run_trial, list(enumerate(trs, start=k)), chunksize=2):
                for key, v in acc.items():
                    agg[(u,) + key] += v
            k += len(trs)
            print(f"unit {u}: {len(trs)} trials", flush=True)
    with gzip.open(CURVES, "wt", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(x62.COLS)
        for (u, det, sname, kb), v in sorted(agg.items()):
            w.writerow([SIG, u, det, sname, kb, *v.tolist()])


def main():
    if len(_s.argv) > 1 and _s.argv[1] == "run":
        return run()
    a = r1._norm(pd.read_csv(x62.CURVES, dtype={"group": str}))
    b = r1._norm(pd.read_csv(r1.D2P_X62, dtype={"group": str}))
    c = r1._norm(pd.read_csv(CURVES, dtype={"group": str}))
    G = x52.group_pooled(pd.concat([a, b, c], ignore_index=True))
    dets = ["D2p", "R2w", "M", "Mr"]
    v = {d: r1b.held_out(G, d, 10.0)[0] for d in dets}
    reg = {d: np.array([np.nan if r is None else r.recall for r in x55.held_out(G, d, x55.budget).values()])
           for d in ["D2"] + dets}
    L = ["# X66: call-masked start against a matched random-position mask, X62 fresh segments (2026-12-01, confirmatory)", "",
         "| start | R1b recall | minus D2p (95 % t) | registered recall | minus D2 (95 % t) |", "|---|---|---|---|---|"]
    for d in dets:
        m, lo, hi, _ = tint(v[d] - v["D2p"])
        m2, lo2, hi2, _ = tint(reg[d] - reg["D2"])
        L.append(f"| {d} | {np.nanmean(v[d]):.3f} | {m:+.3f} ({lo:+.3f} to {hi:+.3f}) | {np.nanmean(reg[d]):.3f} | {m2:+.3f} ({lo2:+.3f} to {hi2:+.3f}) |")
    d1 = v["M"] - v["Mr"]
    k1 = tint(d1)
    p1 = r1b.signflip(d1)
    d2 = tint(v["Mr"] - v["R2w"])
    K1 = ("call-located masking recovers more than matched random masking (contamination supported)" if (k1[1] > 0 and p1 <= 0.05)
          else "opposite" if k1[2] < 0 else "inconclusive")
    K2 = "random masking has no effect (margin 0.05)" if (d2[1] >= -0.05 and d2[2] <= 0.05) else "not shown"
    L += ["", "## Decisions (fixed before running)", "",
          f"- K1: M - Mr {k1[0]:+.3f} ({k1[1]:+.3f} to {k1[2]:+.3f}), sign-flip p = {p1:.3f} -> **{K1}**",
          f"- K2: Mr - R2w {d2[0]:+.3f} ({d2[1]:+.3f} to {d2[2]:+.3f}) -> **{K2}**",
          "", "Per unit (M / Mr / R2w / D2p): " + "; ".join(f"{u}: {v['M'][i]:.2f} / {v['Mr'][i]:.2f} / {v['R2w'][i]:.2f} / {v['D2p'][i]:.2f}" for i, u in enumerate(UNITS))]
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X66_mask_control.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
