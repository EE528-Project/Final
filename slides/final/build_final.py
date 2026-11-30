"""Build the final presentation (12/16, 5 min, English) from SLIDES.md content and results/ figures.

    python slides/final/build_final.py      # -> slides/final/final_16.pptx, slides/final/SCRIPT.md

Built on the lab template slides/camel_base_ver2.pptx: the title slide and each slide's frame (title 36 pt bold,
navy rules, key line 24 pt black at 120 % spacing, page number <n>) are the template's own shapes. Content follows
the grid described at "layout grid" below; every text >= 20 pt, Malgun Gothic.
"""

import copy
import hashlib
import re
import subprocess
import sys
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import textfit  # noqa: E402
ROOT = HERE.parents[1]
RES = ROOT / "results"
NAVY = RGBColor(0x1F, 0x30, 0x81)
BLUE = RGBColor(0x25, 0x7D, 0xE0)
LBLUE = RGBColor(0xDD, 0xEB, 0xFB)
GRAY = RGBColor(0x80, 0x80, 0x80)
LGRAY = RGBColor(0xEE, 0xEE, 0xEE)
INK = RGBColor(0x00, 0x00, 0x00)                     # body text is black
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
FONT = "맑은 고딕"
MIN_PT = 20
NOTES = {}


# ---------------------------------------------------------------- layout grid (CAMEL template)
# The frame of every slide (title, the two navy rules, the key line, the page number) is cloned shape by shape from
# slides/camel_base_ver2.pptx, so it is the template's own formatting. Content follows one grid:
#   - the navy rules span LX..RX; every left-aligned block starts at LX (text starts exactly on the rule's left end),
#     nothing passes RX
#   - content sits between the key line and CB and is centred vertically (stack), so no slide is crammed or empty
#   - body text is black; emphasis = bold or navy / blue; grey text only in the page number (template)
#   - every paragraph uses 120 % line spacing (template body text); boxes keep >= 0.15 in inner margins

TEMPLATE = ROOT / "slides" / "camel_base_ver2.pptx"
LX, RX = 0.23, 13.10
CW = RX - LX
CB = 6.6                        # content ends 0.3 in above the bottom rule (6.91): visible margin
GAP = 0.3
SPACING = 1.2
KEY_PT = 24
_TPL = []


def _face(run):
    run.font.name = FONT
    rpr = run._r.get_or_add_rPr()
    for tag in ("a:ea", "a:cs"):
        el = rpr.find(qn(tag))
        if el is None:
            el = rpr.makeelement(qn(tag), {})
            rpr.append(el)
        el.set("typeface", FONT)


def _font(run, size, bold=False, color=INK, italic=False):
    f = run.font
    f.size = Pt(size)
    f.bold = bold
    f.italic = italic
    f.color.rgb = color
    _face(run)


def _norm(lines, size, bold):
    if isinstance(lines, str):
        lines = [lines]
    out = []
    for ln in lines:
        s, o = (ln, {}) if isinstance(ln, str) else ln
        out.append((s, dict(size=o.get("size", size), bold=o.get("bold", bold), color=o.get("color"),
                            italic=o.get("italic", False))))
    return out


def _paras(lines, size, bold):
    return [(s, o["size"], o["bold"]) for s, o in _norm(lines, size, bold)]


def text_h(lines, w, size=20, bold=False, spacing=SPACING):
    """Height of a text block placed with text() (0.05 in top / bottom inset)."""
    return textfit.paras_h(_paras(lines, size, bold), w, spacing) + 0.1


def box_h(lines, w, size=20, bold=False, pad=0.15, spacing=SPACING):
    return textfit.paras_h(_paras(lines, size, bold), w - 2 * pad, spacing) + 0.16


def _fill_tf(tf, lines, size, bold, color, align, spacing):
    for i, (s, o) in enumerate(_norm(lines, size, bold)):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = spacing
        r = p.add_run()
        r.text = protect(s)
        _font(r, o["size"], o["bold"], o["color"] or color, o["italic"])


def text(slide, x, y, w, lines, size=20, bold=False, color=INK, align=PP_ALIGN.LEFT, h=None, spacing=SPACING):
    """Text block whose text starts exactly at x (no side inset). Height from the font metrics unless given."""
    h = h or text_h(lines, w, size, bold, spacing)
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP
    tf.margin_left = tf.margin_right = 0
    tf.margin_top = tf.margin_bottom = Inches(0.05)
    _fill_tf(tf, lines, size, bold, color, align, spacing)
    return tb


def box(slide, x, y, w, h, lines, fill=WHITE, line=GRAY, size=20, bold=False, color=INK, align=PP_ALIGN.CENTER,
        lw=1.0, pad=0.15, spacing=SPACING):
    """Plain rectangle. Components = white + grey line; the one emphasised block per figure = light blue + navy line +
    bold navy text (no saturated fills, no rounded corners). Inner margin pad on the sides."""
    sh = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.shadow.inherit = False
    if fill is None:
        sh.fill.background()
    else:
        sh.fill.solid()
        sh.fill.fore_color.rgb = fill
    if line is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line
        sh.line.width = Pt(lw)
    tf = sh.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = Inches(pad)
    tf.margin_top = tf.margin_bottom = Inches(0.06)
    _fill_tf(tf, lines, size, bold, color, align, spacing)
    return sh


def emph(slide, x, y, w, h, lines, size=20, align=PP_ALIGN.CENTER):
    return box(slide, x, y, w, h, lines, fill=LBLUE, line=NAVY, lw=2.25, size=size, bold=True, color=NAVY, align=align)


def arrow(slide, x1, y1, x2, y2, color=NAVY, width=2.25):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = color
    c.line.width = Pt(width)
    ln = c.line._get_or_add_ln()
    ln.append(ln.makeelement(qn("a:tailEnd"), {"type": "triangle", "w": "med", "len": "med"}))
    return c


def line(slide, x1, y1, x2, y2, color=GRAY, width=1.5):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = color
    c.line.width = Pt(width)
    return c


def pic(slide, path, x, y, w=None, h=None):
    kw = {}
    if w:
        kw["width"] = Inches(w)
    if h:
        kw["height"] = Inches(h)
    return slide.shapes.add_picture(str(path), Inches(x), Inches(y), **kw)


