"""X39: periodic restart (restart at pages that are multiples of K from page statistics, keep the state to page j)
against sliding lookback and the converged stateful running mean (SPEC/experiments.md X39, rules fixed before results).

    cd host && python exp2/x39.py      # -> results/X39_periodic.md (needs X2_logo_x39_R95.csv, X2_logo_x37_R95.csv)
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))

import numpy as np
import pandas as pd

from x13 import ROOT  # noqa: E402
from x37 import SIGS, per_signal, tint, gm  # noqa: E402


def main():
    l39 = pd.read_csv(ROOT / "results" / "X2_logo_x39_R95.csv", dtype={"group": str})
    l37 = pd.read_csv(ROOT / "results" / "X2_logo_x37_R95.csv", dtype={"group": str})
    st = per_signal(l37, "D2")                                    # converged stateful (same protocol and seed)
    rows = [("page-local (L = 0)", "R2w", "1"), ("sliding lookback L = 2", "G2", "3"),
            ("restart every 2 pages", "K2", "1.5"), ("restart every 3 pages", "K3", "2"),
            ("restart every 5 pages", "K5", "3")]
    L = ["# X39: periodic restart versus sliding lookback (X39 run, 2026-11-30)", "",
         "Bytes = % of raw at held-out recall >= 0.95 (knob per signal, leave one group out). Ratio = detector / converged "
         "stateful running mean (the same protocol and seed), geometric mean over signals with a 95 % t interval (< 1: fewer "
         "bytes). Reads = pages read by a one-page query, mean over page offsets.", "",
         "| detector | " + " | ".join(SIGS) + " | geo. mean | detector / stateful | recall at rho <= 2 | reads per one-page query |",
         "|---|" + "---|" * (len(SIGS) + 4)]
    for name, d, rd in rows:
        a = per_signal(l39, d)
        r = per_signal(l39, d, "rho2", "recall")
        m, lo, hi = tint(np.log(a / st))
        L.append(f"| {name} | " + " | ".join(f"{v:.2f}" for v in a) +
                 f" | {gm(a):.2f} | {np.exp(m):.3f} ({np.exp(lo):.2f}-{np.exp(hi):.2f}) | {r.mean():.3f} | {rd} |")
    L.append(f"| converged stateful | " + " | ".join(f"{v:.2f}" for v in st) + f" | {gm(st):.2f} | 1 | "
             f"{per_signal(l37, 'D2', 'rho2', 'recall').mean():.3f} | 5-34 |")
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X39_periodic.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
