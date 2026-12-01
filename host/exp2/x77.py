"""X77 (SPEC/experiments.md X77, exploratory, fixed before computing): pooled description of independent units measured
with within-unit time-split selection (X67c, X72, X75).

    cd host && python3 -P exp2/x77.py   # -> results/X77_pooled_independent.md
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))

import numpy as np
import pandas as pd

import r1b  # noqa: E402
import x67  # noqa: E402
import x67c  # noqa: E402
import x72  # noqa: E402
from x52 import ROOT, tint  # noqa: E402


def split_units(df, units, by_file=True):
    out = {}
    for u in units:
        du = df[df.group == u]
        files = sorted(du.file.unique())
        A, B = files[:len(files) // 2], files[len(files) // 2:]
        pa, pb = x67c.pooled(du[du.file.isin(A)]), x67c.pooled(du[du.file.isin(B)])
        na = int(pa[pa.det == "D2p"].n_truth.max()) if len(pa) else 0
        nb = int(pb[pb.det == "D2p"].n_truth.max()) if len(pb) else 0
        if min(na, nb) < 10:
            continue
        v = {}
        for d in ("D2p", "R2w"):
            f = [x67c.fold(pa, pb, d), x67c.fold(pb, pa, d)]
            v[d] = np.nan if all(np.isnan(f)) else np.nanmean(f)
        if not np.isnan(v["D2p"]) and not np.isnan(v["R2w"]):
            out[u] = v["R2w"] - v["D2p"]
    return out


def line(name, dd):
    dd = np.asarray(dd, float)
    m, lo, hi, n = tint(dd)
    return f"| {name} | {n} | {m:+.3f} ({lo:+.3f} to {hi:+.3f}) | {r1b.signflip(dd):.4f} | {int((dd < 0).sum())} of {n} |"


def main():
    rw = split_units(pd.read_csv(x67.FILE_CURVES), x67.UNITS)
    abz = split_units(pd.read_csv(x72.CURVES), x72.SITES)
    u75 = pd.read_csv(ROOT / "results" / "X75_units.csv")
    u75 = u75[u75.excluded.isna() | (u75.excluded == "")]
    x75d = dict(zip(u75.unit, u75.rec_R2w - u75.rec_D2p))
    allv = {**{f"rw:{k}": v for k, v in rw.items()}, **{f"abz:{k}": v for k, v in abz.items()}, **{f"x75:{k}": v for k, v in x75d.items()}}
    days = [k for k in allv if k.startswith("rw:d")]
    merged = {k: v for k, v in allv.items() if k not in days}
    if days:
        merged["rw:DCLDE2013"] = float(np.mean([allv[k] for k in days]))
    L = ["# X77: independent units with within-unit time-split selection, pooled (2026-12-01, exploratory, no verdict)", "",
         "Page-local minus page-scoped stateful recall at ten times the true-event bytes, configuration chosen on one time half "
         "and scored on the other. All three tests were already seen; this is a description.", "",
         "| set | units | mean (95 % t) | exact sign-flip p | negative |", "|---|---|---|---|---|",
         line("all (X67c + X72 + X75)", list(allv.values())),
         line("DCLDE 2013 days as one unit", list(merged.values())),
         line("right whale (X67c)", list(rw.values())),
         line("Antarctic blue whale (X72)", list(abz.values())),
         line("X75 feasible units", list(x75d.values())), "",
         "Per unit: " + "; ".join(f"{k} {v:+.3f}" for k, v in allv.items())]
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X77_pooled_independent.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
