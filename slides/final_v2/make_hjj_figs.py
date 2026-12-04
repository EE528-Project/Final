"""Figures for the HJJ part (S06, S02, S07, S08), drawn at the size placed on the slide, Malgun Gothic 20 pt.

    python3 slides/final_v2/make_hjj_figs.py   -> media/s06_start.png, s02_reads.png, s07_schedule.png, s08_bound.png

S06  schematic: one page, two overlapping requests that start at different pages, and the midnight restart
S02  measured: pages read per lookup, fixed start vs restart at midnight (results/X150_rows.jsonl, all 276 rows)
S07  schematic: the fixed-start schedule c(k) = s*floor((k-L)/s) with L = 4, s = 2; two queries share each page's start
S08  the read bound as a xelatex image
S20  background: the two closest prior fixes (Belletti 2015 warm-up blocks, Nehab 2011 carried state) vs a float's queries\nS11  evaluation: agreement J per deployment at ε 0.005 / 0.05 (results/X151_pressure_j_tele.md)\nS19  background on real data: STA/LTA on a sea-floor pressure channel, warmed up vs started cold (Gorda GB220, 21 Feb 2014)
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
    ax.text(-0.3, 0.47, "pages", ha="right", va="center", fontsize=PT, color=GREY)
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
    ax.set_xlabel("dot: one lookup · line: median", fontsize=PT, color=GREY)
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
    """Intent: two queries that start at different pages both warm page 8 up from page 4, so page 8 gets the same state
    and the same events. Filled = pages the query asks (events reported); bracket = page 8's warm-up (state only)."""
    L, s = 4, 2
    c = lambda k: s * ((k - L) // s)  # noqa: E731
    fig = plt.figure(figsize=(12.3, 3.75), dpi=300)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 12.3)
    ax.set_ylim(0, 3.75)
    ax.axis("off")
    x0, w, h = 1.95, 0.6, 0.5
    X = lambda p: x0 + p * w  # noqa: E731
    # legend
    ax.add_patch(Rectangle((0.3, 3.32), 0.5, 0.3, facecolor=LIGHT, edgecolor=NAVY, lw=1.4))
    ax.text(0.95, 3.47, "asked: reports events", ha="left", va="center", fontsize=PT, color=INK)
    ax.plot([5.3, 6.1], [3.47, 3.47], color=NAVY, lw=2.4, linestyle=(0, (3, 2)))
    ax.plot([5.3, 5.3], [3.35, 3.59], color=NAVY, lw=2.4)
    ax.text(6.25, 3.47, "warm-up of page 8: state only", ha="left", va="center", fontsize=PT, color=INK)
    for name, ask, y in (("Query 1", (6, 9), 1.95), ("Query 2", (8, 13), 0.45)):
        ax.text(x0 - 0.2, y + h / 2 + 0.14, name, ha="right", va="center", fontsize=PT, color=INK, fontweight="bold")
        ax.text(x0 - 0.2, y + h / 2 - 0.22, f"asks {ask[0]}~{ask[1]}", ha="right", va="center", fontsize=PT * 0.8,
                color=GREY)
        for p in range(14):
            on = ask[0] <= p <= ask[1]
            ax.add_patch(Rectangle((X(p), y), w * 0.9, h, facecolor=LIGHT if on else "white",
                                   edgecolor=NAVY if p == 8 else (NAVY if on else GREY), lw=2.4 if p == 8 else 1.0))
            ax.text(X(p) + w * 0.45, y + h / 2, str(p), ha="center", va="center", fontsize=PT * 0.75, color=INK)
        yb = y + h + 0.2
        ax.plot([X(c(8)), X(8) - 0.05], [yb, yb], color=NAVY, lw=2.4, linestyle=(0, (3, 2)))
        ax.plot([X(c(8))] * 2, [yb - 0.12, yb + 0.12], color=NAVY, lw=2.4)
    ax.text(X(14) + 0.1, 1.55, "same start,", ha="left", va="center", fontsize=PT, color=NAVY, fontweight="bold")
    ax.text(X(14) + 0.1, 1.2, "same events", ha="left", va="center", fontsize=PT, color=NAVY, fontweight="bold")
    ax.text(X(14) + 0.1, 0.85, "on page 8", ha="left", va="center", fontsize=PT, color=NAVY, fontweight="bold")
    fig.savefig(MEDIA / "s07_schedule.png", dpi=300, transparent=True)
    plt.close(fig)
    assert c(8) == 4 and c(9) == 4 and c(6) == 2


