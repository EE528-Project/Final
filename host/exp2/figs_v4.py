"""Figures of the re-framed letter (paper/esl_v4, bounded lookback; 2026-11-30), IEEE style with the overlap checks.

    cd host && python exp2/figs_v4.py
    -> results/fig_v4_overview.pdf  read path with lookback L (Visio style)
       results/fig_v4_lookback.pdf  bytes at matched recall 0.95 versus pages read per one-page query (X48)
       results/fig_v4_energy.pdf    one-page query energy relative to page-local versus radio cost per bit (X36 model,
                                    X48 bytes)
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))

from pathlib import Path

import numpy as np
import pandas as pd
from matplotlib.patches import FancyArrowPatch, Rectangle
from matplotlib.ticker import FixedLocator, NullLocator
from scipy import stats

import ieee_style as S  # noqa: E402
import x36  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
RES = ROOT / "results"
SIGS = x36.SIGS


def rel_interval(a, ref):
    """geometric-mean ratio a / ref over signals with a 95 % t interval."""
    lr = np.log(np.asarray(a, float) / np.asarray(ref, float))
    hw = stats.t.ppf(0.975, len(lr) - 1) * lr.std(ddof=1) / np.sqrt(len(lr))
    return np.exp(lr.mean()), np.exp(lr.mean() - hw), np.exp(lr.mean() + hw)


def overview():
    fig, ax = S.figure(3.5, 1.25)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 36)
    ax.axis("off")
    Y0, H = 10, 12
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

    ax.text(1, 32.5, "Sensor node", fontsize=6.5, fontweight="bold", va="center")
    box(1, 12, "NAND\narray", S.VISIO_STORE)
    box(33, 77, "", "white", lw=1.0, ec=S.VISIO_EMPH, y0=5, h=24)
    ax.text(55, 26.2, "Read-path datapath", ha="center", va="center", fontsize=6.5, fontweight="bold",
            color=S.VISIO_EMPH)
    box(35, 43, "4 KB\nbuffer", S.VISIO_STORE)
    arrow(12, 35, YC, r"pages $j-L \ldots j$")
    ax.text(23.5, YC - 1.0, "each read once", ha="center", va="top", fontsize=5.5)
    rows = [r"P1, P2: statistics of page $i$", r"P3: three state slots", r"events: slot from page $i-L$"]
    for k, t in enumerate(rows):
        box(46, 75, t, S.VISIO_PROC, y0=Y0 + H - (k + 1) * H / 3, h=H / 3, fs=5.6)
    arrow(43, 46, YC)
    box(88, 99, "Host", S.VISIO_STORE)
    arrow(88, 77, YC + 3, r"$j$, $h$, $k$, $L$")
    arrow(77, 88, YC - 3, "events", above=False)
    S.save(fig, RES / "fig_v4_overview.pdf")


def matched_bytes():
    """X48: per-signal bytes at matched held-out recall 0.95, scored from page 16 (stateful reference warmed up)."""
    b = pd.read_csv(RES / "X48_matched_bytes.csv", index_col="signal").reindex(SIGS)
    return {c: b[c] for c in b.columns}


# one-page query of the backward-pass start (not built): one page read, the history read, and the backward pass over the
# buffered page charged as one more processed page
RB_COST = (1, 1, 2)


def lookback(acc, out="fig_v4_lookback.pdf", size=(3.5, 2.15), slide=False):
    F = acc
    ref = acc["SE33"]
    fig, ax = S.figure(*size)
    sers = [("Lookback $L$, page-statistics start", [("PL", 1), ("G1", 2), ("G2", 3), ("G4", 5)], acc, 0),
            ("Lookback $L$, first-block start", [("F1", 2), ("F2", 3), ("F4", 5)], F, 2),
            ("Stateful, read until converged", [("SE4", 5), ("SE16", 17), ("SE33", 34)], acc, 1)]
    if "K2" in acc:                                    # X39: restart every K pages; reads = mean over page offsets
        sers.append(("Restart every $K$ pages", [("K2", 1.5), ("K3", 2), ("K5", 3)], acc, 3))
    if "RB" in acc:                                    # X46 / X48: zero extra reads (not built)
        sers.append(("Backward-pass start (not built)", [("RB", 1)], acc, 4))
    for name, pts, src, k in sers:
        xs = np.array([x for _, x in pts], float)
        r = [rel_interval(src[d], ref) for d, _ in pts]
        off = {0: 0.97, 2: 1.03, 1: 1.0, 3: 1.0, 4: 1.07}[k]
        ln = S.series(ax, xs * off, [m for m, _, _ in r], k, name)[0]
        ax.errorbar(xs * off, [m for m, _, _ in r], yerr=[[m - lo for m, lo, _ in r], [hi - m for m, _, hi in r]],
                    fmt="none", ecolor=ln.get_color(), elinewidth=1.2 if slide else 0.6, capsize=3 if slide else 1.5,
                    zorder=2)
    ax.axhline(1.0, color=S.MID, lw=1.2 if slide else 0.6, ls=":", zorder=1)
    ax.set_xscale("log", base=2)
    ticks = [1, 1.5, 2, 3, 5, 17, 34] if "K2" in acc else [1, 2, 3, 5, 17, 34]
    ax.xaxis.set_major_locator(FixedLocator(ticks))
    ax.set_xticklabels([f"{t:g}" for t in ticks])
    ax.xaxis.set_minor_locator(NullLocator())
    ax.set_xlim(0.8, 45)
    ax.set_ylim(0.85, 1.6)
    ax.set_xlabel("Pages read for a one-page query")
    ax.set_ylabel("Bytes at matched recall 0.95\n(relative to stateful)" if not slide else "Bytes at recall 0.95\n(vs. stateful)")
    if slide:
        ax.set_ylim(0.85, 1.75)
    S.place_legend(ax)
    S.save(fig, RES / out)


def energy(acc):
    B = {f: x36.gm(acc[f]) for f in x36.FAMS}
    one = [np.array([100])]
    es = np.logspace(-10, -4, 241)
    cost = {f: np.sum([x36.cost(f, b, "one") for b in one], axis=0) for f in x36.FAMS}
    E = {f: np.array([x36.energy(cost[f], 1, 0, B[f], e) for e in es]) for f in x36.FAMS}   # no connection cost
    if "RB" in acc:
        E["RB"] = np.array([x36.energy(RB_COST, 1, 0, x36.gm(acc["RB"]), e) for e in es])
    fig, ax = S.figure(3.5, 2.15)
    YTOP = 6.5
    sers = [("G1", "Lookback $L=1$", 2), ("G2", "Lookback $L=2$", 0), ("SE4", "Stateful, $L=4$", 3),
            ("SE33", "Stateful, $L=33$", 1)] + ([("RB", "Backward start (est.)", 4)] if "RB" in acc else [])
    for f, name, k in sers:
        c, ls, m, _ = S.SERIES[k]
        r = E[f] / E["PL"]
        r = np.where(r <= YTOP, r, np.nan)          # nothing drawn (or checked) above the frame
        ax.plot(es * 1e9, r, color=c, ls=ls, lw=1.0, label=name, zorder=4 if k == 0 else 3)
    ax.axhline(1.0, color=S.BLACK, lw=0.8, ls="--", zorder=2)
    ax.text(0.13, 0.97, "page-local ($L=0$)", fontsize=6, va="top")   # below the line: no curve is under 1 there
    # radio reference lines: a line collection (guides, not data, so the legend may sit beside them); each name sits
    # just above the frame, centred on its line
    radios = ((14.4, "BLE"), (209, "802.15.4"), (15.9e3, "LoRa"))
    ax.vlines([x for x, _ in radios], 0, 1, transform=ax.get_xaxis_transform(), colors=S.MID, lw=0.6,
              linestyles=":", zorder=1)
    for x, t in radios:
        ax.text(x, 1.015, t, transform=ax.get_xaxis_transform(), fontsize=6, va="bottom", ha="center")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.yaxis.set_major_locator(FixedLocator([0.8, 1, 2, 4]))
    ax.set_yticklabels(["0.8", "1", "2", "4"])
    ax.yaxis.set_minor_locator(NullLocator())
    ax.set_xlim(0.1, 1e5)
    ax.set_ylim(0.75, YTOP)
    ax.set_xlabel("Radio energy per payload bit (nJ)")
    ax.set_ylabel("One-page query energy\n(relative to page-local)")
    S.place_legend(ax, ncol=1)
    S.save(fig, RES / "fig_v4_energy.pdf")


def main():
    S.setup("paper")
    acc = matched_bytes()
    overview()
    lookback(acc)
    energy(acc)
    S.setup("slide")                                   # deck S07: drawn at its placed size (17 pt)
    lookback(acc, out="fig_lookback.png", size=(7.0, 3.1), slide=True)
    for f in ("PL", "RB", "G1", "G2", "G4", "SE4", "SE16", "SE33"):
        print(f, f"{x36.gm(acc[f]):.2f}", *(f"{v:.3f}" for v in rel_interval(acc[f], acc["SE33"])))


if __name__ == "__main__":
    main()
