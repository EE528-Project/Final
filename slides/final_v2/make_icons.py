"""Small icons for the five needs (S04, S18, S06, S17), drawn flat at 0.6 in.

    python3 slides/final_v2/make_icons.py   -> media/icons/need<n>_<navy|grey>.png

1 re-run with new settings: stacked flash pages and a replay arrow
2 fit the link: a wide record narrowing to a short list
3 same events as streaming: two time lines with events at the same places
4 one answer per page: one page, two requests of different reach, one result
5 fewest reads: a row of pages, only a few read
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, Polygon, Rectangle  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "media" / "icons"
OUT.mkdir(parents=True, exist_ok=True)
COLORS = {"navy": ("#1F3081", "#DCE6F2"), "grey": ("#A6A6A6", "#EEEEEE")}


def canvas():
    fig = plt.figure(figsize=(0.6, 0.6), dpi=300)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    return fig, ax


def arrow(ax, a, b, c, rad=0.0, lw=1.6):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=7, color=c, lw=lw,
                                 connectionstyle=f"arc3,rad={rad}"))


def need1(ax, c, f):
    for i in range(3):
        ax.add_patch(Rectangle((1.0 + i * 0.7, 1.0 + i * 0.7), 4.2, 5.2, facecolor=f, edgecolor=c, lw=1.2))
    arrow(ax, (9.3, 2.0), (7.6, 9.2), c, rad=0.35)


def need2(ax, c, f):
    ax.add_patch(Polygon([(0.6, 1.5), (0.6, 8.5), (5.5, 6.0), (5.5, 4.0)], closed=True, facecolor=f, edgecolor=c, lw=1.2))
    for y in (4.4, 5.0, 5.6):
        ax.plot([6.6, 9.4], [y, y], color=c, lw=1.4)


def need3(ax, c, f):
    for y in (7.0, 3.0):
        ax.plot([0.6, 9.4], [y, y], color=c, lw=1.4)
        for x in (2.5, 5.2, 8.0):
            ax.plot([x, x], [y - 1.0, y + 1.0], color=c, lw=1.8)
    for x in (2.5, 5.2, 8.0):
        ax.plot([x, x], [4.0, 6.0], color=c, lw=0.8, linestyle=(0, (1.5, 1.5)))


def need4(ax, c, f):
    ax.add_patch(Rectangle((5.6, 0.8), 3.6, 4.6, facecolor=f, edgecolor=c, lw=1.2))
    ax.plot([6.4, 7.2, 8.6], [3.0, 2.0, 4.2], color=c, lw=1.8)             # check mark: one answer
    ax.plot([0.6, 9.2], [8.6, 8.6], color=c, lw=1.4)                      # long request
    ax.plot([4.2, 9.2], [6.8, 6.8], color=c, lw=1.4)                      # short request
    for y in (8.6, 6.8):
        ax.plot([9.2, 9.2], [y - 0.6, y + 0.6], color=c, lw=1.4)


def need5(ax, c, f):
    for i in range(5):
        for j in range(2):
            on = j == 0 and i in (2, 3)
            ax.add_patch(Rectangle((0.5 + i * 1.9, 5.6 - j * 4.0), 1.5, 3.2, facecolor=c if on else "white",
                                   edgecolor=c, lw=1.0))


for n, fn in enumerate((need1, need2, need3, need4, need5), 1):
    for name, (c, f) in COLORS.items():
        fig, ax = canvas()
        fn(ax, c, f)
        fig.savefig(OUT / f"need{n}_{name}.png", dpi=300, transparent=True)
        plt.close(fig)
print(OUT)
