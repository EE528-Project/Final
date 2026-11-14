"""Figures: current algorithm (ADAPTIVE = V0, as computed by the golden model) vs proposed V9 on real data.

    python host/realdata/plot_results.py      -> host/realdata/figs/*.png

fig1  F1 on 10 real data sets (from bench10_summary.json), with ORACLE_G as reference
fig2  one ECG page pair: golden threshold vs V9 location + threshold, detections vs true beats
"""

import json
import math
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "host"))
sys.path.insert(0, str(HERE))
from isp import defs, golden  # noqa: E402
import ablation as AB  # noqa: E402
import bench10 as B  # noqa: E402
import run_ecg as E  # noqa: E402
import validate as VA  # noqa: E402

OUT = HERE / "figs"
P = defs.PAGE_SAMPLES
GOLD, V9C, REF = "#eb6834", "#2a78d6", "#8a8984"
INK, INK2, GRID = "#0b0b0b", "#52514e", "#e4e3df"

plt.rcParams.update({
    "font.size": 10, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
    "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False,
    "figure.facecolor": "#fcfcfb", "axes.facecolor": "#fcfcfb", "savefig.facecolor": "#fcfcfb",
})

NAMES = {
    "1 ECG MIT-BIH": "ECG (MIT-BIH, 43 rec.)", "2 NSTDB ECG+noise": "ECG + electrode noise",
    "3 Kepler PDCSAP": "Kepler transits (PDC)", "4 Kepler SAP": "Kepler transits (raw SAP)",
    "5 NSTDB noise": "Biomedical noise *", "6 EEG": "Scalp EEG *", "7 Seismic": "Seismic *",
    "8 Audio": "Environmental audio *", "9 Vibration": "Bearing vibration *",
    "10 GW strain": "Gravitational-wave strain *",
}


def fig1():
    S = json.load(open(HERE / "bench10_summary.json"))
    names = [NAMES[d] for d, *_ in S]
    og = np.array([o for _, o, _, _ in S])
    v0 = np.array([b["V0"] for *_, b in S])
    v9 = np.array([b["V9"] for *_, b in S])
    yy = np.arange(len(S))[::-1]

    fig, ax = plt.subplots(figsize=(8.4, 6.0))
    ax.grid(axis="x", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    for i in range(len(S)):
        ax.plot([v0[i], v9[i]], [yy[i]] * 2, color=GRID, lw=3, solid_capstyle="round", zorder=1)
    ax.scatter(og, yy, marker="|", s=260, lw=2, color=REF, zorder=2,
               label="Best fixed threshold, chosen with ground truth (ORACLE_G)")
    ax.scatter(v0, yy, s=70, color=GOLD, edgecolor="#fcfcfb", lw=1.5, zorder=3,
               label="Current algorithm (ADAPTIVE)")
    ax.scatter(v9, yy, s=70, marker="D", color=V9C, edgecolor="#fcfcfb", lw=1.5, zorder=4,
               label="Proposed algorithm (V9, data-chosen baseline)")
    for i in range(len(S)):
        d = v9[i] - v0[i]
        ax.text(1.02, yy[i], f"{v0[i]:.2f} -> {v9[i]:.2f}" + (f"  (+{d:.2f})" if d >= 0.005 else ""),
                va="center", ha="left", color=INK, fontsize=9, transform=ax.get_yaxis_transform())
    ax.set_yticks(yy, names)
    ax.set_xlim(0, 1)
    ax.set_xlabel("F1 score (higher is better)")
    ax.set_title("Real data, one rule for all 10 sets: current vs proposed algorithm",
                 loc="left", color=INK, fontsize=12, pad=58)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=1, frameon=False, fontsize=8.5,
              handletextpad=0.4)
    fig.text(0.01, 0.045, "* real recorded noise + injected pulses (exact truth).  "
             "Without *: real events (annotated beats, catalogued planet transits).", fontsize=7.5, color=INK2)
    fig.text(0.01, 0.015, "Same 16-tap filter for all detectors; best k per detector per set. "
             "Where only one marker shows, both detectors score the same.", fontsize=7.5, color=INK2)
    fig.subplots_adjust(left=0.27, right=0.80, top=0.80, bottom=0.15)
    fig.savefig(OUT / "fig1_f1_10sets.png", dpi=200)
    plt.close(fig)


def thresholds_v9(y, k):
    yf = y.astype(float)
    pages = yf.reshape(-1, P)
    cands = [np.zeros_like(yf), np.repeat(np.median(pages, axis=1), P),
             B.loc_blocks(yf, 512), B.loc_blocks(yf, 256), B.loc_blocks(yf, 128)]
    res = np.stack([np.abs(yf - c).reshape(-1, P).mean(1) for c in cands])
    pick = res.argmin(0)
    loc = np.concatenate([cands[pick[j]][j * P:(j + 1) * P] for j in range(len(pick))])
    return loc, np.repeat(k * B.C * res.min(0), P), pick


