"""SM1 smoke (SPEC/experiments.md SM1, go/no-go fixed before running): page-local first-block start F0-128 / F0-512
on the X55 exploration segments. D2, R2w, G1 and Sa come from the X60 curves (same segments and scoring).

    cd host && python exp2/sm1.py   # -> results/smoke/SM1_first_block.md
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
import x55  # noqa: E402
import x60  # noqa: E402
from x52 import P, UNITS, ROOT, golden, tint  # noqa: E402

A0 = x60.A0
N0 = {"F128": 128, "F512": 512}
OUT = ROOT / "results" / "smoke"
CURVES = OUT / "SM1_curves.csv.gz"


def run_trial(tr):
    y = golden.filter_y(tr["x"], tr["h"], 0, len(tr["x"]) // P).astype(float)
    n = len(y)
    truth = tr["truth"][tr["truth"] >= A0] - A0
    n_s = n - A0
    ideal = core.ideal_bytes(truth, n_s)
    rows = []
    for det, n0 in N0.items():
        st = []
        for k in range(n // P):
            q = y[k * P:k * P + n0]
            st.append((q.mean(), np.abs(q - q.mean()).mean()))
        for a, b in x60.S9:
            z, s, kind = x60.run_start(y, a, b, st)
            for kb in D.KGRID:
                pos = core.events_paged(z, s, kb, kb, 0, tr["dmerge"])
                pos = pos[pos >= A0] - A0
                rows.append([tr["sig"], tr["tid"], tr["group"], det, D.sname("R2w", dict(Tb=a, Ts=b)), float(kb),
                             len(truth), len(pos), core.match(pos, truth, tr["tol"]), core.match(pos, truth, 64),
                             core.nbytes(pos, n_s), ideal, n_s])
    return rows


def main():
    OUT.mkdir(exist_ok=True)
    trs = [t for u in UNITS for t in x55.unit_trials(u)]
    with Pool(JOBS) as pool:
        out = pool.map(run_trial, trs, chunksize=1)
    with gzip.open(CURVES, "wt", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(x60.COLS)
        for rows in out:
            w.writerows(rows)
    df = pd.concat([pd.read_csv(x60.CURVES, dtype={"group": str}), pd.read_csv(CURVES, dtype={"group": str})])
    G = x52.group_pooled(df)
    fams = ["D2", "R2w", "F128", "F512", "G1", "Sa"]
    rec = {d: np.array([np.nan if r is None else r.recall for r in x55.held_out(G, d, x55.budget).values()]) for d in fams}
    nm = {"R2w": "page-local, own-page start", "F128": "page-local, first-128-sample start",
          "F512": "page-local, first-512-sample start", "G1": "lookback L = 1", "Sa": "page-local, stored 17-value sketch"}
    L = ["# SM1 smoke: page-local first-block start (2026-11-30, exploratory)", "",
         f"X55 exploration segments, scored from page 16, budget-10x held-out recall; stateful {np.nanmean(rec['D2']):.3f}.", "",
         "| detector | recall | difference to stateful (95 % t) |", "|---|---|---|"]
    d = {}
    for f in fams[1:]:
        m, lo, hi, _ = tint(rec[f] - rec["D2"])
        d[f] = m
        L.append(f"| {nm[f]} | {np.nanmean(rec[f]):.3f} | {m:+.3f} ({lo:+.3f} to {hi:+.3f}) |")
    go = [f for f in ("F128", "F512") if d[f] >= -0.05 and d[f] - d["R2w"] >= 0.10]
    L += ["", f"**Go/no-go (fixed before running): {'GO (' + ', '.join(go) + ')' if go else 'NO-GO'}**"]
    txt = "\n".join(L) + "\n"
    (OUT / "SM1_first_block.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
