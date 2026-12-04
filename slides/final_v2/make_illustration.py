"""S03 illustration: a MERMAID float in the ocean, what it hears, and how it reports (flat style, drawn at slide size).

    python3 slides/final_v2/make_illustration.py   -> media/float_scene.png

Scene (simple icons, not to scale): the application at a glance. A float (plain rectangle) in the sea hears earthquakes and whale calls
and sends an event list to an Iridium satellite. Both sources are ones the float records (hydrophone, below 20 Hz:
earthquake P waves and T-phases, fin and blue whale calls).
Colours: muted (FIGURE_STYLE.md), no gradients or shadows; labels Malgun Gothic 20 pt at the size placed on the slide.
"""
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402
from matplotlib.patches import Arc, Circle, FancyArrowPatch, PathPatch, Polygon, Rectangle  # noqa: E402
from matplotlib.path import Path as MPath  # noqa: E402
from matplotlib.transforms import Affine2D  # noqa: E402

HERE = Path(__file__).resolve().parent
FONT = Path.home() / "Workspace_ubuntu" / "malgun.ttf"
FONTB = Path.home() / "Workspace_ubuntu" / "malgunbd.ttf"
for f in (FONT, FONTB):
    font_manager.fontManager.addfont(str(f))
plt.rcParams["font.family"] = font_manager.FontProperties(fname=str(FONT)).get_name()

W, H = 6.7, 3.6                        # inches = size on the slide (S03 left of the service table)
PT = 20                                # label size at that size
SKY, SEA, DEEP, FLOOR = "#F4F6FA", "#DCE6F2", "#C9D7EA", "#E6DCB8"
NAVY, INK, QUAKE, WHALE, GREY = "#1F3081", "#262626", "#CC6677", "#117733", "#7F7F7F"

fig = plt.figure(figsize=(W, H), dpi=300)
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, 100)
ax.set_ylim(0, 49)
ax.axis("off")

# layers: sky, sea, sea floor
ax.add_patch(Rectangle((0, 38), 100, 11, color=SKY, lw=0))
ax.add_patch(Rectangle((0, 7), 100, 31, color=SEA, lw=0))
ax.add_patch(Polygon([(0, 7), (35, 7.8), (60, 6.6), (100, 7.6), (100, 0), (0, 0)], closed=True, color=FLOOR, lw=0))
ax.plot([0, 100], [38, 38], color=NAVY, lw=1.2)


def whale(x, y, s, color):
    """Simple whale icon (side view, head left), size s = length / 20."""
    P = lambda u, v: (x + u * s, y + v * s)  # noqa: E731
    verts = [P(0, 1), P(0, 4), P(6, 5), P(11, 4), P(14, 3.5), P(16, 2.6), P(17, 2.0),        # back
             P(19.6, 4.6), P(19.8, 3.0), P(18.6, 1.4),                                       # upper fluke
             P(19.8, 0.4), P(19.8, -1.2), P(17.0, 0.6),                                      # lower fluke
             P(14, -0.8), P(8, -2.2), P(3, -1.5), P(1, -1.2), P(0, -0.3), P(0, 1)]           # belly
    codes = [MPath.MOVETO] + [MPath.CURVE4] * 6 + [MPath.LINETO, MPath.CURVE3, MPath.CURVE3,
                                                   MPath.CURVE3, MPath.CURVE3, MPath.LINETO] + [MPath.CURVE4] * 6
    ax.add_patch(PathPatch(MPath(verts, codes), facecolor=color, edgecolor="none", zorder=4))
    ax.add_patch(Polygon([P(6, -0.6), P(9, -0.9), P(7, -2.6)], closed=True, facecolor=color, zorder=4))  # flipper
    ax.add_patch(Circle(P(2.6, 1.6), 0.35 * s, facecolor="white", zorder=5))                            # eye