# ------------------------------------------------------------------ xelatex formulas
def tex_png(name, body, pt=24):
    """Formula as an image (deck rule: every formula is typeset with xelatex, never typed as slide text)."""
    tex = (r"\documentclass[border=2pt]{standalone}\usepackage{amsmath}\begin{document}"
           + rf"\fontsize{{{pt}}}{{{int(pt * 1.2)}}}\selectfont " + body + r"\end{document}")
    with tempfile.TemporaryDirectory() as d:
        Path(d, "b.tex").write_text(tex)
        subprocess.run(["xelatex", "-interaction=batchmode", "b.tex"], cwd=d, check=True, stdout=subprocess.DEVNULL)
        subprocess.run(["pdftocairo", "-png", "-r", "600", "-transp", "-singlefile", "b.pdf", str(MEDIA / name)],
                       cwd=d, check=True)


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
    """Background on real data: a sea-floor pressure channel (Gorda GB220, HDH, 21 Feb 2014) with a ComCat M3.1
    earthquake (09:03:02 UTC, 25 km SW of Scotia). STA/LTA on 3-15 Hz energy, STA 1 s, LTA 30 s (recursive), k = 4.
    A run warmed up from 09:00 finds the P arrival; a run started cold at 09:03:00 fires a false event at its start."""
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
    fig = plt.figure(figsize=(12.3, 3.8), dpi=300)
    a1 = fig.add_axes([0.1, 0.62, 0.62, 0.34])
    a2 = fig.add_axes([0.1, 0.2, 0.62, 0.38], sharex=a1)
    a1.plot(ts[sl], y[sl] / np.abs(y[sl]).max(), color=INK, lw=0.6)
    a1.set_yticks([])
    a1.set_ylabel("Pressure", fontsize=PT)
    a2.plot(ts[sl], warm[sl], color=NAVY, lw=1.8)
    a2.plot(ts[sl], cold[sl], color=RED, lw=1.8, linestyle=(0, (4, 2)))
    a2.axhline(k, color=GREY, lw=1.2, linestyle=(0, (2, 2)))
    a2.set_yscale("log")
    a2.set_ylim(0.3, 60)
    a2.set_ylabel("STA/LTA", fontsize=PT)
    a2.set_xlabel("Seconds after 09:00 UTC", fontsize=PT)
    for ax in (a1, a2):
        ax.tick_params(labelsize=PT, direction="in", top=True, right=True)
        for s in ax.spines.values():
            s.set_linewidth(1.2)
    plt.setp(a1.get_xticklabels(), visible=False)
    i_f = 18000 + int(np.argmax(cold[18000:] > k))
    a2.annotate("false event", xy=(ts[i_f], cold[i_f]), xytext=(168, 22), fontsize=PT, color=RED, fontweight="bold",
                arrowprops=dict(arrowstyle="-|>", color=RED, lw=2, mutation_scale=16))
    a2.plot([ts[i_f]], [cold[i_f]], "o", ms=9, mfc="none", mec=RED, mew=2)
    i_q = 16500 + int(np.argmax(warm[16500:] > k))
    a2.text(ts[i_q] - 1, 32, "quake", fontsize=PT, color=NAVY, fontweight="bold", ha="right", va="center")
    a2.set_yticks([1, 4, 10])
    a2.set_yticklabels(["1", "k = 4", "10"])
    fig.text(0.74, 0.86, "Earthquake, M3.1", fontsize=PT, color=INK, va="center")
    fig.text(0.74, 0.5, "Warmed up from 09:00:", fontsize=PT, color=NAVY, va="center")
    fig.text(0.76, 0.41, "one event, the quake", fontsize=PT, color=NAVY, va="center")
    fig.text(0.74, 0.29, "Started cold at 180 s:", fontsize=PT, color=RED, va="center")
    fig.text(0.76, 0.2, "a false event at once", fontsize=PT, color=RED, va="center")
    fig.savefig(MEDIA / "s19_background.png", dpi=300, transparent=True)
    plt.close(fig)
    print("S19 cold first > k at", ts[18000 + np.argmax(cold[18000:] > k)], "warm first > k after 165 s at",
          ts[16500 + np.argmax(warm[16500:] > k)])



