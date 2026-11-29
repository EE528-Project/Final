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


def box(slide, x, y, w, h, lines, fill=LBLUE, line=NAVY, size=20, bold=False, color=INK, shape=MSO_SHAPE.ROUNDED_RECTANGLE,
        align=PP_ALIGN.CENTER):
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
        sh.line.width = Pt(1.5)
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


def arrow(slide, x1, y1, x2, y2, color=NAVY, width=2.25):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = color
    c.line.width = Pt(width)
    ln = c.line._get_or_add_ln()
    tail = ln.makeelement(qn("a:tailEnd"), {"type": "triangle", "w": "med", "len": "med"})
    ln.append(tail)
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


def frame(prs, n, title, msg=None):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    for ph in list(s.placeholders):
        ph._element.getparent().remove(ph._element)
    text(s, 0.23, 0.06, 12.87, 0.71, title, size=36, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    rule(s, 0.885)
    rule(s, 6.91)
    text(s, 0.13, 6.93, 2.0, 0.5, f"<{n}>", size=24, color=GRAY)
    if msg:
        text(s, 0.13, 1.0, 13.0, 0.75, msg, size=20, bold=True, color=NAVY)
    return s


def notes(slide, key, script):
    slide.notes_slide.notes_text_frame.text = script
    NOTES[key] = script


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
    notes(s, "S01", "Hello, we are Team 16. Our project is a page-local event detector on the flash read path of a sensor "
                    "node, and the one thing we want you to remember is: it gives exact answers from any page.")


def s02(prs):
    s = frame(prs, 2, "Setting: The Archive Stays on the Node",
              "A battery sensor node keeps raw data in flash; the host later asks for the events in a time range.")
    box(s, 0.5, 2.0, 7.6, 3.4, "", fill=WHITE, line=NAVY)
    text(s, 0.65, 2.05, 4.0, 0.5, "Sensor node (battery)", size=20, bold=True, color=NAVY)
    xs = [(0.75, "Sensor"), (2.55, "NAND flash\n(raw archive)"), (4.55, "Read-path\ndetector"), (6.45, "Radio")]
    for i, (x, lab) in enumerate(xs):
        box(s, x, 3.0, 1.5 if i != 1 else 1.75, 1.4, lab.split("\n"), fill=LBLUE if i != 2 else BLUE,
            color=INK if i != 2 else WHITE, bold=(i == 2))
    for a, b in ((2.25, 2.55), (4.3, 4.55), (6.05, 6.45)):
        arrow(s, a, 3.7, b, 3.7)
    box(s, 10.0, 2.8, 2.7, 1.8, ["Host", ("(proxy / base", {"size": 20}), ("station)", {"size": 20})], fill=LGRAY, line=GRAY,
        bold=True)
    arrow(s, 10.0, 3.25, 8.15, 3.25)
    text(s, 8.15, 2.25, 1.85, 0.95, ["events in", "[a, b)?"], size=20, bold=True, color=NAVY, align=PP_ALIGN.CENTER)
    arrow(s, 8.15, 4.15, 10.0, 4.15, color=BLUE)
    text(s, 8.2, 4.25, 1.9, 0.6, "event list", size=20, bold=True, color=BLUE, align=PP_ALIGN.CENTER)
    text(s, 0.5, 5.6, 12.3, 1.2, ["System model of archival sensor storage (TSAR [1], StonesDB [2]);",
                                 "a volcano network fetched 60 s windows after the fact (Volcano [3])."], size=20)
    notes(s, "S02", "Our setting: a battery sensor node keeps its raw samples in NAND flash. Later, a host asks: what "
                    "events happened between time a and time b? Instead of sending raw data, a small detector on the flash "
                    "read path answers with an event list. This system model comes from archival sensor storage work, "
                    "and a real volcano network used exactly this kind of after-the-fact window request.")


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
            box(s, x, y, 1.6, 0.95, lab, fill=BLUE if q else (LBLUE if w else WHITE), color=WHITE if q else INK,
                line=NAVY if (q or w) else GRAY, bold=q, shape=MSO_SHAPE.RECTANGLE)
        text(s, 10.95, y + 0.15, 2.3, 0.7, "reads 3 pages" if warm else "reads 1 page", size=20, bold=True,
             color=INK if warm else BLUE)
    text(s, 3.9, 3.25, 3.4, 0.45, "warm-up: L = 2 pages", size=20, color=NAVY, align=PP_ALIGN.CENTER)
    box(s, 0.4, 5.05, 12.5, 1.6, [("Read only page j: the running mean differs from the whole-log answer on 19.9 % of pages, "
                                   "STA/LTA on 80.4 % (X6b).", {"size": 20}),
                                  ("Store the state per page? It is a statistic of the filter output, so it is invalid once "
                                   "the host changes the filter.", {"size": 20, "bold": True})],
        fill=LGRAY, line=None, align=PP_ALIGN.LEFT)
    notes(s, "S03", "Here is the problem. A stateful detector like a running mean or STA/LTA carries state from page to "
                    "page. If you read only the queried page, its answer differs from the whole-log answer on 20 to 80 "
                    "percent of pages. To be exact it must read L warm-up pages first; for our running mean L is two. "
                    "And storing the state per page does not help once the host changes the filter, because the state "
                    "belongs to the old filter.")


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
            ["Page-local, aligned (HW)", "0", "0", "1", "1 page + tR"],
            ["+ self-contained page", "0", "0", "0", "1 page"]]
    table(s, rows, 5.6, 1.95, 7.5, col_w=[3.55, 0.55, 0.55, 0.55, 2.3], size=20, row_h=0.6, bold_rows=(3,))
    text(s, 0.4, 5.25, 12.6, 1.5, ["Self-contained page: store the last 15 raw samples of the previous page with each page "
                                  "(0.7 % of storage); raw samples stay valid for any new filter."], size=20)
    notes(s, "S04", "Our idea fits in one line: the reads for an exact answer are q plus L plus M plus H. L is the warm-up "
                    "for detector state, M is one more page when the detection window is not aligned to the flash page, "
                    "and H is the extra read for the filter history. Page-local detection makes L zero, alignment makes M "
                    "zero, and our current hardware still pays one extra array read for H, which a self-contained page "
                    "would remove.")


