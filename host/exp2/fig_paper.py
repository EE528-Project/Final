"""Print-size figures for the ESL draft (single column, 3.5 in, 8 pt, vector PDF), 2026-11-29 (autorun T5).

    cd host && python exp2/fig_paper.py
      -> results/fig_p_overview.pdf, fig_p_exact.pdf, fig_p_acc.pdf, fig_p_window.pdf
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
import pandas as pd

import x3  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
RES = ROOT / "results"
W = 3.5
BLUE, ORANGE, AQUA, YELLOW, GREY, INK = "#257de0", "#f47230", "#00b894", "#f2a600", "#6b6b6b", "#222222"
plt.rcParams.update({"font.size": 8, "font.family": "DejaVu Sans", "axes.linewidth": 0.6, "xtick.major.width": 0.6,
                     "ytick.major.width": 0.6, "pdf.fonttype": 42})


def style(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color("#888888")
    ax.grid(axis="y", color="#e8e8e8", lw=0.5, zorder=0)


def overview():
    """Square boxes only; one emphasised block (PACT: navy line); components white with grey lines."""
    fig, ax = plt.subplots(figsize=(W, 1.8))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 50)
    ax.axis("off")

    def box(x, y, w, h, t, ec="#888888", lw=0.6, bold=False, fs=6.5, fc="white", tc=INK):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="square,pad=0", fc=fc, ec=ec, lw=lw))
        if t:
            ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=fs, color=tc,
                    fontweight="bold" if bold else "normal")

    def arr(x1, y1, x2, y2, c="#1f3081"):
        ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=6, lw=0.7, color=c))

    box(1, 7, 74, 39, "")
    ax.text(2.5, 42.5, "Sensor node", fontsize=6.5, fontweight="bold", color=INK)
    box(3, 24, 12, 12, "NAND\narray")
    box(18, 24, 13, 12, "page\nregister")
    arr(15.3, 30, 17.7, 30)
    ax.text(24.5, 19.5, "one read\nper page", ha="center", va="center", fontsize=5.5, color=GREY)
    box(34, 9.5, 39.5, 31, "", ec="#1f3081", lw=1.2, fc="#f4f8fe")
    ax.text(53.75, 36.5, "PACT accelerator", ha="center", fontsize=6.5, fontweight="bold", color="#1f3081")
    box(36, 21.5, 10, 10, "4 KB\nbuffer", fs=6)
    box(49.5, 27.5, 22, 6, "P1 block sums", fs=6)
    box(49.5, 20, 22, 6, "P2 baseline, σ̂", fs=6)
    box(49.5, 12.5, 22, 6, "P3 y − L > kσ̂", fs=6)
    arr(31.3, 30, 35.7, 27)
    arr(46.3, 26.5, 49.2, 26.5)
    box(79, 23, 20, 18, "Host\nquery [a, b),\nfilter h, knob k", fc="#f2f2f2", fs=6)
    arr(78.7, 37, 73.8, 37)
    arr(73.8, 15, 78.7, 15, c=BLUE)
    ax.text(76.2, 11.5, "events", ha="left", va="center", fontsize=6, color=BLUE)
    ax.text(50, 2.0, "Exact q-page query: R = q + L + M + H reads; L = 0 (no state), M = 0 (window = page)",
            ha="center", fontsize=5.8, color=INK)
    fig.savefig(RES / "fig_p_overview.pdf", bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)


def exact():
    d = pd.read_csv(RES / "X6b_consistency.csv")
    d = d[d.fir_hist == 1]
    g = d.groupby(["det", "w"])[["agree", "pages"]].sum()
    g["pct"] = 100 * (g.pages - g.agree) / g.pages
    ser = [("D3", "STA/LTA", AQUA, "^"), ("D2", "Running mean", ORANGE, "s"), ("D6", "OS-CFAR", YELLOW, "D"),
           ("A1", "Page median + MAD", GREY, "v"), ("P", "PACT", BLUE, "o")]
    fig, ax = plt.subplots(figsize=(W, 2.0))
    for det, name, c, m in ser:
        y = g.loc[det].pct.reindex([0, 1, 2]).values
        ax.plot([0, 1, 2], y, color=c, lw=1.2, marker=m, ms=4, markeredgecolor="white", markeredgewidth=0.6, label=name,
                zorder=3 if det != "P" else 4)
    ax.set_xticks([0, 1, 2])
    ax.set_xlabel("Warm-up pages L read before the queried page")
    ax.set_ylabel("Pages differing from\nwhole-log answer (%)")
    ax.set_ylim(-2, 100)
    ax.legend(frameon=False, fontsize=6.5, loc="upper right", bbox_to_anchor=(1.0, 1.04))
    style(ax)
    fig.savefig(RES / "fig_p_exact.pdf", bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)


def acc():
    txt = (RES / "X2_report.md").read_text()
    names = {"fixed (query-start cal.)": "Fixed threshold", "running mean/dev": "Running mean", "STA/LTA": "STA/LTA",
             "MAD (centred)": "Sliding MAD", "CA-CFAR": "CA-CFAR", "OS-CFAR": "OS-CFAR", "PACT": "PACT"}

    def table(head):
        seg = txt[txt.index(head):].split("\n## ")[0]
        out = {}
        for line in seg.splitlines():
            c = [x.strip() for x in line.strip("|").split("|")]
            if line.startswith("| ") and c[0] in names:
                vals = [float(v.split()[0]) for v in c[1:]]
                out[names[c[0]]] = (vals[-1], min(vals[:-1]), max(vals[:-1]))
        return out
    tuned = table("## Per-signal knob (LOGO): held-out recall at mean rho <= 2")
    shared = table("## Shared knob, byte budget (every other signal rho <= 2): held-out recall")
    order = sorted(names.values(), key=lambda n: shared[n][0])
    fig, ax = plt.subplots(figsize=(W, 2.2))
    for i, n in enumerate(order):
        for dy, t, c, lab in ((0.17, tuned, "#84b9f3", "Knob tuned per signal"), (-0.17, shared, BLUE if n == "PACT" else GREY,
                                                                                   "One knob shared by all signals")):
            m, lo, hi = t[n]
            ax.plot([lo, hi], [i + dy, i + dy], color=c, lw=0.8, zorder=2)
            ax.plot([m], [i + dy], marker="o", ms=4, color=c, markeredgecolor="white", markeredgewidth=0.5, zorder=3,
                    label=lab if i == 0 else None)
    ax.set_yticks(range(len(order)))
    ax.set_yticklabels(order)
    ax.set_xlim(0.25, 1.01)
    ax.set_xlabel("Held-out recall at a fixed byte budget")
    ax.legend(frameon=False, fontsize=6.5, loc="lower center", bbox_to_anchor=(0.42, 1.0), ncol=2, handletextpad=0.3,
              columnspacing=1.0)
    style(ax)
    ax.grid(axis="x", color="#e8e8e8", lw=0.5)
    fig.savefig(RES / "fig_p_acc.pdf", bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)


def window():
    chips = [("(a) SPI NAND, 2 KB page register", x3.CHIPS["SPI-2KB (MX35LF/W25N class, ECC on)"], 2048),
             ("(b) Two-plane NAND, 4 KB page register", x3.CHIPS["ONFI-2KB x2 plane (MT29F4G08ABADA)"], 4096)]
    Ws = [512, 1024, 2048, 4096, 8192]
    fig, axes = plt.subplots(2, 1, figsize=(W, 3.3), sharex=True)
    for ax, (title, ch, reg) in zip(axes, chips):
        ser = {}
        for key, off, buf in (("a1", 0, True), ("m1", 1, True), ("a3", 0, False)):
            ser[key] = []
            for Wn in Ws:
                Wb = 2 * Wn
                r, out, b = x3.simulate(ch, Wb, (Wb // 2) * off, 16384, 3, buf)
                ser[key].append((r * ch["E_tR"] + out * ch["e_o"] + b * x3.E_SRAM) * 1e6)
        x = [2 * Wn / 1024 for Wn in Ws]
        ax.plot(x, ser["a1"], color=BLUE, lw=1.2, marker="o", ms=4, label="Aligned, one read (v3)")
        ax.plot(x, ser["m1"], color=ORANGE, lw=1.2, marker="s", ms=4, label="Misaligned, one read")
        ax.plot(x, ser["a3"], color=GREY, lw=1.2, ls="--", marker="^", ms=4, label="Aligned, three passes (v2.1)")
        ax.axvline(reg / 1024, color="#999999", lw=0.6, ls=":")
        ax.set_title(title, fontsize=8, loc="left")
        ax.set_ylim(0, 160)
        ax.set_ylabel("Flash energy (µJ)")
        ax.set_xscale("log", base=2)
        ax.set_xticks(x)
        ax.set_xticklabels([f"{v:g}K" for v in x])
        style(ax)
    axes[0].legend(frameon=False, fontsize=6, loc="lower right", ncol=1)
    axes[1].set_xlabel("Detection window (bytes)")
    fig.tight_layout(h_pad=0.6)
    fig.savefig(RES / "fig_p_window.pdf", bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)


if __name__ == "__main__":
    overview()
    exact()
    acc()
    window()
    print("results/fig_p_{overview,exact,acc,window}.pdf")
