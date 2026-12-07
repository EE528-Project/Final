"""Figures for the HJJ part (S06, S02, S07, S08), drawn at the size placed on the slide, Malgun Gothic 20 pt.

    python3 slides/final_v2/make_hjj_figs.py   -> media/s06_start.png, s02_reads.png, s07_schedule.png, s08_bound.png

S06  schematic: one page, two overlapping requests that start at different pages, and the midnight restart
S02  measured: pages read per lookup, fixed start vs restart at midnight (results/X150_rows.jsonl, all 276 rows)
S07  schematic: the map page k -> start c(k) = s*floor((k-L)/s), L = 4, s = 2; two queries share page 8's start
S08  the read bound as a xelatex image
S20  background: the two closest prior fixes (Belletti 2015 warm-up blocks, Nehab 2011 carried state) vs a float's queries\nS11  evaluation: agreement J per deployment at ε 0.005 / 0.05 (results/X151_pressure_j_tele.md)\nS21  hardware: which run each state slot holds, page by page (L = 4, s = 2, m = 3), load vs keep\nS19  background on real data: STA/LTA on a sea-floor pressure channel, warmed up vs started cold (Gorda GB220, 21 Feb 2014)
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
    """Intent: the same page 8, asked by two requests that start warming up at different pages, gives different events;
    restarting at midnight agrees but reads far more. Bars = pages each request reads up to page 8; tick = its start."""
    fig = plt.figure(figsize=(12.3, 2.45), dpi=300)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(-4.2, 13.8)
    ax.set_ylim(0, 4.9)
    ax.axis("off")
    page_row(ax, 12, 0.1, 0.75, hi=(8,))
    ax.text(-0.3, 0.47, "pages", ha="right", va="center", fontsize=PT, color=INK)
    rows = [("Request A", 3, 1.25, NAVY, "finds the event"), ("Request B", 7, 2.15, NAVY, "misses it"),
            ("Midnight restart", 0, 3.05, GREY, "finds it, reads 9 pages")]
    for name, s, y, c, res in rows:
        ax.text(-0.3, y + 0.3, name, ha="right", va="center", fontsize=PT, color=INK)
        ax.add_patch(Rectangle((s, y + 0.12), 8 + 0.92 - s, 0.36, facecolor=c, alpha=0.25 if c == GREY else 0.35, lw=0))
        ax.plot([s, s], [y, y + 0.6], color=c, lw=2.2)
        ax.text(9.15, y + 0.3, res, ha="left", va="center", fontsize=PT, color=RED if "misses" in res else INK,
                fontweight="bold" if "misses" in res else "normal")
    # legend: what the marks mean
    ax.plot([0, 0], [4.2, 4.8], color=NAVY, lw=2.2)
    ax.text(0.25, 4.5, "where warm-up starts", ha="left", va="center", fontsize=PT, color=INK)
    ax.add_patch(Rectangle((4.6, 4.32), 1.0, 0.36, facecolor=NAVY, alpha=0.35, lw=0))
    ax.text(5.8, 4.5, "pages read to answer page 8", ha="left", va="center", fontsize=PT, color=INK)
    fig.savefig(MEDIA / "s06_start.png", dpi=300, transparent=True)
    plt.close(fig)


# ------------------------------------------------------------------ S02
def s02():
    rows = [json.loads(l) for l in open(ROOT / "results" / "X150_rows.jsonl")]
    # all lookups (230 run on the board + 46 reference-only), as in X150 P5 (median ratio 124)
    a = np.array([r["reads"] for r in rows], float)
    b = np.array([r["reads_mid"] for r in rows], float)
    fig = plt.figure(figsize=(6.2, 3.75), dpi=300)
    ax = fig.add_axes([0.2, 0.27, 0.76, 0.7])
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
    ax.set_xlabel("dot: one lookup · line: median", fontsize=PT, color=INK)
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
    """Intent: the rule, built from the example before its formula. Page 8 goes back L = 4 pages to page 4, a start;
    page 9 goes back to 5, then down to the start 4 (starts sit every s = 2 pages), so pages 8 and 9 share one run.
    Both queries that contain page 8 use the same start. Starts are shaded. L = 4, s = 2 (same on S08, S21)."""
    L, s = 4, 2
    c = lambda k: s * ((k - L) // s)  # noqa: E731
    fig = plt.figure(figsize=(12.3, 2.85), dpi=300)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 12.3)
    ax.set_ylim(0, 2.85)
    ax.axis("off")
    x0, w, h, yr = 1.75, 0.74, 0.46, 1.42
    X = lambda k: x0 + k * w  # noqa: E731
    ax.text(x0 - 0.15, yr + h / 2, "page k", ha="right", va="center", fontsize=PT, color=INK, fontweight="bold")
    ax.add_patch(Rectangle((0.25, 2.27), 0.3, 0.26, facecolor=LIGHT, edgecolor=GREY, lw=1.0))
    ax.text(0.62, 2.4, "start page", ha="left", va="center", fontsize=PT * 0.8, color=INK)
    for k in range(14):
        start, focus = k % s == 0, k in (8, 9)
        ax.add_patch(Rectangle((X(k), yr), w * 0.92, h, facecolor=LIGHT if start else "white",
                               edgecolor=NAVY if k == 4 else (INK if focus else GREY),
                               lw=2.6 if k == 4 else (2.0 if focus else 1.0)))
        ax.text(X(k) + w * 0.46, yr + h / 2, str(k), ha="center", va="center", fontsize=PT * 0.85, color=INK,
                fontweight="bold" if focus or k == 4 else "normal")
    for name, (p0, p1), y in (("Query 1: pages 6~9", (6, 9), 2.6), ("Query 2: pages 8~13", (8, 13), 2.18)):
        ax.plot([X(p0), X(p1) + w * 0.92], [y, y], color=INK, lw=2.2)
        for xx in (X(p0), X(p1) + w * 0.92):
            ax.plot([xx, xx], [y - 0.1, y + 0.1], color=INK, lw=2.2)
        ax.text(X(p0) - 0.12, y, name, ha="right", va="center", fontsize=PT * 0.85, color=INK)
    mid = lambda k: X(k) + w * 0.46  # noqa: E731
    ax.add_patch(FancyArrowPatch((mid(8), yr - 0.02), (mid(4), yr - 0.02), connectionstyle="arc3,rad=-0.5",
                                 arrowstyle="-|>", mutation_scale=18, color=NAVY, lw=2.2))
    ax.add_patch(FancyArrowPatch((mid(9), yr - 0.02), (mid(5) + 0.05, yr - 0.02), connectionstyle="arc3,rad=-0.25",
                                 arrowstyle="-|>", mutation_scale=18, color=RED, lw=2.0, linestyle=(0, (4, 2))))
    ax.add_patch(FancyArrowPatch((mid(5) - 0.02, yr - 0.1), (mid(4) + 0.14, yr - 0.1), arrowstyle="-|>",
                                 mutation_scale=16, color=RED, lw=2.0))
    ax.text(0.2, 0.72, "page 8: back L = 4  →  4", ha="left", va="center", fontsize=PT * 0.85, color=NAVY,
            fontweight="bold")
    ax.text(0.2, 0.32, "page 9: back 4 → 5, then down to 4", ha="left", va="center", fontsize=PT * 0.85, color=RED,
            fontweight="bold")
    fig.savefig(MEDIA / "s07_schedule.png", dpi=300, transparent=True)
    plt.close(fig)
    assert c(8) == 4 and c(9) == 4 and c(6) == 2


def s07_steps():
    """S07 below the figure: the three steps in words, then the same rule as a formula (formula last)."""
    tex_png("s07_steps", r"\color[HTML]{262626}\begin{tabular}{@{}l@{}}"
                         r"\textbf{1.} Back $L$ = 4 pages, so a cold start fades (S19): 8 → 4, 9 → 5\\"
                         r"\textbf{2.} Down to a start, one every $s$ = 2 pages: 9 → 4, so 8 and 9 share one run\\"
                         r"\textbf{3.} The rule uses only $k$: every query gives page 8 the same start, 4\\[3pt]"
                         r"\textcolor[HTML]{1F3081}{\textbf{As a formula:}}\quad "
                         r"$c(k)=s\left\lfloor\dfrac{k-L}{s}\right\rfloor$"
                         r"\end{tabular}", pt=20)


def s08_example():
    """S08 left. Intent: what one query reads, page by page, before the general bound. Query pages 9-12 (q = 4) with
    L = 4, s = 2 (S07): page 9 starts at 4, so it reads 5-8 (warm-up L), 4 (rounded down to the start) and 3 (the
    filter history), 10 pages = q + L + s, as in the paper's schedule figure (pages 3-12)."""
    fig = plt.figure(figsize=(6.3, 2.6), dpi=300)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 6.3)
    ax.set_ylim(-0.4, 2.2)
    ax.axis("off")
    ax.text(0.05, 1.98, "Example: a query asks pages 9~12 (q = 4)", fontsize=PT, color=INK, va="center")
    x0, w, y, h = 0.25, 0.58, 1.05, 0.5
    kind = {3: "s", 4: "s", 5: "L", 6: "L", 7: "L", 8: "L", 9: "q", 10: "q", 11: "q", 12: "q"}
    fill = {"s": "#BFBFBF", "L": "#EDEDED", "q": LIGHT}
    for i, k in enumerate(range(3, 13)):
        ax.add_patch(Rectangle((x0 + i * w, y), w * 0.92, h, facecolor=fill[kind[k]], edgecolor=GREY, lw=1.0))
        ax.text(x0 + i * w + w * 0.46, y + h / 2, str(k), ha="center", va="center", fontsize=PT * 0.85, color=INK)
    for lab, a, b in (("s = 2", 0, 2), ("L = 4", 2, 6), ("q = 4", 6, 10)):
        xa, xb = x0 + a * w, x0 + b * w - w * 0.08
        ax.plot([xa, xb], [y - 0.1, y - 0.1], color=INK, lw=1.4)
        ax.text((xa + xb) / 2, y - 0.33, lab, ha="center", va="center", fontsize=PT, color=INK, fontweight="bold")
    ax.text(0.05, 0.2, "s: round down to the start (4) + filter history (3)", fontsize=PT * 0.8, color=GREY,
            va="center")
    ax.text(0.05, -0.2, "2 + 4 + 4 = 10 pages read", fontsize=PT, color=NAVY, va="center", fontweight="bold")
    fig.savefig(MEDIA / "s08_example.png", dpi=300, transparent=True)
    plt.close(fig)


