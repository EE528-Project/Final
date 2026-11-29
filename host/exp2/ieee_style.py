"""Paper / deck figures in Origin-like graph style with automatic layout checks (2026-11-29, user request).

Graphs (Origin look): Arial-metric sans (Liberation Sans, TrueType so PDFs embed cleanly), closed axis frame, major and
minor ticks pointing in on all four sides, filled symbols joined by solid lines, Origin's classic colour order
(black = this work, then red, blue, magenta, olive), distinct symbol shapes so greyscale prints stay readable,
square-cornered legend with a thin black frame, no in-figure titles, exact figure width with minimal margins.
Diagrams (Visio look) are drawn by the figure script with the VISIO_* constants: flat rectangles, thin dark-grey
outlines, light fills, orthogonal connectors with solid arrowheads, dashed group frames.

Checks (run by save(); any finding aborts the build):
  - two text items overlap (tick labels, axis labels, panel labels, annotations, legend)
  - a text item or the legend sticks out of the figure (clipped margin)
  - the legend or an annotation covers plotted data (line samples, markers, bars)
  - a text item overflows the box it labels (diagrams: register with label_in_box)
place_legend() tries the standard locations and keeps the first one that passes the checks.
"""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle

BLACK, DARK, MID, LIGHT, PALE = "#000000", "#404040", "#7f7f7f", "#a6a6a6", "#d9d9d9"
# Paul Tol "muted" palette (user: Origin's pure red / blue too strong). Checked with the dataviz validator: adjacent
# pairs keep CVD separation >= 9.5 dE (protan / deutan / tritan); black stays the neutral colour for this work.
ROSE, INDIGO, GREEN, PURPLE, CYAN, SAND, TEAL = "#cc6677", "#332288", "#117733", "#aa4499", "#88ccee", "#ddcc77", "#44aa99"
RED, BLUE, MAGENTA, OLIVE, NAVY = ROSE, INDIGO, PURPLE, GREEN, INDIGO      # names used by figure code
# (colour, line style, marker, filled) for series 0 = this work, then baselines
SERIES = [(BLACK, "-", "s", True), (ROSE, "-", "o", True), (INDIGO, "-", "^", True), (GREEN, "-", "v", True),
          (PURPLE, "-", "D", True)]
HATCH = ["", "////", "....", "xxxx", "\\\\\\\\"]
# Visio-style diagram constants
VISIO_LINE, VISIO_PROC, VISIO_STORE, VISIO_EMPH = "#404040", "#dae8fc", "#f2f2f2", "#1f3081"

SCALE = {"paper": dict(font=8, lw=1.0, ms=3.8, axlw=1.0, tick=3.5),
         "slide": dict(font=17, lw=2.0, ms=9.0, axlw=1.8, tick=7.0)}
_BOXED = []          # (text, patch) pairs registered for the box-overflow check


def setup(scale="paper"):
    s = SCALE[scale]
    plt.rcParams.update({
        "font.family": "sans-serif", "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"],
        "mathtext.fontset": "custom", "mathtext.rm": "Liberation Sans", "mathtext.it": "Liberation Sans:italic",
        "mathtext.bf": "Liberation Sans:bold", "font.size": s["font"], "axes.labelsize": s["font"], "xtick.labelsize": s["font"],
        "ytick.labelsize": s["font"], "legend.fontsize": s["font"] - (1 if scale == "paper" else 2),
        "axes.linewidth": s["axlw"], "axes.edgecolor": BLACK, "axes.grid": False,
        "xtick.direction": "in", "ytick.direction": "in", "xtick.top": True, "ytick.right": True,
        "xtick.major.size": s["tick"], "ytick.major.size": s["tick"], "xtick.minor.size": s["tick"] / 2,
        "ytick.minor.size": s["tick"] / 2, "xtick.minor.visible": True, "ytick.minor.visible": True,
        "xtick.major.width": s["axlw"], "ytick.major.width": s["axlw"], "xtick.minor.width": s["axlw"] * 0.8,
        "ytick.minor.width": s["axlw"] * 0.8,
        "lines.linewidth": s["lw"], "lines.markersize": s["ms"], "lines.markeredgewidth": s["axlw"],
        "legend.frameon": True, "legend.fancybox": False, "legend.edgecolor": BLACK, "legend.framealpha": 1.0,
        "legend.borderpad": 0.3, "legend.handlelength": 2.2, "legend.labelspacing": 0.25,
        "patch.linewidth": s["axlw"], "hatch.linewidth": s["axlw"] * 0.7,
        "savefig.dpi": 300, "pdf.fonttype": 42, "ps.fonttype": 42,
    })
    _BOXED.clear()
    return s


def figure(w, h, nrows=1, ncols=1, **kw):
    fig, axes = plt.subplots(nrows, ncols, figsize=(w, h), layout="constrained", **kw)
    fig.get_layout_engine().set(w_pad=0.01, h_pad=0.01, wspace=0.03, hspace=0.03)
    return fig, axes


def series(ax, x, y, k, label, **kw):
    c, ls, m, filled = SERIES[k]
    return ax.plot(x, y, color=c, ls=ls, marker=m, mfc=c if filled else "white", mec=c, mew=0.6, label=label,
                   zorder=4 if k == 0 else 3, **kw)


def label_in_box(text_artist, patch):
    _BOXED.append((text_artist, patch))


# ---------------------------------------------------------------- checks

def _samples(ax, r):
    pts = []
    for ln in ax.lines:
        if not ln.get_visible():
            continue
        xy = ln.get_transform().transform(np.column_stack(ln.get_data()).astype(float))
        xy = xy[np.isfinite(xy).all(axis=1)]
        for a, b in zip(xy[:-1], xy[1:]):
            for t in np.linspace(0, 1, 25):
                pts.append(a + t * (b - a))
        pts.extend(list(xy))
    return np.array(pts) if pts else np.zeros((0, 2))


