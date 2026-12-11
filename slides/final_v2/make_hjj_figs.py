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
    ax = fig.add_axes([0.2, 0.3, 0.76, 0.67])
    rng = np.random.default_rng(0)
    for i, (v, c) in enumerate(((a, NAVY), (b, GREY))):
        ax.scatter(i + rng.uniform(-0.18, 0.18, len(v)), v, s=6, color=c, alpha=0.5, lw=0)
        med = np.median(v)
        ax.plot([i - 0.28, i + 0.28], [med, med], color=INK, lw=2.4)
        ax.text(i + 0.32, med, f"{med:.0f}", va="center", ha="left", fontsize=PT, color=INK)
    ax.set_yscale("log")
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["Fixed start", "Midnight restart"], fontsize=PT)
    ax.set_ylabel("Pages read (log)", fontsize=PT)
    ax.set_xlabel("Where the warm-up starts", fontsize=PT, color=INK, labelpad=6)
    from matplotlib.lines import Line2D
    ax.legend(handles=[Line2D([], [], marker="o", ls="", color=INK, alpha=0.6, markersize=5, label="one query"),
                       Line2D([], [], color=INK, lw=2.4, label="median")],
              loc="upper left", fontsize=PT * 0.8, frameon=True, edgecolor=GREY, handletextpad=0.4,
              borderpad=0.4, labelspacing=0.3)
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
    tex_png("s07_steps", r"\color[HTML]{262626}\renewcommand{\arraystretch}{1.45}\begin{tabular}{@{}l@{}}"
                         r"\textbf{1.} Go back $\cL$ = 4 pages, so a cold start can fade (slide 6): 8 → 4, 9 → 5\\"
                         r"\textbf{2.} Then round down to a start, one every $\cs$ = 2 pages: 9 → 4, so 8 and 9 share one run and its warm-up\\"
                         r"\textbf{3.} The rule uses only $k$: every query gives page 8 the same start, 4\\[8pt]"
                         r"\textcolor[HTML]{1F3081}{\textbf{As a formula:}}\quad "
                         r"$c(k)=\cs\left\lfloor\dfrac{k-\cL}{\cs}\right\rfloor$"
                         r"\end{tabular}", pt=20)


# S08 term colours (one per term, strong against white, same on cells, sums and the bound): s rose (as the round-down
# arrow on S07), L navy (as the go-back arrow on S07), q green
TERM = {"s": "#CC6677", "L": "#1F3081", "q": "#117733"}


def s08_example():
    """S08 left. Intent: what a query reads, page by page, and why the s term is there. L = 4, s = 2 (S07).
    Runs start only on every s-th page (marked above), so a page may first round down to the start before it
    (rose, at most s - 1 pages). The recursion starts cold on the start page; the page before it is read only for
    the last 15 samples that fill the 16-tap filter (hatched, 1 page). So the s term = 1 + round-down <= s.
    Query 8~11: (1 + 0) + 4 + 4 = 9. Query 9~12: (1 + 1) + 4 + 4 = 10 = s + L + q, the worst case.
    One symbol, one meaning: hatched grey = filter history, rose = rounded down, navy = warm-up, green = asked."""
    fig = plt.figure(figsize=(6.4, 3.0), dpi=300)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 6.4)
    ax.set_ylim(0, 3.0)
    ax.axis("off")
    ax.text(0.05, 2.82, "Two queries of q = 4 pages (L = 4, s = 2 fixed):", fontsize=PT * 0.85, color=INK, va="center")
    x0, w, h = 0.95, 0.335, 0.42
    X = lambda k: x0 + (k - 3) * w  # noqa: E731
    # start pages (every s = 2), as on S07
    ys = 2.4
    ax.text(X(13) + 0.15, ys + 0.07, "start pages (every s)", ha="left", va="center", fontsize=PT * 0.62, color=INK)
    for k in range(4, 13, 2):
        ax.add_patch(Rectangle((X(k), ys), w * 0.9, 0.14, facecolor=LIGHT, edgecolor=NAVY, lw=0.8))
    def cell(k, y, kind):
        xx = X(k)
        if kind == "h":
            ax.add_patch(Rectangle((xx, y), w * 0.9, h, facecolor="white", edgecolor=GREY, lw=1.0))
            ax.add_patch(Rectangle((xx + w * 0.55, y), w * 0.35, h, facecolor="white", edgecolor=GREY, lw=0.0,
                                   hatch="////"))
            ax.text(xx + w * 0.3, y + h / 2, str(k), ha="center", va="center", fontsize=PT * 0.66, color=GREY,
                    fontweight="bold")
        else:
            ax.add_patch(Rectangle((xx, y), w * 0.9, h, facecolor=TERM[kind], edgecolor="white", lw=1.0))
            ax.text(xx + w * 0.45, y + h / 2, str(k), ha="center", va="center", fontsize=PT * 0.66, color="white",
                    fontweight="bold")
    rows = (("8~11", 8, 1.86, "0", "9"), ("9~12", 9, 1.22, "1", "10"))
    for name, a, y, rd, total in rows:
        ax.text(x0 - 0.1, y + h / 2, name, ha="right", va="center", fontsize=PT * 0.85, color=INK, fontweight="bold")
        for k in range(3, a + 4):
            kind = "q" if k >= a else ("L" if k >= a - 4 else ("s" if k >= 4 else "h"))
            cell(k, y, kind)
        seq = [("(", INK), ("1", GREY), ("+", INK), (rd, TERM["s"]), (") + ", INK), ("4", TERM["L"]), (" + ", INK),
               ("4", TERM["q"]), (" = " + total, INK)]
        prev = ax.text(X(13) + 0.15, y + h / 2, seq[0][0], ha="left", va="center", fontsize=PT * 0.72,
                       color=seq[0][1], fontweight="bold")
        for s_, c_ in seq[1:]:
            prev = ax.annotate(s_, xy=(1, 0.5), xycoords=prev, ha="left", va="center", fontsize=PT * 0.72, color=c_,
                               fontweight="bold")
    # legend: one entry per symbol, two rows
    for lab, kind, xx, ly in (("filter history (1 page)", "h", 0.05, 0.74), ("rounded down to a start (≤ s - 1)", "s", 2.75, 0.74),
                              ("warm-up L", "L", 0.05, 0.44), ("asked q", "q", 2.75, 0.44)):
        if kind == "h":
            ax.add_patch(Rectangle((xx, ly - 0.11), 0.24, 0.22, facecolor="white", edgecolor=GREY, lw=1.0, hatch="////"))
        else:
            ax.add_patch(Rectangle((xx, ly - 0.11), 0.24, 0.22, facecolor=TERM[kind], edgecolor="white", lw=1.0))
        ax.text(xx + 0.3, ly, lab, ha="left", va="center", fontsize=PT * 0.6,
                color=GREY if kind == "h" else TERM[kind], fontweight="bold")
    ax.text(0.05, 0.13, "Hatched: page 3's last 15 samples fill the filter; the recursion starts cold on page 4.",
            fontsize=PT * 0.6, color=INK, va="center")
    fig.savefig(MEDIA / "s08_example.png", dpi=300, transparent=True)
    plt.close(fig)


