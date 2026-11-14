"""Milestone figures (SPEC/milestones.md): predicted curves (model.py) + measured points.

    cd host
    python -m isp.plots MS5                       # results/fig_MS5.png
    python -m isp.plots all --predict-only        # every figure from the model alone
    python -m isp.plots MS5 --results ../results/fake    # figures from fake-device CSVs

Inputs (common P6 columns): MS1 E1_*.csv, MS2 E2_time.csv, MS4 E4_modes.csv,
MS5 E5_k_sweep.csv, MS5b E6_segments.csv, MS6 E7_*.csv, S1 S1_summary.csv (real
data, ADAPTIVE vs ROBUST; no prediction), S1P S1_perf_summary.csv (real data on the board). A missing CSV just means no measured points.
ROBUST rows (V9, 02-algorithm 3.5) get their own device constants (c_sw_r, c_fw_r),
so they do not change the ADAPTIVE / FIXED fits. Device constants (c_sw, c_fw, c_rd) and the PC detection time
t_pc are fitted from measured END cycles / t_pc_s when CSVs exist; otherwise
c_* are the assumed defaults below and t_pc is timed on this PC. The values used
are printed in each figure's footnote.

Data measured on the unchanged P03 board (MS1, the 8-page MS2 draft) has no flash and so
no tR: add --no-tr, or the fits subtract a tR that never happened (c_rd came out negative).
    python -m isp.plots MS1 --no-tr
    python -m isp.plots MS2 --no-tr
"""

import argparse
import math
import time
from dataclasses import dataclass
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import FuncFormatter, LogLocator, NullFormatter  # noqa: E402
import numpy as np  # noqa: E402

from . import defs, golden, model  # noqa: E402
from .run import group, mean_of, read_rows  # noqa: E402

FIGS = ["MS1", "MS2", "MS4", "MS5", "MS5b", "MS6", "S1", "S1P"]

# Reference categorical palette, first three slots (validated all-pairs, light surface)
COLOR = {"HOST": "#2a78d6", "SW": "#eb6834", "HW": "#1baf7a",
         "ADAPTIVE": "#2a78d6", "FIXED": "#eb6834", "ROBUST": "#1baf7a"}
LABEL = {"HOST": "HOST", "SW": "SW_ISP", "HW": "HW_ISP"}
INK, INK2, GRID = "#0b0b0b", "#52514e", "#e4e3df"

# assumed device constants (cycles) until measured CSVs exist
DEFAULT_C_SW = 100.0      # per sample, SW detection (E1 measures it)
DEFAULT_C_FW = 500.0      # per page, HW driver overhead (E10 measures it)
DEFAULT_C_RD = 4.0        # per word, AHB read loop in HOST mode
# ROBUST (V9) until measured: SW 178 vs 146 cycles/sample on the core (x1.22),
# HW firmware + ~2,500 cycles/page (candidates, LOC table, LSUM read; Q13)
DEFAULT_C_SW_R = DEFAULT_C_SW * 1.22
DEFAULT_C_FW_R = DEFAULT_C_FW + 2500.0
K_FINE = np.round(np.arange(2.0, 5.0001, 0.05), 3)


def style():
    plt.rcParams.update({
        "font.size": 9.5, "axes.titlesize": 10.5, "axes.labelsize": 9.5,
        "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
        "ytick.color": INK2, "text.color": INK, "axes.spines.top": False,
        "axes.spines.right": False, "axes.grid": True, "axes.axisbelow": True, "grid.color": GRID,
        "grid.linewidth": 0.6, "legend.frameon": False, "figure.dpi": 100,
        "savefig.dpi": 200, "lines.linewidth": 2.0, "font.family": "DejaVu Sans"})


# ---------------------------------------------------------------- parameters

@dataclass
class Params:
    c_sw: float = DEFAULT_C_SW
    c_fw: float = DEFAULT_C_FW
    c_rd: float = DEFAULT_C_RD
    c_sw_r: float = DEFAULT_C_SW_R
    c_fw_r: float = DEFAULT_C_FW_R
    t_pc_per_page: float = 0.0
    src: dict = None
    with_tr: bool = True          # False: data from the P03 board (main memory, no flash, no tR)

    def t_pc(self, npages):
        return self.t_pc_per_page * npages

    def note(self):
        s = self.src
        return (f"model: c_sw = {self.c_sw:.0f} cyc/sample ({s['c_sw']}), "
                f"c_fw = {self.c_fw:.0f} cyc/page ({s['c_fw']}), "
                f"c_rd = {self.c_rd:.1f} cyc/word ({s['c_rd']}), "
                f"t_pc = {1e3 * self.t_pc(64):.1f} ms / 64 pages ({s['t_pc']})"
                + ("" if self.with_tr else ", no tR (P03 board)"))

    def note_robust(self):
        s = self.src
        return (f"ROBUST: c_sw_r = {self.c_sw_r:.0f} cyc/sample ({s.get('c_sw_r', 'assumed')}), "
                f"c_fw_r = {self.c_fw_r:.0f} cyc/page ({s.get('c_fw_r', 'assumed')}), 3 passes; "
                f"detection predicted with the ADAPTIVE model")


