"""Fig. 1 of main_sensj (J15 reviews): each start's recall minus the page-scoped stateful reference against the byte
budget, metric (a) (structure from the other groups, each group's own operating point), mean and 95 % t interval over
the six groups, on the registered BirdVox fresh sample (X98) and on NBM (X100). Same numbers as results/X98c_budget_metric.md
at 3, 5, 10 and 20x.

    cd host && python3 -P exp2/fig_j_diff.py   # -> results/fig_j_diff.pdf, results/fig_j_diff.csv
"""
import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
import numpy as np
import pandas as pd
import ieee_style as S  # noqa: E402
import x52  # noqa: E402
from x52 import ROOT, tint  # noqa: E402
from x98c import interp  # noqa: E402

BUDGETS = [3, 5, 7, 10, 15, 20]
SETS = [("BirdVox flight calls (X98)", ROOT / "results/X98_curves.csv.gz"), ("NBM recordings (X100)", ROOT / "results/X100_curves.csv.gz")]
DETS = [("R2w", "page-local"), ("Sa", "17-value sketch"), ("G1", "lookback $L=1$"), ("G2", "lookback $L=2$")]


def main():
    rows = []
    for lab, f in SETS:
        df = pd.read_csv(f, dtype={"group": str})
        G = x52.group_pooled(df)
        groups = sorted(df.group.unique())
        for B in BUDGETS:
            ref = interp(G, "D2p", groups, float(B))
            for d, _ in DETS:
                m, lo, hi, _ = tint(interp(G, d, groups, float(B)) - ref)
                rows.append(dict(set=lab, budget=B, det=d, diff=m, lo=lo, hi=hi))
    T = pd.DataFrame(rows)
    T.to_csv(ROOT / "results" / "fig_j_diff.csv", index=False)
    S.setup("paper")
    fig, axes = S.figure(3.5, 2.3, 1, 2, sharey=True)
    for ax, (lab, _) in zip(axes, SETS):
        ax.axhline(0, color="0.5", lw=0.5, zorder=1)
        ax.axvline(10, color="0.75", lw=0.5, ls=":", zorder=1)
        for k, (d, name) in enumerate(DETS):
            q = T[(T.set == lab) & (T.det == d)]
            x = np.array(q.budget, float) * (1 + 0.03 * (k - 1.5))
            (ln,) = S.series(ax, x, q["diff"], k, name)
            ax.vlines(x, q.lo, q.hi, color=ln.get_color(), lw=0.6, zorder=2)
        ax.set_xscale("log")
        ax.set_xticks(BUDGETS)
        ax.set_xticklabels([str(b) for b in BUDGETS])
        ax.minorticks_off()
        ax.text(0.03, 0.04, lab.split(' (')[0], transform=ax.transAxes, fontsize=6.5, va='bottom', ha='left')
    axes[0].set_ylabel("recall $-$ stateful reference")
    for ax in axes:
        ax.set_xlabel("budget / true-event bytes", fontsize=7)
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="outside upper center", ncol=4, columnspacing=0.8, handlelength=1.6, fontsize=6)
    S.save(fig, ROOT / "results" / "fig_j_diff.pdf")
    print(T[T.budget.isin([3, 10, 20])].round(3).to_string())


if __name__ == "__main__":
    main()
