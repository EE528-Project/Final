"""X67c (SPEC/experiments.md X67c, exploratory re-analysis fixed before computing): right whale units, configuration
chosen within each unit on one time half at a budget of 10x and scored on the other half (2-fold).

    cd host && python3 -P exp2/x67.py files && python3 -P exp2/x67c.py   # -> results/X67c_within_unit.md
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))

import numpy as np
import pandas as pd

import r1b  # noqa: E402
import x67  # noqa: E402
from x52 import ROOT, tint  # noqa: E402

DETS = ["D2p", "D2", "R2w", "G1", "G2", "RB", "Sp"]


def pooled(df):
    g = df.groupby(["det", "struct", "knob"])[["n_truth", "tp", "M", "bytes", "ideal"]].sum().reset_index()
    g["recall"] = g.tp / g.n_truth.clip(lower=1)
    g["rho"] = g.bytes / g.ideal.clip(lower=1)
    return g


def fold(sel, ev, det):
    s = sel[(sel.det == det) & (sel.rho <= 10)]
    if s.empty:
        return np.nan
    c = s.sort_values(["recall", "bytes"], ascending=[False, True]).iloc[0]
    e = ev[(ev.det == det) & (ev.struct == c.struct) & (ev.knob == c.knob)]
    return float(e.recall.iloc[0]) if len(e) else np.nan


def main():
    df = pd.read_csv(x67.FILE_CURVES)
    val = {d: {} for d in DETS}
    notes = []
    for u in x67.UNITS:
        du = df[df.group == u]
        files = sorted(du.file.unique())
        A, B = files[:len(files) // 2], files[len(files) // 2:]
        pa, pb = pooled(du[du.file.isin(A)]), pooled(du[du.file.isin(B)])
        na = int(pa[(pa.det == "D2p")].n_truth.max()) if len(pa) else 0
        nb = int(pb[(pb.det == "D2p")].n_truth.max()) if len(pb) else 0
        if min(na, nb) < 10:
            notes.append(f"{u}: excluded ({na} / {nb} calls in the halves)")
            continue
        for d in DETS:
            v = [fold(pa, pb, d), fold(pb, pa, d)]
            val[d][u] = np.nanmean(v) if not all(np.isnan(v)) else np.nan
    units = [u for u in x67.UNITS if u in val["D2p"] and not np.isnan(val["D2p"][u]) and not np.isnan(val["R2w"].get(u, np.nan))]
    L = ["# X67c: right whale units, within-unit time-split selection (2026-12-01, exploratory)", "",
         f"Units used: {', '.join(units)}. " + ("; ".join(notes) if notes else "") , "",
         "| detector | recall (mean) | minus D2p, all (95 % t; p) | minus D2p, NEFSC (95 % t; p) |", "|---|---|---|---|"]
    for d in DETS:
        out = []
        for sel in (units, [u for u in units if u in x67.NEFSC]):
            dd = np.array([val[d].get(u, np.nan) - val["D2p"][u] for u in sel])
            dd = dd[~np.isnan(dd)]
            m, lo, hi, _ = tint(dd) if len(dd) > 1 else (np.nan,) * 4
            out.append(f"{m:+.3f} ({lo:+.3f} to {hi:+.3f}; p = {r1b.signflip(dd) if d != 'D2p' and len(dd) else 1:.3f}, n = {len(dd)})")
        L.append(f"| {d} | {np.nanmean([val[d].get(u, np.nan) for u in units]):.3f} | {out[0]} | {out[1]} |")
    L += ["", "Per unit (D2p / R2w / G2 / Sp): " + "; ".join(f"{u}: {val['D2p'][u]:.2f} / {val['R2w'][u]:.2f} / {val['G2'].get(u, np.nan):.2f} / {val['Sp'].get(u, np.nan):.2f}" for u in units)]
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X67c_within_unit.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