def time_pc(reps=7):
    """t_pc on this PC: HOST-mode Golden detection over 64 pages (same call as run.py)."""
    from .gen import make
    x, _, _, h = make("STAT")
    raw = x.astype("<i2").tobytes()
    ts = []
    for _ in range(reps):
        t0 = time.perf_counter()
        xr = np.frombuffer(raw, dtype="<i2")
        golden.detect_fast(xr, h, defs.MODE_ADAPTIVE, K=golden.k_to_K(4.0))
        ts.append(time.perf_counter() - t0)
    return float(np.median(ts)) / defs.FLASH_PAGES


def fit_params(rdir, predict_only, with_tr=True):
    """Per-exec device constants from END cycles (device clock only) and t_pc_s.
    with_tr=False: the rows come from the P03 board, whose pages cost no tR."""
    p = Params(t_pc_per_page=time_pc(), with_tr=with_tr,
               src=dict(c_sw="assumed", c_fw="assumed", c_rd="assumed", t_pc="timed here"))
    tr = defs.TR_CYCLES if with_tr else 0
    if predict_only:
        return p
    rows = []
    for name in ("E4_modes.csv", "E5_k_sweep.csv", "E2_time.csv", "E10_runs.csv"):
        if (rdir / name).exists():
            rows += read_rows(rdir / name)
    for f in sorted(rdir.glob("E7_*.csv")):
        rows += read_rows(f)
    rob = group([r for r in rows if r.get("mode") == "ROBUST"], ["exec"])
    g = group([r for r in rows if r.get("mode") != "ROBUST"], ["exec"])

    def per_page(rs):
        return [(r["t_dev_cycles"] - r["t_tx_cycles"]) / r["npages"] for r in rs]

    if ("SW",) in rob:
        p.c_sw_r = (np.mean(per_page(rob[("SW",)])) - tr) / defs.PAGE_SAMPLES
        p.src["c_sw_r"] = "fit"
    if ("HW",) in rob:
        p.c_fw_r = float(np.mean(per_page(rob[("HW",)]))) - tr \
            - model.PASSES_BY_NAME["ROBUST"] * defs.PAGE_WORDS
        p.src["c_fw_r"] = "fit"

    if ("SW",) in g:
        p.c_sw = (np.mean(per_page(g[("SW",)])) - tr) / defs.PAGE_SAMPLES
        p.src["c_sw"] = "fit"
    else:                                   # E1 on P03: data in main memory, no tR
        e1 = [r for f in e1_files(rdir) for r in read_rows(f) if r.get("exec") == "SW"]
        if e1:
            p.c_sw = np.mean(per_page(e1)) / defs.PAGE_SAMPLES
            p.src["c_sw"] = "fit E1"
    if ("HW",) in g:
        passes = model.PASSES_BY_NAME
        p.c_fw = float(np.mean([(r["t_dev_cycles"] - r["t_tx_cycles"]) / r["npages"]
                                - tr - passes[r["mode"]] * defs.PAGE_WORDS
                                for r in g[("HW",)]]))
        p.src["c_fw"] = "fit"
    if ("HOST",) in g:
        p.c_rd = (np.mean(per_page(g[("HOST",)])) - tr) / defs.PAGE_WORDS
        if p.c_rd < 0:
            print(f"warning: fitted c_rd = {p.c_rd:.1f} cycles/word < 0: the HOST pages took "
                  f"less than tR. If this data is from the P03 board, add --no-tr.")
        p.t_pc_per_page = float(np.mean([r["t_pc_s"] / r["npages"] for r in g[("HOST",)]]))
        p.src["c_rd"] = p.src["t_pc"] = "fit"
    return p


def e1_files(rdir):
    return sorted(f for f in rdir.glob("E1_*.csv") if f.name != "E1_summary.csv")


# ---------------------------------------------------------------- model helpers

def pred_m_out(mode, k_or_u, npages):
    """Predicted events. ROBUST uses the ADAPTIVE model (on STAT both estimate the
    same noise scale; measured F1 0.905 vs 0.917 at k = 4)."""
    N = npages * defs.PAGE_SAMPLES
    n_ev = model.NEV_STAT * npages / defs.FLASH_PAGES
    d = model.predict_adaptive(k_or_u, N, n_ev) if mode in ("ADAPTIVE", "ROBUST") \
        else model.predict_fixed(k_or_u, N, n_ev)
    return d["m_out"]


