"""Final deck T4 figures (2026-11-29):
  fig_whyhw.png  : core energy per page, firmware vs accelerator (T2 SoC-simulation cycles x 156 pJ/cycle), vs BLE
                   energy to send one page's events (X2 energy)
  fig_window.png : flash energy of an exact 16 KB query vs detection-window size, aligned / misaligned, one read
                   (v3 page buffer) / three passes (v2.1), for a 2 KB-register SPI NAND and a 4 KB (two-plane) ONFI NAND
                   (X3 read model); detection recall is flat across windows (X3_acc)

    cd host && python exp2/fig_t4.py
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))

import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

import x3  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
RES = ROOT / "results"
EC = 156e-12
plt.rcParams.update({"font.size": 18, "font.family": "DejaVu Sans"})


def style(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color("#999999")


def whyhw():
    t = (RES / "T2_bench_page.md").read_text()
    num = lambda pat: int(re.search(pat, t).group(1).replace(",", ""))
    fw = num(r"PACT in firmware \(copy \+ FIR \+ 3 passes\) \| ([\d,]+)")
    rm = num(r"Running mean in firmware \(copy \+ FIR \+ EMA\) \| ([\d,]+)")
    hw = num(r"PACT on the accelerator .*? \| [\d,]+ \| [\d,]+ \| ([\d,]+)")
    d = pd.read_csv(RES / "X2_energy.csv")
    radio = d[(d.Q == 1) & (d.method == "PACT HW")].radio_uJ.mean()
    rows = [("Running mean, firmware", rm * EC * 1e6, "#6b6b6b"), ("PACT, firmware", fw * EC * 1e6, "#6b6b6b"),
            ("PACT, accelerator", hw * EC * 1e6, "#257de0"), ("BLE: send one page's events", radio, "#f2a600")]
    fig, ax = plt.subplots(figsize=(11, 5.2), dpi=200)
    for i, (n, v, c) in enumerate(rows):
        ax.barh(i, v, height=0.6, color=c, edgecolor="white", lw=2, zorder=3)
        ax.text(v + 1.2, i, f"{v:.1f} µJ", va="center", fontsize=17, color="#222222")
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r[0] for r in rows])
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.set_xlabel("Energy per 4 KB page (µJ)")
    ax.grid(axis="x", color="#e5e5e5", lw=1, zorder=0)
    style(ax)
    fig.tight_layout()
    fig.savefig(RES / "fig_whyhw.png")
    print("results/fig_whyhw.png", [round(r[1], 2) for r in rows])


def window():
    chips = [("SPI NAND, 2 KB page register", x3.CHIPS["SPI-2KB (MX35LF/W25N class, ECC on)"], 2048),
             ("Two-plane NAND, 4 KB page register", x3.CHIPS["ONFI-2KB x2 plane (MT29F4G08ABADA)"], 4096)]
    Ws = [512, 1024, 2048, 4096, 8192]
    Lb = 16384
    fig, axes = plt.subplots(1, 2, figsize=(15, 5.6), dpi=200, sharey=True)
    for ax, (title, ch, reg) in zip(axes, chips):
        series = {("aligned", True): [], ("misaligned", True): [], ("aligned", False): []}
        for W in Ws:
            Wb = 2 * W
            for (al, buf) in series:
                r, out, b = x3.simulate(ch, Wb, 0 if al == "aligned" else Wb // 2, Lb, 3, buf)
                series[(al, buf)].append((r * ch["E_tR"] + out * ch["e_o"] + b * x3.E_SRAM) * 1e6)
        x = [2 * W / 1024 for W in Ws]
        ax.plot(x, series[("aligned", True)], color="#257de0", lw=2.5, marker="o", ms=10, markeredgecolor="white",
                markeredgewidth=2, label="Aligned, one read (v3)", zorder=3)
        ax.plot(x, series[("misaligned", True)], color="#f47230", lw=2.5, marker="s", ms=10, markeredgecolor="white",
                markeredgewidth=2, label="Misaligned, one read", zorder=3)
        ax.plot(x, series[("aligned", False)], color="#6b6b6b", lw=2.5, ls="--", marker="^", ms=10,
                markeredgecolor="white", markeredgewidth=2, label="Aligned, three passes (v2.1)", zorder=3)
        ax.axvline(reg / 1024, color="#999999", lw=1.2, ls=":", zorder=1)
        ax.text(reg / 1024 * 1.06, 12, f"page register {reg // 1024} KB", fontsize=14, color="#555555")
        ax.set_xscale("log", base=2)
        ax.set_xticks(x)
        ax.set_xticklabels([f"{v:g}K" for v in x])
        ax.set_xlabel("Detection window (bytes)")
        ax.set_title(title, fontsize=17, loc="left")
        ax.set_ylim(0, 280)
        ax.grid(axis="y", color="#e5e5e5", lw=1, zorder=0)
        style(ax)
    axes[0].set_ylabel("Flash energy, exact 16 KB query (µJ)")
    axes[0].legend(loc="upper left", frameon=False, fontsize=13)
    fig.tight_layout()
    fig.savefig(RES / "fig_window.png")
    print("results/fig_window.png")


if __name__ == "__main__":
    whyhw()
    window()
