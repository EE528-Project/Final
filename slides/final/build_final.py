"""Build the final presentation (12/16, 5 min, English) from SLIDES.md content and results/ figures.

    python slides/final/build_final.py      # -> slides/final/final_16.pptx, slides/final/SCRIPT.md

Style follows the proposal deck (slides/proposal/proposal_16.pptx): title 36 pt bold, navy rules,
key message 20 pt bold navy, page number <n>, every text >= 20 pt, Malgun Gothic.
"""

import copy
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RES = ROOT / "results"
NAVY = RGBColor(0x1F, 0x30, 0x81)
BLUE = RGBColor(0x25, 0x7D, 0xE0)
LBLUE = RGBColor(0xDD, 0xEB, 0xFB)
GRAY = RGBColor(0x80, 0x80, 0x80)
LGRAY = RGBColor(0xEE, 0xEE, 0xEE)
INK = RGBColor(0x22, 0x22, 0x22)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
FONT = "맑은 고딕"
MIN_PT = 20
NOTES = {}


# ---------------------------------------------------------------- primitives

def _font(run, size, bold=False, color=INK, italic=False):
    f = run.font
    f.size = Pt(size)
    f.bold = bold
    f.italic = italic
    f.color.rgb = color
    f.name = FONT
    rpr = run._r.get_or_add_rPr()
    for tag in ("a:ea", "a:cs"):
        el = rpr.find(qn(tag))
        if el is None:
            el = rpr.makeelement(qn(tag), {})
            rpr.append(el)
        el.set("typeface", FONT)