def pred_t(exec_, mode, k_or_u, npages, baud, p, with_tr=None):
    """Predicted T_e2e (s), 02-algorithm 7.2. with_tr=None: as the data (p.with_tr)."""
    if with_tr is None:
        with_tr = p.with_tr
    if exec_ == "HOST":
        return model.t_host(npages, baud, model.t_proc_host(npages, p.c_rd, with_tr), p.t_pc(npages))
    robust = mode == "ROBUST"
    if exec_ == "SW":
        tp = model.t_proc_sw(npages, p.c_sw_r if robust else p.c_sw, with_tr)
    else:
        tp = model.t_proc_hw(npages, c_fw=p.c_fw_r if robust else p.c_fw,
                             passes=model.PASSES_BY_NAME[mode])
    return model.t_isp(npages, baud, tp, pred_m_out(mode, k_or_u, npages))


def speedup_curve(ks, npages, baud, exec_, p):
    """Same as model.speedup_curve (02-algorithm 7.2) with our Params.
    (model.speedup_curve currently raises: duplicate 'k' key in its dict.)"""
    th = pred_t("HOST", "ADAPTIVE", 4.0, npages, baud, p)
    out = []
    for k in ks:
        d = model.predict_adaptive(k, npages * defs.PAGE_SAMPLES,
                                   model.NEV_STAT * npages / defs.FLASH_PAGES)
        out.append({**d, "speedup": th / pred_t(exec_, "ADAPTIVE", k, npages, baud, p)})
    return out


def u_fixed():
    """FIXED tau over sigma_y for STAT (meta.json; 4.0 by construction)."""
    try:
        from .gen import load_set
        meta = load_set("STAT")[3]
        return meta["tau_fixed"] / meta["sigma_y"]
    except FileNotFoundError:
        return 4.0


def pareto(points):
    """Non-dominated (f1, speedup) points, higher is better for both. Sorted by f1."""
    front, best = [], -math.inf
    for f1, sp in sorted(points, key=lambda q: (-q[0], -q[1])):
        if sp > best:
            front.append((f1, sp))
            best = sp
    return sorted(front)


def stats(rows, col):
    v = np.array([r[col] for r in rows], dtype=float)
    return v.mean(), (v.std(ddof=1) if len(v) > 1 else 0.0)


def plain_log(axis):
    """Log axis with 1-2-5 ticks written as plain numbers (for time and speedup)."""
    axis.set_major_locator(LogLocator(subs=(1, 2, 5)))
    axis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
    axis.set_minor_formatter(NullFormatter())


def finish(fig, path, note, measured):
    import textwrap
    tag = "" if measured else "prediction only (no measured CSV)."
    width = int(fig.get_figwidth() * 19)              # ~characters per line at 7 pt
    text = textwrap.fill("  ".join(t for t in (tag, note) if t), width)
    fig.text(0.01, 0.005, text, fontsize=7, color=INK2, ha="left", va="bottom")
    bottom = 0.03 * (text.count("\n") + 1) * 4.2 / fig.get_figheight()
    if fig.get_layout_engine() is None:
        fig.tight_layout(rect=(0, bottom, 1, 1))
    else:
        fig.get_layout_engine().set(rect=(0, bottom, 1, 1 - bottom * 0.3))
    fig.savefig(path)
    plt.close(fig)
    print(f"wrote {path}")


def load(rdir, name, predict_only):
    f = rdir / name
    return [] if predict_only or not f.exists() else read_rows(f)


# ---------------------------------------------------------------- figures

def fig_MS1(rdir, p, po, baud):
    """E1: where T_e2e goes, HOST vs SW_ISP, STAT 8 pages, k = 4 (P03, no tR)."""
    npg, k = 8, 4.0
    rows = [] if po else [r for f in e1_files(rdir) for r in read_rows(f)]
    B = model.link_Bps(baud)
    comp = {
        "HOST": [model.t_proc_host(npg, p.c_rd, False), model.bytes_host(npg) / B, p.t_pc(npg)],
        "SW": [model.t_proc_sw(npg, p.c_sw, False),
               model.bytes_isp(pred_m_out("ADAPTIVE", k, npg), npg) / B, 0.0]}
    names = ["device processing", "UART transfer", "PC detection"]
    colors = ["#2a78d6", "#eb6834", "#1baf7a"]
    fig, ax = plt.subplots(figsize=(7.0, 3.2))
    ys = {"HOST": 1, "SW": 0}
    for e, parts in comp.items():
        left = 0.0
        for i, v in enumerate(parts):
            ax.barh(ys[e], v, left=left, height=0.5, color=colors[i], edgecolor="white",
                    linewidth=2, label=names[i] if e == "HOST" else None)
            left += v
        parts_txt = ", ".join(f"{n.split()[0]} {v:.3g} s" for n, v in zip(names, parts) if v > 0)
        ax.text(0, ys[e] + 0.36, f"predicted {left:.3g} s  ({parts_txt})", va="center",
                fontsize=8, color=INK)
    g = group(rows, ["exec"])
    first = True
    for e in ys:
        if (e,) in g:
            m, s = stats(g[(e,)], "t_e2e_s")
            ax.errorbar(m, ys[e], xerr=s, fmt="D", ms=7, color=INK, mfc="white", mew=1.6,
                        label="measured T_e2e" if first else None, zorder=5)
            ax.text(m, ys[e] - 0.38, f"measured {m:.3g} s", fontsize=8, ha="left", color=INK)
            first = False
    ax.set_yticks([0, 1], [LABEL["SW"], LABEL["HOST"]])
    ax.set_ylim(-0.6, 1.6)
    ax.set_xlim(0, ax.get_xlim()[1] * 1.08)
    ax.set_xlabel("time per request (s)")
    ax.set_title("MS1  Data movement dominates: STAT 8 pages, ADAPTIVE k = 4, 115200 baud")
    ax.grid(axis="y", visible=False)
    ax.legend(loc="lower right", fontsize=8)
    finish(fig, rdir / "fig_MS1.png", p.note(), bool(rows))


