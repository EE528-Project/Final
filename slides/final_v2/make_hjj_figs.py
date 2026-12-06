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
    """Intent: what is ours is the map from a page to its warm-up start, c(k), fixed by the page alone; two queries that
    both contain page 8 use the same start (4). Warming up on earlier pages before reporting is prior work (S20), so it
    is not drawn here. Rows: queries, page k, its start c(k) (pairs share one start: the start step s = 2)."""
    L, s = 4, 2
    c = lambda k: s * ((k - L) // s)  # noqa: E731
    fig = plt.figure(figsize=(12.3, 3.35), dpi=300)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 12.3)
    ax.set_ylim(0.1, 3.45)
    ax.axis("off")
    x0, w, h = 2.7, 0.85, 0.5
    X = lambda k: x0 + (k - 4) * w  # noqa: E731
    ya, yb = 1.75, 0.9
    ax.text(x0 - 0.2, ya + h / 2, "page k", ha="right", va="center", fontsize=PT, color=INK, fontweight="bold")
    ax.text(x0 - 0.2, yb + h / 2, "starts at c(k)", ha="right", va="center", fontsize=PT, color=INK, fontweight="bold")
    for k in range(4, 14):
        hi = k == 8
        ax.add_patch(Rectangle((X(k), ya), w * 0.92, h, facecolor=LIGHT if hi else "white",
                               edgecolor=NAVY if hi else GREY, lw=2.4 if hi else 1.0))
        ax.text(X(k) + w * 0.46, ya + h / 2, str(k), ha="center", va="center", fontsize=PT * 0.85, color=INK)
    for k in range(4, 14, 2):                    # one start per pair of pages: start step s = 2
        hi = k == 8
        ax.add_patch(Rectangle((X(k), yb), 2 * w - 0.07, h, facecolor=LIGHT if hi else "white",
                               edgecolor=NAVY if hi else GREY, lw=2.4 if hi else 1.0))
        ax.text(X(k) + w - 0.035, yb + h / 2, str(c(k)), ha="center", va="center", fontsize=PT * 0.85, color=INK,
                fontweight="bold" if hi else "normal")
    for name, (p0, p1), y in (("Query 1", (6, 9), 3.15), ("Query 2", (8, 13), 2.65)):
        ax.plot([X(p0), X(p1) + w * 0.92], [y, y], color=INK, lw=2.4)
        for xx in (X(p0), X(p1) + w * 0.92):
            ax.plot([xx, xx], [y - 0.12, y + 0.12], color=INK, lw=2.4)
        ax.text(X(p0) - 0.15, y, f"{name}: pages {p0}~{p1}", ha="right", va="center", fontsize=PT, color=INK)
    ax.text(6.15, 0.35, f"c(k): back L = {L} pages, then down to a start (one every s = {s} pages), "
                        f"so each page warms up {L}~{L + s - 1} pages",
            ha="center", va="center", fontsize=PT * 0.85, color=INK)
    fig.savefig(MEDIA / "s07_schedule.png", dpi=300, transparent=True)
    plt.close(fig)
    assert c(8) == 4 and c(9) == 4 and c(6) == 2