def fig2():
    AB.GAMMA = 1.475
    # pick the record with the largest V9 - V0 gap (both at their own best k on that record)
    best = None
    for r in sorted(set(E.RECS) | set(VA.HELD)):
        (x, beats), = VA.ecg_windows("mitdb", r, [0])
        y = golden.filter_y(x, B.H)
        sc = B.make_scorer(list(beats + E.LAG), E.TOL)
        f = {d: max((sc(B.detect(y, d, k))["f1"], k) for k in B.KS) for d in ("V0", "V9")}
        gap = f["V9"][0] - f["V0"][0]
        if best is None or gap > best[0]:
            best = (gap, r, x, y, beats, sc, f)
    _, r, x, y, beats, sc, f = best
    (f0, k0), (f9, k9) = f["V0"], f["V9"]
    yf = y.astype(float)
    tau0 = np.repeat(k0 * B.C * np.abs(yf).reshape(-1, P).mean(1), P)
    loc9, tau9, _ = thresholds_v9(y, k9)
    det0, det9 = B.detect(y, "V0", k0), B.detect(y, "V9", k9)
    truth = beats + E.LAG

    # show the 2 pages with the most golden-model errors
    def errs(det, a, b):
        tp = sum(1 for t in truth if a <= t < b and any(abs(p - t) <= E.TOL for p in det))
        n = sum(1 for t in truth if a <= t < b)
        fp = sum(1 for p in det if a <= p < b and not any(abs(p - t) <= E.TOL for t in truth))
        return (n - tp) + fp
    j = max(range(len(yf) // P - 1), key=lambda q: errs(det0, q * P, (q + 2) * P))
    a, b = j * P, (j + 2) * P
    t = np.arange(a, b)
    sec = t / 360.0

    fig, axs = plt.subplots(2, 1, figsize=(9, 6.2), sharex=True)
    for ax, title, thr, det, col, fk in (
            (axs[0], "Current algorithm (ADAPTIVE): threshold around 0", tau0, det0, GOLD, (f0, k0)),
            (axs[1], "Proposed algorithm (V9): threshold around the data-chosen baseline", loc9 + tau9, det9, V9C, (f9, k9))):
        ax.plot(sec, yf[a:b], color=INK2, lw=0.8, label="Filter output y")
        if ax is axs[1]:
            ax.plot(sec, loc9[a:b], color=V9C, lw=1.2, ls=":", label="Chosen baseline (location)")
        ax.plot(sec, thr[a:b], color=col, lw=2, label="Threshold")
        tt = [q for q in truth if a <= q < b]
        ax.scatter(np.array(tt) / 360.0, [yf[a:b].max() * 1.12] * len(tt), marker="v", s=28,
                   color=INK, label="True beat (annotation)")
        hit = [p for p in det if a <= p < b and any(abs(p - q) <= E.TOL for q in truth)]
        miss = [p for p in det if a <= p < b and p not in hit]
        ax.scatter(np.array(hit) / 360.0, yf[hit], s=40, color=col, edgecolor="#fcfcfb", lw=1, zorder=5,
                   label="Detection (correct)")
        ax.scatter(np.array(miss) / 360.0, yf[miss], s=50, marker="x", color="#d03b3b", lw=2, zorder=5,
                   label="False alarm")
        kt = "at every k" if fk[0] == 0 else f"at best k = {fk[1]:g}"
        ax.set_title(f"{title}   (record {r}, F1 {fk[0]:.2f} {kt})", loc="left",
                     fontsize=10, color=INK)
        ax.grid(axis="y", color=GRID, lw=0.8)
        ax.set_ylabel("y (LSB)")
    axs[1].set_xlabel("time (s)")
    hs, ls = {}, {}
    for ax in axs:
        for h_, l_ in zip(*ax.get_legend_handles_labels()):
            if l_ not in ls:
                ls[l_] = h_
    fig.legend(ls.values(), ls.keys(), loc="lower center", ncol=4, frameon=False, fontsize=8)
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    fig.savefig(OUT / "fig2_ecg_example.png", dpi=200)
    plt.close(fig)
    print(f"fig2: record {r}, pages {j}-{j + 1}, V0 F1 {f0:.2f} (k{k0:g}), V9 F1 {f9:.2f} (k{k9:g})")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    fig1()
    fig2()
    print(f"saved to {OUT}")
