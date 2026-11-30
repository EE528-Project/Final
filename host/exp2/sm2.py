"""SM2 smoke (SPEC/experiments.md SM2, go/no-go fixed before running): adaptive lookback A(tau) on the X55
exploration segments and the seven design signals (run_x2 variant sm2).

    cd host && python exp2/run_x2.py --variant sm2 && python exp2/sm2.py   # -> results/smoke/SM2_adaptive.md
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
import x62  # noqa: E402
from x52 import P, UNITS, ROOT, golden, tint  # noqa: E402

A0 = 16 * P
TAUS = {"A12": 1.2, "A15": 1.5, "A20": 2.0}
OUT = ROOT / "results" / "smoke"
CURVES = OUT / "SM2_birdvox_curves.csv.gz"


def run_trial(tr):
    y = golden.filter_y(tr["x"], tr["h"], 0, len(tr["x"]) // P).astype(float)
    n = len(y)
    truth = tr["truth"][tr["truth"] >= A0] - A0
    n_s = n - A0
    ideal = core.ideal_bytes(truth, n_s)
    rows = []
    for det, tau in TAUS.items():
        for a, b in x60.S9:
            z, s, _ = D.d2_running_adaptive(y, a, b, x=tr["x"], h=tr["h"], tau=tau)
            for kb in D.KGRID:
                pos = core.events_paged(z, s, kb, kb, 0, tr["dmerge"])
                pos = pos[pos >= A0] - A0
                rows.append([tr["sig"], tr["tid"], tr["group"], det, D.sname("R2w", dict(Tb=a, Ts=b)), float(kb),
                             len(truth), len(pos), core.match(pos, truth, tr["tol"]), core.match(pos, truth, 64),
                             core.nbytes(pos, n_s), ideal, n_s])
    r = D.half_sketch_ratio(tr["x"], tr["h"])[16:]
    return rows, {det: (int((r > tau).sum()), len(r)) for det, tau in TAUS.items()}


def main():
    OUT.mkdir(exist_ok=True)
    trs = [t for u in UNITS for t in x55.unit_trials(u)]
    with Pool(JOBS) as pool:
        out = pool.map(run_trial, trs, chunksize=1)
    with gzip.open(CURVES, "wt", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(x60.COLS)
        for rows, _ in out:
            w.writerows(rows)
    frac = {d: sum(o[1][d][0] for o in out) / sum(o[1][d][1] for o in out) for d in TAUS}
    df = pd.concat([pd.read_csv(x60.CURVES, dtype={"group": str}), pd.read_csv(CURVES, dtype={"group": str})])
    G = x52.group_pooled(df)
    fams = ["D2", "G1", "Sa"] + list(TAUS)
    rec = {d: np.array([np.nan if r is None else r.recall for r in x55.held_out(G, d, x55.budget).values()]) for d in fams}
    L = ["# SM2 smoke: adaptive lookback (2026-11-30, exploratory)", "",
         f"## BirdVox (X55 exploration segments), stateful recall {np.nanmean(rec['D2']):.3f}", "",
         "| detector | recall | difference to stateful (95 % t) | minus L = 1 | pages read |", "|---|---|---|---|---|"]
    dg = {}
    for f in fams[1:]:
        m, lo, hi, _ = tint(rec[f] - rec["D2"])
        mg = np.nanmean(rec[f] - rec["G1"])
        dg[f] = mg
        rd = {"G1": "1.00", "Sa": "0.00"}.get(f, f"{frac.get(f, np.nan):.2f}")
        L.append(f"| {f} | {np.nanmean(rec[f]):.3f} | {m:+.3f} ({lo:+.3f} to {hi:+.3f}) | {mg:+.3f} | {rd} |")
    rb = None
    if (ROOT / "results" / "X2_curves_sm2.csv.gz").exists():
        import x2_report as XR
        import x41
        import x48
        from x36 import LIMITS
        from x37 import SIGS
        d7, _ = XR.load("sm2")
        d7 = d7[d7.curve_only == 0]
        _, ts, _ = [lim for lim in LIMITS if lim[0] == "SE33"][0]
        d = d7[(d7.det == "D2") & d7.struct.str.contains("|".join(f"Ts={t}\\)" for t in ts), regex=True)].copy()
        d["det"] = "SE"
        d7 = pd.concat([d7[d7.det != "D2"], d], ignore_index=True)
        dets = ["SE", "G1", "Sa"] + list(TAUS)
        pts = x48.curves(d7, dets)
        B = {dd: pd.Series([x41.at95(pts[(pts.det == dd) & (pts.signal == s)])[0] for s in SIGS], index=SIGS) for dd in dets}
        L += ["", "## Seven design signals (bytes at matched held-out recall 0.95)", "",
              "| detector | " + " | ".join(SIGS) + " | / stateful (95 % t) |", "|---|" + "---|" * (len(SIGS) + 1)]
        rb = {}
        for dd in dets[1:]:
            a = B[dd]
            ok = a.notna() & B["SE"].notna()
            m, lo, hi, _ = tint(np.log(a[ok] / B["SE"][ok]))
            rb[dd] = np.exp(m)
            L.append(f"| {dd} | " + " | ".join("-" if np.isnan(v) else f"{v:.2f}" for v in a)
                     + f" | {np.exp(m):.3f} ({np.exp(lo):.2f}-{np.exp(hi):.2f}) |")
    go = [d for d in TAUS if dg[d] >= -0.03 and frac[d] <= 0.5 and rb is not None and rb[d] <= 1.05]
    L += ["", f"**Go/no-go (fixed before running): {'GO (' + ', '.join(go) + ')' if go else 'NO-GO'}**"]
    txt = "\n".join(L) + "\n"
    (OUT / "SM2_adaptive.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