def s05(prs):
    s = frame(prs, 5, "How PACT Works and Its Hardware",
              "Per page: block sums, the baseline with the smallest residual, then τ = k·σ̂ — 2.4 k LUT, no BRAM, bit-exact on the board.")
    steps = [("Pass 1", "16 block sums of filter output y"),
             ("Pass 2", "5 baseline candidates; smallest residual wins → L, σ̂"),
             ("Pass 3", "events where y - L > τ = k·σ̂")]
    for i, (a, b) in enumerate(steps):
        y = 1.95 + i * 1.2
        box(s, 0.4, y, 1.3, 0.95, a, fill=NAVY, color=WHITE, bold=True, line=None)
        box(s, 1.8, y, 4.95, 0.95, b, fill=LBLUE, line=None, align=PP_ALIGN.LEFT)
        if i < 2:
            arrow(s, 1.05, y + 0.95, 1.05, y + 1.2)
    text(s, 0.4, 5.6, 6.2, 1.2, ["τ: threshold · k: knob set by the host", "σ̂: noise from this page's residual · one tR, "
                                "3 passes over the page register"], size=20)
    # SoC
    box(s, 6.9, 1.95, 6.2, 2.25, "", fill=WHITE, line=GRAY)
    box(s, 7.05, 2.1, 1.75, 0.8, "RISC-V core", size=20)
    box(s, 9.0, 2.1, 1.3, 0.8, "DMA", size=20)
    box(s, 10.5, 2.1, 2.45, 0.8, "UART (host link)", size=20)
    box(s, 7.05, 3.25, 2.6, 0.8, "Flash emulator", size=20)
    box(s, 9.85, 3.25, 3.1, 0.8, "PACT detector", size=20, fill=BLUE, color=WHITE, bold=True)
    arrow(s, 9.65, 3.65, 9.85, 3.65)
    text(s, 7.05, 2.9, 5.9, 0.4, "AHB-Lite", size=20, color=GRAY, align=PP_ALIGN.CENTER)
    rows = [["Detector (Artix-7)", "Value"], ["LUT / FF", "2,432 / 2,939"], ["DSP / BRAM", "36 / 0"],
            ["Bit-exact board runs", "600+"], ["Core work vs firmware", "119× less"]]
    table(s, rows, 6.9, 4.35, 6.2, col_w=[3.6, 2.6], size=20, row_h=0.48)
    notes(s, "S05", "PACT works per page in three passes over the page register after one array read. Pass one sums 16 "
                    "blocks, pass two picks the baseline with the smallest residual among five candidates and estimates "
                    "the noise, and pass three marks events above k times sigma. Nothing is carried between pages. On the "
                    "FPGA SoC the detector uses 2,432 LUTs and no BRAM, matches the Python golden model bit for bit in over "
                    "600 board runs, and cuts core work 119 times compared with the same algorithm in firmware.")