# ---------------------------------------------------------------- formulas (LaTeX)
# Every formula and math symbol is typeset by LaTeX (xelatex, Latin Modern Math) and placed as a transparent 600-dpi
# PNG at its true size, so it looks the same in PowerPoint and LibreOffice (slide fonts lack some math glyphs, e.g.
# U+2212). Words inside a formula block use Inter, the closest available face to Malgun Gothic's Latin letters.
TEX = HERE / "tex_cache"
TEX_DOC = r"""\documentclass[border=0pt]{standalone}
\usepackage{fontspec}
\usepackage{unicode-math}
\setmainfont{Inter}
\setmathfont{Latin Modern Math}
\usepackage{xcolor}
\begin{document}
\fontsize{%(size)s}{%(skip)s}\selectfont\color[HTML]{%(color)s}%%
\newsavebox\B\sbox\B{%(body)s}\typeout{DIM:\the\wd\B:\the\ht\B:\the\dp\B}\usebox\B
\end{document}
"""


def tex_png(body, size=20, color=INK):
    """LaTeX `body` (text with $...$ math, or a tabular) at `size` pt -> (png path, width in, height in, depth in).
    Line pitch = the slide text's (Malgun Gothic 1.3375 em x 120 %)."""
    col = "%02X%02X%02X" % (color[0], color[1], color[2])
    skip = round(size * textfit.EM_LINE * SPACING, 2)
    key = hashlib.sha1(f"{body}|{size}|{col}|{skip}".encode()).hexdigest()[:14]
    TEX.mkdir(exist_ok=True)
    png, dim = TEX / f"{key}.png", TEX / f"{key}.dim"
    if not (png.exists() and dim.exists()):
        (TEX / f"{key}.tex").write_text(TEX_DOC % dict(size=size, skip=skip, color=col, body=body))
        r = subprocess.run(["xelatex", "-interaction=nonstopmode", "-halt-on-error", f"{key}.tex"], cwd=TEX,
                           capture_output=True, text=True)
        m = re.search(r"DIM:([\d.]+)pt:([\d.]+)pt:([\d.]+)pt", r.stdout)
        if r.returncode or not m:
            raise RuntimeError(f"LaTeX failed for {body!r}:\n" + r.stdout[-1500:])
        subprocess.run(["pdftocairo", "-png", "-r", "600", "-transp", "-singlefile", f"{key}.pdf", key], cwd=TEX,
                       check=True)
        dim.write_text(" ".join(m.groups()))
        for ext in ("aux", "log", "pdf", "tex"):
            (TEX / f"{key}.{ext}").unlink(missing_ok=True)
    wd, ht, dp = (float(v) / 72.27 for v in dim.read_text().split())
    return png, wd, ht + dp, dp


def math(slide, x, y, body, size=20, color=INK, w=None, h=None, align="center"):
    """Place a LaTeX image with its top-left at (x, y), or centred in the box (x, y, w, h) when w / h are given
    (align 'left' keeps it at x). Returns (width, height) in inches."""
    png, iw, ih, _ = tex_png(body, size, color)
    if w is not None and align == "center":
        x += (w - iw) / 2
    if h is not None:
        y += (h - ih) / 2
    pic(slide, png, x, y, w=iw)
    return iw, ih


def pic_h(path, w):
    from PIL import Image
    iw, ih = Image.open(path).size
    return w * ih / iw


def table(slide, rows, x, y, w, col_w=None, size=20, row_h=0.5, header=True, bold_rows=()):
    nr, nc = len(rows), len(rows[0])
    gt = slide.shapes.add_table(nr, nc, Inches(x), Inches(y), Inches(w), Inches(row_h * nr))
    t = gt.table
    if col_w:
        assert abs(sum(col_w) - w) < 0.02, (sum(col_w), w)
        for j, cw in enumerate(col_w):
            t.columns[j].width = Inches(cw)
    for i, row in enumerate(rows):
        t.rows[i].height = Inches(row_h)
        for j, val in enumerate(row):
            c = t.cell(i, j)
            c.margin_left = c.margin_right = Inches(0.1)
            c.margin_top = c.margin_bottom = Inches(0.03)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            tf = c.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if j else PP_ALIGN.LEFT
            r = p.add_run()
            r.text = str(val)
            hdr = header and i == 0
            _font(r, size, bold=hdr or i in bold_rows, color=WHITE if hdr else INK)
            c.fill.solid()
            c.fill.fore_color.rgb = NAVY if hdr else (LBLUE if i in bold_rows else (WHITE if i % 2 else LGRAY))
    return gt


def _template():
    if not _TPL:
        _TPL.append(Presentation(str(TEMPLATE)))
    return _TPL[0]


def clone(slide, src_idx, name):
    """Copy one shape of template slide src_idx (0 = title slide, 3 = content slide) with its formatting."""
    src = next(sh for sh in _template().slides[src_idx].shapes if sh.name == name)
    el = copy.deepcopy(src._element)
    slide.shapes._spTree.insert_element_before(el, "p:extLst")
    return next(sh for sh in slide.shapes if sh._element is el)


def protect(text):
    """No-break spaces where a line must not break: number | unit, and 'n / m'."""
    import re
    text = re.sub(r"(\d) (µJ|mJ|nJ|pJ|%|KB|ms|Hz|kHz|MHz|×|k\b|pages\b|runs\b|cycles\b)", "\\1\u00a0\\2", text)
    return re.sub(r"(\d) / (\d)", "\\1\u00a0/\u00a0\\2", text)


def nat_lines(text, size, bold, width):
    """Line breaks at natural places: when the text needs two lines, break after '; ', ': ' or ', ' so that both lines
    fit and are as even as possible (clause punctuation preferred over commas); otherwise keep the width wrap."""
    text = protect(text)
    if len(textfit.wrap(text, size, bold, width)) <= 1:
        return [text]
    best = None
    for sep, pen in (("; ", 0), (": ", 0), (", ", 6)):
        i = text.find(sep)
        while i >= 0:
            a, b = text[:i + 1], text[i + 2:]
            if textfit.width_in(a, size, bold) <= width and len(textfit.wrap(b, size, bold, width)) == 1:
                score = abs(textfit.width_in(a, size, bold) - textfit.width_in(b, size, bold)) + pen
                if best is None or score < best[0]:
                    best = (score, [a, b])
            i = text.find(sep, i + 1)
    return best[1] if best else textfit.wrap(text, size, bold, width)


def _br_lines(p, r, lines):
    """Put lines into paragraph p as run r + <a:br/> + copies of r (same formatting)."""
    r.text = lines[0]
    for ln in lines[1:]:
        br = p._p.makeelement(qn("a:br"), {})
        rpr = r._r.find(qn("a:rPr"))
        if rpr is not None:
            br.append(copy.deepcopy(rpr))
        p._p.append(br)
        nr = copy.deepcopy(r._r)
        nr.find(qn("a:t")).text = ln
        p._p.append(nr)


