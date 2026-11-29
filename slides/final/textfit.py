"""Text measurement with the deck font (Malgun Gothic), shared by build_final.py (layout) and check_final.py (C9).

Widths come from the font file; a line is font size x EM_LINE x line spacing (Malgun Gothic ascent + descent = 1.3375 em).
Lines break at spaces only, as PowerPoint / LibreOffice do for English text.
"""

from functools import lru_cache
from pathlib import Path

from PIL import ImageFont

FILES = {False: Path.home() / ".local/share/fonts/malgun.ttf", True: Path.home() / ".local/share/fonts/malgunbd.ttf"}
EM_LINE = 1.3375


def available():
    return all(p.exists() for p in FILES.values())


@lru_cache(None)
def _font(bold):
    return ImageFont.truetype(str(FILES[bool(bold)]), 200)


def width_in(s, size, bold=False):
    return _font(bold).getlength(s) * size / 200 / 72


def wrap(s, size, bold, avail_in):
    lines, cur = [], ""
    for w in s.split(" "):
        t = f"{cur} {w}" if cur else w
        if cur and width_in(t, size, bold) > avail_in:
            lines.append(cur)
            cur = w
        else:
            cur = t
    lines.append(cur)
    return lines


def line_h(size, spacing=1.0):
    return size * EM_LINE * spacing / 72


def paras_h(paras, avail_in, spacing=1.0):
    """paras: [(text, size, bold)]; height in inches of the wrapped paragraphs."""
    return sum(len(wrap(t, sz, b, avail_in)) * line_h(sz, spacing) for t, sz, b in paras)


def widest_word(paras):
    return max((width_in(w, sz, b) for t, sz, b in paras for w in t.split(" ") if w), default=0.0)
