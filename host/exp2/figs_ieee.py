"""All deck and paper figures in IEEE style (ieee_style.py), with automatic overlap / margin checks (2026-11-29).

    cd host && python exp2/figs_ieee.py
Paper (3.5 in single column, 8 pt, PDF): fig_p_overview, fig_p_exact, fig_p_acc, fig_p_window
Slides (true size, 17 pt, PNG):         fig_X6b, fig_X2_parity, fig_window, fig_whyhw, fig_X15
Data: results/X6b_consistency.csv, X2_report.md, X2_energy.csv, X15_energy.csv, T2_bench_page.md; X3 read model.
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))

import re
from pathlib import Path

import pandas as pd
from matplotlib.patches import FancyArrowPatch, Rectangle
from matplotlib.ticker import NullLocator

import ieee_style as S  # noqa: E402
import x3  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
RES = ROOT / "results"


# ---------------------------------------------------------------- data

def x6b():
    """Pages differing from the whole-log answer (%), pre-registered aggregation trial -> group -> signal mean."""
    d = pd.read_csv(RES / "X6b_consistency.csv", dtype={"group": str})
    d = d[d.fir_hist == 1].copy()
    d["m"] = 100 * (d.pages - d.agree) / d.pages
    g = d.groupby(["det", "w", "signal", "group"]).m.mean().groupby(["det", "w", "signal"]).mean().groupby(["det", "w"]).mean()
    return g.rename("pct").to_frame()


X2_NAMES = {"fixed (query-start cal.)": "Fixed threshold", "running mean/dev": "Running mean", "STA/LTA": "STA/LTA",
            "MAD (centred)": "Sliding MAD", "CA-CFAR": "CA-CFAR", "OS-CFAR": "OS-CFAR", "PACT": "PACT"}
RESET_NAMES = {"page-reset running mean": "Page-reset RM (1 pass)", "page-reset CA-CFAR": "Page-reset CA-CFAR"}


def x2(head, report="X2_report_paged.md", names=X2_NAMES):
    txt = (RES / report).read_text()                     # page-scoped events (presented detector)
    seg = txt[txt.index(head):].split("\n## ")[0]
    out = {}
    for line in seg.splitlines():
        c = [x.strip() for x in line.strip("|").split("|")]
        if line.startswith("| ") and c[0] in names:
            v = [float(t.split()[0]) for t in c[1:]]
            out[names[c[0]]] = (v[-1], min(v[:-1]), max(v[:-1]))
    return out


TUNED = "## Per-signal knob (LOGO): held-out recall at mean rho <= 2"
SHARED = "## Shared knob, byte budget (every other signal rho <= 2): held-out recall"


def window_energy(ch, Ws, Lb=16384):
    out = {}
    for key, off, buf in (("a1", 0, True), ("m1", 1, True), ("a3", 0, False)):
        out[key] = []
        for Wn in Ws:
            Wb = 2 * Wn
            r, o, b = x3.simulate(ch, Wb, (Wb // 2) * off, Lb, 3, buf)
            out[key].append((r * ch["E_tR"] + o * ch["e_o"] + b * x3.E_SRAM) * 1e6)
    return out


CHIPS = [("SPI NAND, 2 KB page register", "SPI-2KB (MX35LF/W25N class, ECC on)", 2048),
         ("Two-plane NAND, 4 KB page register", "ONFI-2KB x2 plane (MT29F4G08ABADA)", 4096)]
WS = [512, 1024, 2048, 4096, 8192]


# ---------------------------------------------------------------- plots shared by paper and slides

def plot_exact(ax, with_mad):
    g = x6b()
    sers = [("P", "PACT"), ("D2", "Running mean"), ("D3", "STA/LTA"), ("D6", "OS-CFAR")]
    if with_mad:
        sers += [("A2", "Sliding PACT")]
    for k, (det, name) in enumerate(sers):
        S.series(ax, [0, 1, 2], g.loc[det].pct.reindex([0, 1, 2]).values, k, name)
    ax.set_xticks([0, 1, 2])
    ax.xaxis.set_minor_locator(NullLocator())
    ax.set_xlim(-0.15, 2.15)
    ax.set_ylim(-3, 100)
    ax.set_xlabel("Warm-up pages $L$ read before the queried page")
    ax.set_ylabel("Pages differing from the\nwhole-log answer (%)")


def plot_acc(ax, with_reset=False):
    tuned, shared = x2(TUNED), x2(SHARED)
    if with_reset:                                       # X18 page-reset baselines (same trials and protocol)
        tuned.update(x2(TUNED, "X2_report_pagereset.md", RESET_NAMES))
        shared.update(x2(SHARED, "X2_report_pagereset.md", RESET_NAMES))
    order = sorted(tuned, key=lambda n: shared[n][0])
    for i, n in enumerate(order):
        for dy, t, c, mk, lab in ((0.18, tuned, S.RED, "o", "Knob tuned per signal"),
                                  (-0.18, shared, S.BLACK, "s", "One shared knob")):
            m, lo, hi = t[n]
            ax.plot([lo, hi], [i + dy, i + dy], color=c, lw=0.8 * S.plt.rcParams["lines.linewidth"], zorder=2)
            ax.plot([m], [i + dy], ls="none", marker=mk, color=c, mec=c, label=lab if i == 0 else None, zorder=3)
    ax.set_yticks(range(len(order)))
    ax.set_yticklabels(order)
    ax.yaxis.set_minor_locator(NullLocator())
    for t in ax.get_yticklabels():
        if t.get_text() == "PACT":
            t.set_fontweight("bold")
    ax.set_ylim(-0.6, len(order) - 0.4)
    ax.set_xlim(0.2, 1.02)
    ax.set_xticks([0.2, 0.4, 0.6, 0.8, 1.0])
    ax.set_xlabel("Held-out recall at a fixed byte budget")


def plot_window(ax, title, chipkey, reg, show_xlabel=True, register_label="legend"):
    e = window_energy(x3.CHIPS[chipkey], WS)
    x = [2 * w / 1024 for w in WS]
    S.series(ax, x, e["a1"], 0, "Aligned, one read (buffered)")
    S.series(ax, x, e["m1"], 1, "Misaligned, one read")
    S.series(ax, x, e["a3"], 2, "Aligned, three passes (prototype)")
    ax.axvline(reg / 1024, color=S.MID, lw=0.7 * S.plt.rcParams["lines.linewidth"], ls=":", zorder=1,
               label="Page register size" if register_label == "legend" else None)
    if register_label == "text":
        ax.text(reg / 1024 * 1.06, 147, "page register", ha="left", va="bottom", color=S.BLACK,
                fontsize=S.plt.rcParams["font.size"] - 3)
    ax.set_xscale("log", base=2)
    ax.set_xticks(x)
    ax.set_xticklabels([f"{v:g}" for v in x])
    ax.minorticks_off()
    ax.set_ylim(0, 160)
    ax.set_title(title, loc="left", fontsize=S.plt.rcParams["font.size"])
    if show_xlabel:
        ax.set_xlabel("Detection window (KB)")
    ax.set_ylabel("Flash energy (µJ)")


# ---------------------------------------------------------------- paper

def plot_pareto(ax):
    """Held-out recall vs held-out bytes (X22): stateful detectors solid, page-local ones dashed, PACT black."""
    d = pd.read_csv(RES / "X22_pareto.csv")
    d = d[d.budget >= 1.0]
    sers = [("P", "PACT (page-local)", 0, "-"), ("D2", "Running mean", 1, "-"), ("D4", "Centred MAD", 2, "-"),
            ("R2w", "Page-restarted running mean", 3, "--"), ("R5", "Page-reset CA-CFAR", 4, "--")]
    for det, name, k, ls in sers:
        o = d[d.det == det].sort_values("budget")
        S.series(ax, o.pct, o.recall, k, name)[0].set_linestyle(ls)
    ax.set_xscale("log")
    ax.set_xticks([10, 15, 20, 30])
    ax.set_xticklabels(["10", "15", "20", "30"])
    ax.xaxis.set_minor_locator(NullLocator())
    ax.set_xlim(9, 36)
    ax.set_ylim(0.76, 1.0)
    ax.set_xlabel("Held-out bytes (% of raw, geometric mean)")
    ax.set_ylabel("Held-out recall")


def energy_vs_q():
    """Energy per queried page (uJ, no radio) for an exact query: {firmware, accelerator} x {page-local, stateful L = 2}.
    Flash: X15 datasheet model (PL1 = page-local with the history read, D2w = running mean + 2 warm-up pages).
    Compute per page: accelerator core share 2,998 cycles (T2); firmware Cortex-M4 compiled C (T3: PACT 209-268 k,
    running mean 156-199 k cycles) x 156 pJ."""
    e = pd.read_csv(RES / "X15_energy.csv")
    e = e[(e.N == 4096) & (e.Q == 64) & (e.radio == "local")]
    f = e.pivot(index="q", columns="method", values="flash_uJ")
    qs = [1, 4, 16, 64]
    ec = 156e-6
    acc = 2998 * ec
    fwp, fwr = (121e3 * ec, 268e3 * ec), (156e3 * ec, 199e3 * ec)       # PACT: dual-MAC filter .. compiled C (T3)
    mid = lambda r: sum(r) / 2
    out = {}
    out["fw_rm"] = [((f.D2w[q] + (q + 2) * mid(fwr)) / q, (f.D2w[q] + (q + 2) * fwr[0]) / q, (f.D2w[q] + (q + 2) * fwr[1]) / q) for q in qs]
    out["fw_pl"] = [((f.PL1[q] + q * mid(fwp)) / q, (f.PL1[q] + q * fwp[0]) / q, (f.PL1[q] + q * fwp[1]) / q) for q in qs]
    out["hw_rm"] = [((f.D2w[q] + (q + 2) * acc) / q,) * 3 for q in qs]
    out["hw_pl"] = [((f.PL1[q] + q * acc) / q,) * 3 for q in qs]
    return qs, out


def plot_energy(ax):
    qs, out = energy_vs_q()
    sers = [("hw_pl", "Accelerator, page-local", 0, "-"), ("fw_rm", "Firmware, stateful ($L=2$)", 1, "-"),
            ("fw_pl", "Firmware, page-local", 2, "-"), ("hw_rm", "Accelerator, stateful ($L=2$)", 3, "--")]
    for key, name, k, ls in sers:
        v = out[key]
        ln = S.series(ax, qs, [m for m, _, _ in v], k, name)[0]
        ln.set_linestyle(ls)
        if key.startswith("fw"):
            ax.errorbar(qs, [m for m, _, _ in v], yerr=[[m - lo for m, lo, _ in v], [hi - m for m, _, hi in v]],
                        fmt="none", ecolor=ln.get_color(), elinewidth=0.6, capsize=1.5, zorder=2)
    ax.set_xscale("log", base=2)
    ax.set_xticks(qs)
    ax.set_xticklabels([str(q) for q in qs])
    ax.xaxis.set_minor_locator(NullLocator())
    ax.set_ylim(0, 135)
    ax.set_xlabel("Query length $q$ (pages)")
    ax.set_ylabel("Energy per queried page (\u00b5J)")


def paper():
    S.setup("paper")
    # overview diagram, Visio style. One left-to-right data-flow row: equal box heights on one centre line, straight
    # horizontal connectors only, connector labels on their lines, one emphasised group (PACT), no node frame, no
    # explanatory sentence inside the figure (the caption carries it). The three passes are one compartmented block
    # because all three read the buffer.
    fig, ax = S.figure(3.5, 1.25)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 36)
    ax.axis("off")
    Y0, H = 10, 12                     # common row: boxes span y = 10 .. 22, centre line y = 16
    YC = Y0 + H / 2

    def box(x0, x1, t, fc, lw=0.6, ec=S.VISIO_LINE, y0=Y0, h=H, fs=6.5, bold=False, color=S.BLACK):
        p = Rectangle((x0, y0), x1 - x0, h, fc=fc, ec=ec, lw=lw)
        ax.add_patch(p)
        if t:
            tx = ax.text((x0 + x1) / 2, y0 + h / 2, t, ha="center", va="center", fontsize=fs,
                         fontweight="bold" if bold else "normal", color=color)
            S.label_in_box(tx, p)
        return p

    def arrow(x0, x1, y, label=None, above=True):
        ax.add_patch(FancyArrowPatch((x0, y), (x1, y), arrowstyle="-|>", mutation_scale=6, lw=0.6,
                                     color=S.VISIO_LINE, shrinkA=0, shrinkB=0))
        if label:
            ax.text((x0 + x1) / 2, y + (1.0 if above else -1.0), label, ha="center", va="bottom" if above else "top",
                    fontsize=5.5)

    ax.text(1, 32.5, "Sensor node", fontsize=6.5, fontweight="bold", va="center")
    box(1, 13, "NAND\narray", S.VISIO_STORE)
    box(16, 28, "Page\nregister", S.VISIO_STORE)
    arrow(13, 16, YC)
    # PACT accelerator: emphasised group around buffer + passes
    box(37, 75, "", "white", lw=1.0, ec=S.VISIO_EMPH, y0=5, h=24)
    ax.text(56, 26.2, "Page-local accelerator", ha="center", va="center", fontsize=6.5, fontweight="bold",
            color=S.VISIO_EMPH)
    box(39, 48, "4 KB\nbuffer", S.VISIO_STORE)
    arrow(28, 39, YC, "one read")
    rows = ["P1 block sums", r"P2 baseline, $\hat{\sigma}$", r"P3 $y-L>k\hat{\sigma}$"]
    for k, t in enumerate(rows):
        box(51, 73, t, S.VISIO_PROC, y0=Y0 + H - (k + 1) * H / 3, h=H / 3, fs=5.8)
    arrow(48, 51, YC)
    box(87, 99, "Host", S.VISIO_STORE)
    arrow(87, 75, YC + 3, "query, $h$, $k$")
    arrow(75, 87, YC - 3, "events", above=False)
    S.save(fig, RES / "fig_p_overview.pdf")

    fig, ax = S.figure(3.5, 2.05)
    plot_exact(ax, with_mad=True)
    S.place_legend(ax)
    S.save(fig, RES / "fig_p_exact.pdf")

    fig, ax = S.figure(3.5, 2.55)
    plot_acc(ax, with_reset=True)
    S.place_legend(ax)
    S.save(fig, RES / "fig_p_acc.pdf")                    # supplement

    fig, ax = S.figure(3.5, 2.25)
    plot_pareto(ax)
    S.place_legend(ax)
    S.save(fig, RES / "fig_p_pareto.pdf")

    fig, ax = S.figure(3.5, 2.1)
    plot_energy(ax)
    S.place_legend(ax)
    S.save(fig, RES / "fig_p_energy.pdf")

    fig, axes = S.figure(3.5, 3.4, nrows=2, sharex=True)
    for i, (ax, (t, k, reg)) in enumerate(zip(axes, CHIPS)):
        plot_window(ax, f"({'ab'[i]}) {t}", k, reg, show_xlabel=(i == 1), register_label="text")
    S.place_legend(list(axes))
    S.save(fig, RES / "fig_p_window.pdf")


# ---------------------------------------------------------------- slides

def slides():
    S.setup("slide")
    # slide figures are drawn at the size they are placed on the slide (slides/final/build_final.py), so fonts stay 17 pt
    fig, ax = S.figure(8.9, 4.1)
    plot_exact(ax, with_mad=False)
    S.place_legend(ax)
    S.save(fig, RES / "fig_X6b.png")

    fig, ax = S.figure(8.2, 3.6)
    plot_acc(ax)
    S.place_legend(ax)
    S.save(fig, RES / "fig_X2_parity.png")

    fig, ax = S.figure(8.2, 3.55)                         # S07: held-out Pareto front
    plot_pareto(ax)
    S.place_legend(ax)
    S.save(fig, RES / "fig_pareto.png")

    fig, ax = S.figure(8.4, 4.05)                         # S08: energy per queried page vs query length
    plot_energy(ax)
    S.place_legend(ax)
    S.save(fig, RES / "fig_energy.png")

    fig, axes = S.figure(12.87, 4.25, ncols=2, sharey=True)
    for i, (ax, (t, k, reg)) in enumerate(zip(axes, CHIPS)):
        plot_window(ax, f"({'ab'[i]}) {t}", k, reg, register_label="text")
        if i:
            ax.set_ylabel("")
    S.place_legend(list(axes))
    S.save(fig, RES / "fig_window.png")

    # why hardware: core energy per page (T2 SoC simulation x 156 pJ) vs BLE for one page's events (X2 energy)
    t = (RES / "T2_bench_page.md").read_text()
    num = lambda pat: int(re.search(pat, t).group(1).replace(",", ""))
    fw = num(r"PACT in firmware \(copy \+ FIR \+ 3 passes\) \| ([\d,]+)")
    rm = num(r"Running mean in firmware \(copy \+ FIR \+ EMA\) \| ([\d,]+)")
    hw = num(r"PACT on the accelerator .*? \| [\d,]+ \| [\d,]+ \| ([\d,]+)")
    e2 = pd.read_csv(RES / "X2_energy.csv")
    radio = e2[(e2.Q == 1) & (e2.method == "PACT HW")].radio_uJ.mean()
    rows = [("Running mean, firmware", rm * 156e-6, S.ROSE, ""), ("PACT, firmware", fw * 156e-6, S.ROSE, ""),
            ("PACT, accelerator", hw * 156e-6, S.BLACK, ""), ("BLE: one page's events", radio, S.CYAN, "")]
    fig, ax = S.figure(8.4, 4.05)
    for i, (n, v, fc, h) in enumerate(rows):
        ax.barh(i, v, height=0.55, color=fc, edgecolor=S.BLACK, hatch=h, zorder=3)
        ax.text(v + 1.5, i, f"{v:.1f}", va="center")
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r[0] for r in rows])
    ax.yaxis.set_minor_locator(NullLocator())
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.set_xlabel("Energy per 4 KB page (µJ)")
    S.save(fig, RES / "fig_whyhw.png")

    # X15 (backup): flash energy of an exact 1-page query and node saving vs query length
    d = pd.read_csv(RES / "X15_energy.csv")
    d = d[(d.N == 4096) & (d.Q == 64)]
    fig, (a, b) = S.figure(12.87, 4.25, ncols=2, gridspec_kw=dict(width_ratios=[1.1, 1]))
    bars = [("D2w", "Running\nmean, L=2"), ("PLm", "Mis-\naligned"), ("PL1", "Buffered\n(1 read)"),
            ("PL0", "Self-\ncontained")]
    x = d[(d.q == 1) & (d.radio == "local")].set_index("method").flash_uJ
    for i, (m, _) in enumerate(bars):
        a.bar(i, x[m], width=0.6, color={"D2w": S.ROSE, "PLm": S.CYAN, "PL1": S.BLACK, "PL0": S.SAND}[m],
              edgecolor=S.BLACK, zorder=3)
        a.text(i, x[m] + 1.0, f"{x[m]:.1f}", ha="center", va="bottom")
    a.set_xticks(range(len(bars)))
    a.set_xticklabels([n for _, n in bars])
    a.xaxis.set_minor_locator(NullLocator())
    a.set_ylim(0, 42)
    a.set_xlim(-0.65, len(bars) - 0.35)
    a.set_ylabel("Flash energy, 1-page query (µJ)")
    for k, (radio_mode, lab) in enumerate((("local", "No radio"), ("BLE", "BLE"))):
        g = d[(d.radio == radio_mode) & (d.method == "PL1")].sort_values("q")
        S.series(b, g.q, 100 * g.g_vs_best_exact, k, lab)
    b.axhline(5, color=S.MID, ls=":", lw=1.0, label="5 % line")
    b.set_xscale("log", base=2)
    b.set_xticks([1, 4, 16, 64])
    b.set_xticklabels(["1", "4", "16", "64"])
    b.minorticks_off()
    b.set_ylim(0, 65)
    b.set_xlabel("Query length (pages)")
    b.set_ylabel("Node energy saved (%)")
    S.place_legend(b)
    S.save(fig, RES / "fig_X15.png")


if __name__ == "__main__":
    paper()
    slides()