def set_text(sh, s, size=None, lines=None):
    """Replace the text of a cloned template text box, keeping the first run's formatting."""
    tf = sh.text_frame
    for p in tf.paragraphs[1:]:
        p._p.getparent().remove(p._p)
    p = tf.paragraphs[0]
    runs = p.runs
    for r in runs[1:]:
        r._r.getparent().remove(r._r)
    r = runs[0] if runs else p.add_run()
    if size:
        r.font.size = Pt(size)
    _face(r)
    end = p._p.find(qn("a:endParaRPr"))
    if end is not None:
        p._p.remove(end)
    _br_lines(p, r, lines or [s])
    return sh


def blank(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    for ph in list(s.placeholders):
        ph._element.getparent().remove(ph._element)
    return s


LAST = {}


def frame(prs, title, msg=None):
    """Template content slide: title, navy rules, key line (24 pt, black, 120 %), page number."""
    LAST.update(title=title, msg=msg)
    s = blank(prs)
    set_text(clone(s, 3, "TextBox 3"), title)
    clone(s, 3, "Straight Connector 5")
    clone(s, 3, "Straight Connector 6")
    set_text(clone(s, 3, "TextBox 13"), f"<{len(prs.slides._sldIdLst)}>")
    LAST["ct"] = 1.2
    if msg:
        lines = nat_lines(msg, KEY_PT, False, 12.95 - 0.2)
        k = set_text(clone(s, 3, "TextBox 2"), msg, lines=lines)
        k.width = Inches(12.95)                      # the template box runs past the slide edge
        n = len(lines)
        LAST["ct"] = 1.08 + 0.1 + n * textfit.line_h(KEY_PT, SPACING) + 0.12
    return s


def stack(heights, gaps=GAP):
    """Top y of each block, the blocks stacked with the gaps and centred between the key line and CB."""
    gaps = [gaps] * (len(heights) - 1) if not isinstance(gaps, (list, tuple)) else list(gaps)
    total = sum(heights) + sum(gaps)
    y = LAST["ct"] + max(0.0, (CB - LAST["ct"] - total) / 2)
    out = []
    for i, h in enumerate(heights):
        out.append(y)
        y += h + (gaps[i] if i < len(gaps) else 0)
    return out


# Talk script, one entry per speaking slide (HEAD / LOOK / POINT / NEXT):
#   HEAD  : link words from the previous slide + the key message under the title, read as written ("say" overrides symbols)
#   LOOK  : walk the figure left -> right / top -> bottom using its labels
#   POINT : the one sentence to remember
#   NEXT  : click first; the next slide's HEAD starts with its link words, so only those are memorised
TALK = {
    "S01": dict(time="0:00", head="Hello, we are Team 16. Our project is page-local event detection on the flash read path, "
                                  "and the one thing to remember is: exact answers from any page."),
    "S02": dict(time="0:30", link="Our setting:",
                look="Inside the node: sensor, NAND flash, a read-path detector, radio. The host asks 'events in a to b?' and gets back only an event list.",
                point="Raw data stays on the node; only events cross the radio."),
    "S03": dict(time="0:40", link="But",
                look="Top row: a running mean or STA/LTA reads page j minus 2 and j minus 1 before page j, three pages. "
                     "Bottom row: our page-local detector reads page j only. The grey box: reading only page j, the running "
                     "mean differs from the whole-log answer on 15 percent of pages, STA/LTA on 72.",
                point="Stored state belongs to the old filter, so after a filter change it is useless."),
    "S04": dict(time="0:30", link="So our idea:",
                look="Left, the read model: q pages, plus L for detector state, M for misalignment, H for filter history. Right, a one-page query: running mean three pages, misaligned two, PACT one plus one array read.",
                point="Page-locality makes L zero; alignment makes M zero."),
    "S05": dict(time="0:30", link="Now, how the datapath works.",
                say="Per page: block sums, the best of five baselines, then tau equals k times sigma-hat; or a running mean restarted from the page statistics. One flash read into a 4-kilobyte buffer, bit-exact on the board.",
                look="Left, three passes over the buffered page. Right, the SoC; the buffer adds one BRAM, the running-mean mode adds about 800 LUTs, and both estimators run bit-exact on the board.",
                point="Nothing is carried from one page to the next."),
    "S05b": dict(time="0:30", link="Why hardware, not firmware?",
                 say="In firmware the 16-tap front-end alone costs 57 to 73 microjoules per page, as much as sending the "
                     "page's events by BLE; the accelerator cuts the core's share to half a microjoule.",
                 look="Rose: firmware, running mean 72.7, PACT 56.7. Black: accelerator, 0.5. Light blue: BLE for the events, 83. Firmware also holds the only core 7 milliseconds per page, 17 percent of an audio node.",
                 point="Hardware makes exactness nearly free."),
    "S06": dict(time="0:30", link="Result one:",
                look="X-axis: warm-up pages; y-axis: pages that differ. STA/LTA starts at 72 percent, running mean at 15, OS-CFAR stays near 3; PACT is zero. Box: on the FPGA board, one page plus the history read gives the same answer on every page we tested.",
                point="Any page, no warm-up, the same answer."),
    "S07": dict(time="0:30", link="Exact, but what does it cost in accuracy? Result two:",
                look="X-axis: pages a one-page query reads; y-axis: bytes against a stateful detector read until it converges, up to 34 pages, all scored after its warm-up. Black: our lookback family. Page-local is about 20 percent above; one or two pages of lookback are on the line.",
                point="Two pages of history buy the stateful accuracy, and three state slots let the datapath read every page once."),
    "S08": dict(time="0:40", link="And energy? Result three:",
                look="X-axis: query length; y-axis: energy per queried page. Rose, firmware with warm-up, high on short queries. Black, accelerator, page-local, lowest everywhere. Blue, firmware page-local, flat but high: on long scans the firmware detection costs more than reading the flash.",
                point="Page-locality pays on short queries; the accelerator pays on long scans."),
    "S09": dict(time="0:20", link="Finally, the limits:",
                look="Fewer bytes: no, 19 percent more than a running mean. A shared knob on unseen signals: no, our held-out test failed. Savings: "
                     "five percent or less from four pages with BLE. The design changes came after results.",
                point="Exactness is the claim; efficiency is conditional."),
    "S10": dict(time="Q&A", head="To sum up: exact answers from any page, two pages of lookback for the stateful accuracy, fewer "
                                 "reads for short queries, and cheap long scans in hardware.", point="Thank you; we are happy to take questions."),
}
ORDER = ["S01", "S02", "S03", "S04", "S05", "S05b", "S06", "S07", "S08", "S09", "S10"]


def _head(key):
    t = TALK[key]
    if "head" in t:
        return t["head"]
    body = t.get("say") or LAST["msg"]
    link = t.get("link", "")
    if link and not link.endswith((":", ".", "?")):
        body = body[0].lower() + body[1:]
    return (link + " " + body).strip()


def script(slide, key):
    t = TALK[key]
    i = ORDER.index(key)
    nxt = TALK[ORDER[i + 1]].get("link", "") if i + 1 < len(ORDER) else ""
    parts = {"HEAD": _head(key), "LOOK": t.get("look", ""), "POINT": t.get("point", ""),
             "NEXT": (f'click, then "{nxt}"' if nxt else ("click" if i + 1 < len(ORDER) else ""))}
    slide.notes_slide.notes_text_frame.text = "\n".join(f"[{k}] {v}" for k, v in parts.items() if v)
    NOTES[key] = dict(parts, title=LAST.get("title") or "Title", time=t["time"])


def new_deck():
    prs = Presentation(str(TEMPLATE))
    sld = prs.slides._sldIdLst
    for sid in list(sld):
        prs.part.drop_rel(sid.get(qn("r:id")))
        sld.remove(sid)
    return prs


# ---------------------------------------------------------------- slides

def s01(prs):
    """Template title slide: course label, black title block, presenters, team and date."""
    LAST.update(title="Title", msg=None)
    s = blank(prs)
    lab = set_text(clone(s, 0, "TextBox 2"), "EE.50078 Digital SoC · Final Project", size=20)
    lab.width = Inches(9.0)
    tf = clone(s, 0, "Table 3").table.cell(0, 0).text_frame
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = "Page-Local Event Detection"
    _font(r, 36, bold=True, color=WHITE)
    p = tf.add_paragraph()
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = "on the Flash Read Path"
    _font(r, 36, bold=True, color=WHITE)
    p = tf.add_paragraph()
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = "Exact answers from any page"
    _font(r, 24, color=WHITE)
    set_text(clone(s, 0, "TextBox 4"), "Team 16 · 2026.12.16")
    who = set_text(clone(s, 0, "TextBox 6"), "Jeongjin Han, Jeehwan Lee")
    who.left, who.width = Inches(6.6), Inches(6.5)
    who.text_frame.paragraphs[0].alignment = PP_ALIGN.RIGHT
    script(s, "S01")


def s02(prs):
    s = frame(prs, "Setting: The Archive Stays on the Node",
              "A battery sensor node keeps raw data in flash; the host later asks for the events in a time range.")
    notes = ["Scene: an ECG patch records for days; later a clinician asks for the beats around a symptom.",
             "Model: archival sensor storage [1, 2]; a volcano network fetched 60 s windows after the fact [3]."]
    h_lab, h_row, h_txt = text_h("Battery sensor node", 8.0, bold=True), 1.3, text_h(notes, CW)
    y_lab, y_blk, y_txt = stack([h_lab, h_row + 0.3, h_txt], gaps=[0.1, GAP])
    y0 = y_blk + 0.15                                   # query labels sit 0.15 in above / below the box row
    yc = y0 + h_row / 2
    text(s, LX, y_lab, 8.0, "Battery sensor node", bold=True)
    # Visio style: one row, equal heights, straight connectors, labels on their lines, no group frame
    box(s, LX, y0, 1.5, h_row, "Sensor")
    box(s, 2.18, y0, 2.1, h_row, ["NAND flash", "(raw archive)"], fill=LGRAY)
    emph(s, 4.73, y0, 2.1, h_row, ["Read-path", "detector"])
    box(s, 7.28, y0, 1.3, h_row, "Radio")
    box(s, 11.3, y0, RX - 11.3, h_row, "Host", fill=LGRAY)
    for a_, b_ in ((LX + 1.5, 2.18), (4.28, 4.73), (6.83, 7.28)):
        arrow(s, a_, yc, b_, yc, color=GRAY)
    hq = text_h("event list", 2.72)
    arrow(s, 11.3, yc - 0.3, 8.58, yc - 0.3, color=GRAY)
    text(s, 8.58, yc - 0.35 - hq, 2.72, "events in [a, b)?", align=PP_ALIGN.CENTER)
    arrow(s, 8.58, yc + 0.3, 11.3, yc + 0.3, color=GRAY)
    text(s, 8.58, yc + 0.35, 2.72, "event list", align=PP_ALIGN.CENTER)
    text(s, LX, y_txt, CW, notes)
    script(s, "S02")


def s03(prs):
    s = frame(prs, "Problem: Answers That Depend on History",
              "A stateful detector needs the pages before the query to answer exactly, and stored state breaks when the filter changes.")
    note = [("Queried page only (+15 samples): running mean differs on 15.3 % of pages, STA/LTA on 71.8 %.", {}),
            ("Store the state per page? It belongs to the filter used at recording time.", {"bold": True})]
    rh, h_warm, h_note = 1.0, text_h("warm-up: 2 pages", 3.35), box_h(note, CW, pad=0.2)
    y1, yw, y2, yn = stack([rh, h_warm, rh, h_note], gaps=[0.05, 0.3, GAP])
    labels = ["j-2", "j-1", "j", "j+1"]                     # LaTeX page indices under the word "page"
    for name, sub, warm, y in (("Stateful detector", "(running mean, STA/LTA)", 2, y1), ("Page-local detector", "(ours)", 0, y2)):
        lines = [(name, {"bold": True, "color": NAVY}), sub]
        h = text_h(lines, 3.55)
        text(s, LX, y + (rh - h) / 2, 3.55, lines)
        for i, lab in enumerate(labels):
            x = 4.0 + i * 1.75
            if i == 2:
                emph(s, x, y, 1.6, rh, "")
            else:
                box(s, x, y, 1.6, rh, "", fill=LGRAY if (2 - warm) <= i < 2 else WHITE)
            c = NAVY if i == 2 else INK
            _, _, mh, _ = tex_png(f"${lab}$", 20, c)
            lh = textfit.line_h(20, SPACING)
            yt = y + (rh - (lh + mh)) / 2 - 0.03
            text(s, x, yt - 0.05, 1.6, "page", bold=(i == 2), color=c, align=PP_ALIGN.CENTER)
            math(s, x, yt + lh, f"${lab}$", 20, c, w=1.6)
        h = text_h("reads 3 pages", RX - 11.1, bold=True)
        text(s, 11.1, y + (rh - h) / 2, RX - 11.1, "reads 3 pages" if warm else "reads 1 page", bold=True,
             color=INK if warm else BLUE)
    text(s, 4.0, yw, 3.35, "warm-up: 2 pages", color=NAVY, align=PP_ALIGN.CENTER)
    box(s, LX, yn, CW, h_note, note, fill=LGRAY, line=None, align=PP_ALIGN.LEFT, pad=0.2)
    script(s, "S03")


def s04(prs):
    s = frame(prs, "Idea: Page-Local Detection",
              "Make each page's output depend on that page alone and align the window to the flash page: a query reads only its own pages.")
    eq = r"$\text{reads} = q + L + M + H$"
    defs = (r"\begin{tabular}{@{}r@{\hspace{0.5em}}l@{}}$q$ & pages in the query\\ $L$ & warm-up pages for state\\ "
            r"$M$ & extra page if misaligned\\ $H$ & extra read for filter history\end{tabular}")
    rows = [["Design, one page", "", "", "", "Reads"],
            ["Running mean, warm-up", "2", "0", "0", "3 pages"],
            ["Page-local, misaligned", "0", "1", "0", "2 pages"],
            ["PACT, buffered", "0", "0", "1", "1 page + history"],
            ["+ self-contained page", "0", "0", "0", "1 page"]]
    foot = ("Self-contained page: store the last 15 raw samples of the previous page with each page (0.7 % of storage); "
            "raw samples stay valid for any new filter.")
    _, _, eh, _ = tex_png(eq, 28, NAVY)
    _, _, dh, _ = tex_png(defs, 20)
    h_top = max(2.85, eh + 0.25 + dh + 0.5)
    y0, y1 = stack([h_top, text_h(foot, CW)])
    box(s, LX, y0, 5.2, h_top, "", line=NAVY)
    yf = y0 + (h_top - (eh + 0.25 + dh)) / 2
    math(s, LX + 0.3, yf, eq, 28, NAVY)
    math(s, LX + 0.3, yf + eh + 0.25, defs, 20)
    cw = [3.35, 0.52, 0.52, 0.52, 2.46]
    table(s, rows, 5.73, y0, RX - 5.73, col_w=cw, row_h=h_top / 5, bold_rows=(3,))
    for j, v in enumerate("LMH"):                       # header symbols as LaTeX, centred in their cells (white on navy)
        math(s, 5.73 + sum(cw[:1 + j]), y0, f"${v}$", 20, WHITE, w=cw[1 + j], h=h_top / 5)
    text(s, LX, y1, CW, foot)
    script(s, "S04")


def s05(prs):
    s = frame(prs, "How the Datapath Works",
              "Per page: PACT sets the threshold from the page's own noise, or a running mean restarts from the page; one read into a 4 KB buffer, bit-exact on the board.")
    steps = [("Pass 1", "16 block sums of the filter output"),
             ("Pass 2", "smallest-residual baseline and noise"),
             ("Pass 3", "events where the rule below holds")]
    xm = 6.85                                           # left column LX..xm, right column xr..RX
    xr = 7.15
    wl, wd = 1.3, xm - LX - 1.3
    rh = max(0.8, max(box_h(d, wd) for _, d in steps))
    rule = r"$y - L > \tau = k\,\hat{\sigma}$"
    legend = (r"\begin{tabular}{@{}r@{\hspace{0.35em}}l@{\hspace{1.2em}}r@{\hspace{0.35em}}l@{\hspace{1.2em}}r@{\hspace{0.35em}}l@{}}"
              r"$y$ & filter output & $L$ & baseline & $\hat{\sigma}$ & page noise\\ "
              r"$\tau$ & threshold & $k$ & host knob & & \end{tabular}")
    _, _, rlh, _ = tex_png(rule, 24, NAVY)
    _, _, lgh, _ = tex_png(legend, 20)
    hl = 0.2 + rlh + 0.15 + lgh
    rows = [["Artix-7", "Prototype", "Page-local"], ["LUT / FF", "2,432 / 2,939", "3,533 / 3,375"], ["DSP / BRAM", "36 / 0", "38 / 1"],
            ["Estimators", "PACT", "+ running mean"]]
    soc_h, trh = 2.05, 0.45
    left_h, right_h = 3 * rh + hl, soc_h + GAP + 4 * trh
    (y0,) = stack([max(left_h, right_h)])
    yl, yr = y0 + (max(left_h, right_h) - left_h) / 2, y0 + (max(left_h, right_h) - right_h) / 2
    for i, (a, b) in enumerate(steps):              # one compartmented block: all three passes read the buffer
        y = yl + i * rh
        box(s, LX, y, wl, rh, a, bold=True, color=NAVY, fill=LBLUE)
        box(s, LX + wl, y, wd, rh, b, align=PP_ALIGN.LEFT)
    math(s, LX, yl + 3 * rh + 0.2, rule, 24, NAVY, w=xm - LX)
    math(s, LX + 0.15, yl + 3 * rh + 0.2 + rlh + 0.15, legend, 20)
    # SoC, Visio style: AHB-Lite bus as one line with short taps; data path (flash -> DMA -> PACT) on one row
    ybus, ylow = yr + 1.05, yr + 1.45
    box(s, xr, yr, 1.9, 0.6, "RISC-V core")
    box(s, 10.75, yr, RX - 10.75, 0.6, "UART (host link)")
    line(s, xr, ybus, RX, ybus, color=INK, width=2.25)
    text(s, 9.2, yr + 0.55, 1.55, "AHB-Lite", align=PP_ALIGN.CENTER, h=0.45)
    box(s, xr, ylow, 1.9, 0.6, "Flash emu.", fill=LGRAY)
    box(s, 9.55, ylow, 1.0, 0.6, "DMA")
    emph(s, 10.9, ylow, RX - 10.9, 0.6, "Detector")
    for xc, top, bot in ((xr + 0.95, yr + 0.6, ybus), ((10.75 + RX) / 2, yr + 0.6, ybus), (xr + 0.95, ybus, ylow),
                         (10.05, ybus, ylow), ((10.9 + RX) / 2, ybus, ylow)):
        line(s, xc, top, xc, bot, color=GRAY)
    arrow(s, xr + 1.9, ylow + 0.3, 9.55, ylow + 0.3, color=GRAY)
    arrow(s, 10.55, ylow + 0.3, 10.9, ylow + 0.3, color=GRAY)
    table(s, rows, xr, yr + soc_h + GAP, RX - xr, col_w=[1.8, 1.87, 2.28], row_h=trh)
    script(s, "S05")


def s05b(prs):
    s = frame(prs, "Why Hardware, Not Firmware?",
              "In firmware the 16-tap front-end alone costs 57–73 µJ per page, as much as sending the page's events by BLE; the accelerator cuts the core's share to 0.5 µJ.")
    f, fw = RES / "fig_whyhw.png", 8.4
    panel = [("Cycles / page", {"bold": True, "color": NAVY}), "SoC simulation, board ±1 %", "PACT firmware 363,776",
             "Running mean fw 465,782", "Cortex-M4 (est.) 121–268 k", ("Accelerator 2,998 (core)", {"bold": True, "color": BLUE}),
             "Firmware holds the core 7.3 ms / page: 17 % of a 48 kHz node"]
    xp = 8.9
    hf, hp = pic_h(f, fw), box_h(panel, RX - xp, pad=0.2)
    (y0,) = stack([max(hf, hp)])
    pic(s, f, LX, y0 + (max(hf, hp) - hf) / 2, w=fw)
    box(s, xp, y0 + (max(hf, hp) - hp) / 2, RX - xp, hp, panel, fill=LGRAY, line=None, align=PP_ALIGN.LEFT, pad=0.2)
    script(s, "S05b")


def s06(prs):
    s = frame(prs, "Result 1: Exact from Any Page (L = 0)",
              "PACT matches the whole-log answer on 13,318 of 13,318 pages with no warm-up; a running mean needs 2 pages.")
    f, fw = RES / "fig_X6b.png", 8.9
    panel = [("On the FPGA board", {"bold": True, "color": NAVY}),
             ("One page + history read = whole request: 128 / 128 pages", {"bold": True, "color": BLUE}),
             "Without the history read: 6 of 126 differ"]
    xp = 9.4
    hf, hp = pic_h(f, fw), box_h(panel, RX - xp, pad=0.2)
    (y0,) = stack([max(hf, hp)])
    pic(s, f, LX, y0 + (max(hf, hp) - hf) / 2, w=fw)
    box(s, xp, y0 + (max(hf, hp) - hp) / 2, RX - xp, hp, panel, fill=LGRAY, line=None, align=PP_ALIGN.LEFT, pad=0.2)
    script(s, "S06")


def per_signal_rows():
    """X2 shared-knob byte-budget table: PACT and the best other detector per signal (+ mean)."""
    txt = (RES / "X2_report_paged.md").read_text()      # page-scoped events (presented detector)
    head = "## Shared knob, byte budget (every other signal rho <= 2): held-out recall"
    seg = txt[txt.index(head):].split("\n## ")[0]
    rows, names = {}, None
    for ln in seg.splitlines():
        if ln.startswith("| detector"):
            names = [c.strip() for c in ln.strip("|").split("|")][1:]
        elif ln.startswith("| ") and not ln.startswith("|---"):
            c = [x.strip() for x in ln.strip("|").split("|")]
            if c[0].startswith("abl"):
                continue
            rows[c[0]] = [float(v.split()[0]) for v in c[1:]]
    short = {"ECG": "ECG", "NSTDB-ECG": "ECG+noise", "Noise+inj": "Noise", "EEG+inj": "EEG", "Seismic+inj": "Seismic",
             "Audio+inj": "Audio", "Vib+inj": "Vibration", "mean": "Mean"}
    out = [["Shared knob", "PACT", "Best other"]]
    for i, n in enumerate(names):
        best = max(v[i] for k, v in rows.items() if k != "PACT")
        out.append([short.get(n, n), f"{rows['PACT'][i]:.3f}", f"{best:.3f}"])
    return out


def s07(prs):
    s = frame(prs, "Result 2: How Much History a Query Needs",
              "Page-local costs about 20 % more bytes at recall 0.95; two pages of lookback match the stateful detector.")
    f, fw = RES / "fig_lookback.png", 7.0
    hw = ["Three state slots read each page once;", "bit-exact on the FPGA board."]
    rows = [["Answer", "Reads", "Bytes"], ["Page-local", "1", "14.9 %"], ["1-page lookback", "2", "12.5 %"],
            ["2-page lookback", "3", "12.3 %"], ["Stateful, converged", "5–34", "12.4 %"]]
    note = ["Reads: one-page query.", "Bytes: % of raw at recall 0.95,", "scored after the warm-up."]
    xt, trh = 7.55, 0.5
    left_h = pic_h(f, fw) + 0.1 + text_h(hw, fw)
    right_h = trh * len(rows) + 0.15 + text_h(note, RX - xt)
    (y0,) = stack([max(left_h, right_h)])
    yl = y0 + (max(left_h, right_h) - left_h) / 2
    pic(s, f, LX, yl, w=fw)
    text(s, LX, yl + pic_h(f, fw) + 0.1, fw, hw, bold=True, color=NAVY)
    yr = y0 + (max(left_h, right_h) - right_h) / 2
    table(s, rows, xt, yr, RX - xt, col_w=[3.0, 1.15, RX - xt - 4.15], row_h=trh, bold_rows=(3,))
    text(s, xt, yr + trh * len(rows) + 0.15, RX - xt, note)
    script(s, "S07")


def s08(prs):
    s = frame(prs, "Result 3: Short Queries vs Long Scans",
              "Page-locality saves 56–96 % of a one-page query against a 2–32-page warm-up; the accelerator makes long scans 3–4× cheaper.")
    f, fw = RES / "fig_energy.png", 8.4
    panel = [("Per 4 KB page (est.)", {"bold": True, "color": NAVY}), "Flash read 11.3 µJ",
             "Firmware detection 24–42 µJ", "MCU filter unit: 12–17 µJ", ("Accelerator 0.5 µJ (core)", {"bold": True, "color": BLUE}),
             "Re-scan of 4,096 pages: 48 vs 98–218 mJ"]
    xp = 8.9
    hf, hp = pic_h(f, fw), box_h(panel, RX - xp, pad=0.2)
    (y0,) = stack([max(hf, hp)])
    pic(s, f, LX, y0 + (max(hf, hp) - hf) / 2, w=fw)
    box(s, xp, y0 + (max(hf, hp) - hp) / 2, RX - xp, hp, panel, fill=LGRAY, line=None, align=PP_ALIGN.LEFT, pad=0.2)
    script(s, "S08")


def s09(prs):
    s = frame(prs, "Limits: What PACT Does Not Buy", "PACT's unique property is exactness, not efficiency.")
    rows = [["Claim we tested", "Result"],
            ["Fewer bytes than other detectors", "No — 19 % more than a running mean"],
            ["Best estimator on natural seismic events", "No — STA/LTA 0.47 vs PACT 0.34"],
            ["One knob transfers to unseen signals", "No — held-out test failed (all detectors)"],
            ["Energy saved for any query length", "No — ≤ 5 % for 4 contiguous pages (BLE)"],
            ["Rules fixed before every result", "Four design changes after results (disclosed)"]]
    note = ("Page-scoped events, the page buffer, the history read and the running-mean mode came after early results; "
            "all four run bit-exact on the FPGA board.")
    trh = 0.56
    y0, y1 = stack([trh * len(rows), text_h(note, CW, bold=True)])
    table(s, rows, LX, y0, CW, col_w=[5.9, CW - 5.9], row_h=trh)
    text(s, LX, y1, CW, note, bold=True, color=NAVY)
    script(s, "S09")


def badge(slide, x, y, n, d=0.55):
    """Index badge: navy square with a slightly rounded corner and a white bold number (user's reference)."""
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(d), Inches(d))
    sh.adjustments[0] = 0.18
    sh.shadow.inherit = False
    sh.fill.solid()
    sh.fill.fore_color.rgb = NAVY
    sh.line.fill.background()
    tf = sh.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = str(n)
    _font(r, 24, bold=True, color=WHITE)
    return sh