# ------------------------------------------------------------------ xelatex formulas
def tex_png(name, body, pt=24):
    """Formula as an image (deck rule: every formula is typeset with xelatex, never typed as slide text).
    Text runs use the deck font (Malgun Gothic), so symbol definitions can be typeset here with their symbols."""
    tex = (r"\documentclass[border=2pt]{standalone}\usepackage{amsmath}\usepackage{xcolor}\usepackage{fontspec}"
           r"\setmainfont{Malgun Gothic}"
           r"\newcommand{\cs}{\textcolor[HTML]{CC6677}{s}}\newcommand{\cL}{\textcolor[HTML]{1F3081}{L}}"
           r"\newcommand{\cq}{\textcolor[HTML]{117733}{q}}\begin{document}"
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
                       r"$\begin{aligned}a_n&=" + hl + r"{$a_{n-1}$}+\tfrac{1}{T_a}\bigl(e_n-" + hl + r"{$a_{n-1}$}\bigr)\\[10pt]"
                       r"\ell_n&=" + hl + r"{$\ell_{n-1}$}+\tfrac{1}{T_\ell}\bigl(e_n-" + hl + r"{$\ell_{n-1}$}\bigr)"
                       r"\end{aligned}$"
                       r"&\renewcommand{\arraystretch}{1.4}\begin{tabular}{@{}l@{}}"
                       r"$a$, $\ell$: short and long averages of energy $e$ ($T_a$ = 1 s, $T_\ell$ = 30 s)\\"
                       r"the trigger fires when $a$ is over $k$ times $\ell$\\"
                       + hl + r"{highlighted}: the previous state, so it remembers the past"
                       r"\end{tabular}\end{tabular}", pt=20)


def b23_defs():
    tex_png("b23_defs", r"\color[HTML]{262626}\begin{tabular}{@{}c@{}}$k$: page · $T_{\max}$: slowest time constant · $P$: samples per page\\"
                        r"$\varepsilon$: allowed state error · $m$: slots\end{tabular}", pt=20)


def b4_warm():
    """B4. Intent: what the warm-up does in the formula. The baseline is an exponential average with alpha = 1/T;
    unrolled, its value is the start value times (1 - alpha)^n plus the stream's own weighted samples. The first term
    (rose) is the cold-start error; the warm-up runs L pages (n = L P samples, answers discarded) until that term is
    below epsilon, which gives L. Same for the scale state with T_s, the slowest constant. Exact arithmetic."""
    tex_png("b4_warm", r"\color[HTML]{262626}\begin{tabular}{@{}c@{}}"
                       r"$\ell_n=\textcolor[HTML]{CC6677}{(1-\alpha)^{n}\,\ell_0}\;+\;\sum_{i=1}^{n}\alpha(1-\alpha)^{n-i}\,e_i,"
                       r"\qquad \alpha=\dfrac{1}{T}$\\[6pt]"
                       r"\textcolor[HTML]{CC6677}{start error}: after $\cL$ warm-up pages ($n=\cL P$), "
                       r"$(1-\alpha)^{\cL P}\le\varepsilon\;\Rightarrow\;\cL=\left\lceil\dfrac{T}{P}\ln\dfrac{1}{\varepsilon}\right\rceil$"
                       r"\end{tabular}", pt=20)