def fig_MS2(rdir, p, po, baud):
    """E2: T_e2e and received bytes vs k, HOST and SW_ISP; model vs measurement."""
    rows = load(rdir, "E2_time.csv", po)
    npg = rows[0]["npages"] if rows else 64
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(9.6, 3.8))
    for e in ("HOST", "SW"):
        a1.plot(K_FINE, [pred_t(e, "ADAPTIVE", k, npg, baud, p) for k in K_FINE],
                color=COLOR[e], label=f"{LABEL[e]} predicted")
    a2.plot(K_FINE, [model.bytes_host(npg)] * len(K_FINE), color=COLOR["HOST"],
            label=f"{LABEL['HOST']} predicted")
    a2.plot(K_FINE, [model.bytes_isp(pred_m_out("ADAPTIVE", k, npg), npg) for k in K_FINE],
            color=COLOR["SW"], label=f"{LABEL['SW']} predicted")
    g = group(rows, ["exec", "k"])
    for e in ("HOST", "SW"):
        ks = sorted(k for (ee, k) in g if ee == e)
        if not ks:
            continue
        for ax, col in ((a1, "t_e2e_s"), (a2, "bytes_rx")):
            ms = [stats(g[(e, k)], col) for k in ks]
            ax.errorbar(ks, [m for m, _ in ms], yerr=[s for _, s in ms], fmt="o", ms=7,
                        color=COLOR[e], mfc="white", mew=1.8, label=f"{LABEL[e]} measured")
    a1.set(yscale="log", xlabel="k (threshold / noise sigma)", ylabel="T_e2e (s)",
           title="(a) End-to-end time")
    a2.set(yscale="log", xlabel="k (threshold / noise sigma)",
           ylabel="bytes device -> host (byte)", title="(b) Data moved over the link")
    plain_log(a1.yaxis)
    a1.legend(fontsize=8)
    fig.suptitle(f"MS2  The model predicts the measurement (STAT {npg} pages, {baud} baud)",
                 fontsize=10.5)
    finish(fig, rdir / "fig_MS2.png", p.note(), bool(rows))


def fig_MS4(rdir, p, po, baud):
    """E4: T_e2e and speedup per exec, ADAPTIVE k = 4, FIXED tau_fixed, ROBUST k = 4."""
    rows = load(rdir, "E4_modes.csv", po)
    npg = rows[0]["npages"] if rows else 64
    u = u_fixed()
    modes = [("ADAPTIVE", 4.0, "ADAPTIVE k = 4"), ("FIXED", u, "FIXED tau = tau_fixed"),
             ("ROBUST", 4.0, "ROBUST k = 4")]
    execs = ["HOST", "SW", "HW"]
    g = group(rows, ["mode", "exec"])
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11.0, 3.8))
    w = 0.26
    for i, e in enumerate(execs):
        xs = np.arange(len(modes)) + (i - 1) * w
        pred = [pred_t(e, m, v, npg, baud, p) for m, v, _ in modes]
        pred_host = [pred_t("HOST", m, v, npg, baud, p) for m, v, _ in modes]
        if rows:
            meas = [stats(g[(m, e)], "t_e2e_s")[0] if (m, e) in g else np.nan for m, _, _ in modes]
            host = [stats(g[(m, "HOST")], "t_e2e_s")[0] if (m, "HOST") in g else np.nan
                    for m, _, _ in modes]
            t, sp = meas, [h / t for h, t in zip(host, meas)]
        else:
            t, sp = pred, [h / t for h, t in zip(pred_host, pred)]
        a1.bar(xs, t, w, color=COLOR[e], edgecolor="white", linewidth=2, label=LABEL[e])
        a2.bar(xs, sp, w, color=COLOR[e], edgecolor="white", linewidth=2, label=LABEL[e])
        for x, v in zip(xs, sp):
            if np.isfinite(v):
                a2.text(x, v, f"{v:.0f}x" if v >= 10 else f"{v:.1f}x", ha="center",
                        va="bottom", fontsize=8)
        if rows:                            # predicted value as a black tick on each bar
            psp = [h / t for h, t in zip(pred_host, pred)]
            a1.scatter(xs, pred, marker="_", s=260, color=INK, zorder=5,
                       label="predicted" if i == 0 else None)
            a2.scatter(xs, psp, marker="_", s=260, color=INK, zorder=5,
                       label="predicted" if i == 0 else None)
    for ax in (a1, a2):
        ax.set_xticks(range(len(modes)), [lbl for _, _, lbl in modes])
        ax.grid(axis="x", visible=False)
    a1.set(yscale="log", ylabel="T_e2e (s)", title="(a) End-to-end time (log scale)")
    a2.set(ylabel="speedup vs HOST (x)", title="(b) Speedup = T_e2e(HOST) / T_e2e(mode)")
    plain_log(a1.yaxis)
    a1.legend(fontsize=8)
    kind = "measured" if rows else "predicted"
    fig.suptitle(f"MS4  HW ISP is fastest (STAT {npg} pages, {baud} baud, bars {kind})",
                 fontsize=10.5)
    finish(fig, rdir / "fig_MS4.png", p.note() + "  " + p.note_robust(), bool(rows))