# ------------------------------------------------------------------ xelatex formulas
def tex_png(name, body, pt=24):
    """Formula as an image (deck rule: every formula is typeset with xelatex, never typed as slide text).
    Text runs use the deck font (Malgun Gothic), so symbol definitions can be typeset here with their symbols."""
    tex = (r"\documentclass[border=2pt]{standalone}\usepackage{amsmath}\usepackage{xcolor}\usepackage{fontspec}"
           r"\setmainfont{Malgun Gothic}\begin{document}"
           + rf"\fontsize{{{pt}}}{{{int(pt * 1.2)}}}\selectfont " + body + r"\end{document}")
    with tempfile.TemporaryDirectory() as d:
        Path(d, "b.tex").write_text(tex)
        subprocess.run(["xelatex", "-interaction=batchmode", "b.tex"], cwd=d, check=True, stdout=subprocess.DEVNULL)
        subprocess.run(["pdftocairo", "-png", "-r", "600", "-transp", "-singlefile", "b.pdf", str(MEDIA / name)],
                       cwd=d, check=True)


def s19_eq():
    tex_png("s19_eq", r"\color[HTML]{262626}\setlength{\fboxsep}{1.5pt}$\begin{aligned}a_n&=\colorbox[HTML]{FFD966}{$a_{n-1}$}+\tfrac{1}{T_a}\bigl(e_n-"
                      r"\colorbox[HTML]{FFD966}{$a_{n-1}$}\bigr)\\ \ell_n&=\colorbox[HTML]{FFD966}{$\ell_{n-1}$}+"
                      r"\tfrac{1}{T_\ell}\bigl(e_n-\colorbox[HTML]{FFD966}{$\ell_{n-1}$}\bigr)\end{aligned}"
                      r"\qquad \text{event if } \frac{a_n}{\ell_n}>k$", pt=22)