def b4_eqs():
    """B4 right. Intent: every term of every formula carries the colour of what it is in the example on the left
    (S08): s rose (start step, rounded down), L navy (warm-up), q green (asked), filter history grey; the start error
    (what the warm-up removes) amber, not in the example. Tinted boxes so each term reads at a glance."""
    mac = (r"\newcommand{\bs}[1]{{\setlength{\fboxsep}{1.2pt}\colorbox[HTML]{F6DDE1}{\textcolor[HTML]{B0475A}{#1}}}}"
           r"\newcommand{\bL}[1]{{\setlength{\fboxsep}{1.2pt}\colorbox[HTML]{D9DEF2}{\textcolor[HTML]{1F3081}{#1}}}}"
           r"\newcommand{\bq}[1]{{\setlength{\fboxsep}{1.2pt}\colorbox[HTML]{D5EBDC}{\textcolor[HTML]{117733}{#1}}}}"
           r"\newcommand{\bh}[1]{{\setlength{\fboxsep}{1.2pt}\colorbox[HTML]{E6E6E6}{\textcolor[HTML]{595959}{#1}}}}"
           r"\newcommand{\bE}[1]{{\setlength{\fboxsep}{1.2pt}\colorbox[HTML]{F6E8C3}{\textcolor[HTML]{8A6400}{#1}}}}")
    tex_png("b4_eqs", mac + r"\color[HTML]{262626}\renewcommand{\arraystretch}{1.25}\begin{tabular}{@{}l@{\quad}l@{}}"
            r"$c(k)=\bs{$s$}\left\lfloor\dfrac{k-\bL{$L$}}{\bs{$s$}}\right\rfloor$ & \bL{back $L$}, then \bs{down to a start}\\[16pt]"
            r"$\bL{$L$}=\left\lceil\dfrac{T_{\max}}{P}\,\ln\dfrac{1}{\varepsilon}\right\rceil$ & \bL{warm up} until the \bE{start error} $<\varepsilon$\\[16pt]"
            r"$\bs{$s$}=\left\lceil\dfrac{\bL{$L$}}{m-1}\right\rceil$ & the \bs{step} $m$ slots allow\\[22pt]"
            r"pages read $\le\bs{$s$}+\bL{$L$}+\bq{$q$}$ & \bs{$s$} = \bh{1 history page} + \bs{rounded down}\\[12pt]"
            r"$\ell_n=\bE{$(1-\alpha)^{n}\ell_0$}+\sum_{i=1}^{n}\alpha(1-\alpha)^{n-i}e_i$ & \bE{start error} + the signal itself\\[12pt]"
            r"$\bE{$(1-\alpha)^{n}$}\le\varepsilon$ at $n=\bL{$L$}\,P$ & after \bL{$L$ warm-up pages}: gives \bL{$L$} above"
            r"\end{tabular}", pt=18)


def b4_defs():
    tex_png("b4_defs", r"\color[HTML]{262626}\renewcommand{\arraystretch}{1.45}\begin{tabular}{@{}l@{}}"
                       r"$k$: page · $c(k)$: its start page · $\cq$: pages asked · $m$: slots · $P$: samples per page\\"
                       r"$\ell_n$: long average $n$ samples after the start · $\ell_0$: its start value · $e_i$: energy of sample $i$\\"
                       r"$\alpha=1/T$: update weight · $T$: time constant ($T_{\max}$: slowest) · $\varepsilon$: allowed state error"
                       r"\end{tabular}", pt=16)


def b29_decay():
    """B5 left. Intent: L is where the start error crosses ε. Start error left after n pages, (1 - 1/T_s)^(nP),
    for the slowest time constant T_s = 8,192 samples (4 pages); dashed lines: ε 0.05 and 0.005; marks at the first
    whole page below each (L = 12, 22). Analytic curve, no data."""
    import numpy as np
    plt.rcParams["axes.unicode_minus"] = False
    P, Ts = 2048, 8192
    n = np.arange(0, 31)
    err = (1 - 1 / Ts) ** (n * P)
    fig = plt.figure(figsize=(5.0, 3.4), dpi=300)
    ax = fig.add_axes([0.2, 0.22, 0.66, 0.72])
    ax.semilogy(n, err, color="#1F3081", lw=2, marker="o", ms=3.5)
    for eps, L in ((0.05, 12), (0.005, 22)):
        ax.axhline(eps, color="#8A6400", lw=1.2, ls="--")
        ax.text(30.6, eps, f"ε = {eps}", va="center", ha="left", fontsize=PT - 4, color="#8A6400")
        ax.plot([L], [(1 - 1 / Ts) ** (L * P)], marker="s", ms=9, mfc="none", mec="#1F3081", mew=1.8)
        ax.annotate(f"L = {L}", (L, (1 - 1 / Ts) ** (L * P)), xytext=(L + 0.8, (1 - 1 / Ts) ** (L * P) * 1.9),
                    fontsize=PT - 4, color="#1F3081", ha="left", weight="bold")
    ax.set_xlim(0, 30); ax.set_ylim(5e-4, 1.3)
    ax.set_yticks([1e-3, 1e-2, 1e-1, 1]); ax.set_yticklabels(["0.001", "0.01", "0.1", "1"]); ax.minorticks_off()
    ax.set_xlabel("Warm-up pages n", fontsize=PT - 4)
    ax.set_ylabel("Start error left", fontsize=PT - 4)
    ax.tick_params(labelsize=PT - 4)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    fig.savefig(MEDIA / "b29_decay.png", bbox_inches="tight", transparent=True)
    plt.close(fig)


