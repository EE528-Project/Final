"""Figures of the journal manuscript (paper/journal) that differ from the frozen letter (paper/esl_v4).

    cd host && python exp2/figs_journal.py
    -> results/fig_j_overview.pdf  read path with lookback L, the keep bit and the reversed replay (Visio style)
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))

from pathlib import Path

from matplotlib.patches import FancyArrowPatch, Rectangle

import ieee_style as S  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
RES = ROOT / "results"


def overview():
    fig, ax = S.figure(3.5, 1.5)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 43)
    ax.axis("off")
    Y0, H = 8, 24
    YC = Y0 + H / 2

    def box(x0, x1, t, fc, lw=0.6, ec=S.VISIO_LINE, y0=Y0, h=H, fs=6.2, color=S.BLACK):
        p = Rectangle((x0, y0), x1 - x0, h, fc=fc, ec=ec, lw=lw)
        ax.add_patch(p)
        if t:
            tx = ax.text((x0 + x1) / 2, y0 + h / 2, t, ha="center", va="center", fontsize=fs, color=color)
            S.label_in_box(tx, p)
        return p

    def arrow(x0, x1, y, label=None, above=True):
        ax.add_patch(FancyArrowPatch((x0, y), (x1, y), arrowstyle="-|>", mutation_scale=6, lw=0.6,
                                     color=S.VISIO_LINE, shrinkA=0, shrinkB=0))
        if label:
            ax.text((x0 + x1) / 2, y + (1.0 if above else -1.0), label, ha="center", va="bottom" if above else "top",
                    fontsize=5.5)

    ax.text(1, 40, "Sensor node", fontsize=6.5, fontweight="bold", va="center")
    box(1, 12, "NAND\narray", S.VISIO_STORE, y0=YC - 6, h=12)
    box(31, 76, "", "white", lw=1.0, ec=S.VISIO_EMPH, y0=3, h=34)
    ax.text(53.5, 34.6, "Read-path datapath", ha="center", va="center", fontsize=6.5, fontweight="bold",
            color=S.VISIO_EMPH)
    box(33, 41, "4 KB\nbuffer", S.VISIO_STORE, y0=YC - 6, h=12)
    arrow(12, 33, YC, r"pages $j-L \ldots j$")
    ax.text(22.5, YC - 1.0, "each read once", ha="center", va="top", fontsize=5.5)
    rows = [r"P1, P2: statistics of page $i$", r"R: backward pass, page $i$",
            r"P3: three state slots, keep bit", r"events: slot from page $i-L$"]
    for k, t in enumerate(rows):
        box(44, 74, t, S.VISIO_PROC, y0=Y0 + H - (k + 1) * H / 4, h=H / 4, fs=5.6)
    arrow(41, 44, YC)
    box(88, 99, "Host", S.VISIO_STORE, y0=YC - 6, h=12)
    arrow(88, 76, YC + 3, r"$j$, $h$, $k$, $L$")
    arrow(76, 88, YC - 3, "events", above=False)
    S.save(fig, RES / "fig_j_overview.pdf")


def lookback_energy():
    """Figs. 2 and 3 of the journal: the letter's plots (figs_v4) with labels for the built backward-pass start."""
    import figs_v4 as F
    acc = F.matched_bytes()
    orig = S.series

    def series(ax, x, y, k, label, **kw):
        return orig(ax, x, y, k, label.replace("Backward-pass start (not built)", "Backward-pass start (one read)"), **kw)
    S.series = series
    F.lookback(acc, out="fig_j_lookback.pdf")
    S.series = orig
    import matplotlib.axes
    plot = matplotlib.axes.Axes.plot

    def plot2(self, *a, **kw):
        if kw.get("label") == "Backward start (est.)":
            kw["label"] = "Backward start (model)"
        return plot(self, *a, **kw)
    matplotlib.axes.Axes.plot = plot2
    import pathlib
    out = RES / "fig_v4_energy.pdf"
    keep = out.read_bytes()
    F.energy(acc)
    (RES / "fig_j_energy.pdf").write_bytes(out.read_bytes())
    out.write_bytes(keep)                          # the frozen letter keeps its own figure
    matplotlib.axes.Axes.plot = plot


def main():
    S.setup("paper")
    overview()
    lookback_energy()


if __name__ == "__main__":
    main()