def s10(prs):
    s = frame(prs, "Summary")
    items = [["Exact answers from any page:", "0 of 13,318 pages differ, in RTL and on the FPGA board."],
             ["Accuracy: page-local costs about 20 % more bytes at recall 0.95;", "two pages of lookback match a converged detector."],
             ["Short or scattered queries: one read instead of 3–33", "saves 56–96 % per page (no radio)."],
             ["Long scans: the accelerator makes detection", "a few percent of the flash read."]]
    xt = LX + 0.85
    hs = [text_h(t, RX - xt, size=24) for t in items]
    for i, (t, y) in enumerate(zip(items, stack(hs, gaps=0.25))):
        badge(s, LX, y + 0.05 + (textfit.line_h(24, SPACING) - 0.55) / 2, i + 1)
        text(s, xt, y, RX - xt, t, size=24)
    script(s, "S10")


def backup(prs):
    s = frame(prs, "Backup")
    items = ["B1  How we ran experiments (rules before results)", "B2  3 passes vs 1 pass + buffer: window 512–8 K",
             "B3  Why not store detector state per page?", "B4  Seismic: the gain was the band-pass",
             "B5  Node energy per query: the radio dominates", "B6  Board measurement and firmware comparison",
             "B7  Node energy vs query length", "B8  Signal-specific detectors", "B9  Memory alignment and the page register",
             "B10 Natural seismic events (Ridgecrest)", "B11 Shared knob per signal and ECG",
             "R   References"]
    (y0,) = stack([text_h(items, CW, size=21, spacing=1.1)])
    text(s, LX, y0, CW, items, size=21, spacing=1.1)
    NOTES["B0"] = "Backup list."

    def text_slide(title, msg, lines, size=22):
        s = frame(prs, title, msg)
        (y0,) = stack([text_h(lines, CW, size=size)])
        text(s, LX, y0, CW, lines, size=size)
        return s

    def table_slide(title, msg, rows, col_w, note=None, trh=0.58, bold_rows=()):
        s = frame(prs, title, msg)
        hs = [trh * len(rows)] + ([text_h(note, CW)] if note else [])
        ys = stack(hs)
        table(s, rows, LX, ys[0], CW, col_w=col_w, row_h=trh, bold_rows=bold_rows)
        if note:
            text(s, LX, ys[1], CW, note)
        return s

    text_slide("B1  Rules Before Results",
               "Each experiment's data, baselines, knob selection and pass criteria were committed before running it.",
               ["1. Write the rule in SPEC/experiments.md (data, metric, pass / fail).",
                "2. Commit it; then run (≤ 2 processes).",
                "3. Report every result, including failures; post-hoc changes go to SPEC/CHANGELOG.md.",
                "4. Development reruns are labelled 'dev' and never counted as tests.",
                "Failed this way: the held-out knob test, two ECG re-search tests, the seismic test."])
    NOTES["B1"] = "Process backup."

    table_slide("B2  3 Passes vs 1 Pass + Buffer (64-page query)",
                "Re-reading the page register costs more than an SRAM buffer unless flash output is below 1.88 pJ/B (chips: 0.5–1.7 nJ/B).",
                [["Window (samples)", "3-pass re-read (µJ)", "1-pass + buffer (µJ)", "SRAM (B)"],
                 ["512", "1,221", "724", "1,024"], ["1,024", "1,221", "724", "2,048"], ["2,048", "2,168", "724", "4,096"],
                 ["4,096", "2,168", "724", "8,192"], ["8,192", "2,168", "724", "16,384"]],
                [3.0, 3.6, 3.6, CW - 10.2],
                note="SPI-2KB NAND datasheet values. Accuracy is the same for every window size and alignment.", trh=0.55)
    NOTES["B2"] = "Energy backup."

    text_slide("B3  Why Not Store Detector State per Page?", "Stored state belongs to the filter used at recording time.",
               ["• A running mean's state is a statistic of the filter output → invalid after a new template.",
                "• Heavy-state detectors (sliding median, OS-CFAR) need 1–16 KB; the NAND spare area is 64–128 B.",
                "• Partial programs per page are limited (NoP = 4, W25N01GV [5]) → at most 3 re-tasks in place.",
                "• Re-scan + checkpoint after each re-task costs the whole archive once (energy model)."])
    NOTES["B3"] = "State storage backup."

    table_slide("B4  Seismic: The Gain Was the Band-Pass",
                "Far station, 30 picks / h: a causal band-passed STA/LTA beats the template bank (development data).",
                [["Method", "Recall", "M < 1.5"], ["STA/LTA on raw trace", "0.295", "0.010"],
                 ["Template bank (8)", "0.521", "0.270"], ["Time-reversed templates", "0.501", "0.240"],
                 ["Generic 16-tap band-pass + PACT", "0.480", "0.353"], ["Band-passed STA/LTA (3–9 Hz)", "0.768", "0.559"]],
                [7.0, 2.9, CW - 9.9], bold_rows=(5,))
    NOTES["B4"] = "Seismic backup."

    table_slide("B5  Node Energy per 1-Page Query",
                "The radio dominates; any first stage cuts node energy 2–9× versus sending raw (datasheet estimates).",
                [["Method (prototype)", "Radio (µJ)", "Read (µJ)", "Compute (µJ)", "Total (µJ)"],
                 ["Raw", "471.9", "11.3", "—", "483.2"], ["Running mean", "85.7", "22.6", "—", "108.2"],
                 ["PACT firmware", "83.0", "33.9", "56.3", "173.2"], ["PACT HW", "83.0", "33.9", "0.5", "117.4"]],
                [3.67, 2.3, 2.3, 2.3, 2.3],
                note=["BLE 14.4 nJ/bit; mean of 7 signals; baseline firmware compute not counted.",
                      "PACT read = the prototype's 3 passes on a 2 KB-register chip; the buffered accelerator reads once (B7)."],
                trh=0.48)
    NOTES["B5"] = "Energy backup."

    table_slide("B6  Board Measurement (prototype, 64 pages)",
                "Measured cycles at 50 MHz: the detector removes the firmware compute; the UART link remains.",
                [["Cycles", "Firmware", "Hardware"], ["Total", "26,092,742", "3,366,917"], ["Compute", "23,117,020", "194,587"],
                 ["tR (flash read)", "160,000", "160,000"], ["UART", "2,815,722", "2,815,722"]],
                [4.87, 4.0, 4.0],
                note=["Compute per page: 361 k → 3.0 k cycles (119×), measured on the board.",
                      "SoC vs MCU energy per page was not measured on the board."], trh=0.55)
    NOTES["B6"] = "Board backup."

    s = frame(prs, "B7  Node Energy vs Query Length",
              "Reading each page once, a 1-page query reads 15 µJ of flash instead of 34 µJ: 56 % saving without radio, 17 % with BLE.")
    f = RES / "fig_X15.png"
    (y0,) = stack([pic_h(f, CW)])
    pic(s, f, LX, y0, w=CW)
    NOTES["B7"] = "Query-length backup (vs running mean + 2 warm-up pages; vs 1 warm-up page: 34 % / 8 %)."

    table_slide("B8  Signal-Specific Detectors",
                "On their home signals, standard signal-specific detectors do not beat PACT at the same front-end and byte budget.",
                [["Home signal", "Detector", "Recall", "PACT", "Best generic"], ["EEG", "Line-length", "0.649", "0.731", "0.933"],
                 ["Audio", "Short-time energy", "0.049", "0.946", "0.978"], ["Vibration", "Kurtosis", "0.660", "0.985", "0.983"]],
                [2.4, 3.6, 2.2, 2.2, CW - 10.4],
                note=["Held-out recall, knob tuned per signal, bytes ≤ 2× the true events.",
                      "Events are injected pulses, not the native events these detectors target.",
                      "The energy detector's noise floor follows noise minima, so it fails here."], trh=0.55)
    NOTES["B8"] = "Signal-specific detectors backup (rules fixed before results)."

    s = frame(prs, "B9  Memory Alignment and the Page Register",
              "Aligned and read once, flash energy is flat in window size; misalignment adds a page, and three passes pay only within the page register.")
    f = RES / "fig_window.png"
    (y0,) = stack([pic_h(f, CW)])
    pic(s, f, LX, y0, w=CW)
    NOTES["B9"] = "Alignment backup (former result 3)."

    table_slide("B10  Natural Seismic Events (Ridgecrest 2019)",
                "On 9,891 analyst P picks, page-local STA/LTA loses at most 0.025 across gains and scoring; STA/LTA is the estimator to use.",
                [["Detector (1–9 Hz), bytes ≤ 3×", "Full-scale gain", "Noise ≈ 64 counts"],
                 ["STA/LTA", "0.502", "0.472"], ["Page-reset STA/LTA", "0.490", "0.490"],
                 ["Running mean", "0.351", "0.360"], ["Page-restarted running mean", "0.361", "0.371"],
                 ["PACT", "0.330", "0.340"]],
                [6.27, 3.3, 3.3],
                note=["Full-scale gain leaves about one count of noise; integer PACT then meets no byte budget.",
                      "At 64 counts the hardware PACT and running mean match floating point (0.338, 0.370)."], trh=0.46)
    NOTES["B10"] = "Natural seismic events backup."

    rows = per_signal_rows()                       # former S07 right panel (shared knob) and ECG line
    table_slide("B11  Shared Knob per Signal and ECG",
                f"One shared knob: PACT {rows[-1][1]} versus {rows[-1][2]} for the best other detector.",
                rows[:-1], [6.27, 3.3, 3.3],             # the mean row is in the key line
                note=["ECG (44 records, preset knob) vs Pan-Tompkins [4]: Se 98.88 / 99.38 %, +P 99.44 / 99.70 %"],
                trh=0.47)
    NOTES["B11"] = "Shared-knob and ECG backup (former result 2 panel)."

    refs = ["[1] P. Desnoyers, D. Ganesan, P. Shenoy, \"TSAR: A two tier sensor storage architecture using interval skip graphs,\" ACM SenSys, 2005.",
            "[2] Y. Diao, D. Ganesan, G. Mathur, P. Shenoy, \"Rethinking data management for storage-centric sensor networks,\" CIDR, 2007.",
            "[3] G. Werner-Allen et al., \"Fidelity and yield in a volcano monitoring sensor network,\" OSDI, 2006.",
            "[4] J. Pan, W. J. Tompkins, \"A real-time QRS detection algorithm,\" IEEE Trans. Biomed. Eng., 1985.",
            "[5] Winbond, W25N01GV SpiFlash 1G-bit serial SLC NAND datasheet, Rev. R, 2023.",
            "[6] G. B. Moody, R. G. Mark, \"The impact of the MIT-BIH Arrhythmia Database,\" IEEE EMB Mag., 2001."]
    text_slide("References", None, refs, size=20)
    NOTES["R"] = "References."