def s19_top():
    """S19 top row, one image: the recursion (left) and, beside it, three lines worded as the script says them.
    Typeset so that l (ell) and the subscripts never fall back to another font."""
    hl = r"\colorbox[HTML]{FFD966}"
    tex_png("s19_top", r"\color[HTML]{262626}\setlength{\fboxsep}{1.5pt}\begin{tabular}{@{}l@{\hspace{0.9cm}}l@{}}"
                       r"$\begin{aligned}a_n&=" + hl + r"{$a_{n-1}$}+\tfrac{1}{T_a}\bigl(e_n-" + hl + r"{$a_{n-1}$}\bigr)\\"
                       r"\ell_n&=" + hl + r"{$\ell_{n-1}$}+\tfrac{1}{T_\ell}\bigl(e_n-" + hl + r"{$\ell_{n-1}$}\bigr)"
                       r"\end{aligned}$"
                       r"&\begin{tabular}{@{}l@{}}"
                       r"$a$, $\ell$: short and long averages of energy $e$ ($T_a$ = 1 s, $T_\ell$ = 30 s)\\"
                       r"event when $a$ is over $k$ times $\ell$\\"
                       + hl + r"{highlighted}: the previous state, so it remembers the past"
                       r"\end{tabular}\end{tabular}", pt=20)


