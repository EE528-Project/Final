"""X22 (presentation of existing curves, revision round 1): held-out recall vs held-out bytes (Pareto front).

For each detector and each byte budget B (rho <= B on the selection groups), the knob and structure are chosen leaving
one group out inside each signal (as X2); the held-out group's recall and bytes are recorded. Averaged trial -> group ->
signal; bytes as geometric mean over signals (% of raw). Inputs: X2_curves_paged.csv.gz (stateful detectors, PACT,
page MAD, sliding PACT) and X2_curves_pagereset.csv.gz (page-reset detectors). Nothing is re-run.

    python host/exp2/x22_pareto.py      # -> results/X22_pareto.csv, X22_pareto.md
"""

from pathlib import Path

import numpy as np
import pandas as pd

import x2_report as XR

RES = Path(__file__).resolve().parents[2] / "results"
BUDGETS = [0.75, 1.0, 1.25, 1.5, 2.0, 3.0, 4.0, 6.0, 8.0]
CFG = ["det", "struct", "knob"]


def held_out(variant):
    df, _ = XR.load(variant)
    G = XR.group_level(df[df.curve_only == 0])
    rows = []
    for sig in XR.SIGS:
        gs = G[G.signal == sig]
        for det in gs.det.unique():
            gd = gs[gs.det == det]
            for g in gd.group.unique():
                sel = gd[gd.group != g].groupby(CFG)[["recall", "pct", "rho"]].mean().reset_index()
                held = gd[gd.group == g].set_index(CFG)
                for B in BUDGETS:
                    ok = sel[sel.rho <= B]
                    if ok.empty:
                        continue
                    ch = ok.sort_values(["recall", "pct"], ascending=[False, True]).iloc[0]
                    h = held.loc[tuple(ch[c] for c in CFG)]
                    rows.append(dict(det=det, signal=sig, group=g, budget=B, recall=h.recall, pct=h.pct, rho=h.rho))
    return pd.DataFrame(rows)


def main():
    d = pd.concat([held_out("paged"), held_out("pagereset")[lambda x: x.det.str.startswith("R")],
                   held_out("x23")[lambda x: x.det.isin(["R2w", "C1"])]])                 # X23 (2026-11-30)
    sig = d.groupby(["det", "budget", "signal"])[["recall", "pct", "rho"]].mean().reset_index()
    full = sig.groupby(["det", "budget"]).signal.nunique()
    out = sig.groupby(["det", "budget"]).agg(recall=("recall", "mean"), pct=("pct", lambda v: float(np.exp(np.log(v).mean()))),
                                             rho=("rho", "mean")).reset_index()
    out = out[out.set_index(["det", "budget"]).index.isin(full[full == len(XR.SIGS)].index)]
    out.to_csv(RES / "X22_pareto.csv", index=False)
    L = ["# X22: held-out recall vs held-out bytes (per-signal knob, LOGO), mean of 7 signals", "",
         "Budget B = selection constraint rho <= B; held-out bytes are the realized values (% of raw, geometric mean).", "",
         "| detector | " + " | ".join(f"B={b:g}" for b in BUDGETS) + " |", "|---" * (len(BUDGETS) + 1) + "|"]
    for det in [x for x in XR.ORDER if x in set(out.det)]:
        o = out[out.det == det].set_index("budget")
        L.append(f"| {XR.NAMES[det]} | " + " | ".join(f"{o.recall[b]:.3f} @ {o.pct[b]:.1f} %" if b in o.index else "-"
                                                     for b in BUDGETS) + " |")
    (RES / "X22_pareto.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