def fig_MS5(rdir, p, po, baud):
    """E5: accuracy-speedup Pareto front set by k. Side panels: P_D, P_FA,ev vs k."""
    rows = load(rdir, "E5_k_sweep.csv", po)
    npg = rows[0]["npages"] if rows else 64
    fig = plt.figure(figsize=(10, 4.8), layout="constrained")
    gs = fig.add_gridspec(2, 2, width_ratios=[2.1, 1])
    ax, apd, afa = fig.add_subplot(gs[:, 0]), fig.add_subplot(gs[0, 1]), fig.add_subplot(gs[1, 1])

    pred_pts = []
    for e in ("SW", "HW"):
        c = speedup_curve(K_FINE, npg, baud, e, p)
        ax.plot([d["f1"] for d in c], [d["speedup"] for d in c], color=COLOR[e],
                label=f"{LABEL[e]} predicted")
        pred_pts += [(d["f1"], d["speedup"]) for d in c]
        if e == "HW":                       # label a few k values along the HW curve
            for d in c:
                if d["k"] in (2.0, 3.0, 3.5, 4.0, 4.5, 5.0):
                    ax.annotate(f"k={d['k']:g}", (d["f1"], d["speedup"]), fontsize=8,
                                color=INK2, xytext=(5, 4), textcoords="offset points")
    pd = [model.predict_adaptive(k, npg * defs.PAGE_SAMPLES,
                                 model.NEV_STAT * npg / defs.FLASH_PAGES) for k in K_FINE]
    apd.plot(K_FINE, [d["p_d"] for d in pd], color=INK2, label="predicted")
    afa.plot(K_FINE, [d["p_fa_ev"] for d in pd], color=INK2, label="predicted")

    meas_pts = []
    g = group(rows, ["exec", "k"])
    host = {k: stats(rs, "t_e2e_s")[0] for (e, k), rs in g.items() if e == "HOST"}
    for e in ("SW", "HW"):
        ks = sorted(k for (ee, k) in g if ee == e and k in host)
        if not ks:
            continue
        f1 = [stats(g[(e, k)], "f1")[0] for k in ks]
        sp = [host[k] / stats(g[(e, k)], "t_e2e_s")[0] for k in ks]
        ax.scatter(f1, sp, s=55, facecolor="white", edgecolor=COLOR[e], linewidth=1.8,
                   zorder=5, label=f"{LABEL[e]} measured")
        meas_pts += list(zip(f1, sp))
        apd.plot(ks, [stats(g[(e, k)], "p_d")[0] for k in ks], "o", ms=6, mfc="white",
                 color=COLOR[e], mew=1.6, label=f"{LABEL[e]} measured")
        afa.plot(ks, [max(stats(g[(e, k)], "p_fa_ev")[0], 1e-7) for k in ks], "o", ms=6,
                 mfc="white", color=COLOR[e], mew=1.6, label=f"{LABEL[e]} measured")
    front = pareto(meas_pts or pred_pts)
    ax.plot(*zip(*front), color=INK, lw=9, alpha=0.13, solid_capstyle="round", zorder=1,
            label="Pareto front (" + ("measured" if meas_pts else "predicted") + ")")
    ax.set(yscale="log", xlabel="F1 score", ylabel="speedup vs HOST (x)",
           title="(a) F1 vs speedup as k goes from 2 to 5")
    plain_log(ax.yaxis)
    ax.legend(fontsize=8, loc="lower left")
    apd.set(xlabel="k", ylabel="P_D", title="(b) Detection probability", ylim=(0, 1.05))
    afa.set(xlabel="k", ylabel="P_FA,ev (per sample)", yscale="log",
            title="(c) False events per sample")
    apd.legend(fontsize=7)
    fig.suptitle(f"MS5  One dial k sets accuracy and speedup together (STAT {npg} pages, "
                 f"{baud} baud, ADAPTIVE)", fontsize=10.5)
    finish(fig, rdir / "fig_MS5.png", p.note(), bool(rows))