def b23_defs():
    tex_png("b23_defs", r"\color[HTML]{262626}\begin{tabular}{@{}c@{}}$k$: page · $T_s$: slowest time constant · $P$: samples per page\\"
                        r"$\varepsilon$: allowed state error · $m$: saved states\end{tabular}", pt=20)


def s07_eq():
    tex_png("s07_eq", r"$c(k)=s\left\lfloor\dfrac{k-L}{s}\right\rfloor,\qquad "
                      r"L=\left\lceil\dfrac{T_s}{P}\,\ln\dfrac{1}{\varepsilon}\right\rceil,\qquad "
                      r"s=\left\lceil\dfrac{L}{m-1}\right\rceil$", pt=22)


# ------------------------------------------------------------------ S08 (xelatex)
def s08():
    """S08: the general bound, typeset in the deck font (text) with math symbols, after the example."""
    tex_png("s08_bound", r"\color[HTML]{262626}In general:\quad "
                         r"\textbf{pages read} $\le q + L + s$", pt=22)


def s21_slots():
    """Intent: why m = 3 slots, read off the example (L = 4, s = 2 as on S07): a run lives L + s = 6 pages (warm up 4,
    answer 2) and a new run starts every s = 2 pages, so 3 runs are alive at once (dashed line at page 13: runs started
    at 8, 10, 12); each keeps its own slot (keep bit), loaded by firmware only when the run starts."""
    L, s, m, p0, p1 = 4, 2, 3, 8, 24
    fig = plt.figure(figsize=(7.8, 4.25), dpi=300)
    ax = fig.add_axes([0.11, 0.17, 0.86, 0.42])
    alive13 = []
    for c in range(0, p1, s):
        last = c + L + s - 1
        if c <= 13 <= last:
            alive13.append(c)
        if last < p0:
            continue
        y = m - 1 - (c // s) % m
        a, b = max(c, p0), min(c + L, p1)
        if b > a:
            ax.add_patch(Rectangle((a, y + 0.18), b - a, 0.64, facecolor=LIGHT, edgecolor=INK, lw=1.0, clip_on=True))
        a, b = max(c + L, p0), min(last + 1, p1)
        if b > a:
            ax.add_patch(Rectangle((a, y + 0.18), b - a, 0.64, facecolor=NAVY, edgecolor=INK, lw=1.0, clip_on=True))
        if p0 <= c < p1:
            ax.plot(c, y + 0.82, marker="v", color=RED, ms=11, zorder=5)
    assert alive13 == [8, 10, 12], alive13
    ax.plot([13.5, 13.5], [0, m], color=RED, lw=1.8, linestyle=(0, (3, 2)), zorder=6)
    ax.text(13.7, m + 0.12, "page 13: 3 runs at once", color=RED, fontsize=PT * 0.85, va="bottom",
            fontweight="bold")
    ax.set_xlim(p0, p1); ax.set_ylim(0, m)
    ax.set_yticks([m - 0.5 - i for i in range(m)]); ax.set_yticklabels([f"{i}" for i in range(m)], fontsize=PT)
    ax.set_xticks(range(p0, p1 + 1, 2)); ax.tick_params(labelsize=PT, direction="in", top=True, right=True)
    ax.set_xlabel("Page  (L = 4, s = 2, as on S07)", fontsize=PT); ax.set_ylabel("State slot", fontsize=PT)
    for sp in ax.spines.values():
        sp.set_linewidth(1.2)
    fig.text(0.02, 0.985, "A run lives L + s = 6 pages (warm up 4, answer 2);", color=INK, fontsize=PT, va="top")
    fig.text(0.02, 0.905, "one starts every s = 2 pages  →  m = 3 slots", color=INK, fontsize=PT, va="top",
             fontweight="bold")
    y2 = 0.79
    fig.text(0.02, y2, "■", color=LIGHT, fontsize=PT, va="top")
    fig.text(0.06, y2, "warming up", color=INK, fontsize=PT * 0.85, va="top")
    fig.text(0.27, y2, "■", color=NAVY, fontsize=PT, va="top")
    fig.text(0.31, y2, "answering", color=INK, fontsize=PT * 0.85, va="top")
    fig.text(0.50, y2, "▼", color=RED, fontsize=PT, va="top")
    fig.text(0.54, y2, "firmware loads a start", color=INK, fontsize=PT * 0.85, va="top")
    fig.savefig(MEDIA / "s21_slots.png", dpi=300, transparent=True)
    plt.close(fig)


if __name__ == "__main__":
    s06(); s02(); s07(); s07_steps(); s08_example(); s07_eq(); s19_eq(); s19_top(); b23_defs(); s08(); s08_slots(); s19(); s20(); s11(); s21_slots()
    print(MEDIA)
