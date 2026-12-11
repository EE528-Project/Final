"""Placeholder deck and SLIDES.md for the final talk v2, in the NQE402-Final style (PPT_SPEC.md).

    python3 slides/final_v2/make_placeholders.py   -> final_v2_placeholders.pptx, .pdf, SLIDES.md

Each slide: short topic (30 pt bold), navy key line (22 pt bold), the visual area (dashed box saying what will be drawn),
one evidence line at the bottom, a grey footer beside the page number, the locator (system part highlighted, bottom
right) where `loc` is set, and a grey tag (ID · seconds). Backups: "Backup N: question?", B0 index, key numbers with
slide links. Content: spec.py. Template: slides/camel_base_ver2.pptx (cover kept, frame drawn as in NQE402).
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import spec  # noqa: E402
from textfit import width as tw  # noqa: E402

TEMPLATE = HERE.parent / "camel_base_ver2.pptx"
PDF = HERE / "final_v2_placeholders.pdf"           # the deck is PDF only; the pptx is an intermediate in a temp dir
_TMP = tempfile.TemporaryDirectory()
OUT = Path(_TMP.name) / "final_v2_placeholders.pptx"
NAVY = RGBColor(0x1F, 0x30, 0x81)
DARK = RGBColor(0x26, 0x26, 0x26)       # one ink colour
GREY = RGBColor(0x59, 0x59, 0x59)       # footers, tags, page numbers only
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
STORE = RGBColor(0xEE, 0xEE, 0xEE)      # FIGURE_STYLE: storage = light grey, processing = light blue
PROC = RGBColor(0xDC, 0xE6, 0xF2)
DASH = RGBColor(0x8C, 0x96, 0xB4)
FONT = "맑은 고딕"
MIN_PT = 20
CIRC = "①②③④⑤⑥"


# ---------------------------------------------------------------- text helpers
def add_runs(par, text, size, color=DARK, bold_all=False):
    """'**x**' = bold run; every run Malgun Gothic (Latin and East Asian)."""
    for part in re.split(r"(\*\*[^*]+\*\*|\n)", text):
        if not part:
            continue
        if part == "\n":                         # line break at a meaning boundary, chosen in spec
            par.add_line_break()
            continue
        r = par.add_run()
        b = part.startswith("**")
        r.text = part[2:-2] if b else part
        f = r.font
        f.size, f.name, f.bold = Pt(size), FONT, bold_all or b
        f.color.rgb = color
        rpr = r._r.get_or_add_rPr()
        for t in ("a:ea", "a:cs"):
            el = rpr.find(qn(t))
            if el is None:
                el = etree.SubElement(rpr, qn(t))
            el.set("typeface", FONT)


def nat_h(f):
    """Height in inches of a typeset image at its natural size (rendered at 600 dpi), so its text stays 20 pt."""
    from PIL import Image
    return Image.open(HERE / "media" / f).height / 600


def textbox(sl, x, y, w, h, lines, size=20, color=DARK, bold=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
            wrap=True, gap=0, name=None):
    tb = sl.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        tb.name = name
    tf = tb.text_frame
    tf.word_wrap, tf.vertical_anchor = wrap, anchor
    tf.margin_left = tf.margin_right = Inches(0.05)
    for i, t in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment, p.line_spacing, p.space_after = align, 1.2, Pt(gap)
        add_runs(p, t, size, color, bold)
    return tb


def rule(sl, x0, y0, x1, y1, w=6):
    c = sl.shapes.add_connector(1, Inches(x0), Inches(y0), Inches(x1), Inches(y1))
    c.line.color.rgb, c.line.width = NAVY, Pt(w)


def rect(sl, x, y, w, h, fill=None, line=GREY, lw=1.0, dash=False):
    b = sl.shapes.add_shape(1, Inches(x), Inches(y), Inches(w), Inches(h))
    if fill is None:
        b.fill.background()
    else:
        b.fill.solid()
        b.fill.fore_color.rgb = fill
    b.line.color.rgb, b.line.width = line, Pt(lw)
    if dash:
        b.line.dash_style = MSO_LINE_DASH_STYLE.DASH
    b.shadow.inherit = False
    tf = b.text_frame
    tf.word_wrap, tf.vertical_anchor = True, MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = Inches(0.1)
    tf.margin_top = tf.margin_bottom = Inches(0.03)
    return b


def nlines(text, width, size=MIN_PT, bold=False):
    """Lines a cell text takes when wrapped word by word at `width` inches (a newline breaks a line)."""
    n = 0
    for para in re.sub(r"\*\*", "", text).split("\n"):
        line, k = "", 1
        for w_ in para.split(" "):
            t_ = (line + " " + w_).strip()
            if line and tw(t_, size, bold) > width:
                k, line = k + 1, w_
            else:
                line = t_
        n += k
    return n


def row_heights(rows, colw, rowh, size=MIN_PT):
    """Row heights that hold the wrapped text (LJH tables): one line 0.38 in at 20 pt plus the cell margins."""
    return [max(rowh, 0.1 + 0.38 * max(nlines(str(v), colw[j] - 0.2, size, i == 0) for j, v in enumerate(r)))
            for i, r in enumerate(rows)]


def table(sl, x, y, rows, colw, rowh=0.5, size=20, fit=False):
    hs = row_heights(rows, colw, rowh, size) if fit else None
    gt = sl.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y), Inches(sum(colw)),
                             Inches(sum(hs) if fit else rowh * len(rows)))
    gt.fit_h = sum(hs) if fit else rowh * len(rows)
    t = gt.table
    for j, cw in enumerate(colw):
        t.columns[j].width = Inches(cw)
    for i, r in enumerate(rows):
        t.rows[i].height = Inches(hs[i] if fit else rowh)
        for j, v in enumerate(r):
            c = t.cell(i, j)
            c.text = ""
            c.margin_left = c.margin_right = Inches(0.08)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = c.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if j == len(r) - 1 and colw[j] < 1.6 else PP_ALIGN.LEFT
            add_runs(p, v, size, WHITE if i == 0 else DARK, bold_all=(i == 0))
            c.fill.solid()
            c.fill.fore_color.rgb = NAVY if i == 0 else WHITE
    return gt


# ---------------------------------------------------------------- slide parts
prs = Presentation(str(TEMPLATE))
lst = prs.slides._sldIdLst
for sid in list(lst)[1:]:                       # keep only the cover
    prs.part.drop_rel(sid.get(qn("r:id")))
    lst.remove(sid)
BLANK = prs.slide_layouts[6]
PAGE = {}
LAB = {}                                        # label -> slide (for links)


def new_slide(label):
    sl = prs.slides.add_slide(BLANK)
    for ph in list(sl.placeholders):
        ph._element.getparent().remove(ph._element)
    LAB[label] = sl
    return sl


def frame(sl, topic, key, label):
    textbox(sl, 0.23, 0.08, 12.87, 1.1, [topic], size=30, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    rule(sl, 0.23, 1.25, 13.10, 1.25)
    rule(sl, 0.20, 6.91, 13.07, 6.91)
    textbox(sl, 0.13, 6.96, 1.0, 0.45, [f"<{label}>"], size=16, color=GREY, name="Page")
    if key:
        assert tw(key, 22, True) <= 12.6, f"{label}: key line wraps ({tw(key, 22, True):.2f} in): {key}"
        textbox(sl, 0.35, 1.33, 12.7, 0.55, [key], size=22, color=NAVY, bold=True)


def foot(sl, text):
    if text:
        assert tw(text, MIN_PT) <= 8.5, f"footer runs into the tag: {text}"
        textbox(sl, 1.0, 6.93, 12.25, 0.45, [text], size=MIN_PT, color=GREY, wrap=False)


def tag(sl, text):
    textbox(sl, 9.6, 0.0, 3.6, 0.3, [text], size=12, color=GREY, align=PP_ALIGN.RIGHT,
            name="Time tag")


def pact_badge(sl, sid):
    """Top left: P A C T, the letter of this slide filled, so the audience sees which part of PACT it is."""
    cur = getattr(spec, "PACT_OF", {}).get(sid)
    if not cur:
        return
    for i, ch in enumerate("PACT"):
        on = ch == cur
        b = rect(sl, 0.25 + i * 0.42, 0.33, 0.38, 0.42, fill=NAVY if on else WHITE, line=NAVY if on else GREY,
                 lw=1.25)
        p = b.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        b.text_frame.margin_left = b.text_frame.margin_right = b.text_frame.margin_top = b.text_frame.margin_bottom = 0
        b.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        add_runs(p, ch, 16, WHITE if on else GREY, bold_all=True)


def next_cue(sl, sid):
    """Bottom right: what comes next, so the speaker sees the bridge without memorising it."""
    nx = getattr(spec, "NEXT", {}).get(sid)
    if nx:
        s = f"Next: {nx} →"
        assert tw(s, 16) <= 3.4, f"{sid}: next cue too long ({tw(s, 16):.2f} in): {s}"
        textbox(sl, 9.65, 6.98, 3.5, 0.4, [s], size=16, color=GREY, align=PP_ALIGN.RIGHT, name="Next cue")


def centre_content(sl, n0, n1, has_ev):
    """One layout rule for every slide: the content block (shapes n0..n1) sits in the middle of the band between the
    key line and the takeaway line, so no slide is crowded at the top and empty at the bottom."""
    shapes = list(sl.shapes)[n0:n1]
    if not shapes:
        return

    def seen(s):                                  # visible extent: a picture without its transparent margins
        if s.shape_type == 13:
            import io
            from PIL import Image
            im = Image.open(io.BytesIO(s.image.blob))
            if im.mode == "RGBA":
                bb = im.getchannel("A").getbbox()
                if bb:
                    return s.top + s.height * bb[1] // im.height, s.top + s.height * bb[3] // im.height
        return s.top, s.top + s.height
    ext = [seen(s) for s in shapes]
    top, bot = min(a for a, _ in ext), max(b for _, b in ext)
    lo, hi = Inches(1.98), Inches(6.3 if has_ev else 6.8)   # the takeaway line's text sits at about 6.4-6.8
    off = int((lo + hi) / 2 - (top + bot) / 2)
    off = max(off, int(lo - top)) if bot - top <= hi - lo else int(lo - top)
    for s in shapes:
        s.top = s.top + off


def dashed(sl, x, y, w, h, label):
    b = rect(sl, x, y, w, h, line=DASH, lw=1.25, dash=True)
    b.text_frame.margin_left = b.text_frame.margin_right = Inches(0.2)
    p = b.text_frame.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    add_runs(p, label, MIN_PT)
    return b


LIGHT = RGBColor(0xA6, 0xA6, 0xA6)      # covered needs (S18) only
REF_PT = 14                             # reference lines under need / observation sentences


def arrow_line(sl, x0, y0, x1, y1, w=2.0):
    c = sl.shapes.add_connector(1, Inches(x0), Inches(y0), Inches(x1), Inches(y1))
    c.line.color.rgb, c.line.width = NAVY, Pt(w)
    etree.SubElement(c.line._get_or_add_ln(), qn("a:tailEnd")).set("type", "triangle")


def box(sl, x, y, w, h, text, fill=STORE, bold=False, size=MIN_PT, color=None):
    b = rect(sl, x, y, w, h, fill=fill, line=GREY)
    tf = b.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.06)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    add_runs(p, text, size, color or DARK, bold_all=bold)
    return b


def steps_fig(sl, steps):
    """S02 left: the answer and what follows from it, three boxes joined by down arrows."""
    for i, s in enumerate(steps):
        box(sl, 0.6, 2.15 + i * 1.25, 5.7, 0.85, s, fill=PROC if i == 0 else "white" if False else STORE, bold=(i == 0),
            color=NAVY if i == 0 else None)
        if i:
            arrow_line(sl, 3.45, 2.15 + i * 1.25 - 0.4, 3.45, 2.15 + i * 1.25 - 0.02)


def bound_fig(sl):
    """S08 left. Intent: the bound counts three kinds of pages; the bar shows which, in the order they are read."""
    sl.shapes.add_picture(str(HERE / "media" / "s08_example.png"), Inches(0.4), Inches(2.0), Inches(6.4))
    sl.shapes.add_picture(str(HERE / "media" / "s08_bound.png"), Inches(0.5), Inches(5.2), height=Inches(nat_h("s08_bound.png")))
    textbox(sl, 0.45, 5.65, 8.5, 0.45, ["Proved: none reads fewer without state saved in advance."], size=MIN_PT)


def datapath_fig(sl):
    """S09 left. Intent: pages go from flash through the datapath without the MCU; firmware only sets each start.
    Dashed frame = the hardware datapath; arrows carry pages, states and events."""
    w, h = 2.25, 0.75
    xs, y1, y2 = (0.45, 3.2, 5.85), 2.6, 3.9
    rect(sl, 2.95, 2.0, 5.4, 2.85, fill=None, line=NAVY, lw=1.5, dash=True)
    textbox(sl, 3.05, 2.0, 5.2, 0.45, ["Datapath (hardware)"], size=MIN_PT, color=NAVY, bold=True)
    box(sl, xs[0], y1, w, h, "Flash")
    box(sl, xs[1], y1, w, h, "Page buffer", fill=PROC)
    box(sl, xs[2], y1, w, h, "Averages", fill=PROC)
    box(sl, xs[2], y2, w, h, "Filter, recursion", fill=PROC)
    box(sl, xs[1], y2, w, h, "Slots", fill=PROC)
    box(sl, xs[0], y2, w, h, "Event list")
    for a_, b_ in ((0, 1), (1, 2)):
        arrow_line(sl, xs[a_] + w, y1 + h / 2, xs[b_], y1 + h / 2)
    arrow_line(sl, xs[2] + w / 2, y1 + h, xs[2] + w / 2, y2)
    for a_, b_ in ((2, 1), (1, 0)):
        arrow_line(sl, xs[a_], y2 + h / 2, xs[b_] + w, y2 + h / 2)
    textbox(sl, xs[0], y1 - 0.45, w, 0.4, ["pages"], size=MIN_PT, color=DARK, align=PP_ALIGN.CENTER)
    textbox(sl, xs[0], y2 + h, w, 0.4, ["to the link"], size=MIN_PT, color=DARK, align=PP_ALIGN.CENTER)
    box(sl, 2.95, 5.15, 5.4, 0.7, "MCU firmware: sets each page's start")
    arrow_line(sl, xs[1] + w / 2, 5.15, xs[1] + w / 2, y2 + h)


def mini_map(sl, x, y, his, grey=False, w=1.55, h=0.6):
    """Tiny copy of the S05 system figure (no labels): parts `his` filled, to show where a need sits."""
    k = w / 12.45
    X = lambda v: x + (v - 0.3) * k                 # noqa: E731
    bw, bh = 2.0 * k, 0.17
    r1, r2 = y + 0.14, y + 0.38
    on_c = LIGHT if grey else NAVY
    rect(sl, X(0.3), y, 7.0 * k, h, line=LIGHT if grey else GREY, lw=0.75)
    for n, v in {1: 0.5, 2: 2.75, 3: 5.0, 4: 5.0, 5: 8.25, 6: 10.75}.items():
        on = n in his
        rect(sl, X(v), r2 if n == 4 else r1, bw, bh, fill=on_c if on else STORE, line=on_c if on else (LIGHT if grey else GREY),
             lw=0.75)
    for x0, x1 in ((2.5, 2.75), (4.75, 5.0), (7.0, 8.25), (10.25, 10.75)):
        c = sl.shapes.add_connector(1, Inches(X(x0)), Inches(r1 + bh / 2), Inches(X(x1)), Inches(r1 + bh / 2))
        c.line.color.rgb, c.line.width = (LIGHT if grey else GREY), Pt(0.75)


def need_lines(sl, rows, x=0.55, y=2.05):
    """Need / observation rows: mini system map with the parts where the need sits filled, short phrase, optional note at the right, optional reference
    line in small type below (the small line is an exception to 20 pt, like picture credits; HJJ 12/5).
    style: plain / covered (light grey) / open (navy, bold)."""
    refs = any(len(r) > 4 and r[4] for r in rows)
    rowh = 0.78 if refs else 0.72
    notes = any(r[2] for r in rows)
    for i, r in enumerate(rows):
        n, s, note, st = r[:4]
        col = LIGHT if st == "covered" else NAVY if st == "open" else DARK
        yy = y + i * rowh
        parts = r[5] if len(r) > 5 else ()
        tx = x
        if parts:
            mini_map(sl, x, yy + 0.04, parts, grey=(st == "covered"))
            tx = x + 1.75
        textbox(sl, tx, yy, (8.9 if notes else 12.2) - (tx - x), 0.45, [f"{n} {s}"], size=MIN_PT, color=col,
                bold=(st == "open"))
        if note:
            textbox(sl, x + 9.0, yy, 3.3, 0.45, [note], size=MIN_PT, color=col, bold=(st == "open"))
        if len(r) > 4 and r[4]:
            textbox(sl, tx + 0.4, yy + 0.38, 12.3 - (tx - x) - 0.4, 0.32, [r[4]], size=REF_PT,
                    color=LIGHT if st == "covered" else DARK)


def gap_flow(sl, gaps, answer):
    """S17: the open needs (navy boxes, stacked) -> down arrow -> the answer box (first line bold) with what it gives."""
    for i, (n, s) in enumerate(gaps):
        b = rect(sl, 0.9, 2.05 + i * 0.66, 11.6, 0.56, fill=PROC, line=NAVY, lw=1.5)
        tf = b.text_frame
        tf.margin_left = Inches(0.25)
        tf.paragraphs[0].alignment = PP_ALIGN.LEFT
        add_runs(tf.paragraphs[0], f"{n} {s}", MIN_PT, NAVY, bold_all=True)
    c = sl.shapes.add_connector(1, Inches(6.7), Inches(3.4), Inches(6.7), Inches(3.8))
    c.line.color.rgb, c.line.width = NAVY, Pt(2.5)
    etree.SubElement(c.line._get_or_add_ln(), qn("a:tailEnd")).set("type", "triangle")
    b = rect(sl, 0.9, 3.85, 11.6, 2.0, line=NAVY, lw=2.0)
    tf = b.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.25)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    add_runs(p, answer[0], 22, NAVY, bold_all=True)
    for a in answer[1:]:
        q = tf.add_paragraph()
        q.alignment = PP_ALIGN.LEFT
        q.space_before = Pt(4)
        add_runs(q, a, MIN_PT, DARK)


def locator(sl, hi, x=8.55, y=4.3, w=4.55, h=1.55):
    """Small system map, bottom right: the same layout as the S05 system figure, scaled (float box with 1-3 in a row
    and 4 under 3; 5 and 6 outside to the right, joined by arrows); part `hi` highlighted."""
    k = w / 12.45                                   # S05 spans x = 0.3 .. 12.75 in
    X = lambda v: x + (v - 0.3) * k                 # noqa: E731
    bw, bh, r1, r2 = 2.0 * k, 0.44, y + 0.42, y + 0.98
    rect(sl, X(0.3), y, 7.0 * k, h, line=GREY, lw=1.0)
    textbox(sl, X(0.3) + 0.02, y - 0.04, 1.6, 0.4, ["float"], size=MIN_PT, color=DARK)
    xs = {1: 0.5, 2: 2.75, 3: 5.0, 4: 5.0, 5: 8.25, 6: 10.75}
    for n, v in xs.items():
        on = n == hi
        b = rect(sl, X(v), r2 if n == 4 else r1, bw, bh, fill=PROC if n in (3, 4) else STORE,
                 line=NAVY if on else GREY, lw=2.25 if on else 1.0)
        tf = b.text_frame
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        add_runs(p, CIRC[n - 1], MIN_PT, NAVY if on else DARK, bold_all=on)
    def arrow(x0, y0, x1, y1):
        c = sl.shapes.add_connector(1, Inches(x0), Inches(y0), Inches(x1), Inches(y1))
        c.line.color.rgb, c.line.width = NAVY, Pt(1.25)
        te = etree.SubElement(c.line._get_or_add_ln(), qn("a:tailEnd"))
        te.set("type", "triangle"); te.set("w", "sm"); te.set("len", "sm")
    ym = r1 + bh / 2
    for x0, x1 in ((2.5, 2.75), (4.75, 5.0), (7.0, 8.25), (10.25, 10.75)):
        arrow(X(x0), ym, X(x1), ym)
    arrow(X(6.0), r2, X(6.0), r1 + bh)
    name = dict(spec.PARTS)[hi]
    textbox(sl, x, y - 0.45, w, 0.4, [f"{CIRC[hi - 1]} {name}"], size=MIN_PT, color=NAVY, bold=True, align=PP_ALIGN.RIGHT)


def system(sl):
    """S05 preview: numbered parts, float boundary around 1-4 (final drawing: Visio style)."""
    y, h, w = 2.75, 0.9, 2.0
    xs = {1: 0.5, 2: 2.75, 3: 5.0, 5: 8.25, 6: 10.75}
    rect(sl, 0.3, 2.1, 7.0, 3.0, line=GREY)
    textbox(sl, 0.4, 2.13, 3.0, 0.45, ["MERMAID float"], size=MIN_PT)
    for n, name in spec.PARTS:
        x, yy = (5.0, y + 1.35) if n == 4 else (xs[n], y)
        b = rect(sl, x, yy, w, h, fill=PROC if n in (3, 4) else STORE)
        p = b.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        add_runs(p, f"{CIRC[n - 1]}\n{name}" if len(name) >= 10 else f"{CIRC[n - 1]} {name}", MIN_PT)
    def arrow(x0, y0, x1, y1):
        c = sl.shapes.add_connector(1, Inches(x0), Inches(y0), Inches(x1), Inches(y1))
        c.line.color.rgb, c.line.width = NAVY, Pt(2)
        te = etree.SubElement(c.line._get_or_add_ln(), qn("a:tailEnd"))
        te.set("type", "triangle")
    ym = y + h / 2
    for x0, x1 in ((2.5, 2.75), (4.75, 5.0), (7.0, 8.25), (10.25, 10.75)):
        arrow(x0, ym, x1, ym)
    arrow(6.0, y + 1.35, 6.0, y + h)
    textbox(sl, 0.3, 5.15, 7.0, 0.45, ["Stage 1: one general trigger, on the float"], size=MIN_PT, color=NAVY,
            bold=True, align=PP_ALIGN.CENTER)
    textbox(sl, 10.45, 3.75, 2.6, 0.85, ["Stage 2: detail,", "on shore"], size=MIN_PT, color=NAVY, bold=True,
            align=PP_ALIGN.CENTER)


def join_fig(sl, d):
    """S12 left. Intent: how an answer is joined after a lost message. One query asks ten pages; its first reply
    loses the last part; those pages are asked again and joined to the first part. The chart at the right answers
    the question under it: with a warm-up from the request's start the joined list sometimes differs, with the
    fixed start never."""
    cw, x0, h = 0.42, 2.75, 0.45
    rows = (("One query", range(10), ()), ("First reply", range(6), range(6, 10)),
            ("Asked again", range(6, 10), ()), ("Joined", range(10), ()))
    for i, (lab, full, lost) in enumerate(rows):
        yy = 2.2 + i * 0.75
        textbox(sl, 0.4, yy - 0.01, 2.3, 0.45, [lab], size=MIN_PT)
        for k in full:
            again = (i == 3 and k >= 6)
            rect(sl, x0 + k * cw, yy, cw, h, fill=PROC, line=NAVY if again else GREY, lw=2.0 if again else 1.0)
        if lost:                                  # the lost part: one dashed box, no page lines through the word
            rect(sl, x0 + lost[0] * cw, yy, cw * len(lost), h, line=GREY, lw=1.0, dash=True)
            textbox(sl, x0 + lost[0] * cw, yy - 0.01, cw * len(lost), 0.45, ["lost"], size=MIN_PT, align=PP_ALIGN.CENTER)
    textbox(sl, 0.4, 5.15, 6.9, 0.45, ["Is the joined list the one-query list?"], size=MIN_PT, color=NAVY, bold=True)
    f, x, y, w = d["img"]
    sl.shapes.add_picture(str(HERE / "media" / f), Inches(x), Inches(y), Inches(w))
    assert tw(d["credit"], REF_PT) <= 12.3
    textbox(sl, 0.5, 5.85, 12.3, 0.3, [d["credit"]], size=REF_PT, align=PP_ALIGN.CENTER)


def buys_fig(sl, d):
    """S13: what the fixed start buys a float, three rows (bold claim, then what it rests on); numbers stay in the
    takeaway line."""
    for i, (head, why) in enumerate(d["rows"]):
        assert tw(head, MIN_PT, True) <= 11.0 and tw(why, MIN_PT) <= 11.0, head
        b = rect(sl, 0.9, 2.1 + i * 1.15, 11.5, 0.95, fill=PROC if i == 0 else STORE, line=NAVY if i == 0 else GREY,
                 lw=1.5 if i == 0 else 1.0)
        tf = b.text_frame
        tf.margin_left = Inches(0.3)
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT
        add_runs(p, head, MIN_PT, NAVY, bold_all=True)
        q = tf.add_paragraph()
        q.alignment = PP_ALIGN.LEFT
        add_runs(q, why, MIN_PT, DARK)


def pact_fig(sl, d):
    """S14: PACT, one row per letter: what we showed and the slides that show it (page numbers, clickable); under it
    what comes next. The demo link (drawn by content()) follows."""
    rows = [("PACT", "What we showed", "Slides")] + [(a, b, "") for a, b, _ in d["pact"]]
    gt = table(sl, 0.5, 2.05, rows, [3.2, 6.35, 2.75], rowh=0.52, fit=True)
    assert all(tw(" ".join(f"<{PAGE[i]}>" for i in ids), MIN_PT) <= 2.55 for *_, ids in d["pact"])
    for i, (_, _, ids) in enumerate(d["pact"], start=1):
        p = gt.table.cell(i, 2).text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        for k, sid in enumerate(ids):
            if k:
                add_runs(p, " ", MIN_PT)
            add_runs(p, f"<{PAGE[sid]}>", MIN_PT)
            jump(sl, p.runs[-1], LAB[sid])
    gt.table.cell(0, 2).text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
    assert tw(d["next"], MIN_PT) <= 12.2
    textbox(sl, 0.5, 2.05 + gt.fit_h + 0.2, 12.3, 0.45, [d["next"]], size=MIN_PT)


DRAW = {"s12": join_fig, "s13": buys_fig, "s14": pact_fig}


def media_row(sl, items, x, y, w, h):
    """Pictures side by side, each with a 20 pt label above and a small credit line under it (credits as in NQE402)."""
    from PIL import Image
    n, gap = len(items), 0.3
    cw = (w - gap * (n - 1)) / n
    for k, (f, credit, label) in enumerate(items):
        cx = x + k * (cw + gap)
        textbox(sl, cx, y, cw, 0.45, [label], size=MIN_PT, bold=True, align=PP_ALIGN.CENTER)
        im = Image.open(HERE / "media" / f)
        ar = im.height / im.width
        pw, ph = cw, cw * ar
        if ph > h - 0.85:
            ph = h - 0.85
            pw = ph / ar
        sl.shapes.add_picture(str(HERE / "media" / f), Inches(cx + (cw - pw) / 2), Inches(y + 0.5), Inches(pw), Inches(ph))
        textbox(sl, cx, y + 0.5 + ph + 0.02, cw, 0.3, [credit], size=11, color=GREY, align=PP_ALIGN.CENTER)
    if n == 2:                                    # the float talks to the satellite when it surfaces
        c = sl.shapes.add_connector(1, Inches(x + cw - 0.1), Inches(y + 1.0), Inches(x + cw + gap + 0.4), Inches(y + 1.0))
        c.line.color.rgb, c.line.width = NAVY, Pt(2.5)
        te = etree.SubElement(c.line._get_or_add_ln(), qn("a:tailEnd"))
        te.set("type", "triangle")


def notes(sl, d):
    t = [f"{d['id']} · {d.get('sec', '-')} s"]
    if d.get("src"):
        t.append("Numbers from: " + d["src"])
    if d.get("show"):
        t.append("Visual: " + d["show"])
    sl.notes_slide.notes_text_frame.text = "\n".join(t)


def jump(src, run, dst):
    rid = src.part.relate_to(dst.part, RT.SLIDE)
    h = etree.SubElement(run._r.get_or_add_rPr(), qn("a:hlinkClick"))
    h.set(qn("r:id"), rid)
    h.set("action", "ppaction://hlinksldjump")


# ---------------------------------------------------------------- slides
def cover(d):
    t = prs.slides[0]
    LAB["S01"] = t
    for sh in t.shapes:
        if sh.has_table:
            c = sh.table.cell(0, 0)
            c.text = ""
            for i, ln in enumerate(spec.TITLE):
                p = c.text_frame.paragraphs[0] if i == 0 else c.text_frame.add_paragraph()
                p.alignment = PP_ALIGN.CENTER
                add_runs(p, ln, 32, WHITE, True)
        elif sh.name == "TextBox 2":
            sh.text_frame.text = ""
            add_runs(sh.text_frame.paragraphs[0], spec.COURSE, MIN_PT, GREY)
            sh.width = Inches(9.0)
        elif sh.name == "TextBox 4":
            sh.text_frame.text = ""
            add_runs(sh.text_frame.paragraphs[0], spec.DATE, MIN_PT, GREY)
            sh.width = Inches(6.0)
        elif sh.name == "TextBox 6":
            sh.text_frame.text = ""
            add_runs(sh.text_frame.paragraphs[0], spec.PRESENTERS, 22, DARK)
            sh.left, sh.width = Inches(6.6), Inches(6.5)
            sh.text_frame.paragraphs[0].alignment = PP_ALIGN.RIGHT
    textbox(t, 0.51, 3.75, 12.3, 0.6, [spec.SUBTITLE], size=24, align=PP_ALIGN.CENTER)
    assert tw(re.sub(r"\*\*", "", spec.EXPAND), MIN_PT, True) <= 12.2, "acronym line wraps"
    textbox(t, 0.51, 4.4, 12.3, 0.5, [spec.EXPAND], size=MIN_PT, align=PP_ALIGN.CENTER, wrap=False)
    tag(t, f"{d['sec'] // 60}:{d['sec'] % 60:02d}")
    notes(t, d)


def content(d, label):
    sl = new_slide(d["id"])
    frame(sl, d["topic"], d["key"], label)
    n0 = len(sl.shapes)
    bottom = 5.85 if (d.get("ev") or d.get("eq") or d.get("why") or d.get("demo")) else 6.7
    if d.get("draw"):                             # LJH slides drawn by their own function (S12, S13, S14)
        DRAW[d["draw"]](sl, d)
    elif d.get("bound"):                          # S08: the bound, what it counts, the slot table
        bound_fig(sl)
        sl.shapes.add_picture(str(HERE / "media" / "s08_slots.png"), Inches(6.95), Inches(2.0), Inches(5.9))
    elif d.get("datapath"):                       # S09: datapath blocks
        datapath_fig(sl)
        rows, colw = d["side_table"]
        table(sl, 8.55, 2.05, [list(r) for r in rows], colw, rowh=0.4)
        locator(sl, d["loc"])
    elif d.get("steps"):                          # S02: three stacked boxes + measured chart
        steps_fig(sl, d["steps"])
        f, x, y, w = d["img"]
        sl.shapes.add_picture(str(HERE / "media" / f), Inches(x), Inches(y), Inches(w))
    elif d.get("img") and not d.get("lines"):
        f, x, y, w = d["img"]
        sl.shapes.add_picture(str(HERE / "media" / f), Inches(x), Inches(y), Inches(w))
        if d.get("eq_top"):
            if d["eq_top"][1] == "center":       # one typeset row (formula + its words), natural size, centred
                f, _, ey = d["eq_top"]
                pic = sl.shapes.add_picture(str(HERE / "media" / f), 0, Inches(ey), height=Inches(nat_h(f)))
                pic.left = int((prs.slide_width - pic.width) / 2)
                defs = None
            else:
                f, ex, ey, eh, defs = d["eq_top"]
                sl.shapes.add_picture(str(HERE / "media" / f), Inches(ex), Inches(ey), height=Inches(eh))
            if defs is None:
                pass
            elif isinstance(defs, str):             # definitions typeset as an image (symbols such as ell)
                sl.shapes.add_picture(str(HERE / "media" / defs), Inches(6.3), Inches(ey - 0.05), height=Inches(nat_h(defs)))
            else:
                textbox(sl, 6.3, ey + 0.02, 6.9, 0.8, defs, size=MIN_PT)
        if d.get("below"):
            textbox(sl, 0.6, 5.85, 12.1, 0.45, d["below"], size=MIN_PT, color=NAVY)
        if d.get("side"):
            textbox(sl, 8.7, 2.2, 4.3, 3.5, d["side"], size=MIN_PT)
        if d.get("side_table"):                   # S21: implementation numbers beside the figure
            rows, colw = d["side_table"]
            table(sl, 8.1, 2.05, [list(r) for r in rows], colw, rowh=0.45)
    elif d.get("system"):
        system(sl)
    elif d.get("lines"):
        need_lines(sl, d["lines"])
        if d.get("img"):
            f, x, y, w = d["img"]
            sl.shapes.add_picture(str(HERE / "media" / f), Inches(x), Inches(y), Inches(w))
        elif d.get("figure"):                     # illustration under the sentences
            top = 2.05 + len(d["lines"]) * (0.78 if any(len(r) > 4 and r[4] for r in d['lines']) else 0.72) + 0.1
            dashed(sl, 0.5, top, 12.3, bottom - top, "NEW: " + d["figure"])
    elif d.get("gapflow"):
        gap_flow(sl, d["gapflow"], d["answer"])
    elif d.get("table"):                          # final table (content fixed): header row navy
        rows, colw = d["table"]
        table(sl, 0.5, 2.05, [list(r) for r in rows], colw, rowh=0.62)
    elif d.get("picture") and d.get("panel"):     # picture left, small service table right
        sl.shapes.add_picture(str(HERE / "media" / d["picture"]), Inches(0.4), Inches(2.0), Inches(6.7))
        table(sl, 7.35, 2.1, [list(r) for r in d["panel"]], [1.35, 4.25], rowh=0.55)
    elif d.get("picture"):                        # our own drawing at slide size (make_illustration.py)
        sl.shapes.add_picture(str(HERE / "media" / d["picture"]), Inches(0.5), Inches(2.05), Inches(7.85))
        dashed(sl, 8.55, 2.05, 4.55, bottom - 2.05, "NEW: " + d["show"])
    elif d.get("still"):                          # S10: the board video's last frame (the video is linked on S14)
        poster, x, y, w = d["still"]
        pic = sl.shapes.add_picture(str(HERE / "media" / poster), Inches(x), Inches(y), Inches(w))
        if d.get("side_table"):                   # S10: what was tested, beside the still
            rows, colw = d["side_table"]
            table(sl, x + w + 0.2, y, [list(r) for r in rows], colw, rowh=0.5, fit=True)
        else:
            dashed(sl, x + w + 0.2, y, 12.8 - (x + w + 0.2), pic.height / 914400, "NEW: " + d["show"])
    elif d.get("media"):
        media_row(sl, d["media"], 0.5, 2.05, 7.85, bottom - 2.05)
        dashed(sl, 8.55, 2.05, 4.55, bottom - 2.05, "NEW: " + d["show"])
    elif d.get("loc"):
        dashed(sl, 0.5, 2.05, 7.85, bottom - 2.05, "NEW: " + d["show"])
        dashed(sl, 8.55, 2.05, 4.55, 1.75, "detail of the part (figure or table)")
        locator(sl, d["loc"])
    else:
        dashed(sl, 0.5, 2.05, 12.3, bottom - 2.05, "NEW: " + d["show"])
    if d.get("why"):                              # S07: why each part of the rule is there, drawn (formulas in a backup)
        f, x, y, w = d["why"]
        sl.shapes.add_picture(str(HERE / "media" / f), Inches(x), Inches(y), Inches(w))
    centre_content(sl, n0, len(sl.shapes), bool(d.get("ev") or d.get("eq") or d.get("demo")))
    if d.get("demo"):                             # conclusion: link to the board video (YouTube), the talk ends on it
        txt = d["demo"] + ("" if spec.DEMO_URL else "  (link to be added)")
        tb = textbox(sl, 0.35, 6.2, 12.7, 0.6, [txt], size=22, color=NAVY, bold=True, align=PP_ALIGN.CENTER,
                     name="Demo link")
        r = tb.text_frame.paragraphs[0].runs[0]
        if spec.DEMO_URL:
            r.hyperlink.address = spec.DEMO_URL
    next_cue(sl, d["id"])
    pact_badge(sl, d["id"])
    if d.get("ev"):
        textbox(sl, 0.35, 5.95, 12.7, 0.9, [d["ev"]], size=MIN_PT, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.BOTTOM)
    if d.get("eq"):                               # formula as a xelatex image, its symbols defined in a line below
        f, hgt, defs = d["eq"]
        pic = sl.shapes.add_picture(str(HERE / "media" / f), 0, Inches(5.74), height=Inches(hgt))
        pic.left = int((prs.slide_width - pic.width) / 2)
        textbox(sl, 0.35, 6.42, 12.7, 0.45, [defs], size=MIN_PT, align=PP_ALIGN.CENTER)
    foot(sl, d.get("foot", ""))
    tag(sl, f"{d['sec'] // 60}:{d['sec'] % 60:02d}")
    notes(sl, d)


INDEX = (("B0", "1/2", ["Method"], ["Parts"]), ("B0b", "2/2", ["Evidence"], ["Cost", "Prior work"]))
LIST_OF = {}                                   # backup id -> its list slide (the back link goes there)


def backup_index():
    """Two list slides, two columns each, one group per column block; groups in the order a question would come."""
    groups = {}
    for g, bid, q, *_ in sorted(spec.BACKUP, key=lambda b: int(b[1][1:])):
        groups.setdefault(g, []).append((bid, q))
    for lab, part, left, right in INDEX:
        sl = new_slide(lab)
        frame(sl, f"Backup ({part})", "Questions we prepared for", "B0")
        k0 = list(spec.KEYNUM)[0]
        textbox(sl, 8.6, 1.33, 4.45, 0.55, [f"{k0}  Key numbers →"], size=22, color=NAVY, bold=True, align=PP_ALIGN.RIGHT,
                name="Keynum link")
        other = INDEX[1][0] if lab == "B0" else INDEX[0][0]
        textbox(sl, 9.6, 6.9, 3.5, 0.4, ["Other list →" if lab == "B0" else "← Other list"], size=16, color=NAVY,
                align=PP_ALIGN.RIGHT, name="List link:" + other)
        for x, gs in ((0.5, left), (6.9, right)):
            tb = sl.shapes.add_textbox(Inches(x), Inches(1.95), Inches(6.2), Inches(4.8))
            tf = tb.text_frame
            tf.word_wrap = True
            first = True
            for g in gs:
                for bid, _ in groups.get(g, []):
                    LIST_OF[bid] = lab
                if g not in groups:
                    continue
                p = tf.paragraphs[0] if first else tf.add_paragraph()
                first = False
                add_runs(p, g, MIN_PT, bold_all=True)
                p.space_before, p.space_after = Pt(8), Pt(2)
                for bid, q in groups[g]:
                    p = tf.add_paragraph()
                    add_runs(p, f"{bid}  {q}", MIN_PT)
                    p.space_after = Pt(1)
                    p.line_spacing = 0.9
    for bid in spec.KEYNUM:
        LIST_OF[bid] = "B0"


def backup(g, bid, q, key, ev, src, loc):
    sl = new_slide(bid)
    frame(sl, f"Backup {bid[1:]}: {q}", key, bid)
    if bid in getattr(spec, "BACKUP_SPLIT", {}):   # B4: S08's example (left) beside the formulas it explains (right)
        d_ = spec.BACKUP_SPLIT[bid]
        lw, rx, rw = d_["left_w"], d_["right_x"], d_["right_w"]
        lp = sl.shapes.add_picture(str(HERE / "media" / d_["left"]), Inches(0.35), Inches(2.05), Inches(lw))
        y = 2.0
        for f in d_["right"]:
            from PIL import Image
            im = Image.open(HERE / "media" / f)
            w_in = min(rw, im.width / 600)
            sl.shapes.add_picture(str(HERE / "media" / f), Inches(rx), Inches(y), Inches(w_in))
            y += w_in * im.height / im.width + 0.18
        assert y <= 6.9, f"{bid}: formulas run into the footer ({y:.2f})"
        ny = 2.05 + lw * lp.height / lp.width + 0.15
        textbox(sl, 0.4, ny, lw, 0.45 * len(d_["notes"]), d_["notes"], size=MIN_PT)
    elif bid in getattr(spec, "BACKUP_EQ", {}):
        f, hgt, defs, *extra = spec.BACKUP_EQ[bid]
        pic = sl.shapes.add_picture(str(HERE / "media" / f), 0, Inches(2.2), height=Inches(hgt))
        pic.left = int((prs.slide_width - pic.width) / 2)
        dp = sl.shapes.add_picture(str(HERE / "media" / defs), 0, Inches(3.0), height=Inches(nat_h(defs)))
        dp.left = int((prs.slide_width - dp.width) / 2)
        for ex in extra:                                   # B4: the warm-up term of the formula
            xp = sl.shapes.add_picture(str(HERE / "media" / ex), 0, Inches(3.7), height=Inches(nat_h(ex)))
            xp.left = int((prs.slide_width - xp.width) / 2)
        nts = getattr(spec, "BACKUP_NOTE", {}).get(bid)
        if nts:
            for t_ in nts:
                assert tw(t_, MIN_PT) <= 12.2, f"{bid} note wraps: {t_}"
            textbox(sl, 0.5, 4.3 + (0.8 if extra else 0), 12.3, 0.45 * len(nts), nts, size=MIN_PT)
        else:
            dashed(sl, 0.5, 3.95, 12.3, 2.8, "NEW: " + ev)
    elif bid in getattr(spec, "BACKUP_TABLE", {}):
        rows, colw = spec.BACKUP_TABLE[bid]
        ljh = spec.BACKUP_OWNER[bid] == "LJH" or bid in getattr(spec, "BACKUP_NOTE", {})
        g = table(sl, 0.5, 2.05, [list(r) for r in rows], colw, rowh=0.62 if len(rows) <= 6 else 0.42, fit=ljh)
        notes_ = getattr(spec, "BACKUP_NOTE", {}).get(bid, []) if ljh else []
        if notes_:
            for t_ in notes_:
                assert tw(t_, MIN_PT) <= 12.2, f"{bid} note wraps: {t_}"
            y = 2.05 + g.fit_h + 0.2
            assert y + 0.45 * len(notes_) <= 6.85, f"{bid}: notes run into the footer"
            textbox(sl, 0.5, y, 12.3, 0.45 * len(notes_), notes_, size=MIN_PT)
    elif bid in getattr(spec, "BACKUP_FIG", {}):   # B15: what a page is carried in, stage by stage
        f, nts = spec.BACKUP_FIG[bid]
        sl.shapes.add_picture(str(HERE / "media" / f), Inches(0.5), Inches(2.0), Inches(12.3))
        for t_ in nts:
            assert tw(t_, MIN_PT) <= 12.2, f"{bid} note wraps: {t_}"
        textbox(sl, 0.5, 4.95, 12.3, 0.45 * len(nts), nts, size=MIN_PT)
    elif bid in getattr(spec, "BACKUP_PART", {}):  # LJH part backups: why lines, alternative table, locator
        why, rows, colw = spec.BACKUP_PART[bid]
        for t_ in why:
            assert tw(t_, MIN_PT) <= 12.2, f"{bid} line wraps: {t_}"
        textbox(sl, 0.5, 2.0, 12.3, 0.45 * len(why), why, size=MIN_PT)
        ty = 2.2 + 0.44 * len(why)
        g = table(sl, 0.5, ty, [list(r) for r in rows], colw, rowh=0.45, fit=True)
        assert ty + g.fit_h <= 6.85 and sum(colw) <= 7.9, f"{bid}: table too large"
        locator(sl, loc)
    elif loc:
        dashed(sl, 0.5, 2.05, 12.3, 1.8, "NEW: bullets (why this part) — " + ev)
        dashed(sl, 0.5, 4.15, 7.85, 1.7, "NEW: table, alternative / why not")
        locator(sl, loc)
    else:
        dashed(sl, 0.5, 2.05, 12.3, 4.7, "NEW: " + ev)
    foot(sl, spec.BACKUP_FOOT[bid] if bid in getattr(spec, "BACKUP_FOOT", {}) else "Sources: " + src if len(src) < 70 else "")
    sl.notes_slide.notes_text_frame.text = f"{bid} · Numbers from: {src}"


def keynum(bid, title, rows):
    sl = new_slide(bid)
    frame(sl, f"Backup {bid[1:]}: {title.split(' (')[0]}", f"Key numbers {title[title.index('('):]}: click a slide number to open it", bid)
    table(sl, 0.5, 1.95, [["What", "Value", "Slide"]] + [[w, v, f"<{PAGE[s]}>"] for w, v, s in rows], [2.6, 8.4, 1.3])


def references():
    sl = new_slide("R")
    frame(sl, "References", "", "R")
    for k, (x, col) in enumerate(((0.45, spec.REFS[0]), (6.75, spec.REFS[1]))):
        tb = sl.shapes.add_textbox(Inches(x), Inches(1.45), Inches(6.15), Inches(5.3))
        tf = tb.text_frame
        tf.word_wrap = True
        first = True
        for head, items in col:
            p = tf.paragraphs[0] if first else tf.add_paragraph()
            first = False
            add_runs(p, head, 13, NAVY, bold_all=True)
            p.space_before = Pt(6)
            for it in items:                  # authors · venue, then the title on its own line
                q = tf.add_paragraph()
                mt = re.match(r"(.+?), “(.+?),?” (.+)", it, re.S)
                if mt:
                    au, ti, ve = mt.groups()
                    it = f"{au} · {ve.rstrip('.')}\n{ti}"
                add_runs(q, it, 11, DARK)
                q.space_after = Pt(3)


# ---------------------------------------------------------------- build
n = 0
for d in spec.SLIDES:
    n += 1
    PAGE[d["id"]] = n
for _, bid, *_ in spec.BACKUP:
    PAGE[bid] = bid
for d in spec.SLIDES:
    if d.get("kind") == "title":
        cover(d)
    else:
        content(d, PAGE[d["id"]])
backup_index()
for b in sorted(spec.BACKUP, key=lambda b: int(b[1][1:])):
    backup(*b)
for bid, (title, rows) in spec.KEYNUM.items():
    keynum(bid, title, rows)
references()

# links: B0 rows -> backups; each backup page number -> B0; B0 "Key numbers" -> first key-number page;
# key-number tables: "<n>" -> slide n
for lab0, *_ in INDEX:
    sl0 = LAB[lab0]
    for sh in sl0.shapes:
        if not sh.has_text_frame:
            continue
        if sh.name == "Keynum link":
            for r in sh.text_frame.paragraphs[0].runs:
                jump(sl0, r, LAB[list(spec.KEYNUM)[0]])
            continue
        if sh.name.startswith("List link:"):
            for r in sh.text_frame.paragraphs[0].runs:
                jump(sl0, r, LAB[sh.name.split(":")[1]])
            continue
        for p in sh.text_frame.paragraphs:
            m = re.match(r"(B\d+)\s", p.text)
            if m and m.group(1) in LAB:
                for r in p.runs:
                    jump(sl0, r, LAB[m.group(1)])
sl0 = LAB["B0"]
for lab, s in LAB.items():
    if lab.startswith("B") and lab not in ("B0", "B0b"):
        dst = LAB[LIST_OF.get(lab, "B0")]
        for sh in s.shapes:
            if sh.name == "Page":
                for r in sh.text_frame.paragraphs[0].runs:
                    jump(s, r, dst)
        tb = textbox(s, 10.3, 0.05, 2.9, 0.4, ["← Backup list"], size=16, color=NAVY, align=PP_ALIGN.RIGHT,
                     name="Back link")
        for r in tb.text_frame.paragraphs[0].runs:
            jump(s, r, dst)
for bid in spec.KEYNUM:
    s = LAB[bid]
    for sh in s.shapes:
        if sh.has_table:
            for i in range(1, len(sh.table.rows)):
                c = sh.table.cell(i, 2)
                m = re.fullmatch(r"<(\d+)>", c.text.strip())
                if m:
                    dst = next(LAB[k] for k, v in PAGE.items() if v == int(m.group(1)))
                    for r in c.text_frame.paragraphs[0].runs:
                        jump(s, r, dst)

# S03 service table: "etc." -> B31 (what else a float hears)
for sh in LAB["S03"].shapes:
    if sh.has_table:
        for row in sh.table.rows:
            for c in row.cells:
                if c.text.endswith("etc."):
                    for r in c.text_frame.paragraphs[0].runs:
                        jump(LAB["S03"], r, LAB["B13"])

# S18 footer "Backup 30" -> B21
for sh in LAB["S18"].shapes:
    if sh.has_text_frame and "Backup 30" in sh.text_frame.text and sh.name != "Page":
        for r in sh.text_frame.paragraphs[0].runs:
            jump(LAB["S18"], r, LAB["B30"])

# S20 footer "Backup 31" -> B13
for sh in LAB["S20"].shapes:
    if sh.has_text_frame and "Backup 31" in sh.text_frame.text and sh.name != "Page":
        for r in sh.text_frame.paragraphs[0].runs:
            jump(LAB["S20"], r, LAB["B31"])

# HJJ footers: each "... Backup N" piece links to backup N (S07 -> B4, S21 -> B6, S08 -> B9 and B11)
import copy
for sid_ in ("S07", "S21", "S08"):
    for sh in LAB[sid_].shapes:
        if not (sh.has_text_frame and sh.name != "Page" and re.search(r"Backup \d+", sh.text_frame.text)):
            continue
        par = sh.text_frame.paragraphs[0]
        r0 = par.runs[0]
        text = "".join(r.text for r in par.runs)
        pieces = re.findall(r".*?Backup \d+|.+$", text)
        for r in par.runs[1:]:
            r._r.getparent().remove(r._r)
        r0.text = pieces[0]
        prev, runs = r0._r, [r0]
        for piece in pieces[1:]:
            el = copy.deepcopy(r0._r)
            prev.addnext(el)
            prev = el
            runs.append(type(r0)(el, par))
            runs[-1].text = piece
        for r, piece in zip(runs, pieces):
            m_ = re.search(r"Backup (\d+)", piece)
            if m_:
                jump(LAB[sid_], r, LAB[f"B{m_.group(1)}"])

prs.save(str(OUT))


def to_pdf(path):
    """PDF beside the pptx: LibreOffice where installed, else PowerPoint itself (Windows, COM)."""
    try:
        subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", str(path.parent), str(path)],
                       check=True, capture_output=True, timeout=180)
        return
    except FileNotFoundError:
        pass
    exe = Path("C:/Windows/System32/WindowsPowerShell/v1.0/powershell.exe")
    ps = (f"$p = New-Object -ComObject PowerPoint.Application; "
          f"$d = $p.Presentations.Open('{path}', $true, $false, $false); "
          f"$d.SaveAs('{path.with_suffix('.pdf')}', 32); $d.Close(); $p.Quit()")
    subprocess.run([str(exe) if exe.exists() else "powershell", "-NoProfile", "-Command", ps], check=True,
                   capture_output=True, timeout=300)


to_pdf(OUT)
shutil.copy(OUT.with_suffix(".pdf"), PDF)
if os.environ.get("KEEP_PPTX"):                   # optional copy of the intermediate, for slide-by-slide checks
    shutil.copy(OUT, os.environ["KEEP_PPTX"])
if not spec.DEMO_URL:
    print("NOTE: spec.DEMO_URL is empty: the demo link on the conclusion slide is not set yet")

# ---------------------------------------------------------------- SLIDES.md
main = [d for d in spec.SLIDES]
tot = sum(d["sec"] for d in main)
L = ["# Slide spec: final talk v2, 10 minutes (NQE402-Final style)", "",
     "`spec.py`에서 생성 (`python3 slides/final_v2/make_placeholders.py`). 규칙: `PPT_SPEC.md`. "
     "덱: `final_v2_placeholders.pdf`. 모든 핵심 메시지는 합의 전까지 초안이다.", "",
     f"**표지:** {' '.join(spec.TITLE)} — {spec.SUBTITLE}", "",
     f"**약어 줄:** {spec.EXPAND.replace('**', '')}", "",
     f"**Punchline:** {spec.PUNCHLINE}", "",
     f"**시간:** 본편 {len(main)}장, {tot // 60}분 {tot % 60}초.", "",
     "## 1. 흐름과 담당 (초안, proposal과 같은 방식)", "",
     "문제 정의 · 시스템 정의 · 선행연구 (LJH) → 펀치라인과 설계 (HJJ) → 평가 (LJH) 세 구간이다 (HJJ 12/5, proposal과 같은 방식). "
     "담당 표시 (영어, 예: `S06 · HJJ · 0:45`)는 slide 오른쪽 아래에 있고 제출 전에 지운다. "
     "작업 규칙 (자기 slide만 고친다, pptx는 한 번에 한 사람, 핵심 메시지 `초안` → `합의 (날짜)`)은 "
     "`slides/proposal/README.md` 2절을 따른다.", "", "```", " S01 Title"]
for who, name, ids in spec.FLOW:
    secs = sum(next(d["sec"] for d in main if d["id"] == i) for i in ids)
    topics = " --> ".join(f"{i} {next(d['topic'] for d in main if d['id'] == i)}" for i in ids)
    L.append(f" {topics}   {who}  {secs // 60}:{secs % 60:02d}")
L += [" B0 Backup --> B1 .. B34 --> R References", "```", "",
      "| 구간 | 담당 | slide | 시간 |", "|---|---|---|---|"]
for who, name, ids in spec.FLOW:
    secs = sum(next(d["sec"] for d in main if d["id"] == i) for i in ids)
    L.append(f"| {name} | {who} | {', '.join(ids)} | {secs // 60}:{secs % 60:02d} |")
per = {}
for d in main:
    if d["id"] != "S01":
        per[d["who"]] = per.get(d["who"], 0) + d["sec"]
L += ["", "- 발표자별 합계: " + ", ".join(f"{w} {s // 60}:{s % 60:02d}" for w, s in per.items()) + " (S01 표지 0:20은 Joint)",
      "- 순서 근거: 요구 다섯 (S04) → 선행연구가 덮은 것 (S18) → 관찰 (S06) → HJJ가 S02 Our Answer로 남은 두 요구 (④ ⑤)를 닫는 펀치라인을 말한다 (12/5: S17은 S02에 합침). 설계는 S07 (P) → S08 (C) → S09 · S21 (T, datapath와 slot 동작). 평가는 board → streaming과 같은 event → 이어 붙인 답 → 무엇을 얻나 → 결론 순서",
      "- 메시지 일관성: S02의 펀치라인과 S14의 결론은 같은 문장이다. ID는 바꾸지 않았으므로 쪽 순서와 ID 순서가 다르다",
      "- backup 담당 (답하는 사람): HJJ " + ", ".join(b for b, w in spec.BACKUP_OWNER.items() if w == "HJJ") + "; LJH " + ", ".join(b for b, w in spec.BACKUP_OWNER.items() if w == "LJH") + ". B0 · Key numbers · R은 Joint",
      "", "## 2. 본 발표 slide", ""]
L += [
     "| 쪽 | ID | 담당 | 제목 · 핵심 메시지 | 보여줄 것 | 근거 줄 | 숫자 출처 | 위치 | 시간 |", "|---|---|---|---|---|---|---|---|---|"]
for d in main:
    if d.get("kind") == "title":
        L.append(f"| 1 | S01 | Joint | **{' '.join(spec.TITLE)}** | 제목, 부제, 약어 줄, 이름, 날짜 | | | | {d['sec']} s |")
        continue
    loc = CIRC[d["loc"] - 1] if d.get("loc") else ""
    L.append(f"| {PAGE[d['id']]} | {d['id']} | {d['who']} | **{d['topic']}** · {d['key']} | {d['show']} | {d.get('ev', '')} | "
             f"{d.get('src', '')} | {loc} | {d['sec']} s |")
L += ["", "## 3. Backup", "", "| ID | 담당 | 묶음 | 제목 (질문) | 한 줄 답 | 근거 | 출처 | 위치 |", "|---|---|---|---|---|---|---|---|"]
for g, bid, q, key, ev, src, loc in spec.BACKUP:
    L.append(f"| {bid} | {spec.BACKUP_OWNER[bid]} | {g} | Backup {bid[1:]}: {q} | {key} | {ev} | {src} | {CIRC[loc - 1] if loc else ''} |")
for bid, (title, rows) in spec.KEYNUM.items():
    L.append(f"| {bid} | Joint | Key numbers | {title} | (표: what / value / slide, 쪽 번호 링크) | | | |")
L += ["", "## 4. Key numbers (각 숫자 → 보여주는 쪽)", ""]
for bid, (title, rows) in spec.KEYNUM.items():
    L += [f"- **{bid} {title}:** " + "; ".join(f"{w} = {v} (<{PAGE[s]}>)" for w, v, s in rows)]
(HERE / "SLIDES.md").write_text("\n".join(L) + "\n", encoding="utf-8")
print(PDF, len(prs.slides._sldIdLst), "slides; main", f"{tot // 60}:{tot % 60:02d}")
