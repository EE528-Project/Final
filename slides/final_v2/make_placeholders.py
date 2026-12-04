"""Placeholder deck for the final talk v2 (PPT_SPEC.md): CAMEL template frame, title, key line, dashed figure boxes
(what goes there + source), owner tag. Content from spec.py; template helpers from slides/final/build_final.py.

    python3 slides/final_v2/make_placeholders.py      # -> final_v2_placeholders.pptx, .pdf
"""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "final"))
sys.path.insert(0, str(HERE))
import build_final as bf  # noqa: E402
from pptx.dml.color import RGBColor  # noqa: E402
from pptx.enum.dml import MSO_LINE  # noqa: E402
from pptx.enum.shapes import MSO_SHAPE  # noqa: E402
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN  # noqa: E402
from pptx.util import Inches, Pt  # noqa: E402
import spec  # noqa: E402

OUT = HERE / "final_v2_placeholders.pptx"
LIGHT = RGBColor(0xA0, 0xA0, 0xA0)


def dashed(slide, x, y, w, h, lines):
    sh = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.background()
    sh.line.color.rgb = bf.GRAY
    sh.line.width = Pt(1.25)
    sh.line.dash_style = MSO_LINE.DASH
    sh.shadow.inherit = False
    tf = sh.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    for i, (t, size, bold) in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = t
        bf._font(r, size, bold=bold)
    return sh


def tag(slide, sid, owner, time):
    tb = slide.shapes.add_textbox(Inches(9.6), Inches(7.0), Inches(3.5), Inches(0.4))
    tb.name = "Owner tag (delete before submit)"
    p = tb.text_frame.paragraphs[0]
    p.alignment = PP_ALIGN.RIGHT
    r = p.add_run()
    r.text = f"{sid} · {owner} · {time}"
    bf._font(r, 12, color=bf.GRAY)


def footnote(slide, text):
    tb = slide.shapes.add_textbox(Inches(bf.LX), Inches(6.45), Inches(bf.CW), Inches(0.4))
    r = tb.text_frame.paragraphs[0].add_run()
    r.text = text
    bf._font(r, 20, color=bf.GRAY)


def title_slide(prs, s):
    sl = bf.blank(prs)
    lab = bf.set_text(bf.clone(sl, 0, "TextBox 2"), "EE.50078 Digital SoC · Final Project", size=20)
    lab.width = Inches(9.0)
    tf = bf.clone(sl, 0, "Table 3").table.cell(0, 0).text_frame
    for i, (t, size) in enumerate(((spec.PUNCH[0], 32), (spec.PUNCH[1], 26))):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = t
        bf._font(r, size, bold=(i == 0), color=bf.WHITE)
    bf.set_text(bf.clone(sl, 0, "TextBox 4"), "Team 16 · 2026.12.16")
    who = bf.set_text(bf.clone(sl, 0, "TextBox 6"), "Jeongjin Han, Jeehwan Lee")
    who.left, who.width = Inches(6.6), Inches(6.5)
    who.text_frame.paragraphs[0].alignment = PP_ALIGN.RIGHT
    tag(sl, s["id"], s["owner"], s["time"])


def outline_slide(prs, s):
    sl = bf.frame(prs, "Outline")
    y = 2.0
    for k, v in spec.PARTS.items():
        tb = sl.shapes.add_textbox(Inches(1.2), Inches(y), Inches(11.0), Inches(0.7))
        r = tb.text_frame.paragraphs[0].add_run()
        r.text = f"{k}.  {v}"
        bf._font(r, 28, bold=(k == s["part"]), color=(bf.INK if k == s["part"] else LIGHT))
        y += 1.1
    tag(sl, s["id"], s["owner"], s["time"])


def content_slide(prs, s):
    sl = bf.frame(prs, s["title"], s["key"])
    top = bf.LAST["ct"] + 0.25
    bottom = 6.3 if s.get("note") else 6.55
    figs = s["figs"]
    n = len(figs)
    gap = 0.3
    w = (bf.CW - gap * (n - 1)) / n
    for i, (what, src) in enumerate(figs):
        dashed(sl, bf.LX + i * (w + gap), top, w, bottom - top,
               [("FIGURE", 20, True), (what, 20, False), (f"source: {src}", 20, False)])
    if s.get("note"):
        footnote(sl, s["note"])
    tag(sl, s["id"], s["owner"], s["time"])


def summary_slide(prs, s):
    sl = bf.frame(prs, "Summary")
    y = 1.9
    for k, v in spec.PARTS.items():
        tb = sl.shapes.add_textbox(Inches(bf.LX + 0.3), Inches(y), Inches(12.0), Inches(0.7))
        r = tb.text_frame.paragraphs[0].add_run()
        r.text = f"{k}.  {v}"
        bf._font(r, 26, bold=True)
        y += 0.9
    dashed(sl, bf.LX, y + 0.3, bf.CW, 1.4, [("Punchline (same words as the title slide)", 20, True),
                                            (f"{spec.PUNCH[0]}: {spec.PUNCH[1].lower()}", 20, False)])
    tag(sl, s["id"], s["owner"], s["time"])


def backup_list(prs):
    sl = bf.frame(prs, "Backup")
    half = (len(spec.BACKUP) + 1) // 2
    for col, items in enumerate((spec.BACKUP[:half], spec.BACKUP[half:])):
        y = 1.6
        for bid, q, _ in items:
            tb = sl.shapes.add_textbox(Inches(bf.LX + col * 6.45), Inches(y), Inches(6.3), Inches(0.9))
            tb.text_frame.word_wrap = True
            r = tb.text_frame.paragraphs[0].add_run()
            r.text = f"{bid}  {q}"
            bf._font(r, 20)
            y += 1.0
    tag(sl, "B0", "HJJ", "-")


def backup_slide(prs, bid, q, src):
    sl = bf.frame(prs, q, "(one-line answer)")
    top = bf.LAST["ct"] + 0.25
    dashed(sl, bf.LX, top, bf.CW, 6.55 - top, [("FIGURE", 20, True), ("evidence for the answer", 20, False),
                                               (f"source: {src}", 20, False)])
    tag(sl, bid, "HJJ", "-")


def main():
    prs = bf.new_deck()
    for s in spec.SLIDES:
        k = s.get("kind")
        {"title": title_slide, "outline": outline_slide, "summary": summary_slide}.get(k, content_slide)(prs, s)
    backup_list(prs)
    for b in spec.BACKUP:
        backup_slide(prs, *b)
    sl = bf.frame(prs, "References")
    dashed(sl, bf.LX, 1.6, bf.CW, 4.9, [("References", 20, True), ("from the paper's bibliography, cited slides only", 20, False)])
    prs.save(str(OUT))
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", str(HERE), str(OUT)],
                   check=True, capture_output=True)
    print(OUT, len(prs.slides._sldIdLst), "slides")


if __name__ == "__main__":
    main()
