"""X68 (SPEC/experiments.md X68, rules fixed before running; confirmatory negative control): fin whale 20 Hz pulses on the
other six days of the DCLDE 2013 MARU week, R1b at a budget of 3x against D2p (fallback fixed in the rule).

    cd host && python3 -P exp2/x68.py   # -> results/X68_fin_control.md
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))

import gzip

import numpy as np

import r1b  # noqa: E402
import sm9  # noqa: E402
import x52  # noqa: E402
from x52 import ROOT, tint  # noqa: E402

DAYS = ["20090329", "20090330", "20090331", "20090401", "20090402", "20090403"]
DETS = ["D2p", "D2", "R2w", "G1", "G2", "Sp"]


def main():
    trs, df = sm9.run(DAYS)
    with gzip.open(ROOT / "results" / "X68_fin_curves.csv.gz", "wt", newline="") as fh:
        df.to_csv(fh, index=False)
    G = x52.group_pooled(df)
    r1b.UNITS = DAYS
    val = {d: r1b.held_out(G, d, 3.0)[0] for d in DETS}
    undefined = int(np.isnan(val["D2p"]).sum() + np.isnan(val["R2w"]).sum() > 0) and int(np.sum(np.isnan(val["D2p"]) | np.isnan(val["R2w"])))
    fallback = undefined > 2
    if fallback:
        val = {}
        for d in DETS:
            v = []
            for u in DAYS:
                g = G[(G.det == d) & (G.group == u) & (G.rho <= 3.0)]
                v.append(g.recall.max() if len(g) else np.nan)
            val[d] = np.array(v)
    L = ["# X68: fin whale 20 Hz pulses, negative control on six further days (2026-12-01, confirmatory)", "",
         f"{len(trs)} segments; metric: " + ("in-sample per-unit best recall at 3x (fallback fixed in the rule; NOT confirmatory) "
                                            "because R1b was undefined in more than two units" if fallback else
                                            "R1b (held-out knob, interpolated) at 3x against D2p") + ".", "",
         "| detector | recall (mean) | minus D2p (95 % t; sign-flip p) |", "|---|---|---|"]
    res = {}
    for d in DETS:
        dd = val[d] - val["D2p"]
        m, lo, hi, _ = tint(dd)
        res[d] = (m, lo, hi)
        L.append(f"| {d} | {np.nanmean(val[d]):.3f} | {m:+.3f} ({lo:+.3f} to {hi:+.3f}; p = {r1b.signflip(dd) if d != 'D2p' else 1:.3f}) |")
    feas = np.nanmean(val["D2p"]) >= 0.3
    r = res["R2w"]
    f1 = ("not testable" if not feas else ("no page-local loss (margin 0.03)" if (r[1] >= -0.03 and r[2] <= 0.03)
          else "loss (differs from prediction)" if r[2] < 0 else "inconclusive"))
    if fallback:
        f1 = "primary not evaluable; fallback: " + f1
    eq = lambda q: q[1] >= -0.03 and q[2] <= 0.03
    L += ["", "## Decisions (fixed before running)", "", f"- Feasibility (D2p mean >= 0.3): {np.nanmean(val['D2p']):.3f}",
          f"- F1: page-local minus D2p {r[0]:+.3f} ({r[1]:+.3f} to {r[2]:+.3f}) -> **{f1}**",
          f"- F2: L = 1 {'equivalent' if eq(res['G1']) else 'not shown'}, L = 2 {'equivalent' if eq(res['G2']) else 'not shown'}",
          "", "Per day (D2p / R2w / G2): " + "; ".join(f"{u}: {val['D2p'][i]:.3f} / {val['R2w'][i]:.3f} / {val['G2'][i]:.3f}" for i, u in enumerate(DAYS))]
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X68_fin_control.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