def b29_eqs():
    """B5 right: the same derivation in three steps, the colors of B4 (L navy, start error amber)."""
    mac = (r"\newcommand{\bL}[1]{{\setlength{\fboxsep}{1.2pt}\colorbox[HTML]{D9DEF2}{\textcolor[HTML]{1F3081}{#1}}}}"
           r"\newcommand{\bE}[1]{{\setlength{\fboxsep}{1.2pt}\colorbox[HTML]{F6E8C3}{\textcolor[HTML]{8A6400}{#1}}}}")
    tex_png("b29_eqs", mac + r"\color[HTML]{262626}\renewcommand{\arraystretch}{1.3}\begin{tabular}{@{}l@{}}"
            r"\textbf{1.} Each sample keeps $1-\alpha$ of the \bE{start error}, $\alpha = 1/T_{\max}$\\[14pt]"
            r"\textbf{2.} After $n$ pages: \bE{$(1-\alpha)^{nP}$} $\approx \exp(-nP/T_{\max})$, one page $\times\,0.78$\\[14pt]"
            r"\textbf{3.} Below $\varepsilon$ once $n \ge \dfrac{T_{\max}}{P}\ln\dfrac{1}{\varepsilon}$, so "
            r"\bL{$L=\left\lceil\dfrac{T_{\max}}{P}\ln\dfrac{1}{\varepsilon}\right\rceil$}\\[18pt]"
            r"$T_{\max}=8{,}192$, $P=2{,}048$: \ $\varepsilon=0.005 \Rightarrow$ \bL{$L=\lceil 4\times5.30\rceil=22$}\\[6pt]"
            r"\hspace{4.95cm}$\varepsilon=0.05 \Rightarrow$ \bL{$L=\lceil 4\times3.00\rceil=12$}"
            r"\end{tabular}", pt=20)
    tex_png("b29_defs", r"\color[HTML]{262626}\renewcommand{\arraystretch}{1.45}\begin{tabular}{@{}l@{}}"
            r"$T_{\max}$: slowest time constant, in samples · $P$: samples per page · $\alpha$: update weight\\"
            r"$n$: pages since the cold start · $\varepsilon$: allowed start error · $L$: warm-up pages"
            r"\end{tabular}", pt=16)


def b7_state():
    """B8. Intent: which symbols of the update equations are the state. Yellow (as on slide 6): kept per run in a slot,
    32 bits each; grey: the filter window, one copy shared by all runs. Equations follow SPEC 02 3.6/3.7 (written in
    real numbers; the hardware uses shifts, 16 fraction bits)."""
    mac = (r"\newcommand{\st}[1]{{\setlength{\fboxsep}{1.2pt}\colorbox[HTML]{FFD966}{$#1$}}}"
           r"\newcommand{\sh}[1]{{\setlength{\fboxsep}{1.2pt}\colorbox[HTML]{E6E6E6}{$#1$}}}")
    tex_png("b7_state", mac + r"\color[HTML]{262626}\renewcommand{\arraystretch}{1.25}"
            r"\begin{tabular}{@{}l@{\qquad}l@{}}"
            r"$y_n=\sum_{j=0}^{15} h_j\,\sh{x_{n-j}}$ & filter: \sh{\text{last 15 samples}}, one window for all runs\\[10pt]"
            r"$\st{b_n}=\st{b_{n-1}}+\tfrac{1}{T_b}\bigl(y_n-\st{b_{n-1}}\bigr)$, \ $e_n=|y_n-b_n|$ & \st{\text{baseline}}: slot, 32 bit\\[10pt]"
            r"$\st{\ell_n}=\st{\ell_{n-1}}+\tfrac{1}{T_\ell}\bigl(e_n-\st{\ell_{n-1}}\bigr)$ & \st{\text{long average}}: slot, 32 bit\\[10pt]"
            r"$\st{a_n}=\st{a_{n-1}}+\tfrac{1}{T_a}\bigl(e_n-\st{a_{n-1}}\bigr)$ & \st{\text{short average}}: slot, 32 bit\\[10pt]"
            r"event if $a_n>k\,\ell_n$ \ (as on slide 6) & $k$, taps $h_j$, $T_b, T_\ell, T_a$, $L$, $s$: from the request"
            r"\end{tabular}", pt=20)


