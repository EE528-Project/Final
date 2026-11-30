"""X50: accuracy of the datapath's backward-pass start (RBh: raw page reversed, zero filter history, Q.16) against the
float model (RB), with the stateful running mean, page-local detection and L = 2 (SPEC/experiments.md X50, rules fixed
before results; exploratory). Scored from page 16 (x50) and page 0 (x50w0).

    cd host && python exp2/x50.py      # -> results/X50_backward_hw.md
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))

import numpy as np
import pandas as pd

import x41  # noqa: E402
from x13 import ROOT  # noqa: E402
from x37 import SIGS, tint, gm  # noqa: E402

DETS = ["D2", "R2w", "G2", "RB", "RBh"]
NAMES = {"D2": "stateful", "R2w": "page-local (L = 0)", "G2": "lookback L = 2",
         "RB": "backward-pass start, float model (X46)", "RBh": "backward-pass start, datapath definition"}
INJ = ["Noise+inj", "EEG+inj", "Seismic+inj", "Audio+inj", "Vib+inj"]
RUNS = [("x50", 16), ("x50w0", 0)]


def ratio(a, b, sigs):
    a, b = a.reindex(sigs), b.reindex(sigs)
    ok = a.notna() & b.notna()
    m, lo, hi = tint(np.log(a[ok] / b[ok]))
    return f"{np.exp(m):.3f} ({np.exp(lo):.2f}-{np.exp(hi):.2f})"


def main():
    L = ["# X50: the datapath's backward-pass start against the float model (2026-11-30, exploratory)", "",
         "RBh = 02-algorithm 3.6.3 (the page's raw samples reversed and filtered from a zero history, Q.16 recursion, "
         "threshold from Sd >> 8); RB = float model of X46 (forward filter output reversed). Bytes (% of raw); ratios are "
         "geometric means over signals with 95 % t intervals.", ""]
    for v, W in RUNS:
        pts = x41.curves(v, DETS)
        mb = {d: pd.Series([x41.at95(pts[(pts.det == d) & (pts.signal == s)])[0] for s in SIGS], index=SIGS) for d in DETS}
        p95 = pts[pts.R == 0.95]
        sb = {d: p95[p95.det == d].set_index("signal").pct.reindex(SIGS) for d in DETS}
        L += [f"## Scored from page {W}", "",
              "| detector | matched recall 0.95: bytes (geo.) | / stateful, 7 signals | / stateful, 5 injected | "
              "selected knob: / stateful, 7 signals | realized recall |", "|---|---|---|---|---|---|"]
        for d in DETS:
            L.append(f"| {NAMES[d]} | {gm(mb[d].dropna()):.2f} | {ratio(mb[d], mb['D2'], SIGS)} | "
                     f"{ratio(mb[d], mb['D2'], INJ)} | {ratio(sb[d], sb['D2'], SIGS)} | "
                     f"{p95[p95.det == d].recall.mean():.3f} |")
        L += ["", f"Datapath / float backward start: matched recall {ratio(mb['RBh'], mb['RB'], SIGS)}, selected knob "
              f"{ratio(sb['RBh'], sb['RB'], SIGS)}.", "",
              "| detector | " + " | ".join(SIGS) + " |", "|---|" + "---|" * len(SIGS)]
        for d in DETS:
            L.append(f"| {NAMES[d]} | " + " | ".join("-" if np.isnan(x) else f"{x:.2f}" for x in mb[d]) + " |")
        L.append("")
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X50_backward_hw.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
