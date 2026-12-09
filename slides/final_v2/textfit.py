"""
Natural line breaks for slide text (PPT_SPEC.md 4절; from the NQE203-Final deck tools).

fit(text, width_in, size_pt=20, bold=False) -> text with explicit '\n'
  - measures real glyph widths (Noto Sans CJK KR, close to Malgun Gothic; 4 % safety margin),
  - never breaks inside a protected phrase (TERMS.md names, number + unit, "a → b" chains),
  - prefers breaks at " · ", then ", " / ": ", then " → ", then spaces,
  - balances two-line text so the last line is not a lonely word.
Manual '\n' in the input is kept; each part is fitted separately.
"""
import re
from functools import lru_cache

from pathlib import Path

from PIL import ImageFont

NBSP = " "
# Measure with the deck font (Malgun Gothic) when installed, so widths match PowerPoint; Noto CJK otherwise.
_MG = Path.home() / ".local/share/fonts"
_WIN = Path("C:/Windows/Fonts")                  # Windows: the deck font itself
if (_MG / "malgun.ttf").exists():
    REG, BOLD, _IDX = str(_MG / "malgun.ttf"), str(_MG / "malgunbd.ttf"), 0
elif (_WIN / "malgun.ttf").exists():
    REG, BOLD, _IDX = str(_WIN / "malgun.ttf"), str(_WIN / "malgunbd.ttf"), 0
else:
    REG, BOLD, _IDX = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 1
SAFETY = 1.04

PROTECT = ["MERMAID float", "fixed start", "continuous warm-up", "pressure channel", "event list", "flash page",
           "host model", "state slots", "start page", "read path", "bit for bit", "one-shot", "station-days",
           "q + L + s", "q + L", "Artix-7", "50 MHz", "Iridium SBD"]
UNITS = r"(?:B|kB|MB|Hz|kHz|MHz|ms|s|min|h|days|d|%|pages|LUT|FF|µs|mJ|J)"


def protect(t):
    for ph in sorted(PROTECT, key=len, reverse=True):
        t = t.replace(ph, ph.replace(" ", NBSP))
    t = re.sub(r"(\d[\d.,]*)\s(?=" + UNITS + r"(?![A-Za-z]))", lambda m: m.group(1) + NBSP, t)  # 0.7 t, 100 L/min, 2 %
    t = re.sub(r"(\S+) → (?=\S)", lambda m: m.group(1) + NBSP + "→" + NBSP, t)                 # a → b → c stays together
    t = re.sub(r"(\d[\d.]*) vs (\d)", lambda m: m.group(1) + NBSP + "vs" + NBSP + m.group(2), t)
    return t


@lru_cache(maxsize=None)
def _font(size, bold):
    return ImageFont.truetype(BOLD if bold else REG, int(round(size * 10)), index=_IDX)


def width(t, size=20, bold=False):
    return _font(size, bold).getlength(t.replace(NBSP, " ")) / 10 / 72 * SAFETY


def _wrap(t, w, size, bold):
    """Greedy wrap on spaces, choosing among candidates by separator priority."""
    words = t.split(" ")
    lines, cur = [], ""
    for i, wd in enumerate(words):
        trial = (cur + " " + wd).strip()
        if cur and width(trial, size, bold) > w:
            # try to move the break back to a better separator inside cur
            best = None
            for sep in (" · ", ", ", ": ", " → "):
                k = cur.rfind(sep)
                if k > len(cur) * 0.45:
                    best = (k + len(sep.rstrip()), sep)
                    break
            if best:
                k = best[0]
                lines.append(cur[:k].rstrip())
                cur = (cur[k:].lstrip(" ·") + " " + wd).strip()
            else:
                lines.append(cur)
                cur = wd
        else:
            cur = trial
    lines.append(cur)
    return lines


def _balance(lines, w, size, bold):
    if len(lines) != 2:
        return lines
    a, b = lines
    if width(b, size, bold) > 0.45 * width(a, size, bold):
        return lines
    words = (a + " " + b).split(" ")
    seps = [k for k in range(1, len(words)) if words[k - 1].endswith((",", ":")) or words[k] in ("·", "→")]
    cands = seps if seps else range(1, len(words))
    best = lines
    for k in cands:
        l1, l2 = " ".join(words[:k]).rstrip(" ·"), " ".join(words[k:]).lstrip("· ")
        if width(l1, size, bold) <= w and width(l2, size, bold) <= w:
            if abs(width(l1, size, bold) - width(l2, size, bold)) < abs(width(best[0], size, bold) - width(best[1], size, bold)):
                best = [l1, l2]
    return best


def _wrap_prose(t, w, size, bold):
    """Paragraph text: fill each line, but end a line at a sentence end (". ") when that line is already >= 60 % full.
    No comma back-tracking (that makes ragged short lines in prose)."""
    words = t.split(" ")
    lines, cur = [], ""
    for wd in words:
        trial = (cur + " " + wd).strip()
        if cur and width(trial, size, bold) > w:
            lines.append(cur)
            cur = wd
        else:
            cur = trial
            if cur.endswith((".", "?", "!")) and width(cur, size, bold) >= 0.6 * w:
                lines.append(cur)
                cur = ""
    if cur:
        lines.append(cur)
    # no orphan: if the last line is one short word, pull a word down from the line above
    if len(lines) >= 2 and " " not in lines[-1].replace(NBSP, "x") and width(lines[-1], size, bold) < 0.25 * w:
        head, _, last = lines[-2].rpartition(" ")
        if head:
            lines[-2], lines[-1] = head, last + " " + lines[-1]
    return lines


def fit(text, w, size=20, bold=False, prose=False):
    """prose=True for paragraphs (README §3c: fill lines, break at sentence ends, no orphans)."""
    out = []
    for part in text.split("\n"):
        if not part.strip():
            out.append(part)
            continue
        p = protect(part)
        if prose:
            out += _wrap_prose(p, w, size, bold)
            continue
        lines = _wrap(p, w, size, bold)
        if any(width(ln, size, bold) > w for ln in lines):        # a protected chain is too long: allow a break after "→"
            lines = _wrap(p.replace(NBSP + "→" + NBSP, " → "), w, size, bold)
        lines = _balance(lines, w, size, bold)
        out += [ln.strip(" ·") if ln.endswith(" ·") else ln for ln in lines]
    return "\n".join(out)


if __name__ == "__main__":
    for t, w in [("Checks: range vs NIST P-star table within 0–2 % · Textbook Example 10.1: 49.0 vs 48.9 mR/h · primary protons only, 1D", 12.3),
                 ("soil + atmosphere already stop SPE", 4.2), ("SPE alert → Water Shelter", 2.7), ("Buried Habitat + Hydrogen Liner", 4.2)]:
        print(repr(fit(t, w)).replace(NBSP, "~"))
