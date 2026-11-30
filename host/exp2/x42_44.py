"""X42 (stateful reference with a page-statistics start) and X44 (write-time sketch start): bytes at the knob selected for
recall 0.95 and at matched held-out recall 0.95 (X41 method), ratios to the fair stateful reference (SPEC X42, X44).

    cd host && python exp2/x42_44.py      # -> results/X42_X44.md
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))

import numpy as np
import pandas as pd

import x41  # noqa: E402
from x13 import ROOT  # noqa: E402
from x37 import SIGS, per_signal, tint, gm  # noqa: E402

NAMES = {"D2": "stateful, first-block start", "D2s": "stateful, page-statistics start", "R2w": "page-local (L = 0)",
         "G1": "lookback L = 1", "G2": "lookback L = 2", "S0": "page-local, own write-time sketch",
         "S1": "page-local, previous page's write-time sketch"}


def table(variant, dets, ref, title):
    lg = pd.read_csv(ROOT / "results" / f"X2_logo_{variant}_R95.csv", dtype={"group": str})
    sel = {d: per_signal(lg, d) for d in dets}
    rec = {d: per_signal(lg, d, "R", "recall") for d in dets}
    pts = x41.curves(variant, dets)
    mat = {d: pd.Series([x41.at95(pts[(pts.det == d) & (pts.signal == s)])[0] for s in SIGS], index=SIGS) for d in dets}
    L = [f"## {title}", "", "| detector | bytes at the knob selected for recall 0.95 | realized held-out recall | ratio to reference "
         "| bytes at matched held-out recall 0.95 | ratio to reference |", "|---|---|---|---|---|---|"]
    for d in dets:
        r1 = tint(np.log(sel[d] / sel[ref]))
        ok = mat[d].notna() & mat[ref].notna()
        r2 = tint(np.log(mat[d][ok] / mat[ref][ok]))
        f = lambda r: f"{np.exp(r[0]):.3f} ({np.exp(r[1]):.2f}-{np.exp(r[2]):.2f})"
        L.append(f"| {NAMES[d]} | {gm(sel[d]):.2f} | {rec[d].mean():.3f} | {f(r1)} | {gm(mat[d][ok]):.2f} | {f(r2)} |")
    return L + [""]


def main():
    L = ["# X42 / X44: fair stateful reference and write-time sketch starts (2026-11-30)", "",
         "Bytes = % of raw, geometric mean over the seven signals; ratios to the reference with 95 % t intervals over signals.", ""]
    L += table("x42", ["D2s", "D2", "R2w", "G2"], "D2s", "X42: reference = stateful running mean started from page statistics")
    L += table("x44", ["D2", "R2w", "G1", "G2", "S0", "S1"], "D2",
               "X44: write-time sketch starts (reference = stateful, first-block start, as in the earlier tables)")
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X42_X44.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
