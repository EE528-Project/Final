"""Final slide S08 figure (X15): flash read energy of an exact 1-page query, and node-energy gain vs query length.

    cd host && python exp2/fig_x15.py      # -> results/fig_X15.png
"""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
BARS = [("D2w", "Running mean\n+2 warm-up"), ("PLm", "Page-local\nmisaligned"),
        ("PL1", "Page-local\naligned\n(1 read)"), ("PL0", "Page-local\naligned +\nself-contained")]


def main():
    d = pd.read_csv(ROOT / "results" / "X15_energy.csv")
    d = d[(d.N == 4096) & (d.Q == 64)]
    plt.rcParams.update({"font.size": 18, "font.family": "DejaVu Sans"})
    fig, (a, b) = plt.subplots(1, 2, figsize=(15, 6.4), dpi=200, gridspec_kw=dict(width_ratios=[1.15, 1]))

    x = d[(d.q == 1) & (d.radio == "local")].set_index("method").flash_uJ
    vals = [x[m] for m, _ in BARS]
    cols = ["#9c9c9c", "#9c9c9c", "#257de0", "#84b9f3"]
    a.bar(range(4), vals, width=0.62, color=cols, edgecolor="white", linewidth=2, zorder=3)
    for i, v in enumerate(vals):
        a.text(i, v + 0.8, f"{v:.1f}", ha="center", va="bottom", fontsize=17, color="#222222")
    a.set_xticks(range(4))
    a.set_xticklabels([n for _, n in BARS], fontsize=14)
    a.set_ylabel("Flash read energy per\nexact 1-page query (µJ)")
    a.set_ylim(0, 40)
    a.set_title("Alignment and page-locality remove extra reads", fontsize=17, loc="left")

    for radio, col, mk, lab in (("local", "#257de0", "o", "No radio (local query)"), ("BLE", "#f47230", "s", "BLE (events sent)")):
        g = d[(d.radio == radio) & (d.method == "PL1")].sort_values("q")
        b.plot(g.q, 100 * g.g_vs_best_exact, color=col, lw=2.5, marker=mk, ms=11, markeredgecolor="white",
               markeredgewidth=2, zorder=3, label=lab)
    b.axhline(5, color="#999999", lw=1.2, ls="--", zorder=2)
    b.text(1.05, 6.3, "5 % (no-gain line)", fontsize=13, color="#555555", ha="left")
    b.set_xscale("log", base=2)
    b.set_xticks([1, 4, 16, 64])
    b.set_xticklabels(["1", "4", "16", "64"])
    b.set_xlabel("Query length (pages)")
    b.set_ylabel("Node energy saved by page-local\n(1 read) vs best exact alternative (%)")
    b.set_ylim(0, 65)
    b.set_title("The gain is a short-query effect", fontsize=17, loc="left")
    b.legend(loc="upper right", frameon=False, fontsize=14)

    for ax in (a, b):
        ax.grid(axis="y", color="#e5e5e5", lw=1, zorder=0)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        for s in ("left", "bottom"):
            ax.spines[s].set_color("#999999")
    fig.text(0.01, 0.01, "Datasheet estimates (SPI NAND, W25N01GV program), archive 4,096 pages, 64 queries per filter change; "
             "alternatives: running mean + 2 warm-up pages, re-scan + checkpoints, replay (X15)", fontsize=11, color="#555555")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(ROOT / "results" / "fig_X15.png")
    print("results/fig_X15.png")


if __name__ == "__main__":
    main()