def b23_flow():
    """B15. Intent: what a page is carried in, stage by stage, and in what order (numbers). One BRAM (RAMB36,
    1,024 x 32 bit) holds exactly one 4 KB page; flash is read once per page by DMA; the statistics passes and the
    detection pass read the buffer; each filtered sample goes to every live slot (2 x 32-bit registers per run);
    events leave as 8-byte entries. Sources: isp_accel.v (pbuf, c_hist, rm_b, rm_s), defs.py, SPEC 02 3.6."""
    fig = plt.figure(figsize=(12.3, 2.75), dpi=300)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 12.3); ax.set_ylim(0, 2.75); ax.axis("off")
    bh = 0.8
    def stage(x, y, bw, n, title, holds, fill="white"):
        ax.add_patch(Rectangle((x, y), bw, bh, facecolor=fill, edgecolor=NAVY if fill != "white" else GREY, lw=1.2))
        ax.text(x + bw / 2, y + bh * 0.68, title, ha="center", va="center", fontsize=PT * 0.75, color=INK, fontweight="bold")
        ax.text(x + bw / 2, y + bh * 0.28, holds, ha="center", va="center", fontsize=PT * 0.62, color=INK)
        ax.text(x, y + bh + 0.14, n, ha="left", va="center", fontsize=PT * 0.7, color=NAVY, fontweight="bold")
    def arrow(x0, y0, x1, y1):
        ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.0))
    y1, y2 = 1.66, 0.28
    w1, g1 = 2.2, 0.3
    x1s = [0.05 + i * (w1 + g1) for i in range(5)]
    for x, n, ti, ho, f in zip(x1s, "12345", ("Flash page", "DMA", "Page buffer", "Passes 1, 2", "Firmware"),
                               ("4 KB, 2,048 samples", "flash port, not the bus", "1 BRAM holds 1 page",
                                "start pages only", "start state of a run"),
                               ("white", "white", LIGHT, LIGHT, "white")):
        stage(x, y1, w1, n, ti, ho, f)
    for a, b in zip(x1s, x1s[1:]):
        arrow(a + w1, y1 + bh / 2, b, y1 + bh / 2)
    w2, g2 = 1.82, 0.264
    x2s = [0.05 + i * (w2 + g2) for i in range(6)]
    for x, n, ti, ho, f in zip(x2s, ("6", "7", "8", "9", "10", "11"),
                               ("Pass 3", "FIR window", "Slots (m = 3)", "Event rule", "Event list", "Link"),
                               ("replays buffer", "16 taps", "2~3 x 32 bit per run", "vs threshold",
                                "8 B per event", "SBD, 340 B max"),
                               (LIGHT, LIGHT, LIGHT, LIGHT, "white", "white")):
        stage(x, y2, w2, n, ti, ho, f)
    for a, b in zip(x2s, x2s[1:]):
        arrow(a + w2, y2 + bh / 2, b, y2 + bh / 2)
    arrow(x1s[2] + w1 * 0.3, y1, x2s[0] + w2 * 0.7, y2 + bh)
    ax.text(1.3, 1.38, "same page, no flash read", ha="center", va="center",
            fontsize=PT * 0.6, color=GREY)
    arrow(x1s[4] + w1 * 0.3, y1, x2s[2] + w2 * 0.6, y2 + bh)
    ax.text(11.15, 1.38, "loads a slot when a run starts", ha="center", va="center",
            fontsize=PT * 0.6, color=GREY)
    ax.text(12.25, 0.1, "shaded: datapath (hardware)", ha="right", va="center",
            fontsize=PT * 0.6, color=GREY)
    fig.savefig(MEDIA / "b23_flow.png", dpi=300, transparent=True)
    plt.close(fig)


def s07_eq():
    tex_png("s07_eq", r"$c(k)=\cs\left\lfloor\dfrac{k-\cL}{\cs}\right\rfloor,\qquad "
                      r"\cL=\left\lceil\dfrac{T_{\max}}{P}\,\ln\dfrac{1}{\varepsilon}\right\rceil,\qquad "
                      r"\cs=\left\lceil\dfrac{\cL}{m-1}\right\rceil$", pt=22)


# ------------------------------------------------------------------ S08 (xelatex)
def s08():
    """S08: the general bound, typeset in the deck font (text) with math symbols, after the example."""
    tex_png("s08_bound", r"\color[HTML]{262626}In general:\quad \textbf{pages read} $\le "
                         r"\cs+\cL+\cq$",
                         pt=22)  # same order and colours as the S08 cells (s, L, q)