def fig_MS5b(rdir, p, po, baud):
    """E6: NONSTAT, per noise segment P_FA,ev and P_D for FIXED vs ADAPTIVE (HW_ISP)."""
    rows = load(rdir, "E6_segments.csv", po)
    from .gen import load_set
    from .run import segments
    meta = load_set("NONSTAT")[3]
    segs = segments(meta)
    sy, tau = meta["sigma_y"], meta["tau_fixed"]
    floor = 1e-7
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(9.6, 3.8))
    xl = [f"pages {j}-{j + n - 1}\nnoise x{sc:g}" for j, n, sc in segs]
    for mode, off in (("FIXED", -0.12), ("ADAPTIVE", 0.12)):
        for i, (j, n, sc) in enumerate(segs):
            N = n * defs.PAGE_SAMPLES
            n_ev = meta["n_events"] * n / defs.FLASH_PAGES
            d = model.predict_fixed(tau / (sy * sc), N, n_ev, 5.0 / sc) if mode == "FIXED" \
                else model.predict_adaptive(4.0, N, n_ev, 5.0 / sc)
            kw = dict(color=COLOR[mode], lw=2.2,
                      label=f"{mode} predicted" if i == 0 else None)
            a1.plot([i - 0.35, i + 0.35], [max(d["p_fa_ev"], floor)] * 2, **kw)
            a2.plot([i - 0.35, i + 0.35], [d["p_d"]] * 2, **kw)
        g = group([r for r in rows if r["mode"] == mode], ["segment"])
        if g:
            idx = sorted(s for (s,) in g)
            fa = [stats(g[(s,)], "p_fa_ev")[0] for s in idx]
            pdv = [stats(g[(s,)], "p_d")[0] for s in idx]
            a1.scatter([s + off for s in idx], [max(v, floor) for v in fa],
                       marker="o", s=50, facecolor="white", edgecolor=COLOR[mode],
                       linewidth=1.8, zorder=5, label=f"{mode} measured")
            for s, v in zip(idx, fa):
                if v == 0:
                    a1.annotate("0", (s + off, floor), xytext=(0, 6), textcoords="offset points",
                                ha="center", fontsize=7, color=INK2)
            a2.scatter([s + off for s in idx], pdv, marker="o", s=50, facecolor="white",
                       edgecolor=COLOR[mode], linewidth=1.8, zorder=5,
                       label=f"{mode} measured")
    for ax in (a1, a2):
        ax.set_xticks(range(len(segs)), xl, fontsize=8)
        ax.grid(axis="x", visible=False)
    a1.set(yscale="log", ylim=(floor * 0.5, 1e-1), ylabel="P_FA,ev (false events / sample)",
           title=f"(a) False alarms (values < {floor:g} drawn at the floor)")
    a2.set(ylim=(0, 1.05), ylabel="P_D", title="(b) Detection probability")
    a1.legend(fontsize=8, loc="upper right")
    fig.suptitle(f"MS5b  ADAPTIVE k = 4 holds P_FA when noise changes; FIXED tau = {tau} does not "
                 f"(NONSTAT, HW_ISP)", fontsize=10.5)
    finish(fig, rdir / "fig_MS5b.png", p.note(), bool(rows))


def fig_MS6(rdir, p, po, baud):
    """E7: speedup vs link bandwidth B_L; ISP loses when the link is fast."""
    rows = [] if po else [r for f in sorted(rdir.glob("E7_*.csv")) for r in read_rows(f)]
    npg, k = 64, 4.0
    B = np.logspace(3, 8, 200)                       # byte/s, up to 100 MB/s
    fig, ax = plt.subplots(figsize=(7.0, 4.2))
    for e in ("SW", "HW"):
        sp = [pred_t("HOST", "ADAPTIVE", k, npg, b * 10, p) / pred_t(e, "ADAPTIVE", k, npg, b * 10, p)
              for b in B]
        ax.plot(B, sp, color=COLOR[e], label=f"{LABEL[e]} predicted")
        sp = np.array(sp)
        cross = np.flatnonzero((sp[:-1] >= 1) & (sp[1:] < 1))
        if cross.size:
            bx = B[cross[0]]
            ax.annotate(f"{LABEL[e]} loses\nabove {bx / 1e3:.3g} KB/s", (bx, 1), fontsize=8,
                        color=INK2, xytext=(8, 18), textcoords="offset points",
                        arrowprops=dict(arrowstyle="-", color=INK2, lw=0.8))
    g = group(rows, ["exec", "baud"])
    for e in ("SW", "HW"):
        pts = []
        for (ee, bd), rs in g.items():
            if ee == e and ("HOST", bd) in g:
                pts.append((model.link_Bps(bd),
                            stats(g[("HOST", bd)], "t_e2e_s")[0] / stats(rs, "t_e2e_s")[0]))
        if pts:
            ax.scatter(*zip(*sorted(pts)), s=55, facecolor="white", edgecolor=COLOR[e],
                       linewidth=1.8, zorder=5, label=f"{LABEL[e]} measured")
    ax.axhline(1, color=INK, lw=1, ls=(0, (4, 3)))
    ax.text(B[0], 1.08, "speedup = 1", fontsize=8, color=INK2)
    ax.axvline(model.link_Bps(defs.UART_BAUD_DEFAULT), color=GRID, lw=1.5, zorder=0)
    ax.text(model.link_Bps(defs.UART_BAUD_DEFAULT) * 1.1, ax.get_ylim()[1] * 0.5,
            "UART 115200", fontsize=8, color=INK2)
    ax.set(xscale="log", yscale="log", xlabel="link bandwidth B_L (byte/s)",
           ylabel="speedup vs HOST (x)",
           title="MS6  A faster link shrinks the ISP gain (STAT 64 pages, ADAPTIVE k = 4)")
    plain_log(ax.yaxis)
    ax.legend(fontsize=8, loc="lower left")
    finish(fig, rdir / "fig_MS6.png", p.note(), bool(rows))


