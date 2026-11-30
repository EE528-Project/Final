"""SM7 smoke (SPEC/experiments.md SM7, go/no-go fixed before running): the call-masked start (M) against a matched
control (Mr) that masks intervals of the same length in the same pages at random positions, on the X55 segments.

    cd host && python exp2/sm7.py   # -> results/smoke/SM7_random_mask.md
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
import r1  # noqa: E402
import r1b  # noqa: E402
import x52  # noqa: E402
import x55  # noqa: E402
import x60  # noqa: E402
from x52 import P, UNITS, ROOT, golden, tint  # noqa: E402

A0 = 16 * P
OUT = ROOT / "results" / "smoke"
CURVES = OUT / "SM7_curves.csv.gz"


def random_mask(n, ext, rng):
    """For each masked interval (call extent +- margin), an interval of the same length in the same page at a random
    position that does not overlap the original mask (least overlap if impossible)."""
    orig = np.zeros(n, bool)
    iv = []
    for a, b in ext:
        lo, hi = max(0, a - x60.MARGIN), min(n, b + x60.MARGIN)
        orig[lo:hi] = True
        iv.append((lo, hi))
    out = np.zeros(n, bool)
    for lo, hi in iv:
        pg = lo // P
        L = min(hi - lo, P)
        starts = np.arange(pg * P, pg * P + P - L + 1)
        cs = np.concatenate(([0], np.cumsum(orig[pg * P:pg * P + P])))
        ov = cs[starts - pg * P + L] - cs[starts - pg * P]
        cand = starts[ov == ov.min()]
        s = int(rng.choice(cand))
        out[s:s + L] = True
    return out


def run_trial(args):
    i, tr = args
    y = golden.filter_y(tr["x"], tr["h"], 0, len(tr["x"]) // P).astype(float)
    ext = x60.call_extents(y, tr["truth"])
    mr = random_mask(len(y), ext, np.random.default_rng(7000 + i))
    st, _ = x60.starts(y, tr["x"], tr["h"], mr)
    n = len(y)
    truth = tr["truth"][tr["truth"] >= A0] - A0
    n_s = n - A0
    ideal = core.ideal_bytes(truth, n_s)
    rows = []
    for a, b in x60.S9:
        z, s, _ = x60.run_start(y, a, b, st["M"])
        for kb in D.KGRID:
            pos = core.events_paged(z, s, kb, kb, 0, tr["dmerge"])
            pos = pos[pos >= A0] - A0
            rows.append([tr["sig"], tr["tid"], tr["group"], "Mr", D.sname("R2w", dict(Tb=a, Ts=b)), float(kb), len(truth),
                         len(pos), core.match(pos, truth, tr["tol"]), core.match(pos, truth, 64), core.nbytes(pos, n_s), ideal, n_s])
    return rows


def main():
    OUT.mkdir(exist_ok=True)
    trs = [t for u in UNITS for t in x55.unit_trials(u)]
    with Pool(JOBS) as pool:
        out = pool.map(run_trial, list(enumerate(trs)), chunksize=2)
    with gzip.open(CURVES, "wt", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(x60.COLS)
        for r in out:
            w.writerows(r)
    G = r1.load_x55()
    G = pd.concat([G, x52.group_pooled(r1._norm(pd.read_csv(CURVES, dtype={"group": str})))], ignore_index=True)
    dets = ["D2p", "R2w", "M", "Mr", "G1"]
    b = {d: r1b.held_out(G, d, 10.0)[0] for d in dets}
    reg = {d: np.array([np.nan if r is None else r.recall for r in x55.held_out(G, d, x55.budget).values()])
           for d in ["D2"] + dets}
    L = ["# SM7 smoke: matched random-position mask control (2026-12-01, exploratory)", "",
         "X55 segments, scored from page 16. R1b = held-out-knob interpolated recall at 10x (D2p reference); registered = "
         "budget-10x held-out recall (D2 reference).", "",
         "| start | R1b recall | minus D2p (95 % t) | registered recall | minus D2 (95 % t) |", "|---|---|---|---|---|"]
    for d in dets:
        m, lo, hi, _ = tint(b[d] - b["D2p"])
        m2, lo2, hi2, _ = tint(reg[d] - reg["D2"])
        L.append(f"| {d} | {np.nanmean(b[d]):.3f} | {m:+.3f} ({lo:+.3f} to {hi:+.3f}) | {np.nanmean(reg[d]):.3f} | {m2:+.3f} ({lo2:+.3f} to {hi2:+.3f}) |")
    mm = np.nanmean(b["M"] - b["Mr"])
    mr = np.nanmean(b["Mr"] - b["R2w"])
    m0 = np.nanmean(b["M"] - b["R2w"])
    md = tint(b["M"] - b["Mr"])
    go = mm >= 0.10 and mr <= 0.05
    half = mr >= m0 / 2
    L += ["", f"M - Mr {mm:+.3f} ({md[1]:+.3f} to {md[2]:+.3f}); Mr - R2w {mr:+.3f}; M - R2w {m0:+.3f}.", "",
          f"**Go/no-go (fixed before running): {'GO' if go else 'NO-GO'}**" +
          (" — the masked amount or the label produces the recovery (Mr - R2w >= half of M - R2w)" if half else "")]
    txt = "\n".join(L) + "\n"
    (OUT / "SM7_random_mask.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