def s06(prs):
    s = frame(prs, 6, "Result 1: Exact from Any Page (L = 0)",
              "PACT matches the whole-log answer on 13,318 of 13,318 pages with no warm-up; a running mean needs 2 pages.")
    pic(s, RES / "fig_X6b.png", 0.3, 1.85, h=5.0)
    box(s, 9.7, 2.3, 3.4, 3.6, [("v3: close events at each page end", {"bold": True, "color": NAVY}),
                                ("100 %, verified in RTL and SoC simulation", {"bold": True, "color": BLUE}),
                                ("v2.1 (board runs) carried open events across pages: 98.8 %", {})],
        fill=LGRAY, line=None, align=PP_ALIGN.LEFT)
    notes(s, "S06", "Result one. We query one page and compare with the whole-log answer, using the same front-end for all "
                    "detectors. PACT agrees on all 13,318 pages with no warm-up. The running mean needs two warm-up pages, "
                    "STA/LTA more, and centred-window detectors like OS-CFAR never get there from earlier pages because "
                    "they also need the next page. Our first board runs carried an event that was still open at a page end into the "
                    "next page, which gave 98.8 percent; the new firmware closes events at each page end, verified in RTL and "
                    "full SoC simulation, and that makes it exact.")


def s07(prs):
    s = frame(prs, 7, "Result 2: Accuracy on Par with Standard Detectors",
              "With the same front-end and bytes, PACT is as accurate as tuned generic detectors; on ECG it matches Pan-Tompkins.")
    pic(s, RES / "fig_X2_parity.png", 0.25, 1.8, w=8.4)
    rows = [["ECG (MIT-BIH)", "Se %", "+P %"], ["PACT events", "99.69", "99.34"], ["Pan-Tompkins [4]", "99.37", "99.70"]]
    table(s, rows, 8.85, 2.3, 4.25, col_w=[2.35, 0.95, 0.95], size=20, row_h=0.6)
    text(s, 8.85, 4.2, 4.3, 0.9, ["One shared knob:", "PACT 0.874 vs running mean 0.873"], size=20)
    text(s, 8.85, 5.25, 4.3, 1.5, ["On par, not better:", "exactness is our claim."], size=20, bold=True, color=NAVY)
    notes(s, "S07", "Result two answers the question about state-of-the-art baselines. With the same front-end and the same "
                    "byte budget, PACT's held-out recall is on par with the best generic first-stage detectors: 0.874 with "
                    "one shared knob, against 0.873 for the running mean. On ECG its event list matches Pan-Tompkins. We "
                    "claim parity, not superiority.")


def s08(prs):
    s = frame(prs, 8, "Result 3: Memory Alignment",
              "An exact 1-page query reads 15 µJ of flash instead of 34 µJ; the node saves 56 % without radio, 17 % with BLE.")
    pic(s, RES / "fig_X15.png", 0.87, 1.85, h=4.95)
    notes(s, "S08", "Result three answers the alignment question. On the left, an exact one-page query: a running mean with "
                    "warm-up reads 34 microjoules of flash, a misaligned page-local window 23, our aligned hardware 15, and "
                    "a self-contained page 11. On the right, the node-level saving: 56 percent without radio, 17 percent "
                    "with BLE, and it fades as queries grow. Beyond four to sixteen pages there is no gain, and we show "
                    "that boundary as it is.")


