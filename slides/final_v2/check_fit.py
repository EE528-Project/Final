"""
Fit check with the deck font (Malgun Gothic metrics, textfit.width): finds text that PowerPoint will break
inside a word, lines that overflow their box, and tight boxes (> 92 % of the usable width).
Run: python3 slides/final_v2/check_fit.py [first_page last_page]
"""
import sys
from pathlib import Path

from pptx import Presentation
from pptx.util import Emu

from textfit import width, NBSP

DECK = Path(__file__).resolve().parent / "final_v2_placeholders.pptx"
EMU = 914400


def usable(sh):
    tf = sh.text_frame
    l = tf.margin_left if tf.margin_left is not None else Emu(91440)
    r = tf.margin_right if tf.margin_right is not None else Emu(91440)
    return (sh.width - l - r) / EMU


def main(lo=1, hi=999):
    prs = Presentation(str(DECK))
    issues = 0
    for n, sl in enumerate(prs.slides, 1):
        if not lo <= n <= hi:
            continue
        for sh in sl.shapes:
            if not sh.has_text_frame or not sh.text_frame.text.strip() or sh.width is None:
                continue
            wrap = sh.text_frame.word_wrap is not False
            avail = usable(sh)
            for p in sh.text_frame.paragraphs:
                runs = [r for r in p.runs if r.text]
                if not runs:
                    continue
                size = max((r.font.size.pt if r.font.size else 18) for r in runs)
                bold = any(r.font.bold for r in runs)
                text = p.text                      # a:br line breaks come back as \x0b
                for line in text.replace("\x0b", "\n").split("\n"):
                    if not line.strip():
                        continue
                    lw = width(line, size, bold)
                    words = [w for w in line.split(" ") if w]
                    big = [w for w in words if width(w, size, bold) > avail]
                    if wrap and big:
                        print(f"p{n:02d} BREAKS WORD  [{sh.name}] '{big[0].replace(NBSP, ' ')}' needs {width(big[0], size, bold):.2f} in, box {avail:.2f}")
                        issues += 1
                    elif not wrap and lw > avail:
                        print(f"p{n:02d} OVERFLOW     [{sh.name}] '{line[:50]}' {lw:.2f} > {avail:.2f} in")
                        issues += 1
                    elif lw > avail and sh.height / EMU < 0.9 and len(sh.text_frame.paragraphs) == 1:
                        print(f"p{n:02d} WRAPS        [{sh.name}] one-line box: '{line[:50].replace(NBSP, ' ')}' {lw:.2f} > {avail:.2f} in")
                        issues += 1
                    elif lw > avail:
                        pass  # wraps at spaces inside a tall box: fine
                    elif lw > 0.92 * avail and len(line) > 12:
                        print(f"p{n:02d} tight        [{sh.name}] '{line[:50].replace(NBSP, ' ')}' {lw:.2f} / {avail:.2f} in")
    print(f"{issues} breaking/overflowing lines")


if __name__ == "__main__":
    main(*map(int, sys.argv[1:3])) if len(sys.argv) > 2 else main()