def text(slide, x, y, w, h, lines, size=20, bold=False, color=INK, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    """lines: str or list of str / (str, dict(size, bold, color, italic))."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    for side in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(tf, side, Inches(0.04))
    if isinstance(lines, str):
        lines = [lines]
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        s, o = (ln, {}) if isinstance(ln, str) else ln
        r = p.add_run()
        r.text = s
        _font(r, o.get("size", size), o.get("bold", bold), o.get("color", color), o.get("italic", False))
    return tb


def box(slide, x, y, w, h, lines, fill=WHITE, line=GRAY, size=20, bold=False, color=INK, shape=MSO_SHAPE.RECTANGLE,
        align=PP_ALIGN.CENTER, lw=1.0):
    """Plain rectangle. Style rule: components = white + grey line; the one emphasised block per figure = light blue
    + thick navy line + bold navy text (no saturated fills, no rounded corners)."""
    sh = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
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
    for side in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(tf, side, Inches(0.05))
    if isinstance(lines, str):
        lines = [lines]
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        s, o = (ln, {}) if isinstance(ln, str) else ln
        r = p.add_run()
        r.text = s
        _font(r, o.get("size", size), o.get("bold", bold), o.get("color", color), o.get("italic", False))
    return sh


def emph(slide, x, y, w, h, lines, size=20, align=PP_ALIGN.CENTER):
    return box(slide, x, y, w, h, lines, fill=LBLUE, line=NAVY, lw=2.25, size=size, bold=True, color=NAVY, align=align)


def arrow(slide, x1, y1, x2, y2, color=NAVY, width=2.25):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = color
    c.line.width = Pt(width)
    ln = c.line._get_or_add_ln()
    tail = ln.makeelement(qn("a:tailEnd"), {"type": "triangle", "w": "med", "len": "med"})
    ln.append(tail)
    return c


def line(slide, x1, y1, x2, y2, color=GRAY, width=1.5):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = color
    c.line.width = Pt(width)
    return c


def rule(slide, y, width_pt=6):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(0.23), Inches(y), Inches(13.1), Inches(y))
    c.line.color.rgb = NAVY
    c.line.width = Pt(width_pt)


def pic(slide, path, x, y, w=None, h=None):
    kw = {}
    if w:
        kw["width"] = Inches(w)
    if h:
        kw["height"] = Inches(h)
    return slide.shapes.add_picture(str(path), Inches(x), Inches(y), **kw)


def table(slide, rows, x, y, w, col_w=None, size=20, row_h=0.5, header=True, bold_rows=()):
    nr, nc = len(rows), len(rows[0])
    gt = slide.shapes.add_table(nr, nc, Inches(x), Inches(y), Inches(w), Inches(row_h * nr))
    t = gt.table
    if col_w:
        for j, cw in enumerate(col_w):
            t.columns[j].width = Inches(cw)
    for i, row in enumerate(rows):
        t.rows[i].height = Inches(row_h)
        for j, val in enumerate(row):
            c = t.cell(i, j)
            c.margin_left = c.margin_right = Inches(0.06)
            c.margin_top = c.margin_bottom = Inches(0.02)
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


LAST = {}


def frame(prs, n, title, msg=None):
    LAST.update(title=title, msg=msg)
    s = prs.slides.add_slide(prs.slide_layouts[6])
    for ph in list(s.placeholders):
        ph._element.getparent().remove(ph._element)
    text(s, 0.23, 0.06, 12.87, 0.71, title, size=36, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    rule(s, 0.885)
    rule(s, 6.91)
    n = len(prs.slides._sldIdLst)                       # page number = position (n argument ignored)
    text(s, 0.13, 6.93, 2.0, 0.5, f"<{n}>", size=24, color=GRAY)
    if msg:
        text(s, 0.13, 1.0, 13.0, 0.75, msg, size=20, bold=True, color=NAVY)
    return s



# Talk script, one entry per speaking slide (HEAD / LOOK / POINT / NEXT):
#   HEAD  : link words from the previous slide + the navy key message, read as written ("say" overrides symbols)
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
                     "mean differs from the whole-log answer on 20 percent of pages, STA/LTA on 80.",
                point="Stored state belongs to the old filter, so after a filter change it is useless."),
    "S04": dict(time="0:30", link="So our idea:",
                look="Left, the read model: q pages, plus L for detector state, M for misalignment, H for filter history. Right, a one-page query: running mean three pages, misaligned two, PACT one plus one array read.",
                point="Page-locality makes L zero; alignment makes M zero."),
    "S05": dict(time="0:30", link="Now, how PACT works.",
                say="Per page: block sums, the best of five baselines, then tau equals k times sigma-hat; one flash read into a 4-kilobyte buffer, bit-exact in simulation.",
                look="Left, three passes over the buffered page. Right, the SoC; the buffer adds one BRAM, and the earlier version ran bit-exact 600 times on the board.",
                point="Nothing is carried from one page to the next."),
    "S05b": dict(time="0:30", link="Why hardware, not firmware?",
                 say="In firmware the 16-tap front-end alone costs 57 to 73 microjoules per page, as much as sending the "
                     "page's events by BLE; the accelerator cuts the core's share to half a microjoule.",
                 look="Rose: firmware, running mean 72.7, PACT 56.7. Black: accelerator, 0.5. Light blue: BLE for the events, 83. Firmware also holds the only core 7 milliseconds per page, 17 percent of an audio node.",
                 point="Hardware makes exactness nearly free."),
    "S06": dict(time="0:30", link="Result one:",
                look="X-axis: warm-up pages; y-axis: pages that differ. STA/LTA starts at 80 percent, running mean at 20, OS-CFAR stays near 4; PACT is zero. Box: the new firmware closes events at each page end.",
                point="Any page, no warm-up, the same answer."),
    "S07": dict(time="0:30", link="Exact, but is it accurate? Result two:",
                look="Left: rose circles, knob tuned per signal; black squares, one shared knob. Right: per signal, PACT against the best other; best on average, 0.874 versus 0.873. Bottom: on ECG, sensitivity matches Pan-Tompkins; beats split at page ends cost some precision.",
                point="On par, not better; exactness is our claim."),
    "S08": dict(say="aligned and read once, energy is flat in window size; misalignment adds a page, and three passes pay only within the page register.", time="0:40", link="Which window size? Result three, memory alignment:",
                look="X-axis: window, 1 to 16 kilobytes; y-axis: flash energy of an exact 16-kilobyte query, for 2- and 4-kilobyte page registers. Black, aligned and read once, stays flat; rose, misaligned, grows; indigo, three passes, jumps past the register.",
                point="Align to the page and read it once; a one-page query then saves 56 percent without radio, 17 with "
                      "BLE."),
    "S09": dict(time="0:20", link="Finally, the limits:",
                look="Fewer bytes: no, on par. A shared knob on unseen signals: no, our held-out test failed. Savings: "
                     "five percent or less from four pages with BLE. Two design changes came after results.",
                point="Exactness is the claim; efficiency is conditional."),
    "S10": dict(time="Q&A", head="To sum up: exact answers from any page, accuracy on par, nearly free in hardware, and "
                                 "alignment that pays for short queries.", point="Thank you; we are happy to take questions."),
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
    prs = Presentation(str(ROOT / "slides" / "proposal" / "proposal_16.pptx"))
    sld = prs.slides._sldIdLst
    for sid in list(sld):
        rid = sid.get(qn("r:id"))
        prs.part.drop_rel(rid)
        sld.remove(sid)
    return prs


# ---------------------------------------------------------------- slides

def s01(prs):
    LAST.update(title="Title", msg=None)
    s = prs.slides.add_slide(prs.slide_layouts[6])
    for ph in list(s.placeholders):
        ph._element.getparent().remove(ph._element)
    text(s, 0.41, 0.55, 12.5, 0.5, "EE.50078 Digital SoC · Final Project", size=24, color=GRAY)
    rule(s, 1.25)
    text(s, 0.6, 1.7, 12.1, 2.2, [("Page-Local Event Detection", {"size": 44, "bold": True, "color": NAVY}),
                                 ("on the Flash Read Path:", {"size": 44, "bold": True, "color": NAVY}),
                                 ("Exact Answers from Any Page", {"size": 36, "bold": True})], align=PP_ALIGN.LEFT)
    rule(s, 4.55, 3)
    text(s, 0.6, 4.8, 12.0, 0.5, "Jeongjin Han, Jeehwan Lee", size=28, bold=True)
    text(s, 0.6, 5.45, 12.0, 0.5, "Team 16 · 2026.12.16", size=24, color=GRAY)
    script(s, "S01")


def s02(prs):
    s = frame(prs, 2, "Setting: The Archive Stays on the Node",
              "A battery sensor node keeps raw data in flash; the host later asks for the events in a time range.")
    # Visio style: one row, equal heights, straight connectors, labels on their lines, no group frame
    y0, h = 2.75, 1.3
    yc = y0 + h / 2
    text(s, 0.5, 2.05, 8.2, 0.5, "Battery sensor node", size=20, bold=True)
    box(s, 0.5, y0, 1.45, h, "Sensor")
    box(s, 2.45, y0, 2.0, h, ["NAND flash", "(raw archive)"], fill=LGRAY)
    emph(s, 4.95, y0, 2.0, h, ["Read-path", "detector"])
    box(s, 7.45, y0, 1.3, h, "Radio")
    box(s, 11.1, y0, 1.8, h, "Host", fill=LGRAY)
    for a_, b_ in ((1.95, 2.45), (4.45, 4.95), (6.95, 7.45)):
        arrow(s, a_, yc, b_, yc, color=GRAY)
    arrow(s, 11.1, yc - 0.3, 8.75, yc - 0.3, color=GRAY)
    text(s, 8.75, yc - 0.95, 2.35, 0.55, "events in [a, b)?", size=20, align=PP_ALIGN.CENTER)
    arrow(s, 8.75, yc + 0.3, 11.1, yc + 0.3, color=GRAY)
    text(s, 8.75, yc + 0.4, 2.35, 0.55, "event list", size=20, align=PP_ALIGN.CENTER)
    text(s, 0.5, 4.75, 12.4, 1.2, ["Scene: an ECG patch records for days; later a clinician asks for the beats around a symptom.",
                                 "Model: archival sensor storage [1, 2]; a volcano network fetched 60 s windows after the fact [3]."],
         size=20)
    script(s, "S02")


def s03(prs):
    s = frame(prs, 3, "Problem: Answers That Depend on History",
              "A stateful detector needs the pages before the query to answer exactly, and stored state breaks when the filter changes.")
    labels = ["page j−2", "page j−1", "page j", "page j+1"]
    for row, (name, warm, y) in enumerate((("Stateful detector\n(running mean, STA/LTA)", 2, 2.25),
                                            ("Page-local detector\n(ours)", 0, 3.75))):
        text(s, 0.4, y, 3.4, 1.0, name.split("\n"), size=20, bold=True, color=NAVY)
        for i, lab in enumerate(labels):
            x = 3.9 + i * 1.75
            q = i == 2
            w = (2 - warm) <= i < 2
            if q:
                emph(s, x, y, 1.6, 0.95, lab)
            else:
                box(s, x, y, 1.6, 0.95, lab, fill=LGRAY if w else WHITE)
        text(s, 10.95, y + 0.15, 2.3, 0.7, "reads 3 pages" if warm else "reads 1 page", size=20, bold=True,
             color=INK if warm else BLUE)
    text(s, 3.9, 3.25, 3.4, 0.45, "warm-up: L = 2 pages", size=20, color=NAVY, align=PP_ALIGN.CENTER)
    box(s, 0.4, 5.05, 12.5, 1.6, [("Read only page j: the running mean differs from the whole-log answer on 19.9 % of pages, "
                                   "STA/LTA on 80.4 %.", {"size": 20}),
                                  ("Store the state per page? It is a statistic of the filter output, so it is invalid once "
                                   "the host changes the filter.", {"size": 20, "bold": True})],
        fill=LGRAY, line=None, align=PP_ALIGN.LEFT)
    script(s, "S03")


def s04(prs):
    s = frame(prs, 4, "Idea: Page-Local Detection",
              "Make each page's output depend on that page alone, align the window to the flash page: a q-page query reads q pages.")
    box(s, 0.4, 1.95, 5.0, 3.0, [("reads = q + L + M + H", {"size": 28, "bold": True, "color": NAVY}),
                                 ("q : pages in the query", {"size": 20}),
                                 ("L : warm-up pages for state", {"size": 20}),
                                 ("M : extra page if misaligned", {"size": 20}),
                                 ("H : extra read for filter history", {"size": 20})],
        fill=WHITE, line=NAVY, align=PP_ALIGN.LEFT)
    rows = [["Design (q = 1)", "L", "M", "H", "Reads"],
            ["Running mean, warm-up", "2", "0", "0", "3 pages"],
            ["Page-local, misaligned", "0", "1", "0", "2 pages"],
            ["PACT, buffered (aligned)", "0", "0", "1", "1 page + tR"],
            ["+ self-contained page", "0", "0", "0", "1 page"]]
    table(s, rows, 5.6, 1.95, 7.5, col_w=[3.55, 0.55, 0.55, 0.55, 2.3], size=20, row_h=0.6, bold_rows=(3,))
    text(s, 0.4, 5.25, 12.6, 1.5, ["Self-contained page: store the last 15 raw samples of the previous page with each page "
                                  "(0.7 % of storage); raw samples stay valid for any new filter."], size=20)
    script(s, "S04")


def s05(prs):
    s = frame(prs, 5, "How PACT Works and Its Hardware",
              "Per page: block sums, the baseline with the smallest residual, then τ = k·σ̂; the page is read once into a 4 KB buffer, bit-exact in RTL / SoC simulation.")
    steps = [("Pass 1", "16 block sums of filter output y"),
             ("Pass 2", "5 baseline candidates; smallest residual wins → L, σ̂"),
             ("Pass 3", "events where y - L > τ = k·σ̂")]
    for i, (a, b) in enumerate(steps):              # one compartmented block: all three passes read the buffer
        y = 1.95 + i * 0.95
        box(s, 0.4, y, 1.3, 0.95, a, bold=True, color=NAVY, fill=LBLUE)
        box(s, 1.7, y, 5.05, 0.95, b, align=PP_ALIGN.LEFT)
    text(s, 0.4, 5.0, 6.3, 1.2, ["τ: threshold · k: knob set by the host", "σ̂: noise from this page's residual · one flash "
                                "read, 3 passes over a 4 KB buffer"], size=20)
    # SoC, Visio style: AHB-Lite bus as one line with short taps; data path (flash -> DMA -> PACT) on one row
    ybus = 3.0
    box(s, 7.0, 1.95, 1.9, 0.6, "RISC-V core")
    box(s, 10.55, 1.95, 2.35, 0.6, "UART (host link)")
    line(s, 7.0, ybus, 12.9, ybus, color=INK, width=2.25)
    text(s, 8.95, 2.42, 1.55, 0.5, "AHB-Lite", size=20, color=INK, align=PP_ALIGN.CENTER)
    box(s, 7.0, 3.4, 1.9, 0.6, "Flash emu.", fill=LGRAY)
    box(s, 9.25, 3.4, 1.0, 0.6, "DMA")
    emph(s, 10.6, 3.4, 2.3, 0.6, "PACT")
    for xc, top, bot in ((7.95, 2.55, ybus), (11.725, 2.55, ybus), (7.95, ybus, 3.4), (9.75, ybus, 3.4),
                         (11.75, ybus, 3.4)):
        line(s, xc, top, xc, bot, color=GRAY)
    arrow(s, 8.9, 3.7, 9.25, 3.7, color=GRAY)
    arrow(s, 10.25, 3.7, 10.6, 3.7, color=GRAY)
    rows = [["Artix-7", "prototype → buffered"], ["LUT / FF", "2,432 / 2,939 → +44 / +13"], ["DSP / BRAM", "36 / 0 → 36 / 1"],
            ["Bit-exact", "600+ board runs → RTL, SoC sim"], ["Core work", "119× less than firmware"]]
    table(s, rows, 6.9, 4.35, 6.2, col_w=[1.75, 4.45], size=20, row_h=0.48)
    script(s, "S05")


def s05b(prs):
    s = frame(prs, 0, "Why Hardware, Not Firmware?",
              "In firmware the 16-tap front-end alone costs 57–73 µJ per page, as much as sending the page's events by BLE; the accelerator cuts the core's share to 0.5 µJ.")
    pic(s, RES / "fig_whyhw.png", 0.2, 1.95, w=8.6)
    box(s, 9.0, 2.0, 4.1, 4.6, [("Cycles / page", {"bold": True, "color": NAVY}),
                                ("(SoC simulation = board ±1 %)", {}),
                                ("PACT firmware 363,776", {}), ("Running mean fw 465,782", {}),
                                ("Cortex-M4 (est.) 121–268 k", {}),
                                ("Accelerator 2,998 (core)", {"bold": True, "color": BLUE}),
                                ("Firmware holds the only core 7.3 ms / page: 17 % of a 48 kHz node", {})],
        fill=LGRAY, line=None, align=PP_ALIGN.LEFT)
    script(s, "S05b")


def s06(prs):
    s = frame(prs, 6, "Result 1: Exact from Any Page (L = 0)",
              "PACT matches the whole-log answer on 13,318 of 13,318 pages with no warm-up; a running mean needs 2 pages.")
    pic(s, RES / "fig_X6b.png", 0.3, 1.85, h=5.0)
    box(s, 9.7, 2.3, 3.4, 3.6, [("Page-scoped events", {"bold": True, "color": NAVY}),
                                ("100 %, verified in RTL and SoC simulation", {"bold": True, "color": BLUE}),
                                ("Prototype board runs carried events across pages: 98.8 %", {})],
        fill=LGRAY, line=None, align=PP_ALIGN.LEFT)
    script(s, "S06")


def per_signal_rows():
    """X2 shared-knob byte-budget table: PACT and the best other detector per signal (+ mean)."""
    txt = (RES / "X2_report_paged.md").read_text()      # page-scoped events (presented detector)
    head = "## Shared knob, byte budget (every other signal rho <= 2): held-out recall"
    seg = txt[txt.index(head):].split("\n## ")[0]
    rows, names = {}, None
    for line in seg.splitlines():
        if line.startswith("| detector"):
            names = [c.strip() for c in line.strip("|").split("|")][1:]
        elif line.startswith("| ") and not line.startswith("|---"):
            c = [x.strip() for x in line.strip("|").split("|")]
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
    s = frame(prs, 7, "Result 2: Accuracy on Par with Standard Detectors",
              "With the same front-end and bytes, PACT is as accurate as tuned generic detectors; on ECG its sensitivity matches Pan-Tompkins.")
    pic(s, RES / "fig_X2_parity.png", 0.2, 1.85, w=8.3)
    table(s, per_signal_rows(), 8.7, 1.85, 4.45, col_w=[1.9, 1.05, 1.5], size=20, row_h=0.42, bold_rows=(8,))
    text(s, 8.7, 5.7, 4.5, 1.15, ["ECG vs Pan-Tompkins [4]:", "Se 99.70 / 99.37 %", "+P 98.67 / 99.70 %"], size=20)
    script(s, "S07")


def s08(prs):
    s = frame(prs, 8, "Result 3: Memory Alignment",
              "Aligned and read once, flash energy is flat in window size (recall 0.93–0.95 for all); misalignment adds a page, and three passes pay only if the window fits the page register.")
    pic(s, RES / "fig_window.png", 0.45, 2.0, w=12.4)
    script(s, "S08")


def s09(prs):
    s = frame(prs, 9, "Limits: What PACT Does Not Buy",
              "PACT's unique property is exactness, not efficiency.")
    rows = [["Claim we tested", "Result"],
            ["Fewer bytes than other detectors", "No — on par"],
            ["One knob transfers to unseen signals", "No — held-out test failed (all detectors)"],
            ["Energy saved for any query length", "No — ≤ 5 % from 4 pages with BLE"],
            ["Rules fixed before every result", "Two design changes after results (disclosed)"]]
    table(s, rows, 0.4, 1.9, 12.5, col_w=[5.9, 6.6], size=20, row_h=0.72)
    text(s, 0.4, 5.75, 12.5, 1.0, "Page-scoped events and the page buffer were added after the agreement and energy tests; both are verified in "
         "simulation, not yet on the board.", size=20, bold=True, color=NAVY)
    script(s, "S09")


def s10(prs):
    s = frame(prs, 10, "Summary")
    items = [("1", "Page-local detection with page-scoped events answers any page exactly — 0 of 13,318 pages differ."),
             ("2", "Accuracy is on par with standard detectors under the same front-end and bytes."),
             ("3", "The accelerator makes it nearly free: 0.5 µJ per page versus 57 µJ in firmware."),
             ("4", "Aligned, read-once pages save 56 % (no radio) / 17 % (BLE) on 1-page queries; ≤ 5 % from 4 pages (BLE).")]
    for i, (n, t) in enumerate(items):
        y = 1.3 + i * 1.35
        text(s, 0.6, y - 0.05, 0.9, 0.9, n, size=32, bold=True, color=NAVY, align=PP_ALIGN.CENTER)
        text(s, 1.8, y, 11.0, 1.2, t, size=24)
    script(s, "S10")


def backup(prs):
    s = frame(prs, 11, "Backup")
    text(s, 0.8, 1.5, 11.5, 5.0, ["B1  How we ran experiments (rules before results)",
                                 "B2  3 passes vs 1 pass + buffer: window 512–8 K",
                                 "B3  Why not store detector state per page?",
                                 "B4  Seismic: the gain was the band-pass",
                                 "B5  Node energy per query: the radio dominates",
                                 "B6  Board measurement and firmware comparison",
                                 "B7  Node energy vs query length",
                                 "B8  Signal-specific detectors",
                                 "R   References"], size=24)
    NOTES["B0"] = "Backup list."

    s = frame(prs, 12, "B1  Rules Before Results",
              "Each experiment's data, baselines, knob selection and pass criteria were committed before running it.")
    text(s, 0.6, 2.0, 12.0, 4.5, ["1. Write the rule in SPEC/experiments.md (data, metric, pass / fail).",
                                 "2. Commit it; then run (≤ 2 processes).",
                                 "3. Report every result, including failures; post-hoc changes go to SPEC/CHANGELOG.md.",
                                 "4. Development reruns are labelled 'dev' and never counted as tests.",
                                 "Failed this way: the held-out knob test, two ECG re-search tests, the seismic test."], size=22)
    NOTES["B1"] = "Process backup."

    s = frame(prs, 13, "B2  3 Passes vs 1 Pass + Buffer (64-page query)",
              "Re-reading the page register costs more than an SRAM buffer unless flash output is below 1.88 pJ/B (chips: 0.5–1.7 nJ/B).")
    rows = [["Window (samples)", "3-pass re-read (µJ)", "1-pass + buffer (µJ)", "SRAM (B)"],
            ["512", "1,221", "724", "1,024"], ["1,024", "1,221", "724", "2,048"], ["2,048", "2,168", "724", "4,096"],
            ["4,096", "2,168", "724", "8,192"], ["8,192", "2,168", "724", "16,384"]]
    table(s, rows, 1.0, 2.0, 11.3, col_w=[2.8, 3.1, 3.1, 2.3], size=20, row_h=0.6)
    text(s, 1.0, 5.85, 11.3, 0.8, "SPI-2KB NAND datasheet values. Accuracy is the same for every window size and alignment.",
         size=20)
    NOTES["B2"] = "Energy backup."

    s = frame(prs, 14, "B3  Why Not Store Detector State per Page?",
              "Stored state belongs to the filter used at recording time.")
    text(s, 0.6, 2.0, 12.2, 4.6, ["• A running mean's state is a statistic of the filter output → invalid after a new template.",
                                 "• Heavy-state detectors (sliding median, OS-CFAR) need 1–16 KB; the NAND spare area is 64–128 B.",
                                 "• Partial programs per page are limited (NoP = 4, W25N01GV [5]) → at most 3 re-tasks in place.",
                                 "• Re-scan + checkpoint after each re-task costs the whole archive once (energy model)."], size=22)
    NOTES["B3"] = "State storage backup."

    s = frame(prs, 15, "B4  Seismic: The Gain Was the Band-Pass",
              "Far station, 30 picks / h: a causal band-passed STA/LTA beats the template bank (development data).")
    rows = [["Method", "Recall", "M < 1.5"], ["STA/LTA on raw trace", "0.295", "0.010"], ["Template bank (8)", "0.521", "0.270"],
            ["Time-reversed templates", "0.501", "0.240"], ["Generic 16-tap band-pass + PACT", "0.480", "0.353"],
            ["Band-passed STA/LTA (3–9 Hz)", "0.768", "0.559"]]
    table(s, rows, 1.5, 2.0, 10.3, col_w=[5.8, 2.25, 2.25], size=20, row_h=0.62, bold_rows=(5,))
    NOTES["B4"] = "Seismic backup."

    s = frame(prs, 16, "B5  Node Energy per 1-Page Query",
              "The radio dominates; any first stage cuts node energy 2–9× versus sending raw (datasheet estimates).")
    rows = [["Method (prototype)", "Radio (µJ)", "Read (µJ)", "Compute (µJ)", "Total (µJ)"],
            ["Raw", "471.9", "11.3", "—", "483.2"], ["Running mean", "85.7", "22.6", "—", "108.2"],
            ["PACT firmware", "83.0", "33.9", "56.3", "173.2"], ["PACT HW", "83.0", "33.9", "0.5", "117.4"]]
    table(s, rows, 1.0, 2.0, 11.3, col_w=[3.3, 2.0, 2.0, 2.0, 2.0], size=20, row_h=0.62)
    text(s, 1.0, 5.3, 11.3, 1.4, ["BLE 14.4 nJ/bit; mean of 7 signals; baseline firmware compute not counted.",
                                 "PACT read = the prototype's 3 passes on a 2 KB-register chip; the buffered accelerator reads once (B7)."],
         size=20)
    NOTES["B5"] = "Energy backup."

    s = frame(prs, 17, "B6  Board Measurement (prototype, 64 pages)",
              "Measured cycles at 50 MHz: the detector removes the firmware compute; the UART link remains.")
    rows = [["Cycles", "Firmware", "Hardware"], ["Total", "26,092,742", "3,366,917"], ["Compute", "23,117,020", "194,587"],
            ["tR (flash read)", "160,000", "160,000"], ["UART", "2,815,722", "2,815,722"]]
    table(s, rows, 1.5, 2.0, 10.3, col_w=[3.7, 3.3, 3.3], size=20, row_h=0.62)
    text(s, 1.5, 5.3, 10.3, 1.4, ["Compute per page: 361 k → 3.0 k cycles (119×), measured on the board.",
                                 "SoC vs MCU energy per page was not measured on the board."], size=20)
    NOTES["B6"] = "Board backup."

    s = frame(prs, 0, "B7  Node Energy vs Query Length (buffered accelerator)",
              "Reading each page once, an exact 1-page query reads 15 µJ of flash instead of 34 µJ: 56 % node saving without radio, 17 % with BLE.")
    pic(s, RES / "fig_X15.png", 0.87, 1.85, h=4.95)
    NOTES["B7"] = "Query-length backup (vs running mean + 2 warm-up pages; vs 1 warm-up page: 34 % / 8 %)."

    s = frame(prs, 0, "B8  Signal-Specific Detectors",
              "On their home signals, standard signal-specific detectors do not beat PACT at the same front-end and byte budget.")
    rows = [["Home signal", "Detector", "Recall", "PACT", "Best generic"],
            ["EEG", "Line-length", "0.649", "0.731", "0.933"],
            ["Audio", "Short-time energy", "0.049", "0.946", "0.978"],
            ["Vibration", "Kurtosis", "0.660", "0.985", "0.983"]]
    table(s, rows, 0.9, 2.0, 11.5, col_w=[2.2, 3.3, 1.9, 1.9, 2.2], size=20, row_h=0.62)
    text(s, 0.9, 4.75, 11.6, 1.9, ["Held-out recall, knob tuned per signal, bytes ≤ 2× the true events.",
                                  "Events are injected pulses, not the native events these detectors target.",
                                  "The energy detector's noise floor follows noise minima, so it fails here."], size=20)
    NOTES["B8"] = "Signal-specific detectors backup (rules fixed before results)."

    s = frame(prs, 18, "References")
    text(s, 0.5, 1.2, 12.4, 5.6, [
        "[1] P. Desnoyers, D. Ganesan, P. Shenoy, \"TSAR: A two tier sensor storage architecture using interval skip graphs,\" ACM SenSys, 2005.",
        "[2] Y. Diao, D. Ganesan, G. Mathur, P. Shenoy, \"Rethinking data management for storage-centric sensor networks,\" CIDR, 2007.",
        "[3] G. Werner-Allen et al., \"Fidelity and yield in a volcano monitoring sensor network,\" OSDI, 2006.",
        "[4] J. Pan, W. J. Tompkins, \"A real-time QRS detection algorithm,\" IEEE Trans. Biomed. Eng., 1985.",
        "[5] Winbond, W25N01GV SpiFlash 1G-bit serial SLC NAND datasheet, Rev. R, 2023.",
        "[6] G. B. Moody, R. G. Mark, \"The impact of the MIT-BIH Arrhythmia Database,\" IEEE EMB Mag., 2001."], size=20)
    NOTES["R"] = "References."


def main():
    prs = new_deck()
    for f in (s01, s02, s03, s04, s05, s05b, s06, s07, s08, s09, s10, backup):
        f(prs)
    out = HERE / "final_16.pptx"
    prs.save(str(out))
    L = ["# Final talk script (English, generated by build_final.py)", "",
         "Each slide: **[HEAD]** read the navy key message (after the link words) · **[LOOK]** walk the figure by its "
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