def oracle_g():
    """ORACLE_G per real data set (host/realdata/bench10_summary.json): F1 of the best single
    fixed threshold per trial chosen WITH the truth (bound for fixed thresholds only)."""
    import json
    f = defs.ROOT / "host/realdata/bench10_summary.json"
    if not f.exists():
        return {}
    return {d: og for d, og, _ol, _b in json.loads(f.read_text())}


def fig_S1(rdir, p, po, baud):
    """S1: real data, best F1 per data set for ADAPTIVE and ROBUST (Golden or board)."""
    f = rdir / "S1_summary.csv"
    if po or not f.exists():
        print("S1: no results/S1_summary.csv (run `python -m isp.run exp S1`); skipped")
        return
    rows = read_rows(f)
    sets = [s for s in dict.fromkeys(r["set"] for r in rows) if s != "MEAN"] + ["MEAN"]
    by = {(r["set"], r["mode"]): r for r in rows}
    og = oracle_g()
    if og and all(s in og for s in sets if s != "MEAN"):
        og["MEAN"] = float(np.mean([og[s] for s in sets if s != "MEAN"]))
    fig, ax = plt.subplots(figsize=(7.4, 0.42 * len(sets) + 1.9))
    h = 0.38
    for i, mode in enumerate(("ADAPTIVE", "ROBUST")):
        ys = np.arange(len(sets)) + (i - 0.5) * h
        v = [by[(s, mode)]["f1"] if (s, mode) in by else np.nan for s in sets]
        ax.barh(ys, v, h, color=COLOR[mode], edgecolor="white", label=mode)
        for y, s, x in zip(ys, sets, v):
            if np.isfinite(x):
                k = by[(s, mode)]["best_k"]
                ax.text(max(x, og.get(s, 0.0)) + 0.015, y,
                        f"{x:.2f}" + (f"  (k={k:g})" if k != "" else ""),
                        va="center", fontsize=7.5, color=INK2)
    if any(s in og for s in sets):
        ys = [i for i, s in enumerate(sets) if s in og]
        ax.scatter([og[sets[i]] for i in ys], ys, marker="|", s=420, color=INK, linewidths=2,
                   zorder=5, label="best fixed threshold, chosen with the truth (bench10)")
    ax.set_yticks(range(len(sets)), sets)
    ax.invert_yaxis()
    ax.grid(axis="y", visible=False)
    ax.set(xlim=(0, 1.15), xlabel="F1 at the best k for each data set and mode",
           title="S1  Real data: one rule for every set (best k per set and mode)")
    ax.legend(fontsize=8, loc="upper center", bbox_to_anchor=(0.45, -0.09), ncol=3, frameon=False)
    n_tr = {r["set"]: r.get("n_trials", "") for r in rows}
    src = "Golden Model, mean F1 over each set's trials"
    board = rdir / "S1_board.csv"
    if board.exists():
        hw = [r for r in read_rows(board) if r.get("exec") == "HW"]
        if hw:
            ok = sum(1 for r in hw if r.get("bitexact") == 1)
            src += f"; board HW_ISP: {ok} / {len(hw)} runs bit-exact on {len({r['set'] for r in hw})} trials"
    if any(n_tr.values()):
        ax.set_yticks(range(len(sets)), [f"{s}  (n={n_tr.get(s, '')})" if s != "MEAN" else s
                                         for s in sets])
    finish(fig, rdir / "fig_S1.png", f"source: {src}. ROBUST = V9 (02-algorithm 3.5).", True)


