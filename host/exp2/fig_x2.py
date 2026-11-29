"""Final slide S07 figure (X2): held-out recall at the same byte budget, 7 generic first-stage detectors.

Reads the two tables from results/X2_report.md (per-signal knob and shared knob, rho <= 2).
    cd host && python exp2/fig_x2.py      # -> results/fig_X2_parity.png
"""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
NAMES = {"fixed (query-start cal.)": "Fixed", "running mean/dev": "Running mean", "STA/LTA": "STA/LTA",
         "MAD (centred)": "Sliding MAD", "CA-CFAR": "CA-CFAR", "OS-CFAR": "OS-CFAR", "PACT": "PACT"}
HEADS = {"tuned": "## Per-signal knob (LOGO): held-out recall at mean rho <= 2",
         "shared": "## Shared knob, byte budget (every other signal rho <= 2): held-out recall"}


def table(txt, head):
    out, on = {}, False
    for line in txt.splitlines():
        if line.startswith(head):
            on = True
            continue
        if on and line.startswith("## "):
            break
        if on and line.startswith("| ") and not line.startswith("| detector") and not line.startswith("|---"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            if cells[0] in NAMES:
                out[NAMES[cells[0]]] = float(cells[-1])
    return out


def main():
    txt = (ROOT / "results" / "X2_report.md").read_text()
    tuned, shared = table(txt, HEADS["tuned"]), table(txt, HEADS["shared"])
    order = sorted(NAMES.values(), key=lambda n: shared[n])
    plt.rcParams.update({"font.size": 18, "font.family": "DejaVu Sans"})
    fig, ax = plt.subplots(figsize=(11, 6.2), dpi=200)
    y = range(len(order))
    h = 0.36
    ax.barh([i + h / 2 for i in y], [tuned[n] for n in order], height=h, color="#84b9f3", edgecolor="white", lw=2,
            label="Knob tuned per signal", zorder=3)
    ax.barh([i - h / 2 for i in y], [shared[n] for n in order], height=h,
            color=["#257de0" if n == "PACT" else "#6b6b6b" for n in order], edgecolor="white", lw=2,
            label="One knob shared across signals", zorder=3)
    for i, n in enumerate(order):
        ax.text(shared[n] + 0.006, i - h / 2, f"{shared[n]:.3f}", va="center", fontsize=14, color="#222222")
        ax.text(tuned[n] + 0.006, i + h / 2, f"{tuned[n]:.3f}", va="center", fontsize=14, color="#222222")
    ax.set_yticks(list(y))
    ax.set_yticklabels(order)
    for t in ax.get_yticklabels():
        if t.get_text() == "PACT":
            t.set_fontweight("bold")
    ax.set_xlim(0.5, 1.04)
    ax.set_xlabel("Held-out recall at the same byte budget (mean of 7 signals)")
    ax.grid(axis="x", color="#e5e5e5", lw=1, zorder=0)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color("#999999")
    ax.legend(loc="lower center", bbox_to_anchor=(0.45, 1.0), ncol=2, frameon=False, fontsize=14)
    fig.text(0.01, 0.01, "Same 16-tap front-end for all; bytes <= 2x the true events; held-out groups (X2)", fontsize=12,
             color="#555555")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(ROOT / "results" / "fig_X2_parity.png")
    print("results/fig_X2_parity.png", {n: (tuned[n], shared[n]) for n in order})


if __name__ == "__main__":
    main()
