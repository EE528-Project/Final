"""X23 (unseen part): page-local detectors on the X1b data sets (SPEC/experiments.md X23, rules fixed before results).

Detectors: PACT, PACT with one candidate (C1), page-reset R2-R6 (X18), page-reset running mean with page-statistics
initialisation (R2w). Page-scoped events. Operating points come from the design signals only: (i) recall >= 0.95 on
all seven signals with the fewest bytes, (ii) rho <= 2 on all seven with the highest mean recall; R2-R6 from
X2_curves_pagereset, P / C1 / R2w from X2_curves_x23. Nothing is chosen on the unseen data.

    cd host && python exp2/x23_unseen.py      # -> results/X23_unseen.md, X23_unseen_curves.csv.gz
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
import x1b  # noqa: E402
import x2_report as XR  # noqa: E402
from x1b import P, ROOT, golden  # noqa: E402

DETS = ["P", "C1", "R2", "R3", "R4", "R5", "R6", "R2w"]


def grid():
    g = [x for x in D.grid_x23()] + [x for x in D.grid_pagereset() if x[0].startswith("R")]
    return [x for x in g if x[0] in DETS]


def run_trial(tr):
    y = golden.filter_y(tr["x"], tr["h"], 0, len(tr["x"]) // P).astype(float)
    n = len(y)
    ideal = core.ideal_bytes(tr["truth"], n)
    rows = []
    for det, fn, kw in grid():
        z, s, kind = fn(y, **kw)
        knobs = D.KGRID if kind == "k" else D.RGRID
        ext = kw.get("sta", 0)
        for kb in knobs:
            off = kb if kind == "k" else 1 + (kb - 1) / 2
            pos = core.events_paged(z, s, kb, off, ext, tr["dmerge"])
            rows.append([tr["sig"], tr["tid"], tr["group"], det, D.sname(det, kw), float(kb), len(tr["truth"]), len(pos),
                         core.match(pos, tr["truth"], tr["tol"]), core.nbytes(pos, n), ideal, n])
    return rows


def design_ops():
    parts = []
    for v, keep in (("pagereset", ("R2", "R3", "R4", "R5", "R6")), ("x23", ("P", "C1", "R2w"))):
        df, _ = XR.load(v)
        parts.append(df[df.det.isin(keep) & (df.curve_only == 0)])
    S = XR.sig_level(XR.group_level(pd.concat(parts)))
    ops = {}
    for det, d in S.groupby("det"):
        agg = d.groupby(["struct", "knob"]).agg(minrec=("recall", "min"), maxrho=("rho", "max"), mrec=("recall", "mean"),
                                                 gpct=("pct", lambda v: np.exp(np.log(v.clip(lower=1e-6)).mean()))).reset_index()
        ok = agg[agg.minrec >= 0.95]
        ops[(det, "i")] = tuple(ok.sort_values("gpct").iloc[0][["struct", "knob"]]) if len(ok) else None
        ok = agg[agg.maxrho <= 2.0]
        ops[(det, "ii")] = tuple(ok.sort_values(["mrec", "gpct"], ascending=[False, True]).iloc[0][["struct", "knob"]]) if len(ok) else None
    return ops


def main():
    trs = x1b.svdb_trials() + x1b.spike_trials()
    with Pool(JOBS) as pool:
        out = pool.map(run_trial, trs, chunksize=1)
    cols = ["signal", "trial", "group", "det", "struct", "knob", "n_truth", "M", "tp", "bytes", "ideal", "n"]
    with gzip.open(ROOT / "results" / "X23_unseen_curves.csv.gz", "wt", newline="") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for r in out:
            w.writerows(r)
    df = pd.DataFrame([r for o in out for r in o], columns=cols)
    df["recall"] = df.tp / df.n_truth.clip(lower=1)
    df["prec"] = np.where(df.M > 0, df.tp / df.M.clip(lower=1), 1.0)
    df["pct"] = 100 * df.bytes / (2 * df.n)
    df["rho"] = df.bytes / df.ideal
    G = df.groupby(["signal", "group", "det", "struct", "knob"])[["recall", "prec", "pct", "rho"]].mean().reset_index()
    ops = design_ops()
    sigs = ["SVDB-ECG", "Spike-pos", "Spike-neg"]
    L = ["# X23 unseen data: page-local detectors at operating points chosen on the design signals (page-scoped events)", "",
         "Group mean recall (group bootstrap 95 % CI) / bytes % of raw. SVDB: 78 records; spikes: 4 difficulty families.", ""]
    for mode, title in (("ii", "operating point (ii): design rho <= 2, max mean recall"),
                        ("i", "operating point (i): design recall >= 0.95 on every signal, min bytes")):
        L += [f"## {title}", "", "| detector | structure, knob | " + " | ".join(sigs) + " |", "|---|---|" + "---|" * len(sigs)]
        for det in DETS:
            op = ops.get((det, mode))
            if op is None:
                L.append(f"| {XR.NAMES[det]} | infeasible on design | " + " | ".join("-" for _ in sigs) + " |")
                continue
            cells = []
            for s in sigs:
                g = G[(G.signal == s) & (G.det == det) & (G.struct == op[0]) & (G.knob == op[1])]
                lo, hi = XR.boot_ci(g.recall)
                cells.append(f"{g.recall.mean():.3f} ({lo:.3f}-{hi:.3f}) / {g.pct.mean():.1f}")
            L.append(f"| {XR.NAMES[det]} | {op[0]}, {op[1]} | " + " | ".join(cells) + " |")
        L.append("")
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X23_unseen.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