def fig_S1P(rdir, p, po, baud):
    """S1P: real data on the board (trial 0 of each set). (a) speedup vs HOST for SW_ISP
    (software on the RISC-V core) and HW_ISP, ROBUST; (b) F1 against HW_ISP speedup,
    ADAPTIVE -> ROBUST, each at its own best k."""
    f = rdir / "S1_perf_summary.csv"
    if po or not f.exists():
        print("S1P: no results/S1_perf_summary.csv (run `python -m isp.run exp S1P --port ...`); skipped")
        return
    rows = read_rows(f)
    by = {(r["group"], r["exec"], r["mode"]): r for r in rows}
    groups = list(dict.fromkeys(r["group"] for r in rows))
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12.0, 0.36 * len(groups) + 2.4),
                                 gridspec_kw=dict(width_ratios=[1.15, 1]))
    h = 0.38
    for i, ex in enumerate(("SW", "HW")):
        ys = np.arange(len(groups)) + (i - 0.5) * h
        v = [by[(g, ex, "ROBUST")]["speedup"] if (g, ex, "ROBUST") in by else np.nan for g in groups]
        a1.barh(ys, v, h, color=COLOR[ex], edgecolor="white", label=f"{LABEL[ex]} ROBUST")
        for y, x in zip(ys, v):
            if np.isfinite(x):
                a1.text(x * 1.06, y, f"{x:.0f}x", va="center", fontsize=7.5, color=INK2)
    a1.set_xscale("log")
    plain_log(a1.xaxis)
    a1.set_yticks(range(len(groups)), groups)
    a1.invert_yaxis()
    a1.grid(axis="y", visible=False)
    a1.set(xlabel="speedup vs HOST = T_e2e(HOST) / T_e2e (log)",
           title="(a) Same request, three places to detect (ROBUST)")
    a1.set_xlim(1, max(r["speedup"] for r in rows) * 2.2)
    a1.legend(fontsize=8, loc="lower right")
    for g in groups:
        ka, kr = by.get((g, "HW", "ADAPTIVE")), by.get((g, "HW", "ROBUST"))
        if not (ka and kr):
            continue
        a2.annotate("", xy=(kr["f1"], kr["speedup"]), xytext=(ka["f1"], ka["speedup"]),
                    arrowprops=dict(arrowstyle="->", color=GRID, lw=1.4))
        a2.scatter(ka["f1"], ka["speedup"], s=36, color=COLOR["ADAPTIVE"], zorder=4)
        a2.scatter(kr["f1"], kr["speedup"], s=36, color=COLOR["ROBUST"], zorder=4)
        a2.annotate(g.split(" ", 1)[0], (kr["f1"], kr["speedup"]), fontsize=7.5, color=INK2,
                    xytext=(4, 3), textcoords="offset points")
    a2.scatter([], [], s=36, color=COLOR["ADAPTIVE"], label="HW_ISP ADAPTIVE")
    a2.scatter([], [], s=36, color=COLOR["ROBUST"], label="HW_ISP ROBUST")
    a2.set_yscale("log")
    plain_log(a2.yaxis)
    a2.set(xlim=(-0.02, 1.02), xlabel="F1 (this trial, own best k)", ylabel="speedup vs HOST (log)",
           title="(b) ADAPTIVE -> ROBUST on the accelerator")
    a2.legend(fontsize=8, loc="upper right")
    fig.suptitle("S1P  Real data on the FPGA: HOST vs SW_ISP (RISC-V core) vs HW_ISP", fontsize=10.5)
    nrep = max(r["reps"] for r in rows)
    ok = all(r["bitexact"] == 1 for r in rows)
    finish(fig, rdir / "fig_S1P.png",
           f"board, trial 0 of each set, {nrep} repeats, 115200 baud; k = each mode's best k from S1 "
           f"(Golden, all trials). Numbers in (b) = data set. All runs bit-exact: {'yes' if ok else 'NO'}.",
           True)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("fig", choices=FIGS + ["all"])
    ap.add_argument("--predict-only", action="store_true",
                    help="ignore measured CSVs: model curves with assumed constants")
    ap.add_argument("--results", default=str(defs.RESULTS), help="CSV input and figure output folder")
    ap.add_argument("--baud", type=int, default=defs.UART_BAUD_DEFAULT, help="link for the model")
    ap.add_argument("--c-sw", type=float, help="override c_sw (cycles/sample)")
    ap.add_argument("--c-fw", type=float, help="override c_fw (cycles/page)")
    ap.add_argument("--c-rd", type=float, help="override c_rd (cycles/word)")
    ap.add_argument("--no-tr", action="store_true",
                    help="data from the P03 board (no flash, no tR): MS1 and the MS2 draft")
    a = ap.parse_args(argv)
    rdir = Path(a.results)
    rdir.mkdir(parents=True, exist_ok=True)
    style()
    p = fit_params(rdir, a.predict_only, with_tr=not a.no_tr)
    for name in ("c_sw", "c_fw", "c_rd"):
        v = getattr(a, name)
        if v is not None:
            setattr(p, name, v)
            p.src[name] = "given"
    for f in (FIGS if a.fig == "all" else [a.fig]):
        globals()[f"fig_{f}"](rdir, p, a.predict_only, a.baud)


if __name__ == "__main__":
    main()