# ------------------------------------------------------------------ S20
def s20():
    """Background, the two closest prior fixes against a float's queries, one row each, with a plain caption under each row.
    Units are inches on the slide (12.3 x 3.9)."""
    fig = plt.figure(figsize=(12.3, 3.9), dpi=300)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 12.3)
    ax.set_ylim(-0.15, 3.85)
    ax.axis("off")
    x0, w, h, n = 3.35, 0.7, 0.4, 12
    X = lambda p: x0 + p * w  # noqa: E731
    rows = [("Warm-up blocks", "Belletti 2015", 3.05, "One run, cut into blocks; each warms up on 2 pages before it"),
            ("Carried state", "Nehab 2011", 1.85, "Exact, but each block waits for the state of the one before"),
            ("A float's queries", "our setting", 0.38, "Queries start at any page and overlap; blocks don't line up")]
    for name, ref, y, cap in rows:
        ax.text(3.15, y + h / 2 + 0.1, name, ha="right", va="center", fontsize=PT, color=INK, fontweight="bold")
        ax.text(3.15, y + h / 2 - 0.25, ref, ha="right", va="center", fontsize=PT * 0.75, color=GREY)
        shade = name != "A float's queries"
        for p in range(n):
            ax.add_patch(Rectangle((X(p), y), w * 0.92, h, facecolor=LIGHT if shade and (p // 4) % 2 else "white",
                                   edgecolor=GREY, lw=1.0))
            ax.text(X(p) + w * 0.46, y + h / 2, str(p), ha="center", va="center", fontsize=PT * 0.7, color=GREY)
        ax.text(x0, y - 0.3, cap, ha="left", va="center", fontsize=PT, color=INK)
    y = 3.05                                   # warm-up brackets: 2 pages before blocks starting at 4 and 8
    for b0 in (4, 8):
        ax.plot([X(b0 - 2), X(b0) - 0.06], [y + h + 0.16] * 2, color=NAVY, lw=2.2, linestyle=(0, (3, 2)))
        ax.plot([X(b0 - 2)] * 2, [y + h + 0.06, y + h + 0.26], color=NAVY, lw=2.2)
    y = 1.85                                   # carried state arrows from the last page of a block to the next
    for b0 in (4, 8):
        ax.add_patch(FancyArrowPatch((X(b0 - 1) + 0.3, y + h + 0.02), (X(b0) + 0.3, y + h + 0.02), arrowstyle="-|>",
                                     mutation_scale=14, color=NAVY, lw=2.2, connectionstyle="arc3,rad=-0.8"))
    y = 0.38                                   # queries: red bars at different pages and heights
    for (q0, q1), lv in (((5, 6), 0), ((6, 9), 1), ((9, 10), 0), ((2, 3), 1)):
        yy = y + h + 0.08 + 0.18 * lv
        ax.plot([X(q0), X(q1) + w * 0.92], [yy, yy], color=RED, lw=2.6, solid_capstyle="butt")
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
    fig = plt.figure(figsize=(8.0, 3.75), dpi=300)
    ax = fig.add_axes([0.17, 0.36, 0.8, 0.6])
    for j, (eps, c, lab, dx) in enumerate((("0.005", NAVY, "ε 0.005", -0.12), ("0.05", GREY, "ε 0.05", 0.12))):
        for i, dep in enumerate(names):
            med, mn = rows[(dep, eps)]
            ax.plot([i + dx] * 2, [mn, med], color=c, lw=2)
            ax.plot(i + dx, med, "o", color=c, ms=10, label=lab if i == 0 else None)
            ax.plot(i + dx, mn, "_", color=c, ms=14, mew=2)
    ax.axhline(0.99, color=GREY, lw=1, linestyle=(0, (2, 2)))
    ax.set_xticks(range(4))
    ax.set_xticklabels(list(names.values()), fontsize=PT)
    ax.set_ylim(0.9, 1.003)
    ax.set_yticks([0.90, 0.95, 1.00])
    ax.set_ylabel("Agreement J", fontsize=PT)
    ax.set_xlabel("dot: median of 27 settings · bar: down to the lowest", fontsize=PT * 0.85, color=GREY)
    ax.tick_params(axis="y", labelsize=PT, direction="in", right=True)
    ax.tick_params(axis="x", direction="in", top=True)
    ax.set_xlim(-0.5, 3.5)
    ax.legend(fontsize=PT, loc="lower left", frameon=False, ncol=2)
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


if __name__ == "__main__":
    s06(); s02(); s07(); s07_eq(); s08(); s08_slots(); s19(); s20(); s11()
    print(MEDIA)