def s09(prs):
    s = frame(prs, 9, "Limits: What PACT Does Not Buy",
              "PACT's unique property is exactness, not efficiency.")
    rows = [["Claim we tested", "Result", "Data"],
            ["Fewer bytes than other detectors", "No — on par", "X2"],
            ["3 passes save energy on external flash", "No — 1 pass + SRAM buffer is cheaper", "X3"],
            ["Template re-search helps remote seismic nodes", "No — band-passed STA/LTA: 0.77 vs 0.52", "X14"],
            ["Energy gain is unique to PACT", "No — any first stage saves 2–9×", "X2"]]
    table(s, rows, 0.4, 1.9, 12.5, col_w=[5.4, 5.9, 1.2], size=20, row_h=0.72)
    text(s, 0.4, 5.75, 12.5, 1.0, "Every experiment fixed its rules and pass criteria before seeing results.", size=20,
         bold=True, color=NAVY)
    notes(s, "S09", "We also report what PACT does not buy. It does not send fewer bytes than other detectors. Three passes "
                    "over the page register cost more than one pass with a small buffer on external flash. A seismic "
                    "re-search idea failed once we gave the baseline the same band-pass filter. And the energy saving of "
                    "two to nine times belongs to any first-stage detector. Every experiment fixed its rules before we saw "
                    "results.")


def s10(prs):
    s = frame(prs, 10, "Summary")
    items = [("1", "Page-local detection with page-scoped events answers any page exactly — 0 of 13,318 pages differ."),
             ("2", "Accuracy is on par with standard detectors under the same front-end and bytes."),
             ("3", "Alignment removes extra reads: 56 % (no radio) / 17 % (BLE) on 1-page queries, none beyond 4–16 pages.")]
    for i, (n, t) in enumerate(items):
        y = 1.6 + i * 1.6
        box(s, 0.6, y, 0.9, 0.9, n, fill=NAVY, color=WHITE, bold=True, line=None, shape=MSO_SHAPE.OVAL, size=28)
        text(s, 1.8, y, 11.0, 1.2, t, size=24)
    notes(s, "S10", "Summary slide, shown while taking questions.")


