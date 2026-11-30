"""X67b (SPEC/experiments.md X67b, post hoc deviation fixed before computing): bytes at held-out recall 0.5 (the
registered secondary metric of X55) on the X67 right whale units.

    cd host && python3 -P exp2/x67b.py   # -> results/X67b_narw_matched.md
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))

import numpy as np
import pandas as pd

import r1b  # noqa: E402
import x52  # noqa: E402
import x55  # noqa: E402
import x67  # noqa: E402
from x52 import ROOT, tint  # noqa: E402

UNITS = x67.UNITS
x55.UNITS = UNITS
DETS = ["D2p", "D2", "R2w", "G1", "G2", "RB", "Sp"]


def bytes_at_half(G, det):
    pts = {u: ([], []) for u in UNITS}
    for R in x55.RT:
        for u, r in x55.held_out(G, det, x55.target(R)).items():
            if r is not None:
                pts[u][0].append(r.recall)
                pts[u][1].append(r.pct)
    return {u: x55.at_r(*pts[u]) for u in UNITS}


def main():
    G = x52.group_pooled(pd.read_csv(x67.CURVES, dtype={"group": str}))
    b = {d: bytes_at_half(G, d) for d in DETS}
    L = ["# X67b: right whale upcalls, bytes at held-out recall 0.5 (2026-12-01, post hoc deviation of X67)", "",
         "Bytes (% of raw) at held-out recall 0.5, log-interpolated over selections at recall targets 0.40-0.60 chosen on "
         "the other units; ratio to the page-scoped stateful detector per unit, geometric mean with 95 % t and the exact "
         "sign-flip test. nan = held-out recalls do not bracket 0.5.", "",
         "| detector | units | / D2p, all (95 % t; p) | units (NEFSC) | / D2p, NEFSC (95 % t; p) |", "|---|---|---|---|---|"]
    res = {}
    for d in DETS:
        out = []
        for sel in (UNITS, x67.NEFSC):
            lr = np.array([np.log(b[d][u] / b["D2p"][u]) for u in sel])
            ok = ~np.isnan(lr)
            m, lo, hi, _ = tint(lr[ok]) if ok.sum() > 1 else (np.nan,) * 4
            p = r1b.signflip(lr[ok]) if d != "D2p" and ok.sum() else 1.0
            out.append((int(ok.sum()), np.exp(m), np.exp(lo), np.exp(hi), p))
        res[d] = out
        (na, ma, la, ha, pa), (nb, mb, lb, hb, pb) = out
        L.append(f"| {d} | {na} | {ma:.3f} ({la:.2f}-{ha:.2f}; p = {pa:.3f}) | {nb} | {mb:.3f} ({lb:.2f}-{hb:.2f}; p = {pb:.3f}) |")
    L += ["", "Per unit bytes at recall 0.5 (D2p / R2w / G1 / G2 / Sp): " + "; ".join(
        f"{u}: " + " / ".join(f"{b[d][u]:.2f}" for d in ("D2p", "R2w", "G1", "G2", "Sp")) for u in UNITS)]

    def v1(o):
        n, m, lo, hi, p = o
        return ("page-local needs more bytes at the same recall (loss replicated)" if (lo > 1 and p <= 0.05)
                else "opposite" if hi < 1 else "inconclusive")
    eq = lambda o: 0.95 <= o[2] and o[3] <= 1.05
    L += ["", "## Decisions (fixed before computing)", "",
          f"- N1': {v1(res['R2w'][0])} ({res['R2w'][0][1]:.3f}, {res['R2w'][0][2]:.2f}-{res['R2w'][0][3]:.2f}, p = {res['R2w'][0][4]:.3f}, {res['R2w'][0][0]} units)",
          f"- N1' NEFSC only: {v1(res['R2w'][1])} ({res['R2w'][1][1]:.3f}, {res['R2w'][1][2]:.2f}-{res['R2w'][1][3]:.2f}, p = {res['R2w'][1][4]:.3f}, {res['R2w'][1][0]} units)",
          f"- N2': L = 1 {'equivalent' if eq(res['G1'][0]) else 'not shown'}; L = 2 {'equivalent' if eq(res['G2'][0]) else 'not shown'}",
          f"- N3': backward start {'does not remove the cost' if res['RB'][0][2] > 1 else 'not shown'}",
          f"- N4': recency sketch {'equivalent' if eq(res['Sp'][0]) else 'not shown'}"]
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X67b_narw_matched.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
