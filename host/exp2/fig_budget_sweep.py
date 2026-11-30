"""Budget sweep on BirdVox (J4-meth W3): held-out-knob interpolated recall (R1b definition) at budgets 2-20x for the
page-scoped stateful detector, page-local, lookback L = 1 / 2 and the recency sketch, both samples. Exploratory.

    cd host && python3 -P exp2/fig_budget_sweep.py   # -> results/fig_j_budget.pdf, results/budget_sweep.csv
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))

import numpy as np
import pandas as pd

import ieee_style as S  # noqa: E402
import r1  # noqa: E402
import r1b  # noqa: E402
import x52  # noqa: E402
import x62  # noqa: E402
import x65  # noqa: E402
from x52 import ROOT, tint  # noqa: E402

BUDGETS = [2, 3, 5, 7, 10, 15, 20]
DETS = [("D2p", "stateful, page-scoped events"), ("R2w", "page-local"), ("G1", "lookback $L=1$"), ("G2", "lookback $L=2$"),
        ("Sp", "recency-weighted sketch")]


def samples():
    Ga = r1.load_x55()
    a = r1._norm(pd.read_csv(x62.CURVES, dtype={"group": str}))
    b = r1._norm(pd.read_csv(r1.D2P_X62, dtype={"group": str}))
    c = r1._norm(pd.read_csv(x65.CURVES_A, dtype={"group": str}))
    Gb = x52.group_pooled(pd.concat([a, b[b.det == "D2p"], c], ignore_index=True))
    return [("first sample (360 segments)", Ga), ("second sample (1,800 segments)", Gb)]


def main():
    rows = []
    for lab, G in samples():
        for B in BUDGETS:
            ref = r1b.held_out(G, "D2p", float(B))[0]
            for d, _ in DETS:
                v = r1b.held_out(G, d, float(B))[0]
                m, lo, hi, _ = tint(v - ref)
                rows.append(dict(sample=lab, budget=B, det=d, recall=np.nanmean(v), diff=m, lo=lo, hi=hi))
    T = pd.DataFrame(rows)
    T.to_csv(ROOT / "results" / "budget_sweep.csv", index=False)
    S.setup("paper")
    fig, axes = S.figure(3.5, 1.9, 1, 2, sharey=True)
    for ax, (lab, _) in zip(axes, samples()):
        for k, (d, name) in enumerate(DETS):
            q = T[(T["sample"] == lab) & (T.det == d)]
            S.series(ax, q.budget, q.recall, k, name)
        ax.set_xscale("log")
        ax.set_xticks(BUDGETS)
        ax.set_xticklabels([str(b) for b in BUDGETS])
        ax.minorticks_off()
        ax.set_title(lab, fontsize=7)
    axes[0].set_ylabel("held-out recall")
    fig.supxlabel("byte budget / true-event bytes", fontsize=8)
    axes[0].set_ylim(0, 0.75)
    S.place_legend(list(axes))
    S.save(fig, ROOT / "results" / "fig_j_budget.pdf")
    print(T[T.budget.isin([3, 10, 20])].round(3).to_string())


if __name__ == "__main__":
    main()