def backup(prs):
    s = frame(prs, 11, "Backup")
    text(s, 0.8, 1.5, 11.5, 5.0, ["B1  How we ran experiments (rules before results)",
                                 "B2  3 passes vs 1 pass + buffer: window 512–8 K",
                                 "B3  Why not store detector state per page?",
                                 "B4  Seismic: the gain was the band-pass",
                                 "B5  Node energy per query: the radio dominates",
                                 "B6  Board measurement and firmware comparison",
                                 "R   References"], size=24)
    NOTES["B0"] = "Backup list."

    s = frame(prs, 12, "B1  Rules Before Results",
              "Each experiment's data, baselines, knob selection and pass criteria were committed before running it.")
    text(s, 0.6, 2.0, 12.0, 4.5, ["1. Write the rule in SPEC/experiments.md (data, metric, pass / fail).",
                                 "2. Commit it; then run (≤ 2 processes).",
                                 "3. Report every result, including failures; post-hoc changes go to SPEC/CHANGELOG.md.",
                                 "4. Development reruns are labelled 'dev' and never counted as tests.",
                                 "Failed this way: X1b (held-out knob), X11 / X12 (ECG), X13 (seismic)."], size=22)
    NOTES["B1"] = "Process backup."

    s = frame(prs, 13, "B2  3 Passes vs 1 Pass + Buffer (64-page query)",
              "Re-reading the page register costs more than an SRAM buffer unless flash output is below 1.88 pJ/B (chips: 0.5–1.7 nJ/B).")
    rows = [["Window (samples)", "3-pass re-read (µJ)", "1-pass + buffer (µJ)", "SRAM (B)"],
            ["512", "1,221", "724", "1,024"], ["1,024", "1,221", "724", "2,048"], ["2,048", "2,168", "724", "4,096"],
            ["4,096", "2,168", "724", "8,192"], ["8,192", "2,168", "724", "16,384"]]
    table(s, rows, 1.0, 2.0, 11.3, col_w=[2.8, 3.1, 3.1, 2.3], size=20, row_h=0.6)
    text(s, 1.0, 5.85, 11.3, 0.8, "SPI-2KB NAND datasheet values (X3). Accuracy is the same for every window size and alignment.",
         size=20)
    NOTES["B2"] = "Energy backup."

    s = frame(prs, 14, "B3  Why Not Store Detector State per Page?",
              "Stored state belongs to the filter used at recording time.")
    text(s, 0.6, 2.0, 12.2, 4.6, ["• A running mean's state is a statistic of the filter output → invalid after a new template.",
                                 "• Heavy-state detectors (sliding median, OS-CFAR) need 1–16 KB; the NAND spare area is 64–128 B.",
                                 "• Partial programs per page are limited (NoP = 4, W25N01GV [5]) → at most 3 re-tasks in place.",
                                 "• Re-scan + checkpoint after each re-task costs the whole archive once (X15)."], size=22)
    NOTES["B3"] = "State storage backup."

    s = frame(prs, 15, "B4  Seismic: The Gain Was the Band-Pass",
              "Far station, 30 picks / h: a causal band-passed STA/LTA beats the template bank (X14 ablation, dev data).")
    rows = [["Method", "Recall", "M < 1.5"], ["STA/LTA on raw trace", "0.295", "0.010"], ["Template bank (8)", "0.521", "0.270"],
            ["Time-reversed templates", "0.501", "0.240"], ["Generic 16-tap band-pass + PACT", "0.480", "0.353"],
            ["Band-passed STA/LTA (3–9 Hz)", "0.768", "0.559"]]
    table(s, rows, 1.5, 2.0, 10.3, col_w=[5.8, 2.25, 2.25], size=20, row_h=0.62, bold_rows=(5,))
    NOTES["B4"] = "Seismic backup."

    s = frame(prs, 16, "B5  Node Energy per 1-Page Query",
              "The radio dominates; any first stage cuts node energy 2–9× versus sending raw (X2, datasheet estimates).")
    rows = [["Method", "Radio (µJ)", "Read (µJ)", "Compute (µJ)", "Total (µJ)"],
            ["Raw", "471.9", "11.3", "—", "483.2"], ["Running mean", "85.7", "22.6", "—", "108.2"],
            ["PACT firmware", "83.0", "33.9", "56.3", "173.2"], ["PACT HW", "83.0", "33.9", "0.5", "117.4"]]
    table(s, rows, 1.0, 2.0, 11.3, col_w=[3.3, 2.0, 2.0, 2.0, 2.0], size=20, row_h=0.62)
    text(s, 1.0, 5.3, 11.3, 1.2, "BLE 14.4 nJ/bit; mean of 7 signals; firmware compute of baselines not counted (lower bounds).",
         size=20)
    NOTES["B5"] = "Energy backup."

    s = frame(prs, 17, "B6  Board Measurement (64 pages, ROBUST)",
              "Measured cycles at 50 MHz: the detector removes the firmware compute; the UART link remains.")
    rows = [["Cycles", "Firmware", "Hardware"], ["Total", "26,092,742", "3,366,917"], ["Compute", "23,117,020", "194,587"],
            ["tR (flash read)", "160,000", "160,000"], ["UART", "2,815,722", "2,815,722"]]
    table(s, rows, 1.5, 2.0, 10.3, col_w=[3.7, 3.3, 3.3], size=20, row_h=0.62)
    text(s, 1.5, 5.3, 10.3, 1.4, ["Compute per page: 361 k → 3.0 k cycles (119×), E10.",
                                 "SoC vs MCU energy per page was not measured on the board."], size=20)
    NOTES["B6"] = "Board backup."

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
    for f in (s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, backup):
        f(prs)
    out = HERE / "final_16.pptx"
    prs.save(str(out))
    L = ["# Final talk script (English, generated by build_final.py)", "",
         "Speaking slides S02–S09, target 4:40 at about 140 words per minute.", ""]
    total = 0
    for k, v in NOTES.items():
        if k.startswith("S") and k not in ("S01", "S10"):
            total += len(v.split())
        L += [f"## {k}", "", v, ""]
    L.insert(3, f"Words on S02–S09: {total} (about {total / 140:.1f} min at 140 wpm).")
    (HERE / "SCRIPT.md").write_text("\n".join(L) + "\n")
    print(out, f"words {total}")


if __name__ == "__main__":
    main()
