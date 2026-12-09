"""Figure for the LJH evaluation part (S12), drawn at the size placed on the slide, Malgun Gothic 20 pt.
S11 uses s11_agree.png from make_hjj_figs.py.

    python slides/final_v2/make_ljh_figs.py   -> media/s12_join.png

S12  measured: days whose answer, joined after a lost message, differs from the one-query answer
     (results/X149_consistency.md: 33 of 420 vs 0 of 420)
"""
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RES = ROOT / "results"
MEDIA = HERE / "media"
for d in (Path.home() / "Workspace_ubuntu", Path("C:/Windows/Fonts")):
    if (d / "malgun.ttf").exists():
        for f in ("malgun.ttf", "malgunbd.ttf"):
            font_manager.fontManager.addfont(str(d / f))
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=str(d / "malgun.ttf")).get_name()
        break
PT = 20
NAVY, INK, GREY, ROSE = "#1F3081", "#262626", "#7F7F7F", "#CC6677"


def _closed_axes(ax):
    ax.tick_params(axis="y", labelsize=PT, direction="in", right=True)
    ax.tick_params(axis="x", direction="in", top=True)
    for s in ax.spines.values():
        s.set_linewidth(1.2)


# ------------------------------------------------------------------ S12
def s12():
    """Intent: after a lost message, re-asked pages joined to the first answer change the list on some days when the
    warm-up starts at the request, and on no day with the fixed start."""
    txt = (RES / "X149_consistency.md").read_text(encoding="utf-8")
    cw = re.search(r"B CW: station-days whose stitched list differs \| [0-9.]+ \((\d+) of (\d+)\)", txt)
    fs = re.search(r"B GLs: station-days whose stitched list differs \| [0-9.]+ \((\d+) of (\d+)\)", txt)
    n_cw, tot = int(cw.group(1)), int(cw.group(2))
    n_fs, tot2 = int(fs.group(1)), int(fs.group(2))
    assert tot == tot2 == 420 and n_cw == 33 and n_fs == 0
    vals = [100 * n_cw / tot, 100 * n_fs / tot]
    fig = plt.figure(figsize=(5.6, 3.85), dpi=300)
    ax = fig.add_axes([0.2, 0.25, 0.76, 0.7])
    x = [0, 1]
    ax.bar(x, [vals[0], 0.12], 0.55, color=[ROSE, NAVY], edgecolor=INK, lw=0.8)
    ax.text(0, vals[0] + 0.35, f"{vals[0]:.1f} %", ha="center", va="bottom", fontsize=PT, color=INK)
    ax.text(1, 0.5, "0 %", ha="center", va="bottom", fontsize=PT, color=INK)
    ax.set_xticks(x)
    ax.set_xticklabels(["Warm-up from\nthe request", "Fixed\nstart"], fontsize=PT)
    ax.set_xlim(-0.6, 1.6)
    ax.set_ylim(0, 10.5)
    ax.set_yticks([0, 5, 10])
    ax.set_ylabel("Days that differ (%)", fontsize=PT)
    _closed_axes(ax)
    ax.tick_params(axis="x", which="both", top=False, bottom=False)
    fig.savefig(MEDIA / "s12_join.png", dpi=300, transparent=True)
    plt.close(fig)
    print("S12", n_cw, "of", tot, "vs", n_fs, "of", tot2)


if __name__ == "__main__":
    s12()
    print(MEDIA)
