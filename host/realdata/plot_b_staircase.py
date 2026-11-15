"""Backup slide: the five staircase baselines on one real ECG page, and what each one does.

One page of MIT-BIH ECG (bench10 trial, repo integer Golden Model, k = 3.5). For every candidate
c = 0..4 the page is detected as if c were chosen: tau_c = tau_from_sum(S_c, K), d = y - L_c,
events = runs of d > tau_c, scored against the annotated beats (bench10 scorer, same tolerance).

Output: figs/fig_b_staircase.png, and the table printed on stdout
Usage : python realdata/plot_b_staircase.py [trial page]      (from host/, default 1 19)
"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
from isp import defs, golden  # noqa: E402
import bench10 as B  # noqa: E402

NAVY, ORANGE, GRAY, TEXT = "#1F3081", "#E8590C", "#A6A6A6", "#1A1A1A"
NAMES = ["0: zero", "1: page level", "2: 512-sample", "3: 256-sample", "4: 128-sample"]
COLORS = ["#BFBFBF", "#7F7F7F", "#9DB2E0", "#5A78C8", NAVY]
K_DIAL = 3.5


def main():
    ti, j = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (1, 19)
    tr = B.ds_ecg()[ti]
    x = np.asarray(tr["x"])
    P = defs.PAGE_SAMPLES
    K = golden.k_to_K(K_DIAL)
    y = golden.filter_y(x, tr["h"], 0, len(x) // P)
    yp = y[j * P:(j + 1) * P]
    yb = yp.reshape(defs.V9_NBLK, -1)
    L = np.array(golden.robust_locations([int(v) for v in yb.sum(axis=1)]))
    S = [int(np.abs(yb - L[c][:, None]).sum()) for c in range(defs.V9_NCAND)]
    cs = golden.robust_select(S)
    rows = []
    for c in range(defs.V9_NCAND):
        tau = golden.tau_from_sum(S[c], K, defs.MODE_ROBUST)
        d = (yb - L[c][:, None]).reshape(-1)
        pos = [p + j * P for p in B.runs(d > tau, d)]
        sc = tr["scorer"](pos)
        rows.append(dict(c=c, S=S[c], tau=tau, tp=sc["tp"], fp=sc["fp"]))

    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 16})
    fig, ax = plt.subplots(figsize=(12.2, 4.0), dpi=200)
    n = np.arange(P)
    ax.plot(n, yp, color="#C9CEDF", lw=0.8, label="filter output y")
    for c in range(defs.V9_NCAND):
        stair = np.repeat(L[c], P // defs.V9_NBLK)
        lw = 3.2 if c == cs else 1.8
        ax.plot(n, stair, color=ORANGE if c == cs else COLORS[c], lw=lw,
                label=NAMES[c] + ("  (chosen)" if c == cs else ""), drawstyle="steps-post")
    for b in range(1, defs.V9_NBLK):
        ax.axvline(b * (P // defs.V9_NBLK), color="#EEEEEE", lw=0.8, zorder=0)
    lo, hi = np.percentile(yp, 0.5), np.percentile(yp, 99.5)
    ax.set_ylim(lo - 0.1 * (hi - lo), hi + 0.1 * (hi - lo))
    ax.set_xlim(0, P)
    ax.set_xlabel("sample in page (16 blocks of 128)")
    ax.set_yticks([])
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.28), ncol=3, frameon=False, fontsize=16,
              columnspacing=1.2, handlelength=1.6)
    fig.tight_layout()
    out = os.path.join(HERE, "figs", "fig_b_staircase.png")
    fig.savefig(out, bbox_inches="tight")
    print(out)
    print("trial", ti, "page", j, "chosen c* =", cs)
    for r in rows:
        print("c=%d  S/S*=%.2f  tau=%d  hits=%d  false=%d" % (r["c"], r["S"] / S[cs], r["tau"], r["tp"], r["fp"]))


if __name__ == "__main__":
    main()
