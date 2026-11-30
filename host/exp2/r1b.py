"""R1b (SPEC/experiments.md R1b, re-analysis fixed before computing; exploratory): budget recall with the knob held out
too - on the other units' mean curve the knob kappa where mean rho = budget is interpolated between grid knobs, the
structure with the best other-unit mean recall at kappa is chosen, and the held-out unit's recall and rho are
interpolated on its own curve at kappa.

    cd host && python exp2/r1b.py   # -> results/R1b_heldout_interp.md
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))

import itertools

import numpy as np
import pandas as pd

import r1  # noqa: E402
import x52  # noqa: E402
import x62  # noqa: E402
import x65  # noqa: E402
from x52 import UNITS, ROOT, tint  # noqa: E402


def kappa(k, rho, B):
    """Knob where the mean rho crosses B (rho falls with k): between the smallest grid knob with rho <= B and the one
    below it; None if no grid knob meets the budget."""
    o = np.argsort(k)
    k, rho = k[o], rho[o]
    ok = np.nonzero(rho <= B)[0]
    if not len(ok):
        return None
    i = ok[0]
    if i == 0 or rho[i - 1] <= rho[i]:
        return float(k[i])
    return float(k[i - 1] + (k[i] - k[i - 1]) * (rho[i - 1] - B) / (rho[i - 1] - rho[i]))


def at(k, v, kap):
    o = np.argsort(k)
    return float(np.interp(kap, k[o], v[o]))


def held_out(G, det, B):
    gd = G[G.det == det]
    rec, rh = [], []
    for u in UNITS:
        oth = gd[gd.group != u].groupby(["struct", "knob"])[["recall", "rho"]].mean().reset_index()
        best = None
        for s, g in oth.groupby("struct"):
            kap = kappa(g.knob.to_numpy(), g.rho.to_numpy(), B)
            if kap is None:
                continue
            r = at(g.knob.to_numpy(), g.recall.to_numpy(), kap)
            if best is None or (r, s) > (best[0], best[1]):
                best = (r, s, kap)
        h = gd[(gd.group == u) & (gd.struct == best[1])] if best else None
        if best is None or h is None or not len(h):
            rec.append(np.nan); rh.append(np.nan); continue
        rec.append(at(h.knob.to_numpy(), h.recall.to_numpy(), best[2]))
        rh.append(at(h.knob.to_numpy(), h.rho.to_numpy(), best[2]))
    return np.array(rec), np.array(rh)


def signflip(d):
    d = d[~np.isnan(d)]
    obs = abs(d.mean())
    vals = [abs((d * np.array(s)).mean()) for s in itertools.product((1, -1), repeat=len(d))]
    return np.mean([v >= obs - 1e-12 for v in vals])


def table(G, label):
    dets = [d for d in r1.NAMES if d in set(G.det)]
    res = {(d, B): held_out(G, d, B) for d in dets for B in (10.0, 5.0, 20.0)}
    L = [f"## {label}", "", "| detector | recall at 10x (realized rho) | minus D2p (95 % t; sign-flip p) | minus D2 (95 % t) | minus D2p at 5x / 20x |",
         "|---|---|---|---|---|"]
    out = {}
    for d in dets:
        v, rh = res[(d, 10.0)]
        dd = v - res[("D2p", 10.0)][0]
        m, lo, hi, _ = tint(dd)
        m2, lo2, hi2, _ = tint(v - res[("D2", 10.0)][0])
        out[d] = (m, lo, hi, signflip(dd) if d != "D2p" else 1.0)
        sens = " / ".join(f"{np.nanmean(res[(d, B)][0] - res[('D2p', B)][0]):+.3f}" for B in (5.0, 20.0))
        L.append(f"| {r1.NAMES[d]} | {np.nanmean(v):.3f} ({np.nanmean(rh):.1f}) | {m:+.3f} ({lo:+.3f} to {hi:+.3f}; p = {out[d][3]:.3f}) | "
                 f"{m2:+.3f} ({lo2:+.3f} to {hi2:+.3f}) | {sens} |")
    return L + [""], out


def main():
    Ga = r1.load_x55()
    a = r1._norm(pd.read_csv(x62.CURVES, dtype={"group": str}))
    b = r1._norm(pd.read_csv(r1.D2P_X62, dtype={"group": str}))
    c = r1._norm(pd.read_csv(x65.CURVES_A, dtype={"group": str}))
    Gb = x52.group_pooled(pd.concat([a, b[b.det == "D2p"], c], ignore_index=True))
    La, _ = table(Ga, "X55 segments (360)")
    Lb, _ = table(Gb, "X62 fresh segments (1,800)")
    txt = "\n".join(["# R1b: budget recall with the knob held out (2026-12-01, exploratory)", "",
                     "Definition: SPEC/experiments.md R1b. Scored from page 16; differences over the six units, 95 % t and the exact "
                     "two-sided sign-flip test (64 sign patterns).", ""] + La + Lb) + "\n"
    (ROOT / "results" / "R1b_heldout_interp.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
