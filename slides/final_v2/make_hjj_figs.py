"""Figures for the HJJ part (S06, S02, S07, S08), drawn at the size placed on the slide, Malgun Gothic 20 pt.

    python3 slides/final_v2/make_hjj_figs.py   -> media/s06_start.png, s02_reads.png, s07_schedule.png, s08_bound.png

S06  schematic: one page, two overlapping requests that start at different pages, and the midnight restart
S02  measured: pages read per lookup, fixed start vs restart at midnight (results/X150_rows.jsonl, all 276 rows)
S07  schematic: the fixed-start schedule c(k) = s*floor((k-L)/s) with L = 4, s = 2; two queries share each page's start
S08  the read bound as a xelatex image
S19  background: warm-up blocks (Belletti 2015), carried state (Nehab 2011), and a float's short overlapping queries
"""
import json
import subprocess
import tempfile
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib import font_manager  # noqa: E402
from matplotlib.patches import FancyArrowPatch, Rectangle  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MEDIA = HERE / "media"
for f in ("malgun.ttf", "malgunbd.ttf"):
    font_manager.fontManager.addfont(str(Path.home() / "Workspace_ubuntu" / f))
plt.rcParams["font.family"] = font_manager.FontProperties(fname=str(Path.home() / "Workspace_ubuntu" / "malgun.ttf")).get_name()
PT = 20
NAVY, INK, GREY, LIGHT, RED, BLUE = "#1F3081", "#262626", "#7F7F7F", "#DCE6F2", "#CC6677", "#1F3081"


def page_row(ax, n, y, h, hi=(), x0=0.0, w=1.0, label=True):
    for k in range(n):
        ax.add_patch(Rectangle((x0 + k * w, y), w * 0.92, h, facecolor=LIGHT if k in hi else "white",
                               edgecolor=NAVY if k in hi else GREY, lw=1.6 if k in hi else 1.0))
        if label:
            ax.text(x0 + k * w + w * 0.46, y + h / 2, str(k), ha="center", va="center", fontsize=PT * 0.8, color=INK)


# ------------------------------------------------------------------ S06
def s06():
    fig = plt.figure(figsize=(12.3, 2.05), dpi=300)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(-4.2, 13.8)
    ax.set_ylim(0, 4.1)
    ax.axis("off")
    page_row(ax, 12, 0.1, 0.75, hi=(8,))
    ax.text(-0.3, 0.47, "pages", ha="right", va="center", fontsize=PT, color=GREY)
    rows = [("Request A", 3, 1.25, NAVY, "finds the event"), ("Request B", 7, 2.15, NAVY, "misses it"),
            ("Midnight restart", 0, 3.05, GREY, "finds it, reads 9 pages")]
    for name, s, y, c, res in rows:
        ax.text(-0.3, y + 0.3, name, ha="right", va="center", fontsize=PT, color=INK)
        ax.add_patch(Rectangle((s, y + 0.12), 8 + 0.92 - s, 0.36, facecolor=c, alpha=0.25 if c == GREY else 0.35, lw=0))
        ax.plot([s, s], [y, y + 0.6], color=c, lw=2.2)
        ax.text(9.15, y + 0.3, res, ha="left", va="center", fontsize=PT, color=RED if "misses" in res else INK,
                fontweight="bold" if "misses" in res else "normal")
    fig.savefig(MEDIA / "s06_start.png", dpi=300, transparent=True)
    plt.close(fig)


# ------------------------------------------------------------------ S02
def s02():
    rows = [json.loads(l) for l in open(ROOT / "results" / "X150_rows.jsonl")]
    # all lookups (230 run on the board + 46 reference-only), as in X150 P5 (median ratio 124)
    a = np.array([r["reads"] for r in rows], float)
    b = np.array([r["reads_mid"] for r in rows], float)
    fig = plt.figure(figsize=(6.2, 3.75), dpi=300)
    ax = fig.add_axes([0.2, 0.17, 0.76, 0.8])
    rng = np.random.default_rng(0)
    for i, (v, c) in enumerate(((a, NAVY), (b, GREY))):
        ax.scatter(i + rng.uniform(-0.18, 0.18, len(v)), v, s=6, color=c, alpha=0.5, lw=0)
        med = np.median(v)
        ax.plot([i - 0.28, i + 0.28], [med, med], color=INK, lw=2.4)
        ax.text(i + 0.32, med, f"{med:.0f}", va="center", ha="left", fontsize=PT, color=INK)
    ax.set_yscale("log")
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["Fixed start", "Midnight restart"], fontsize=PT)
    ax.set_ylabel("Pages read", fontsize=PT)
    ax.tick_params(axis="y", labelsize=PT, direction="in", which="both", right=True)
    ax.tick_params(axis="x", direction="in", top=True)
    ax.set_xlim(-0.5, 1.75)
    for s in ax.spines.values():
        s.set_linewidth(1.2)
    fig.savefig(MEDIA / "s02_reads.png", dpi=300, transparent=True)
    plt.close(fig)
    print("S02 lookups", len(rows), "median reads", np.median(a), "median midnight", np.median(b),
          "median ratio", np.median(b / a))


