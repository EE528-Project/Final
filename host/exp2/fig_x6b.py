"""Final slide S06 figure: pages whose one-page answer differs from the whole-log answer vs warm-up pages (X6b).

    cd host && python exp2/fig_x6b.py      # -> results/fig_X6b.png
"""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
SER = [("P", "PACT (page-local)", "#257de0", "o"),
       ("D2", "Running mean", "#f47230", "s"),
       ("D3", "STA/LTA", "#00b894", "^"),
       ("D6", "OS-CFAR", "#f2a600", "D")]


def main():
    d = pd.read_csv(ROOT / "results" / "X6b_consistency.csv")
    d = d[d.fir_hist == 1]
    g = d.groupby(["det", "w"])[["agree", "pages"]].sum()
    g["miss_pct"] = 100 * (g.pages - g.agree) / g.pages
    plt.rcParams.update({"font.size": 20, "font.family": "DejaVu Sans"})
    fig, ax = plt.subplots(figsize=(10, 6.2), dpi=200)
    for det, name, col, mk in SER:
        y = g.loc[det].miss_pct.reindex([0, 1, 2]).values
        ax.plot([0, 1, 2], y, color=col, lw=2.5, marker=mk, ms=11, markeredgecolor="white", markeredgewidth=2, zorder=3,
                label=name)
        ax.annotate(f"{name}  {y[0]:.1f} %", (0, y[0]), xytext=(-16, 0), textcoords="offset points", va="center",
                    ha="right", fontsize=17, color="#222222")
    ax.set_xticks([0, 1, 2])
    ax.spines["left"].set_bounds(0, 80)
    ax.set_xlabel("Warm-up pages read before the queried page")
    ax.set_ylabel("Pages that differ from\nthe whole-log answer (%)")
    ax.set_xlim(-1.35, 2.15)
    ax.set_ylim(-3, 85)
    ax.grid(axis="y", color="#e5e5e5", lw=1)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.spines["left"].set_color("#999999")
    ax.spines["bottom"].set_color("#999999")
    ax.legend(loc="upper right", bbox_to_anchor=(0.97, 1.0), frameon=False, fontsize=16)
    ax.annotate("PACT: 0 of 13,318\npages differ,\nno warm-up needed", (0.5, 0.3), xytext=(0.12, 27), fontsize=16,
                color="#222222", arrowprops=dict(arrowstyle="-", color="#999999", lw=1.2))
    ax.yaxis.tick_right()
    ax.yaxis.set_label_position("right")
    ax.spines["right"].set_visible(True)
    ax.spines["right"].set_color("#999999")
    ax.spines["right"].set_bounds(0, 80)
    ax.spines["left"].set_visible(False)
    ax.text(0, -0.24, "13,318 pages, 7 signals, same 16-tap front-end, page-scoped events, 15-sample filter history",
            transform=ax.transAxes, fontsize=13, color="#555555")
    fig.tight_layout()
    fig.savefig(ROOT / "results" / "fig_X6b.png")
    print("results/fig_X6b.png")


if __name__ == "__main__":
    main()