def s19():
    """Intent: a recursive trigger carries its state (a, l) from sample to sample, so where it starts changes its events.
    Real record: sea-floor pressure (Gorda GB220, HDH, 21 Feb 2014) with a ComCat M3.1 earthquake (09:03:02 UTC).
    The recursion on the slide, exactly: e_n = y_n^2 (3-15 Hz), a_n = a_{n-1} + (e_n - a_{n-1})/T_a, T_a = 100 samples
    (1 s); l_n likewise with T_l = 3000 (30 s); event when a_n/l_n > k = 4. Warm: started at 09:00 from the mean energy
    of the first 30 s. Cold: started at 180 s with a = l = that sample's energy."""
    import sys
    from datetime import datetime, timezone
    from scipy.signal import butter, sosfiltfilt
    sys.path.insert(0, str(ROOT / "host" / "exp2"))
    import seis
    t0 = datetime(2014, 2, 21, 9, 0, 0, tzinfo=timezone.utc)
    x, m = seis.grid([str(ROOT / "host/realdata/obsP_obs_gorda/GB220_HDH_20140221.mseed")], t0, 300, 100.0)
    assert m.mean() > 0.99
    y = sosfiltfilt(butter(4, [3, 15], "bandpass", fs=100, output="sos"), x - x.mean())
    e = y * y

    def run(i0, init):
        a = np.full(len(e), np.nan)
        b = np.full(len(e), np.nan)
        a[i0] = b[i0] = init
        for i in range(i0 + 1, len(e)):
            a[i] = a[i - 1] + (e[i] - a[i - 1]) / 100
            b[i] = b[i - 1] + (e[i] - b[i - 1]) / 3000
        return a / b
    warm, cold = run(0, e[:3000].mean()), run(18000, e[18000])
    k, ts = 4.0, np.arange(len(e)) / 100
    sl = (ts >= 165) & (ts <= 240)
    fig = plt.figure(figsize=(12.3, 2.85), dpi=300)
    a1 = fig.add_axes([0.1, 0.68, 0.62, 0.3])
    a2 = fig.add_axes([0.1, 0.24, 0.62, 0.42], sharex=a1)
    a1.plot(ts[sl], y[sl] / np.abs(y[sl]).max(), color=INK, lw=0.6)
    a1.set_yticks([])
    a1.set_ylabel("Pressure", fontsize=PT)
    a2.plot(ts[sl], warm[sl], color=NAVY, lw=1.8)
    a2.plot(ts[sl], cold[sl], color=RED, lw=1.8, linestyle=(0, (4, 2)))
    a2.axhline(k, color=GREY, lw=1.2, linestyle=(0, (2, 2)))
    a2.set_yscale("log")
    a2.set_ylim(0.4, 50)
    a2.set_ylabel(r"$a\,/\,\ell$", fontsize=PT)
    a2.set_xlabel("Seconds after 09:00 UTC", fontsize=PT)
    for ax in (a1, a2):
        ax.tick_params(labelsize=PT, direction="in", top=True, right=True)
        for s in ax.spines.values():
            s.set_linewidth(1.2)
    plt.setp(a1.get_xticklabels(), visible=False)
    i_f = 18000 + int(np.argmax(cold[18000:] > k))
    a2.annotate("false event", xy=(ts[i_f], cold[i_f]), xytext=(166, 20), fontsize=PT, color=RED, fontweight="bold",
                arrowprops=dict(arrowstyle="-|>", color=RED, lw=2, mutation_scale=16))
    a2.plot([ts[i_f]], [cold[i_f]], "o", ms=9, mfc="none", mec=RED, mew=2)
    i_q = 16500 + int(np.argmax(warm[16500:] > k))
    a2.text(ts[i_q] - 1, 25, "quake", fontsize=PT, color=NAVY, fontweight="bold", ha="right", va="center")
    a2.set_yticks([1, 4])
    a2.set_yticklabels(["1", "k = 4"])
    a2.minorticks_off()
    fig.text(0.74, 0.8, "Earthquake, M3.1", fontsize=PT, color=INK, va="center")
    fig.text(0.74, 0.55, "Warmed up from 09:00:", fontsize=PT, color=NAVY, va="center")
    fig.text(0.76, 0.44, "one event, the quake", fontsize=PT, color=NAVY, va="center")
    fig.text(0.74, 0.3, "Started cold at 180 s:", fontsize=PT, color=RED, va="center")
    fig.text(0.76, 0.19, "a false event first", fontsize=PT, color=RED, va="center")
    fig.savefig(MEDIA / "s19_background.png", dpi=300, transparent=True)
    plt.close(fig)
    print("S19 cold first > k at", ts[18000 + np.argmax(cold[18000:] > k)], "warm first > k after 165 s at",
          ts[16500 + np.argmax(warm[16500:] > k)])



