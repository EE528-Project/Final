"""SM5 smoke (SPEC/experiments.md SM5, go/no-go fixed before running): recency-weighted write-time sketches Sr (54
values per page, J3-meth M6) and Sp (147 values, scale centred on the detector baseline) on the X55 exploration
segments and the seven design signals (run_x2 variant sm5).

    cd host && python exp2/run_x2.py --variant sm5 && python exp2/sm5.py   # -> results/smoke/SM5_recency_sketch.md
    cd host && python exp2/sm5.py --analyse                                # report from the saved curves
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

A0 = 16 * P
NEW = {"D2p": D.d2_running, "Sr": D.d2_running_recency, "Sp": D.d2_running_recency_pair}
NAMES = {"D2p": "stateful, page-scoped events (exact-state ceiling)", "R2w": "page-local, own-page start",
         "G1": "lookback L = 1", "G2": "lookback L = 2", "Sa": "stored 17-value page sketch (X62)",
         "Sr": "recency-weighted sketch, 54 values", "Sp": "recency-weighted sketch, 147 values (pair-exact)"}
STORE = {"Sa": 17, "Sr": 54, "Sp": 147}
MULS = {"Sa": "16 (at page end: 16 lags x 2,048)", "Sr": "48", "Sp": "144"}
OUT = ROOT / "results" / "smoke"
CURVES = OUT / "SM5_birdvox_curves.csv.gz"


def run_trial(tr):
    y = golden.filter_y(tr["x"], tr["h"], 0, len(tr["x"]) // P).astype(float)
    n = len(y)
    truth = tr["truth"][tr["truth"] >= A0] - A0
    n_s = n - A0
    ideal = core.ideal_bytes(truth, n_s)
    rows = []
    for det, fn in NEW.items():
        for a, b in x60.S9:
            z, s, _ = fn(y, a, b) if det == "D2p" else fn(y, a, b, x=tr["x"], h=tr["h"])
            for kb in D.KGRID:
                pos = core.events_paged(z, s, kb, kb, 0, tr["dmerge"])
                pos = pos[pos >= A0] - A0
                rows.append([tr["sig"], tr["tid"], tr["group"], det, D.sname("R2w", dict(Tb=a, Ts=b)), float(kb),
                             len(truth), len(pos), core.match(pos, truth, tr["tol"]), core.match(pos, truth, 64),
                             core.nbytes(pos, n_s), ideal, n_s])
    return rows


def run():
    OUT.mkdir(exist_ok=True)
    trs = [t for u in UNITS for t in x55.unit_trials(u)]
    with Pool(JOBS) as pool:
        out = pool.map(run_trial, trs, chunksize=1)
    with gzip.open(CURVES, "wt", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(x60.COLS)
        for rows in out:
            w.writerows(rows)


def birdvox():
    old = pd.read_csv(x60.CURVES, dtype={"group": str})
    old = old[old.det.isin(["D2", "R2w", "G1", "G2", "Sa"])]
    df = pd.concat([old, pd.read_csv(CURVES, dtype={"group": str})], ignore_index=True)
    G = x52.group_pooled(df)
    fams = ["D2", "D2p", "R2w", "G1", "G2", "Sa", "Sr", "Sp"]
    rec = {d: np.array([np.nan if r is None else r.recall for r in x55.held_out(G, d, x55.budget).values()])
           for d in fams}
    L = [f"## BirdVox (X55 exploration segments, 360), budget-10x held-out recall, stateful {np.nanmean(rec['D2']):.3f}",
         "", "| detector | recall | difference to stateful (95 % t) | minus L = 1 | minus exact-state ceiling (D2p) |",
         "|---|---|---|---|---|"]
    dg = {}
    for f in fams[1:]:
        m, lo, hi, _ = tint(rec[f] - rec["D2"])
        mg = np.nanmean(rec[f] - rec["G1"])
        mp = np.nanmean(rec[f] - rec["D2p"])
        dg[f] = mg
        L.append(f"| {NAMES[f]} | {np.nanmean(rec[f]):.3f} | {m:+.3f} ({lo:+.3f} to {hi:+.3f}) | {mg:+.3f} | {mp:+.3f} |")
    L += ["", "Per unit (held-out recall): " + "; ".join(
        f"{u}: " + ", ".join(f"{d} {rec[d][i]:.2f}" for d in ("D2", "G1", "Sr", "Sp")) for i, u in enumerate(UNITS))]
    return L + [""], dg, np.nanmean(rec["D2"])


def design():
    if not (ROOT / "results" / "X2_curves_sm5.csv.gz").exists():
        return ["## Seven design signals", "", "Not run.", ""], None
    import x2_report as XR
    import x41
    import x48
    from x36 import LIMITS
    from x37 import SIGS
    d7, _ = XR.load("sm5")
    d7 = d7[d7.curve_only == 0]
    _, ts, _ = [lim for lim in LIMITS if lim[0] == "SE33"][0]
    d = d7[(d7.det == "D2") & d7.struct.str.contains("|".join(f"Ts={t}\\)" for t in ts), regex=True)].copy()
    d["det"] = "SE"
    d7 = pd.concat([d7[d7.det != "D2"], d], ignore_index=True)
    dets = ["SE", "D2p", "G1", "Sa", "Sr", "Sp"]
    pts = x48.curves(d7, dets)
    B = {dd: pd.Series([x41.at95(pts[(pts.det == dd) & (pts.signal == s)])[0] for s in SIGS], index=SIGS) for dd in dets}
    L = ["## Seven design signals (bytes in % of raw at matched held-out recall 0.95, scored from page 16)", "",
         "| detector | " + " | ".join(SIGS) + " | / stateful (95 % t) | / L = 1 (95 % t) |",
         "|---|" + "---|" * (len(SIGS) + 2)]
    rb = {}
    for dd in dets:
        a = B[dd]
        ok = a.notna() & B["SE"].notna()
        m, lo, hi, _ = tint(np.log(a[ok] / B["SE"][ok]))
        ok2 = a.notna() & B["G1"].notna()
        m2, lo2, hi2, _ = tint(np.log(a[ok2] / B["G1"][ok2]))
        rb[dd] = np.exp(m2)
        L.append(f"| {NAMES.get(dd, 'stateful (reference)')} | " + " | ".join("-" if np.isnan(v) else f"{v:.2f}" for v in a)
                 + f" | {np.exp(m):.3f} ({np.exp(lo):.2f}-{np.exp(hi):.2f}) | {np.exp(m2):.3f} ({np.exp(lo2):.2f}-{np.exp(hi2):.2f}) |")
    return L + [""], rb


def main():
    if "--analyse" not in _s.argv:
        run()
    La, dg, r0 = birdvox()
    Lb, rb = design()
    go = [d for d in ("Sr", "Sp") if dg[d] >= -0.03 and rb is not None and rb[d] <= 1.03]
    L = ["# SM5 smoke: recency-weighted write-time sketch (2026-12-01, exploratory)", ""] + La + Lb + [
        "## Cost (report only)", "", "| start | values stored per page | multiplies per written sample |", "|---|---|---|"]
    L += [f"| {NAMES[d]} | {STORE[d]} | {MULS[d]} |" for d in ("Sa", "Sr", "Sp")]
    crit = "; ".join(f"{d}: BirdVox minus L = 1 {dg[d]:+.3f} (>= -0.03), design / L = 1 "
                     + ("not run" if rb is None else f"{rb[d]:.3f}") + " (<= 1.03)" for d in ("Sr", "Sp"))
    L += ["", f"Feasibility (BirdVox stateful recall >= 0.3): {'met' if r0 >= 0.3 else 'not met'} ({r0:.3f}).", "",
          f"Criteria: {crit}.", "",
          f"**Go/no-go (fixed before running): {'GO (' + ', '.join(go) + ')' if go else 'NO-GO'}**"]
    txt = "\n".join(L) + "\n"
    (OUT / "SM5_recency_sketch.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
