"""X71 (SPEC/experiments.md X71, analysis fixed before computing): node energy with BirdVox bytes and recall.

    cd host && python3 -P exp2/x71.py   # -> results/X71_energy_birdvox.md
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))

import numpy as np
import pandas as pd

import fig_budget_sweep as FB  # noqa: E402  (both BirdVox samples as group-pooled frames)
import r1b  # noqa: E402
import x64  # noqa: E402
from x52 import P, UNITS, ROOT  # noqa: E402

FAMS = [("R2w", "PL", "page-local"), ("RBh", "RB", "backward-pass start"), ("G1", "G1", "lookback L = 1 (slots)"),
        ("G2", "G2", "lookback L = 2 (slots)"), ("D2p", "SE33", "stateful, read to convergence")]
WORK = [("one page", [np.array([120])]), ("64-page scan", [np.arange(100, 164)])]


def unit_stats(G, det):
    rec, rho = r1b.held_out(G, det, 10.0)
    g = G[G.det == det].groupby("group")[["ideal", "n", "n_truth"]].max()
    out = {}
    for i, u in enumerate(UNITS):
        if u not in g.index or np.isnan(rec[i]):
            continue
        pct = 100 * rho[i] * g.loc[u, "ideal"] / (2 * g.loc[u, "n"])
        calls_pp = g.loc[u, "n_truth"] / (g.loc[u, "n"] / P)
        out[u] = (rec[i], pct, calls_pp)
    return out


def main():
    L = ["# X71: node energy with natural flight-call bytes (2026-12-01, analysis)", "",
         "Bytes and recall from the held-out-knob selection at 10x (R1b) per unit; energy from the X64 model (radio costs with "
         "protocol overhead, ASIC datapath). Geometric means over units; uJ.", ""]
    for lab, G in FB.samples():
        st = {f: unit_stats(G, det) for det, f, _ in FAMS if det in set(G.det)}
        for wname, batches in WORK:
            npages = sum(len(np.unique(b)) for b in batches)
            L += [f"## {lab}, {wname}", "", "| option | recall | bytes (% raw) | " +
                  " | ".join(f"{r['name']}: per page / per call" for r in x64.PRM["radios"]) + " |",
                  "|---|---|---|" + "---|" * len(x64.PRM["radios"])]
            best = {}
            for det, f, name in FAMS:
                if f not in st:
                    continue
                s = st[f]
                us = list(s)
                cells = []
                for r in x64.PRM["radios"]:
                    pp = [sum(x64.per_query(f, b, s[u][1], r, x64.PRM["E_PROC_ASIC_uJ"]) for b in batches) / npages for u in us]
                    pc = [pp[k] / max(s[u][0] * s[u][2], 1e-9) for k, u in enumerate(us)]
                    gp, gc = np.exp(np.mean(np.log(pp))), np.exp(np.mean(np.log(pc)))
                    cells.append(f"{gp:.1f} / {gc:,.0f}")
                    best.setdefault(r["name"], []).append((gc, name))
                L.append(f"| {name} | {np.mean([s[u][0] for u in us]):.3f} | {np.mean([s[u][1] for u in us]):.2f} | " + " | ".join(cells) + " |")
            L += ["", "Lowest energy per detected call: " + "; ".join(f"{k}: {min(v)[1]}" for k, v in best.items()), ""]
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X71_energy_birdvox.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