def float_icon(x, y, w=3.6, h=6.0):
    """The float as a plain upright rectangle."""
    ax.add_patch(Rectangle((x - w / 2, y - h / 2), w, h, facecolor="white", edgecolor=NAVY, lw=2.2, zorder=5))


def sound(x, y, color, t1, t2, radii=(3, 5, 7)):
    for r in radii:
        ax.add_patch(Arc((x, y), 2 * r, 2 * r, theta1=t1, theta2=t2, color=color, lw=2.2, zorder=3))


# satellite icon: body, two gridded solar panels on struts, a dish facing down to the float; tilted
sx, sy = 60, 43.6


def satellite(x, y, s=1.0, tilt=-25):
    tr = Affine2D().scale(s).rotate_deg(tilt).translate(x, y) + ax.transData
    kw = dict(transform=tr, zorder=4)
    for d in (-1, 1):                                             # struts and panels
        ax.plot([d * 1.4, d * 2.2], [0, 0], color=INK, lw=1.6, **kw)
        x0 = 2.2 if d > 0 else -8.2
        ax.add_patch(Rectangle((x0, -1.3), 6.0, 2.6, facecolor="#5B7DB1", edgecolor=INK, lw=1.2, **kw))
        for k in (1, 2, 3):                                       # panel cells
            ax.plot([x0 + 1.5 * k, x0 + 1.5 * k], [-1.3, 1.3], color="white", lw=0.9, **kw)
        ax.plot([x0, x0 + 6.0], [0, 0], color="white", lw=0.9, **kw)
    ax.add_patch(Rectangle((-1.4, -1.6), 2.8, 3.2, facecolor="#D9D9D9", edgecolor=INK, lw=1.2, **kw))   # body
    ax.plot([0, 0], [-1.6, -2.6], color=INK, lw=1.6, **kw)                                             # dish mast
    ax.add_patch(Arc((0, -3.3), 3.0, 1.6, theta1=0, theta2=180, color=INK, lw=2.0, **kw))             # dish


satellite(sx, sy, s=0.75)
ax.text(sx + 8.5, sy, "Iridium satellite", fontsize=PT, va="center", ha="left", color=INK)

# the float in the middle of the sea; it surfaces to send
fx, fy = 40, 24
float_icon(fx, fy)
ax.text(fx, fy - 5.6, "MERMAID float", fontsize=PT, ha="center", va="center", color=NAVY, fontweight="bold")
ax.add_patch(FancyArrowPatch((fx + 0.6, fy + 3.4), (sx - 2.0, sy - 3.4), arrowstyle="-|>", mutation_scale=18,
                             color=NAVY, lw=2.2, linestyle=(0, (4, 3)), connectionstyle="arc3,rad=-0.25", zorder=3))
ax.text(27, 33.5, "event list", fontsize=PT, ha="center", va="center", color=NAVY, fontweight="bold")

# earthquakes: under the sea floor, left
qx, qy = 14, 3.4
pts = [(qx + (1.8 if i % 2 == 0 else 0.8) * math.cos(i * math.pi / 5 + math.pi / 2),
        qy + (1.8 if i % 2 == 0 else 0.8) * math.sin(i * math.pi / 5 + math.pi / 2)) for i in range(10)]
ax.add_patch(Polygon(pts, closed=True, facecolor=QUAKE, edgecolor=QUAKE, zorder=4))
sound(qx, qy, QUAKE, 25, 80, radii=(6, 10, 14))
ax.text(qx + 3, qy, "Earthquakes", fontsize=PT, ha="left", va="center", color=QUAKE, fontweight="bold")

# whale calls: right
wx, wy = 76, 18
whale(wx, wy, 0.95, "#4A5A6A")
sound(wx - 0.5, wy + 1.0, WHALE, 150, 210)
ax.text(wx + 9.5, wy - 5.2, "Whale calls", fontsize=PT, ha="center", va="center", color=WHALE, fontweight="bold")

out = HERE / "media" / "float_scene.png"
fig.savefig(out, dpi=300)
print(out)