# ------------------------------------------------------------------ S07
def s07():
    L, s = 4, 2
    c = lambda k: s * ((k - L) // s)  # noqa: E731
    fig = plt.figure(figsize=(12.3, 3.75), dpi=300)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(-0.6, 14.4)
    ax.set_ylim(0, 4.6)
    ax.axis("off")
    page_row(ax, 14, 1.75, 0.8, hi=(8,))
    ax.text(9.6, 1.2, "Page 8 starts its warm-up at page 4 in both queries", ha="center", va="center",
            fontsize=PT, color=NAVY, fontweight="bold")
    for name, (p0, p1), y in (("Query 1", (6, 9), 3.45), ("Query 2", (8, 13), 0.45)):
        ax.plot([p0, p1 + 0.92], [y, y], color=INK, lw=2.2)
        for p in (p0, p1 + 0.92):
            ax.plot([p, p], [y - 0.15, y + 0.15], color=INK, lw=2.2)
        ax.text(p0 - 0.25, y, name, ha="right", va="center", fontsize=PT, color=INK)
    ax.add_patch(FancyArrowPatch((8.46, 2.6), (4.46, 2.6), arrowstyle="-|>", mutation_scale=18, color=NAVY, lw=2.2,
                                 connectionstyle="arc3,rad=0.35"))
    ax.add_patch(Rectangle((4, 1.75), 4 * 1.0 - 0.08, 0.8, facecolor="none", edgecolor=NAVY, lw=1.2, linestyle=(0, (3, 2))))
    ax.text(14.3, 4.3, f"warm-up L = {L} pages, start step s = {s}", ha="right", va="center", fontsize=PT, color=INK)
    fig.savefig(MEDIA / "s07_schedule.png", dpi=300, transparent=True)
    plt.close(fig)
    assert c(8) == 4 and c(9) == 4


# ------------------------------------------------------------------ S08 (xelatex)
def s08():
    tex = r"""\documentclass[border=2pt]{standalone}
\usepackage{amsmath}
\begin{document}
\fontsize{30}{36}\selectfont
$\text{pages read} \;\le\; q + L + s$
\end{document}
"""
    with tempfile.TemporaryDirectory() as d:
        Path(d, "b.tex").write_text(tex)
        subprocess.run(["xelatex", "-interaction=batchmode", "b.tex"], cwd=d, check=True, stdout=subprocess.DEVNULL)
        subprocess.run(["pdftocairo", "-png", "-r", "600", "-transp", "-singlefile", "b.pdf", str(MEDIA / "s08_bound")],
                       cwd=d, check=True)


# ------------------------------------------------------------------ S19
def s19():
    """Background: the two prior ways to split a recursion (warm-up blocks, carried state) and what a float asks for."""
    fig = plt.figure(figsize=(12.3, 3.8), dpi=300)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(-5.6, 19.0)
    ax.set_ylim(0, 6.7)
    ax.axis("off")
    N, h = 12, 0.55
    rows = [("Warm-up blocks", "Belletti 2015", 4.9), ("Carried state", "Nehab 2011", 2.75), ("A float's queries", "our setting", 0.6)]
    for name, ref, y in rows:
        ax.text(-0.4, y + h / 2 + 0.25, name, ha="right", va="center", fontsize=PT, color=INK, fontweight="bold")
        ax.text(-0.4, y + h / 2 - 0.35, ref, ha="right", va="center", fontsize=PT * 0.7, color=GREY)
    # row 1: blocks of 4 pages, each warmed up on the 2 pages before it (dashed bracket)
    y = 4.9
    for k in range(N):
        blk = k // 4
        ax.add_patch(Rectangle((k, y), 0.92, h, facecolor=LIGHT if blk % 2 else "white", edgecolor=GREY, lw=1.0))
    for b0 in (4, 8):
        ax.plot([b0 - 2, b0 - 0.08], [y + h + 0.3] * 2, color=NAVY, lw=2, linestyle=(0, (3, 2)))
        ax.plot([b0 - 2, b0 - 2], [y + h + 0.15, y + h + 0.45], color=NAVY, lw=2)
    ax.text(12.4, y + h / 2, "one long run, cut once", ha="left", va="center", fontsize=PT, color=INK)
    # row 2: blocks in order, state carried from block to block
    y = 2.75
    for k in range(N):
        ax.add_patch(Rectangle((k, y), 0.92, h, facecolor=LIGHT if (k // 4) % 2 else "white", edgecolor=GREY, lw=1.0))
    for b0 in (3, 7):
        ax.add_patch(FancyArrowPatch((b0 + 0.5, y + h + 0.05), (b0 + 1.45, y + h + 0.05), arrowstyle="-|>", mutation_scale=14,
                                     color=NAVY, lw=2, connectionstyle="arc3,rad=-0.9"))
    ax.text(12.4, y + h / 2, "exact, in order", ha="left", va="center", fontsize=PT, color=INK)
    # row 3: many short overlapping queries at any page; where should each start?
    y = 0.6
    for k in range(N):
        ax.add_patch(Rectangle((k, y), 0.92, h, facecolor="white", edgecolor=GREY, lw=1.0))
    for (q0, q1), yy in (((4, 6), y + h + 0.3), ((5, 9), y + h + 0.75), ((8, 9), y + h + 0.3), ((10, 11), y + h + 0.75)):
        ax.plot([q0, q1 + 0.92], [yy, yy], color=RED, lw=2.2)
        ax.text(q0 - 0.15, yy, "?", ha="right", va="center", fontsize=PT, color=RED, fontweight="bold")
    ax.text(12.4, y + h / 2, "short, overlapping", ha="left", va="center", fontsize=PT, color=INK)
    fig.savefig(MEDIA / "s19_background.png", dpi=300, transparent=True)
    plt.close(fig)


if __name__ == "__main__":
    s06(); s02(); s07(); s08(); s19()
    print(MEDIA)