def main():
    prs = new_deck()
    for f in (s01, s02, s03, s04, s05, s05b, s06, s07, s08, s09, s10, backup):
        f(prs)
    out = HERE / "final_16.pptx"
    prs.save(str(out))
    L = ["# Final talk script (English, generated by build_final.py)", "",
         "Each slide: **[HEAD]** read the key message under the title (after the link words) · **[LOOK]** walk the figure by its "
         "labels · **[POINT]** the one sentence to remember · **[NEXT]** click first; the next HEAD starts with its link "
         "words, so only those are memorised.", ""]
    total, rows = 0, []
    for k in ORDER:
        v = NOTES[k]
        w = sum(len(v[p].split()) for p in ("HEAD", "LOOK", "POINT"))
        if k not in ("S01", "S10"):
            total += w
            mm, ss = (int(x) for x in v["time"].split(":"))
            rows.append(f"| {k} | {v['time']} | {w} | {round((mm * 60 + ss) * 140 / 60)} |")
        L += [f"## {k} · {v['title']} · {v['time']}", ""]
        L += [f"- **[{p}]** {v[p]}" for p in ("HEAD", "LOOK", "POINT", "NEXT") if v[p]]
        L.append("")
    L[4:4] = [f"Words on S02–S09: {total} (about {total / 140:.1f} min at 140 wpm; budget 4:40).", "",
              "| slide | time | words | budget (140 wpm) |", "|---|---|---|---|"] + rows + [""]
    for k, v in NOTES.items():
        if not k.startswith("S"):
            L += [f"## {k} (backup)", "", v, ""]
    (HERE / "SCRIPT.md").write_text("\n".join(L) + "\n")
    print(out, f"words {total}")


if __name__ == "__main__":
    main()