# ------------------------------------------------------------------ S20
def s20():
    """Intent: the two closest prior fixes split one long run (blocks with warm-up; blocks handing on the state), but a
    float's queries start anywhere and overlap. One row each, a caption under each row, a legend for every mark.
    Units are inches on the slide (12.3 x 3.9)."""
    fig = plt.figure(figsize=(12.3, 4.15), dpi=300)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 12.3)
    ax.set_ylim(-0.15, 4.0)
    ax.axis("off")
    x0, w, h, n = 3.35, 0.7, 0.4, 12
    gap = 0.18
    X = lambda p: x0 + p * w + (min(p, 11) // 4) * gap + (0 if p < 12 else 0)  # noqa: E731
    rows = [("Warm-up blocks", "Belletti 2015", 2.9, "Each block first warms up on the 2 pages before it"),
            ("Carried state", "Nehab 2011", 1.68, "Each block starts from where the block before it ended"),
            ("A float's queries", "our setting", 0.38, "Each red line is a query: any start, overlapping, not on block edges")]
    for name, ref, y, cap in rows:
        ax.text(3.15, y + h / 2 + 0.1, name, ha="right", va="center", fontsize=PT, color=INK, fontweight="bold")
        ax.text(3.15, y + h / 2 - 0.25, ref, ha="right", va="center", fontsize=PT * 0.75, color=INK)
        shade = name != "A float's queries"
        for p in range(n):
            ax.add_patch(Rectangle((X(p), y), w * 0.92, h, facecolor=LIGHT if shade else "white",
                                   edgecolor=GREY, lw=1.0))
            ax.text(X(p) + w * 0.46, y + h / 2, str(p), ha="center", va="center", fontsize=PT * 0.7, color=INK)
        ax.text(x0, y - 0.3, cap, ha="left", va="center", fontsize=PT, color=INK)
    y = 2.9                                    # warm-up brackets: 2 pages before blocks starting at 4 and 8
    for b0 in (4, 8):
        ax.plot([X(b0 - 2), X(b0) - 0.06], [y + h + 0.16] * 2, color=NAVY, lw=2.2, linestyle=(0, (3, 2)))
        ax.plot([X(b0 - 2)] * 2, [y + h + 0.06, y + h + 0.26], color=NAVY, lw=2.2)
    y = 1.68                                   # carried state arrows from the last page of a block to the next
    for b0 in (4, 8):
        ax.add_patch(FancyArrowPatch((X(b0 - 1) + 0.3, y + h + 0.02), (X(b0) + 0.3, y + h + 0.02), arrowstyle="-|>",
                                     mutation_scale=14, color=NAVY, lw=2.2, connectionstyle="arc3,rad=-0.8"))
    y = 0.38                                   # queries: red bars at different pages and heights
    for (q0, q1), lv in (((5, 6), 0), ((6, 9), 1), ((9, 10), 0), ((2, 3), 1)):
        yy = y + h + 0.08 + 0.18 * lv
        ax.plot([X(q0), X(q1) + w * 0.92], [yy, yy], color=RED, lw=2.6, solid_capstyle="butt")
    # legend: every mark used above
    yl = 3.8
    for i in range(4):
        ax.add_patch(Rectangle((0.2 + i * 0.16, yl - 0.11), 0.14, 0.22, facecolor=LIGHT, edgecolor=GREY, lw=0.8))
    ax.text(0.92, yl, "block of 4 pages, run on its own", ha="left", va="center", fontsize=PT * 0.85, color=INK)
    ax.plot([4.75, 5.35], [yl, yl], color=NAVY, lw=2.2, linestyle=(0, (3, 2)))
    ax.plot([4.75, 4.75], [yl - 0.11, yl + 0.11], color=NAVY, lw=2.2)
    ax.text(5.45, yl, "warm-up: run, report nothing", ha="left", va="center", fontsize=PT * 0.85, color=INK)
    ax.add_patch(FancyArrowPatch((8.95, yl - 0.08), (9.5, yl - 0.08), arrowstyle="-|>", mutation_scale=14, color=NAVY,
                                 lw=2.2, connectionstyle="arc3,rad=-0.8"))
    ax.text(9.6, yl, r"state ($a$, $\ell$) handed on", ha="left", va="center", fontsize=PT * 0.85, color=INK)
    fig.savefig(MEDIA / "s20_prior.png", dpi=300, transparent=True)
    plt.close(fig)



# ------------------------------------------------------------------ S11 (evaluation, numbers from results/X151_pressure_j_tele.md)
def s11():
    """Event agreement J (median, whisker to min over 27 settings) per deployment, eps 0.005 and 0.05; 20 pressure channels."""
    import re
    txt = (ROOT / "results" / "X151_pressure_j_tele.md").read_text()
    names = {"X116b": "Cascadia\n2013", "X120": "Alaska\nJul 2018", "X123": "Gorda\n2014", "X129bw1": "Alaska\nAug 2018"}
    rows = {}
    for dep, eps, med, mn in re.findall(r"^\| (\w+) \| (0\.0+5) \| 27 \| ([0-9.]+) \| ([0-9.]+) \|", txt, re.M):
        rows[(dep, eps)] = (float(med), float(mn))
    assert len(rows) == 8
    import sys, pandas as pd                    # moored hydrophones, eps 0.005: X153 window + three X154 blocks (84 days)
    sys.path.insert(0, str(ROOT / "host" / "exp2"))
    import x137
    nrs = {}
    for st in ("NRS02", "NRS04"):
        fs = [ROOT / "results" / "x153" / f"X131_rows_{st}_e0.005.jsonl"] + \
             [ROOT / "results" / "x154" / f"X131_rows_{st}b{i}_e0.005.jsonl" for i in (1, 2, 3)]
        g = pd.concat([x137.jtab(f)[1] for f in fs])
        nrs[st] = (float(g.J.median()), float(g.J.min()))
    fig = plt.figure(figsize=(8.0, 3.75), dpi=300)
    ax = fig.add_axes([0.17, 0.36, 0.8, 0.6])
    for j, (eps, c, lab, dx) in enumerate((("0.005", NAVY, "ε 0.005", -0.12), ("0.05", GREY, "ε 0.05", 0.12))):
        for i, dep in enumerate(names):
            med, mn = rows[(dep, eps)]
            ax.plot([i + dx] * 2, [mn, med], color=c, lw=2)
            ax.plot(i + dx, med, "o", color=c, ms=10)
            ax.plot(i + dx, mn, "_", color=c, ms=14, mew=2)
    for i, st in enumerate(nrs):
        med, mn = nrs[st]
        x = 4.3 + i
        ax.plot([x - 0.12] * 2, [mn, med], color=NAVY, lw=2)
        ax.plot(x - 0.12, med, "o", color=NAVY, ms=10)
        ax.plot(x - 0.12, mn, "_", color=NAVY, ms=14, mew=2)
    ax.axvline(3.65, color=GREY, lw=1)
    ax.text(1.1, 0.94, "sea-floor pressure", ha="center", va="center", fontsize=PT * 0.85, color=INK)
    ax.text(4.8, 0.94, "moored\nhydrophone\n84 days", ha="center", va="center", fontsize=PT * 0.85, color=INK)
    ax.axhline(0.99, color=GREY, lw=1, linestyle=(0, (2, 2)))
    ax.set_xticks([0, 1, 2, 3, 4.3, 5.3])
    ax.set_xticklabels(list(names.values()) + ["NRS02", "NRS04"], fontsize=PT)
    ax.set_ylim(0.9, 1.003)
    ax.set_yticks([0.90, 0.95, 1.00])
    ax.set_ylabel("Agreement J", fontsize=PT)
    ax.set_xlabel("dot: median over settings · bar: down to the lowest", fontsize=PT * 0.85, color=INK)
    ax.tick_params(axis="y", labelsize=PT, direction="in", right=True)
    ax.tick_params(axis="x", direction="in", top=True)
    ax.set_xlim(-0.5, 5.8)
    ax.text(5.75, 0.9885, "0.99", ha="right", va="top", fontsize=PT * 0.8, color=INK)
    for s in ax.spines.values():
        s.set_linewidth(1.2)
    fig.savefig(MEDIA / "s11_agree.png", dpi=300, transparent=True)
    plt.close(fig)



# ------------------------------------------------------------------ S08 right (results/X85_slots_pareto.md, q = 64, L = 3)
def s08_slots():
    """Intent: one slot re-warms every page (4x the asked pages); two already reach the bound, more only cost logic."""
    m = [1, 2, 3, 4]
    reads = [256, 69, 68, 67]
    lut = [3708, 4447, 4876, 5515]
    fig = plt.figure(figsize=(5.9, 3.7), dpi=300)
    ax = fig.add_axes([0.2, 0.25, 0.77, 0.72])
    ax.bar(m, reads, width=0.6, color=[GREY, NAVY, GREY, GREY])
    for x, r, l in zip(m, reads, lut):
        ax.text(x, r + 6, f"{r}", ha="center", va="bottom", fontsize=PT, color=INK)
        ax.text(x, 20, f"{l / 1000:.1f}k", ha="center", va="center", fontsize=PT * 0.8, color="white")
    ax.axhline(64, color=INK, lw=1.2, linestyle=(0, (2, 2)))
    ax.set_xticks(m)
    ax.set_ylim(0, 300)
    ax.set_yticks([0, 64, 200, 300])
    ax.set_xlabel("Slots m (bar text: LUT)", fontsize=PT)
    ax.set_ylabel("Pages read", fontsize=PT)
    ax.tick_params(labelsize=PT, direction="in", top=False, right=True)
    for s in ax.spines.values():
        s.set_linewidth(1.2)
    fig.savefig(MEDIA / "s08_slots.png", dpi=300, transparent=True)
    plt.close(fig)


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
            ax.add_patch(Rectangle((a, y + 0.18), b - a, 0.64, facecolor=TERM["L"], edgecolor="white", lw=1.0, clip_on=True))
        a, b = max(c + L, p0), min(last + 1, p1)
        if b > a:
            ax.add_patch(Rectangle((a, y + 0.18), b - a, 0.64, facecolor=TERM["s"], edgecolor="white", lw=1.0, clip_on=True))
        if p0 <= c < p1:
            ax.plot(c, y + 0.82, marker="v", color=INK, ms=11, zorder=5)
    assert alive13 == [8, 10, 12], alive13
    ax.plot([13.5, 13.5], [0, m], color=INK, lw=1.8, linestyle=(0, (3, 2)), zorder=6)
    ax.text(13.7, m + 0.12, "page 13: 3 runs at once", color=INK, fontsize=PT * 0.85, va="bottom",
            fontweight="bold")
    ax.set_xlim(p0, p1); ax.set_ylim(0, m)
    ax.set_yticks([m - 0.5 - i for i in range(m)]); ax.set_yticklabels([f"{i}" for i in range(m)], fontsize=PT)
    ax.set_xticks(range(p0, p1 + 1, 2)); ax.tick_params(labelsize=PT, direction="in", top=True, right=True)
    ax.set_xlabel("Page  (L = 4, s = 2, as on slide 10)", fontsize=PT); ax.set_ylabel("Slot", fontsize=PT)
    for sp in ax.spines.values():
        sp.set_linewidth(1.2)
    fig.text(0.02, 0.985, "Each run lives L + s = 6 pages: 4 to warm up, 2 to answer;", color=INK, fontsize=PT, va="top")
    fig.text(0.02, 0.905, "new run every s = 2 pages (pipeline) → 6 / 2 = 3 slots", color=INK, fontsize=PT, va="top",
             fontweight="bold")
    y2 = 0.79
    fig.text(0.02, y2, "■", color=TERM["L"], fontsize=PT, va="top")
    fig.text(0.06, y2, "warming up (L)", color=TERM["L"], fontsize=PT * 0.85, va="top")
    fig.text(0.31, y2, "■", color=TERM["s"], fontsize=PT, va="top")
    fig.text(0.35, y2, "answering (s)", color=TERM["s"], fontsize=PT * 0.85, va="top")
    fig.text(0.60, y2, "▼", color=INK, fontsize=PT, va="top")
    fig.text(0.64, y2, "firmware loads a slot", color=INK, fontsize=PT * 0.85, va="top")
    fig.savefig(MEDIA / "s21_slots.png", dpi=300, transparent=True)
    plt.close(fig)


if __name__ == "__main__":
    s06(); s02(); s07(); s07_steps(); s08_example(); s07_eq(); s19_eq(); s19_top(); b23_defs(); b4_warm(); b4_eqs(); b4_defs(); b23_flow(); b7_state(); b29_decay(); b29_eqs(); s08(); s08_slots(); s19(); s20(); s11(); s21_slots()
    print(MEDIA)
