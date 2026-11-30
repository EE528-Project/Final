"""X43: lookback on natural seismic events (SPEC/experiments.md X43, rules fixed before results; exploratory).

Ridgecrest, 6 stations x 48 h, 1-9 Hz band-pass with the X29a gain (about 64 counts of page noise). STA/LTA: stateful
(D3), page-local (R3w), lookback L = 1, 2 (R3L1, R3L2); running mean: stateful (D2), page-local (R2w), lookback L = 2 (G2).
Scoring: the planned +-20 samples over all segments (X26) and the auxiliary +-64 samples without empty segments (X33).
Selection: leave one station out, byte budgets 2 and 3.

    cd host && python exp2/x43.py      # -> results/X43_seismic_lookback.md, X43_curves.csv.gz
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _jobs import JOBS  # noqa: E402

import gzip
import csv
from multiprocessing import Pool

import numpy as np
import pandas as pd
from scipy.signal import firwin

import core  # noqa: E402
import dets as D  # noqa: E402
import x13  # noqa: E402
import x26  # noqa: E402
from x6 import golden  # noqa: E402
from x13 import ROOT  # noqa: E402

PAGED = {"R3w", "R3L1", "R3L2", "R2w", "G2"}
NAMES = {"D3": "STA/LTA, stateful", "R3w": "STA/LTA, page-local (L = 0)", "R3L1": "STA/LTA, lookback L = 1",
         "R3L2": "STA/LTA, lookback L = 2", "D2": "running mean, stateful", "R2w": "running mean, page-local (L = 0)",
         "G2": "running mean, lookback L = 2"}
BUDGETS = [2.0, 3.0]
COLS = ["signal", "trial", "group", "curve_only", "det", "struct", "knob", "n_truth", "M", "tp", "tp64", "bytes", "ideal", "n"]


def run(sta):
    g, _ = x26.gain_for(sta)
    x, truth, _ = x13.load(sta, g)
    h = x26.q15(firwin(16, [1, 9], pass_zero=False, fs=x26.FS), safe=True)
    rows = []
    for si, a in enumerate(range(0, len(x) - x26.SEG + 1, x26.SEG)):
        xs = x[a:a + x26.SEG]
        tr = truth[(truth >= a) & (truth < a + x26.SEG)] - a
        y = golden.filter_y(xs, h, 0, x26.SEG // x26.P).astype(float)
        n = len(y)
        ideal = core.ideal_bytes(tr, n)
        for det, fn, kw in D.grid_x43():
            z, s, kind = fn(y, **kw)
            knobs = D.KGRID if kind == "k" else D.RGRID
            ext = kw.get("sta", 0)
            ev = core.events_paged if det in PAGED else core.events
            for kb in knobs:
                off = kb if kind == "k" else 1 + (kb - 1) / 2
                pos = ev(z, s, kb, off, ext, x26.MERGE)
                pos_c = np.clip(pos - x26.LAG, 0, n - 1)
                rows.append(["Ridgecrest 1-9 Hz", f"{sta}:{si}", sta, 0, det, D.sname(det, kw), float(kb), len(tr), len(pos),
                             core.match(pos_c, tr, x26.TOL), core.match(pos_c, tr, 64), core.nbytes(pos, n), ideal, n])
    return rows


def frame(df, tp):
    d = df.copy()
    d["recall"] = d[tp] / d.n_truth.clip(lower=1)
    d["prec"] = np.where(d.M > 0, d[tp] / d.M.clip(lower=1), 1.0)
    d["pct"] = 100 * d.bytes / (2 * d.n)
    d["rho"] = d.bytes / d.ideal
    d["recall64"] = d.recall
    return d


def main():
    with Pool(JOBS) as pool:
        out = pool.map(run, x26.STATIONS, chunksize=1)
    with gzip.open(ROOT / "results" / "X43_curves.csv.gz", "wt", newline="") as f:
        w = csv.writer(f)
        w.writerow(COLS)
        for r in out:
            w.writerows(r)
    df = pd.DataFrame([r for o in out for r in o], columns=COLS)
    L = ["# X43: lookback on natural seismic events (Ridgecrest 1-9 Hz, gain for ~64 counts; 2026-11-30)", "",
         f"Held-out recall (leave one station out, mean over {len(x26.STATIONS)} stations) at byte budgets 2 and 3; "
         "differences are paired per station (mean, min to max).", ""]
    for lab, d in (("planned +-20 samples, all segments", frame(df, "tp")),
                   ("auxiliary +-64 samples, segments with picks", frame(df[df.n_truth > 0], "tp64"))):
        ho = x26.held_out(d, BUDGETS)
        L += [f"## {lab}", "", "| detector | recall, bytes <= 2x | recall, bytes <= 3x |", "|---|---|---|"]
        for det, name in NAMES.items():
            cells = []
            for B in BUDGETS:
                q = ho[(ho.det == det) & (ho.budget == B)]
                cells.append(f"{q.recall.mean():.3f} ({q.pct.mean():.1f} % of raw)" if len(q) == len(x26.STATIONS) else "-")
            L.append(f"| {name} | " + " | ".join(cells) + " |")
        L += ["", "| difference | bytes <= 2x | bytes <= 3x |", "|---|---|---|"]
        for a, b in (("R3w", "D3"), ("R3L1", "D3"), ("R3L2", "D3"), ("R2w", "D2"), ("G2", "D2")):
            cells = []
            for B in BUDGETS:
                qa = ho[(ho.det == a) & (ho.budget == B)].set_index("group").recall
                qb = ho[(ho.det == b) & (ho.budget == B)].set_index("group").recall
                dd = (qa - qb).dropna()
                cells.append(f"{dd.mean():+.3f} ({dd.min():+.3f} to {dd.max():+.3f})" if len(dd) else "-")
            L.append(f"| {NAMES[a]} - {NAMES[b]} | " + " | ".join(cells) + " |")
        L.append("")
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X43_seismic_lookback.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
