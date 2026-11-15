"""S05 illustration: one fixed tau vs tau set per page, when noise doubles on page 2.

Synthetic Gaussian noise (illustration only, not a measurement). k = 4.
Output: fig_s05_fixed_tau.png (same folder)
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

NAVY, ORANGE, GRAY, TEXT = "#1F3081", "#E8590C", "#A6A6A6", "#1A1A1A"
N, K = 2048, 4.0                       # samples per page, dial
rng = np.random.default_rng(3)
sig = np.r_[np.full(N, 1.0), np.full(N, 2.0)]   # noise std: page 1 = 1, page 2 = 2
y = rng.normal(0, 1, 2 * N) * sig
for c, a in [(500, 7), (1500, 7), (2600, 14), (3500, 14)]:   # 2 pulses per page, same SNR
    y[c - 8:c + 8] += a * np.sin(np.linspace(0, np.pi, 16))
tau_fixed = K * 1.0
tau_page = K * sig
pulse = np.zeros(2 * N, bool)
for c in (500, 1500, 2600, 3500):
    pulse[c - 8:c + 8] = True
fa = (y > tau_fixed) & ~pulse                    # samples above fixed tau that are not a pulse
fa_fixed = [int(fa[:N].sum()), int(fa[N:].sum())]

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 17})
fig, ax = plt.subplots(figsize=(11.0, 3.6), dpi=200)
x = np.arange(2 * N)
ax.plot(x, y, color="#C9CEDF", lw=0.6)
ax.plot(x, np.full(2 * N, tau_fixed), color=ORANGE, lw=2.5, label="one fixed τ (set on page 1)")
ax.plot(x, tau_page, color=NAVY, lw=2.5, ls="--", label="τ set per page (PACT)")
ax.scatter(x[fa], y[fa], s=10, color=ORANGE, zorder=3)
ax.axvline(N, color=TEXT, lw=1)
ax.text(N * 0.5, -11.5, "page 1: noise σ", ha="center", color=TEXT)
ax.text(N * 1.5, -11.5, "page 2: noise 2σ", ha="center", color=TEXT)
ax.text(N * 1.0 + 60, 19.0, f"fixed τ: {fa_fixed[1]} false alarms", ha="left", color=ORANGE,
        fontweight="bold")
ax.text(60, 19.0, f"fixed τ: {fa_fixed[0]} false alarms", ha="left", color=TEXT)
ax.set_ylim(-13, 21)
ax.set_xlim(0, 2 * N)
ax.set_xticks([])
ax.set_yticks([])
for s in ax.spines.values():
    s.set_visible(False)
ax.legend(loc="upper left", bbox_to_anchor=(0.0, -0.02), ncol=2, frameon=False, fontsize=17)
fig.tight_layout()
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fig_s05_fixed_tau.png")
fig.savefig(out)
print(out, fa_fixed)
