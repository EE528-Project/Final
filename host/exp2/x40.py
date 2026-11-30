"""X40: injection-seed repeats of the lookback family (SPEC/experiments.md X40, rules fixed before results).

Seeds 1 and 2 (variants x40rep1 / x40rep2) on the five injected signals; the main seed comes from X37 (stateful,
page-local, lookback) and X39 (restart every 3 pages).

    cd host && python exp2/x40.py      # -> results/X40_seeds.md
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))

import numpy as np
import pandas as pd

from x13 import ROOT  # noqa: E402
from x37 import tint, gm  # noqa: E402

INJ = ["Noise+inj", "EEG+inj", "Seismic+inj", "Audio+inj", "Vib+inj"]
DETS = [("R2w", "page-local (L = 0)"), ("G1", "lookback L = 1"), ("G2", "lookback L = 2"), ("G4", "lookback L = 4"),
        ("K3", "restart every 3 pages")]


def sig(lg, det):
    q = lg[(lg["mode"] == "R") & lg.feasible.astype(bool) & (lg.det == det)]
    return q.groupby("signal").pct.mean().reindex(INJ)


def main():
    res = ROOT / "results"
    l37 = pd.read_csv(res / "X2_logo_x37_R95.csv", dtype={"group": str})
    l39 = pd.read_csv(res / "X2_logo_x39_R95.csv", dtype={"group": str})
    seeds = {0: {d: sig(l37 if d != "K3" else l39, d) for d, _ in DETS} | {"D2": sig(l37, "D2")}}
    for k in (1, 2):
        lg = pd.read_csv(res / f"X2_logo_x40rep{k}_R95.csv", dtype={"group": str})
        seeds[k] = {d: sig(lg, d) for d, _ in DETS} | {"D2": sig(lg, "D2")}
    L = ["# X40: injection-seed repeats of the lookback family (2026-11-30)", "",
         "Five injected signals (the ECG sets do not depend on the injection seed). Bytes = % of raw at held-out recall "
         ">= 0.95 (knob per signal), geometric mean over the five signals; ratio = detector / stateful running mean of the same "
         "seed, geometric mean with a 95 % t interval over signals (pooled: over the 15 signal x seed pairs, which share five "
         "backgrounds; per background: seeds averaged per signal first, t interval over the five backgrounds).", "",
         "| detector | seed 0 bytes | seed 1 bytes | seed 2 bytes | seed 0 ratio | seed 1 ratio | seed 2 ratio | pooled ratio | per background |",
         "|---|---|---|---|---|---|---|---|---|"]
    L.append("| stateful running mean | " + " | ".join(f"{gm(seeds[k]['D2']):.2f}" for k in (0, 1, 2)) + " | 1 | 1 | 1 | 1 | 1 |")
    for d, name in DETS:
        cells = [f"{gm(seeds[k][d]):.2f}" for k in (0, 1, 2)]
        rat = []
        pool = []
        for k in (0, 1, 2):
            lr = np.log(seeds[k][d] / seeds[k]["D2"])
            m, lo, hi = tint(lr)
            rat.append(f"{np.exp(m):.3f} ({np.exp(lo):.2f}-{np.exp(hi):.2f})")
            pool += list(lr)
        m, lo, hi = tint(pool)
        bg = np.mean([np.log(seeds[k][d] / seeds[k]["D2"]) for k in (0, 1, 2)], axis=0)   # seeds averaged per background
        mb, lb, hb = tint(bg)
        L.append(f"| {name} | " + " | ".join(cells) + " | " + " | ".join(rat) + f" | {np.exp(m):.3f} ({np.exp(lo):.2f}-{np.exp(hi):.2f}) | "
                 f"{np.exp(mb):.3f} ({np.exp(lb):.2f}-{np.exp(hb):.2f}) |")
    txt = "\n".join(L) + "\n"
    (res / "X40_seeds.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