def s07_why():
    """Intent: why the rule has its two parts. Left: a cold start's state error shrinks page by page and is below
    epsilon after L pages (Prop. 1), so each page warms up L pages back. Right: if every page had its own start (s = 1),
    L + 1 runs would be alive at once (one state slot each); sharing a start per s pages leaves ceil((L+s)/s) <= m runs
    (Prop. 2). Same L = 4, s = 2, m = 3 as the figure above; schematic."""
    L = 4
    fig = plt.figure(figsize=(12.3, 1.75), dpi=300)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 12.3)
    ax.set_ylim(0, 1.75)
    ax.axis("off")
    # left: error fading over the warm-up
    ax.text(0.3, 1.55, "Why back L pages?", fontsize=PT, color=INK, fontweight="bold", va="center")
    w, h, y = 0.62, 0.42, 0.72
    for i in range(L + 2):
        warm = i < L
        ax.add_patch(Rectangle((0.3 + i * w, y), w * 0.9, h, facecolor=RED if warm else LIGHT,
                               alpha=(0.85 * 0.5 ** i) if warm else 1.0, edgecolor=GREY if warm else NAVY,
                               lw=1.0 if warm else 1.8))
    ax.annotate("", xy=(0.3 + L * w - 0.05, y - 0.12), xytext=(0.3, y - 0.12),
                arrowprops=dict(arrowstyle="<->", color=INK, lw=1.4))
    ax.text(0.3, y - 0.34, "L pages: the error shrinks every page", ha="left", va="center",
            fontsize=PT * 0.8, color=INK)
    ax.text(0.3 + L * w + w * 0.9 + 0.12, y + h + 0.17, r"below $\varepsilon$", ha="left", va="center", fontsize=PT * 0.8,
            color=NAVY, fontweight="bold")
    ax.text(0.3 + (L + 2) * w + 0.1, y + h / 2, "answers", ha="left", va="center", fontsize=PT * 0.8, color=NAVY)
    ax.text(0.3, y + h + 0.17, "cold start", ha="left", va="center", fontsize=PT * 0.8, color=RED)
    # right: runs alive at once, without and with a shared start
    ax.plot([6.15, 6.15], [0.1, 1.65], color=GREY, lw=0.8)
    ax.text(6.4, 1.55, "Why a step of s?", fontsize=PT, color=INK, fontweight="bold", va="center")
    pw = 0.2
    for x0, s, lab in ((6.4, 1, "start every page"), (9.4, 2, "start every s = 2 pages")):
        starts = [c for c in range(0, 9, s) if c + L + s - 1 >= 8]   # runs alive at page 8
        X = lambda p: x0 + (p - 3) * pw  # noqa: E731
        bh = 0.62 / len(starts)
        for i, c in enumerate(starts):
            yy = 0.48 + i * bh
            ax.add_patch(Rectangle((X(c), yy), (L + s) * pw - 0.02, bh * 0.75, facecolor=NAVY, edgecolor="none"))
        ax.plot([X(8) + pw / 2] * 2, [0.42, 1.14], color=RED, lw=1.6, linestyle=(0, (2, 1.5)))
        ax.text(x0, 1.24, f"{lab}:", fontsize=PT * 0.8, color=INK, va="center")
        ax.text(X(8) + pw / 2, 0.24, f"{len(starts)} runs = {len(starts)} saved states", ha="center", va="center", fontsize=PT * 0.8,
                color=INK, fontweight="bold" if s == 2 else "normal")
    fig.savefig(MEDIA / "s07_why.png", dpi=300, transparent=True)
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
            ("Carried state", "Nehab 2011", 1.68, "Each block starts from the state the block before ended with"),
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
    """Intent: one saved state re-warms every page (4x the asked pages); two already reach the bound, more only cost logic."""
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
    ax.set_xlabel("Saved states m (bar text: LUT)", fontsize=PT)
    ax.set_ylabel("Pages read", fontsize=PT)
    ax.tick_params(labelsize=PT, direction="in", top=False, right=True)
    for s in ax.spines.values():
        s.set_linewidth(1.2)
    fig.savefig(MEDIA / "s08_slots.png", dpi=300, transparent=True)
    plt.close(fig)


def s21_slots():
    """Intent: in hardware each run keeps its own state slot across pages (keep bit); firmware loads a slot only when a
    run starts, and the slot is free again before it is reused. Same example as S07: L = 4, s = 2, m = 3; pages 8-24
    (away from the record's first page)."""
    L, s, m, p0, p1 = 4, 2, 3, 8, 24
    fig = plt.figure(figsize=(7.8, 3.7), dpi=300)
    ax = fig.add_axes([0.13, 0.25, 0.85, 0.5])
    for c in range(0, p1, s):
        last = c + L + s - 1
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
    ax.set_xlim(p0, p1); ax.set_ylim(0, m)
    ax.set_yticks([m - 0.5 - i for i in range(m)]); ax.set_yticklabels([f"{i}" for i in range(m)], fontsize=PT)
    ax.set_xticks(range(p0, p1 + 1, 2)); ax.tick_params(labelsize=PT, direction="in", top=True, right=True)
    ax.set_xlabel("Page  (L = 4, s = 2, m = 3, as on S07)", fontsize=PT); ax.set_ylabel("State slot", fontsize=PT)
    for sp in ax.spines.values():
        sp.set_linewidth(1.2)
    y1, y2 = 0.985, 0.88
    fig.text(0.13, y1, "\u25bc", color=RED, fontsize=PT, va="top")
    fig.text(0.17, y1, "firmware loads a start state; otherwise the slot keeps it", color=INK, fontsize=PT * 0.85, va="top")
    fig.text(0.13, y2, "\u25a0", color=LIGHT, fontsize=PT, va="top")
    fig.text(0.17, y2, "warming up", color=INK, fontsize=PT * 0.85, va="top")
    fig.text(0.45, y2, "\u25a0", color=NAVY, fontsize=PT, va="top")
    fig.text(0.49, y2, "answering its pages", color=INK, fontsize=PT * 0.85, va="top")
    fig.savefig(MEDIA / "s21_slots.png", dpi=300, transparent=True)
    plt.close(fig)


if __name__ == "__main__":
    s06(); s02(); s07(); s07_why(); s07_eq(); s19_eq(); s19_top(); b23_defs(); s08(); s08_slots(); s19(); s20(); s11(); s21_slots()
    print(MEDIA)
