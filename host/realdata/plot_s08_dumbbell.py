"""S08 dumbbell: best fixed tau (ground truth) vs PACT (= V9, ROBUST mode) with one k, 10 real data sets.

Input : zm_vs_v9/oracle_fixed_k.json  (og = best fixed tau F1 chosen with truth, V9I = integer PACT,
        FIXED = tau = k * std(y) over the whole trial, one global calibration, no truth)
Output: figs/fig_s08_dumbbell.png
Usage : python realdata/plot_s08_dumbbell.py   (from host/)
"""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
K = "3.5"  # one k for all 10 sets (picked once, best 10-set mean over {3, 3.5, 4, 4.5, 5})

NAVY, ORANGE, GRAY, TEXT = "#1F3081", "#E8590C", "#A6A6A6", "#1A1A1A"
LABELS = {
    "1": "ECG (MIT-BIH)", "2": "ECG + electrode noise", "3": "Kepler, corrected",
    "4": "Kepler, raw", "5": "Clinical noise (NSTDB)", "6": "EEG", "7": "Seismic",
    "8": "Environmental audio", "9": "Bearing vibration", "10": "Gravitational wave",
}


def main():
    d = json.load(open(os.path.join(HERE, "zm_vs_v9", "oracle_fixed_k.json")))
    keys = sorted(d, key=lambda s: int(s.split()[0]))
    rows = [(LABELS[k.split()[0]], d[k]["og"], d[k]["V9I"][K], d[k]["FIXED"][K]) for k in keys]

    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 18})
    fig, ax = plt.subplots(figsize=(12.2, 4.6), dpi=200)
    ys = [i if i < 4 else i + 0.6 for i in range(len(rows))]
    for y, (_, og, v9, v0) in zip(ys, rows):
        ax.plot([og, v9], [y, y], color=GRAY, lw=3, zorder=1, solid_capstyle="round")
        ax.scatter(v0, y, s=70, facecolor="white", edgecolor=ORANGE, lw=2, zorder=2)
        ax.scatter(og, y, s=150, color=GRAY, zorder=3)
        ax.scatter(v9, y, s=150, color=NAVY, zorder=4)
    ax.set_yticks(ys)
    ax.set_yticklabels([r[0] for r in rows], color=TEXT)
    ax.invert_yaxis()
    ax.set_xlim(-0.02, 1.0)
    ax.set_xlabel("F1 score", color=TEXT)
    ax.axhline(3.8, color="#D9D9D9", lw=1)
    ax.text(0.55, 2.55, "real events", ha="left", va="center", color="#595959", fontsize=17,
            style="italic")
    ax.text(0.10, 6.6, "real noise +\ninjected pulses", ha="left", va="center", color="#595959",
            fontsize=17, style="italic")
    ax.grid(axis="x", color="#EEEEEE")
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.tick_params(axis="y", length=0)

    h = [plt.Line2D([], [], marker="o", ls="", ms=11, color=GRAY,
                    label="Best fixed τ (uses ground truth)"),
         plt.Line2D([], [], marker="o", ls="", ms=11, color=NAVY,
                    label=f"PACT, k = {K} for all"),
         plt.Line2D([], [], marker="o", ls="", ms=8, mfc="white", mec=ORANGE, mew=2,
                    label="Fixed τ = k·σ of whole recording")]
    ax.legend(handles=h, loc="lower center", bbox_to_anchor=(0.45, 1.0), ncol=3, frameon=False,
              fontsize=17, handletextpad=0.3, columnspacing=1.0)
    fig.tight_layout()
    out = os.path.join(HERE, "figs", "fig_s08_dumbbell.png")
    fig.savefig(out, bbox_inches="tight")
    n = len(rows)
    print(out)
    print("mean bound %.3f  PACT %.3f  fixed %.3f  max gap %.3f" % (
        sum(r[1] for r in rows) / n, sum(r[2] for r in rows) / n, sum(r[3] for r in rows) / n,
        max(r[1] - r[2] for r in rows)))


if __name__ == "__main__":
    main()