def _bars(ax, r):
    return [p.get_window_extent(r) for p in ax.patches if isinstance(p, Rectangle) and p.get_visible()
            and p.get_width() != 0 and p.get_height() != 0]


def _texts(fig, r):
    out = []
    for i, ax in enumerate(fig.axes):
        items = [("title", ax.title), ("ltitle", ax._left_title)]
        if ax.axison:                         # hidden axes (diagrams) draw no ticks or axis labels
            items += [("xlabel", ax.xaxis.label), ("ylabel", ax.yaxis.label)]
            xl, yl = sorted(ax.get_xlim()), sorted(ax.get_ylim())
            inside = lambda v, lim: lim[0] - 1e-9 <= v <= lim[1] + 1e-9      # locator may return ticks outside the view
            items += [("xtick", t) for t in ax.get_xticklabels() if inside(t.get_position()[0], xl)]
            items += [("ytick", t) for t in ax.get_yticklabels() if inside(t.get_position()[1], yl)]
        items += [("text", t) for t in ax.texts]
        for n, t in items:
            if t.get_visible() and t.get_text().strip():
                out.append((f"ax{i}.{n}:{t.get_text()[:18]}", t.get_window_extent(r), ax, n))
        leg = ax.get_legend()
        if leg is not None:
            out.append((f"ax{i}.legend", leg.get_window_extent(r), ax, "legend"))
    for leg in fig.legends:
        out.append(("fig.legend", leg.get_window_extent(r), None, "legend"))
    for t in fig.texts:
        if t.get_visible() and t.get_text().strip():
            out.append((f"fig.text:{t.get_text()[:18]}", t.get_window_extent(r), None, "text"))
    return out


def _shrink(bb, d=1.0):
    return matplotlib.transforms.Bbox.from_extents(bb.x0 + d, bb.y0 + d, bb.x1 - d, bb.y1 - d)


def check(fig):
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    fb = fig.bbox
    issues = []
    texts = _texts(fig, r)
    for i in range(len(texts)):
        for j in range(i + 1, len(texts)):
            a, b = texts[i], texts[j]
            if _shrink(a[1]).overlaps(_shrink(b[1])):
                issues.append(f"text overlap: {a[0]} / {b[0]}")
    for n, bb, _, _ in texts:
        if bb.x0 < fb.x0 - 0.5 or bb.y0 < fb.y0 - 0.5 or bb.x1 > fb.x1 + 0.5 or bb.y1 > fb.y1 + 0.5:
            issues.append(f"outside figure: {n}")
    for n, bb, ax, kind in texts:
        if ax is None or kind not in ("legend", "text"):
            continue
        # a legend keeps clear of the data by half a marker + 3 pt (no marker touches its frame); a text label may sit close
        clear = (plt.rcParams["lines.markersize"] / 2 + 3) * fig.dpi / 72 if kind == "legend" else -1.5
        sb = _shrink(bb, -clear)
        pts = _samples(ax, r)
        if len(pts) and ((pts[:, 0] > sb.x0) & (pts[:, 0] < sb.x1) & (pts[:, 1] > sb.y0) & (pts[:, 1] < sb.y1)).any():
            issues.append(f"covers data: {n}")
        if kind == "legend" and any(sb.overlaps(_shrink(b, 0.5)) for b in _bars(ax, r)):
            issues.append(f"covers bars: {n}")
    for t, p in _BOXED:
        tb, pb = t.get_window_extent(r), p.get_window_extent(r)
        if tb.x0 < pb.x0 - 0.5 or tb.x1 > pb.x1 + 0.5 or tb.y0 < pb.y0 - 0.5 or tb.y1 > pb.y1 + 0.5:
            issues.append(f"text overflows box: {t.get_text()[:24]!r}")
    return issues


LOCS = ["upper right", "upper left", "lower right", "lower left", "center right", "center left", "upper center",
        "lower center"]


def place_legend(axes, **kw):
    """Legend for the handles of the first axes, placed in the first (axes, location) that touches no data and no
    text; if none is free, a figure legend in its own band above the plots (constrained layout reserves the space)."""
    axes = list(axes) if isinstance(axes, (list, tuple)) or hasattr(axes, "__len__") else [axes]
    fig = axes[0].figure
    h, l = axes[0].get_legend_handles_labels()
    for grow in (0.0, 0.25, 0.5, 0.75):              # Origin-like: add head-room above the data before going outside
        if grow:
            for ax in axes:
                lo, hi = ax.get_ylim()
                if ax.get_yscale() == "linear":
                    ax.set_ylim(lo, hi + (hi - lo) * 0.25)
        for ax in axes:
            for loc in LOCS:
                ax.legend(h, l, loc=loc, **kw)
                if not [i for i in check(fig) if "legend" in i]:
                    return f"{loc} (+{grow:.0%} head-room)"
                ax.get_legend().remove()
    for pos in ("outside upper center", "outside lower center"):
        for ncol in range(len(h), 0, -1):             # widest band that still fits the figure
            leg = fig.legend(h, l, loc=pos, ncol=ncol, **kw)
            if not [i for i in check(fig) if "fig.legend" in i]:
                return f"{pos}, {ncol} columns"
            leg.remove()
    fig.legend(h, l, loc="outside lower center", ncol=1, **kw)
    return "outside"


def save(fig, path, allow=()):
    issues = [i for i in check(fig) if not any(a in i for a in allow)]
    if issues:
        raise SystemExit(f"{Path(path).name}: layout check failed:\n  " + "\n  ".join(issues))
    fig.savefig(path)
    plt.close(fig)
    print(f"ok {Path(path).name}")
