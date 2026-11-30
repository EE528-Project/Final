"""Checks for the final deliverables (slides + ESL draft). Exit code 0 only if every check passes.

    python slides/final/check_final.py

Checks (from slides/proposal/README.md 3 and SLIDES.md Done-when):
  C1 every text run in the deck is >= 20 pt and Malgun Gothic
  C2 no placeholders / owner tags / TBD in the deck or the paper
  C3 key numbers in the deck equal the values recomputed from results/
  C4 pictures and text stay inside the slide and above the bottom rule (except the page number)
  C5 the PDF export exists, is newer than the pptx, and has one page per slide
  C6 the spoken script (S02-S09) is 480-700 words (about 4:40 at 140 wpm)
  C7 the paper PDF exists, has <= 4 pages, and its log has no undefined references or citations
  C8 no internal names (experiment IDs, design versions, code constants) in the deck, the talk script or the paper;
     public terms are listed in slides/final/TERMS.md
  C9 every text fits its text box / shape / table cell (wrapped with Malgun Gothic metrics, slides/final/textfit.py)
  C10 grid: on content slides the leftmost block starts on the navy rule's left end (text start, x = 0.23 in) and
      nothing passes its right end (13.10 in)
  C11 balance: content sits between the key line and the bottom rule with top and bottom gaps within 0.6 in
  C12 body text is black or an emphasis colour (navy, blue, white on navy); grey only in the page number
"""

import re
import subprocess
import sys
from pathlib import Path

import pandas as pd
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pptx.enum.text import MSO_AUTO_SIZE
from pptx.util import Emu

sys.path.insert(0, str(Path(__file__).resolve().parent))
import textfit  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RES = ROOT / "results"
DECK = HERE / "final_16.pptx"
PDF = HERE / "final_16.pdf"
PAPER = ROOT / "paper" / "esl_v3"
PAPER4 = ROOT / "paper" / "esl_v4"                 # re-framed letter (bounded lookback, 2026-11-30)
FAIL = []


def check(name, ok, detail=""):
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" — {detail}" if detail else ""))
    if not ok:
        FAIL.append(name)


def runs(prs):
    for i, s in enumerate(prs.slides, 1):
        for sh in s.shapes:
            frames = []
            if sh.has_text_frame:
                frames.append(sh.text_frame)
            if sh.has_table:
                frames += [c.text_frame for row in sh.table.rows for c in row.cells]
            for tf in frames:
                for p in tf.paragraphs:
                    for r in p.runs:
                        if r.text.strip():
                            yield i, sh, r


def expected_numbers():
    d = pd.read_csv(RES / "X6b_consistency.csv", dtype={"group": str})
    d = d[d.fir_hist == 1].copy()
    pages = int(d[(d.det == "P") & (d.w == 0)].pages.sum())
    d["m"] = 100 * (d.pages - d.agree) / d.pages                  # pre-registered aggregation: trial -> group -> signal
    gm = d.groupby(["det", "w", "signal", "group"]).m.mean().groupby(["det", "w", "signal"]).mean().groupby(["det", "w"]).mean()
    miss = lambda det, w: gm.loc[(det, w)]
    e = pd.read_csv(RES / "X15_energy.csv")
    e = e[(e.N == 4096) & (e.Q == 64)]
    f = e[(e.q == 1) & (e.radio == "local")].set_index("method").flash_uJ
    gl = e[(e.q == 1) & (e.radio == "local") & (e.method == "PL1")].g_vs_best_exact.iloc[0]
    gb = e[(e.q == 1) & (e.radio == "BLE") & (e.method == "PL1")].g_vs_best_exact.iloc[0]
    x2 = (RES / "X2_report_paged.md").read_text()          # page-scoped events (X17); shared-knob values unchanged
    pact_shared = re.search(r"Shared knob, byte budget.*?\| PACT \|.*?\| ([0-9.]+) \|\n", x2, re.S).group(1)
    run_shared = re.search(r"Shared knob, byte budget.*?\| running mean/dev \|.*?\| ([0-9.]+) \|\n", x2, re.S).group(1)
    x5 = (RES / "X5_report_paged44.md").read_text()        # 44 records, page-scoped events, pre-set k = 4
    pt = re.search(r"\| B \(PT on node\) \| - \| ([0-9.]+) \| ([0-9.]+) \|", x5).groups()
    pk = re.search(r"\| PACT only \| 4.0 \| ([0-9.]+) \| ([0-9.]+) \|", x5).groups()
    ab = pd.read_csv(RES / "X14_ablate.csv")
    ab = ab[(ab.station == "TEH") & (ab.budget == 30)].set_index("method").rec
    sbp = max(ab[m] for m in ab.index if m.startswith("Sbp"))
    nums = {
        "13,318 pages": f"{pages:,}",
        "running mean w0 %": f"{miss('D2', 0):.1f} %",
        "STA/LTA w0 %": f"{miss('D3', 0):.1f} %",
        "flash D2w": f"{f.D2w:.0f} µJ".replace("34 µJ", "34 µJ"),
        "flash PL1": f"{f.PL1:.0f} µJ",
        "gain local": f"{100 * gl:.0f} %",
        "gain BLE": f"{100 * gb:.0f} %",
        "X2 PACT shared": pact_shared,
        "X2 running shared": run_shared,
        "X5 PACT Se": pk[0], "X5 PACT +P": pk[1], "X5 PT Se": pt[0], "X5 PT +P": pt[1],
        # X14 (template re-search) left the letter on 2026-11-30 (space); it stays in deck backup B10 / supplement
    }
    return nums


LX, RX, CB = 0.23, 13.10, 6.6
OK_COLORS = {"000000", "1F3081", "257DE0", "FFFFFF"}


def _in(v):
    return Emu(v).inches


def _paras(tf):
    out = []
    for p in tf.paragraphs:
        rs = [r for r in p.runs if r.text]
        if not rs:
            continue
        size = max((r.font.size.pt if r.font.size else 18) for r in rs)
        out.append(("".join(r.text for r in rs), size, any(r.font.bold for r in rs),
                    p.line_spacing if isinstance(p.line_spacing, float) else 1.0))
    return out


def _need(tf, w):
    ps = _paras(tf)
    avail = w - _in(tf.margin_left) - _in(tf.margin_right)
    h = sum(textfit.paras_h([(t, sz, b)], avail, sp) for t, sz, b, sp in ps) + _in(tf.margin_top) + _in(tf.margin_bottom)
    wide = textfit.widest_word([(t, sz, b) for t, sz, b, _ in ps]) > avail + 0.01
    return h, wide


def _frame_part(sh):
    """Title, navy rules, key line and page number of a content slide (cloned from the template)."""
    top, left, w = _in(sh.top), _in(sh.left), _in(sh.width)
    if sh.shape_type == MSO_SHAPE_TYPE.LINE or sh.shape_type == 9:
        return w > 12 and (top < 0.95 or top > 6.85)
    if sh.has_text_frame:
        t = sh.text_frame.text.strip()
        return top < 0.1 or re.fullmatch(r"<\d+>", t) is not None or (1.0 < top < 1.15 and left < 0.2)
    return False


def layout_checks(prs):
    if not textfit.available():
        check("C9 text fits (Malgun Gothic metrics)", False, "font files missing: " + str(textfit.FILES))
        return
    over, grid, bal, col = [], [], [], []
    for i, sl in enumerate(prs.slides, 1):
        content = []
        for sh in sl.shapes:
            grows = sh.has_text_frame and sh.text_frame.auto_size == MSO_AUTO_SIZE.SHAPE_TO_FIT_TEXT   # template boxes grow
            if sh.has_text_frame and sh.text_frame.text.strip() and not grows:
                need, wide = _need(sh.text_frame, _in(sh.width))
                if need > _in(sh.height) + 0.04 or wide:
                    over.append((i, sh.text_frame.text[:28], f"{need:.2f} > {_in(sh.height):.2f} in" + (" (word too wide)" if wide else "")))
            if sh.has_table:
                t = sh.table
                for r_i, row in enumerate(t.rows):
                    for c_i, cell in enumerate(row.cells):
                        if cell.text_frame.text.strip():
                            need, wide = _need(cell.text_frame, _in(t.columns[c_i].width))
                            if need > _in(row.height) + 0.04 or wide:
                                over.append((i, cell.text_frame.text[:28], f"{need:.2f} > {_in(row.height):.2f} in (cell)" + (" (word too wide)" if wide else "")))
            if i == 1 or _frame_part(sh):
                continue
            content.append(sh)
            frames = [sh.text_frame] if sh.has_text_frame else ([c.text_frame for r in sh.table.rows for c in r.cells] if sh.has_table else [])
            for tf in frames:
                for p in tf.paragraphs:
                    for r in p.runs:
                        if r.text.strip() and r.font.color and r.font.color.type is not None and str(r.font.color.rgb) not in OK_COLORS:
                            col.append((i, r.text[:20], str(r.font.color.rgb)))
        if i == 1 or not content:
            continue
        def lx(sh):
            return _in(sh.left) + (_in(sh.text_frame.margin_left) if sh.shape_type == MSO_SHAPE_TYPE.TEXT_BOX else 0)
        def rx(sh):
            return _in(sh.left + sh.width) - (_in(sh.text_frame.margin_right) if sh.shape_type == MSO_SHAPE_TYPE.TEXT_BOX else 0)
        left, right = min(lx(sh) for sh in content), max(rx(sh) for sh in content)
        if abs(left - LX) > 0.03 or right > RX + 0.03 or min(_in(sh.left) for sh in content) < LX - 0.03:
            grid.append((i, f"left {left:.2f}, right {right:.2f}"))
        key = [sh for sh in sl.shapes if sh.has_text_frame and 1.0 < _in(sh.top) < 1.15 and _in(sh.left) < 0.2]
        ct = 1.2
        if key:
            k = key[0]
            n = len(textfit.wrap(k.text_frame.text, 24, False, _in(k.width) - _in(k.text_frame.margin_left) - _in(k.text_frame.margin_right)))
            ct = 1.08 + 0.1 + n * textfit.line_h(24, 1.2) + 0.12
        gt = min(_in(sh.top) for sh in content) - ct
        gb = CB - max(_in(sh.top + sh.height) for sh in content)
        if gt < -0.05 or gb < -0.05 or abs(gt - gb) > 0.6:
            bal.append((i, f"top gap {gt:.2f}, bottom gap {gb:.2f} in"))
    for i, sl in enumerate(prs.slides, 1):                 # titles stay on one line (the template box grows downward)
        for sh in sl.shapes:
            if i > 1 and sh.has_text_frame and _in(sh.top) < 0.1 and sh.text_frame.text.strip():
                if len(textfit.wrap(sh.text_frame.text, 36, True, _in(sh.width) - 0.2)) > 1:
                    over.append((i, sh.text_frame.text[:28], "title wraps"))
    check("C9 text fits its box (Malgun Gothic metrics)", not over, str(over[:8]))
    check("C10 grid: left edge on the rule, nothing past it", not grid, str(grid[:8]))
    check("C11 balance: content centred between key line and bottom rule", not bal, str(bal[:8]))
    check("C12 body text black or emphasis colour", not col, str(col[:8]))


def main():
    prs = Presentation(str(DECK))
    W, H = prs.slide_width, prs.slide_height
    bottom = Emu(int(6.91 * 914400))

    bad = [(i, r.text[:30], r.font.size.pt if r.font.size else None) for i, sh, r in runs(prs)
           if r.font.size is None or r.font.size.pt < 20]
    check("C1 text >= 20 pt", not bad, str(bad[:5]))
    badf = [(i, r.text[:20]) for i, sh, r in runs(prs) if r.font.name != "맑은 고딕"]
    check("C1 font Malgun Gothic", not badf, str(badf[:5]))

    deck_text = "\n".join(r.text for _, _, r in runs(prs)).replace("\u00a0", " ")   # no-break spaces bind number | unit
    paper_tex = (PAPER / "paper.tex").read_text()
    ph = [w for w in ("[ ]", "TBD", "PLACEHOLDER", "Owner tag", "XX", "??") if w in deck_text]
    check("C2 no placeholders in deck", not ph, str(ph))
    php = [w for w in ("\\TBD", "PLACEHOLDER", "\\PH{") if w in paper_tex]
    check("C2 no placeholders in paper", not php, str(php))
    paper4_tex = (PAPER4 / "paper.tex").read_text()
    php4 = sorted(set(re.findall(r"\b(?:RTLEV\d|RTLPG|BOARDEV|BOARDPG|BOARDE3|KEEPLUT|LUTROW|FFROW|DSPROW|CYC\d|SLACK|POWER|SLOT[A-Z]+|XS[A-Z0-9]+)\b|TBD",
                                 paper4_tex[paper4_tex.index("\\begin{document}"):])))
    check("C2 no placeholders in paper v4", not php4, str(php4))

    nums = expected_numbers()
    miss = {k: v for k, v in nums.items() if v not in deck_text}
    check("C3 deck numbers match results/", not miss, str(miss))
    missp = {k: v for k, v in nums.items() if k not in ("flash D2w", "flash PL1", "X2 PACT shared", "X2 running shared") and v.replace(" %", "\\,\\%").replace("µJ", "")
             not in paper_tex and v not in paper_tex}
    check("C3 paper numbers match results/", not missp, str(missp))

    out = []
    for i, s in enumerate(prs.slides, 1):
        for sh in s.shapes:
            if sh.left is None:
                continue
            r, b = sh.left + sh.width, sh.top + sh.height
            is_pn = sh.has_text_frame and re.fullmatch(r"<\d+>", sh.text_frame.text.strip() or "")
            if sh.left < 0 or sh.top < 0 or r > W or b > H:
                out.append((i, sh.name, "outside slide"))
            elif not is_pn and sh.shape_type != 9 and b > bottom + Emu(20000) and i > 1:
                out.append((i, sh.name, f"below rule {Emu(b).inches:.2f} in"))
    check("C4 shapes inside slide / above bottom rule", not out, str(out[:6]))

    ok = PDF.exists() and PDF.stat().st_mtime >= DECK.stat().st_mtime
    pages = None
    if PDF.exists():
        info = subprocess.run(["pdfinfo", str(PDF)], capture_output=True, text=True).stdout
        pages = int(re.search(r"Pages:\s+(\d+)", info).group(1))
    check("C5 PDF exported, current, one page per slide", ok and pages == len(prs.slides),
          f"pages {pages}, slides {len(prs.slides)}")

    script = (HERE / "SCRIPT.md").read_text()
    words = int(re.search(r"Words on S02–S09: (\d+)", script).group(1))
    check("C6 script length 480-700 words", 480 <= words <= 700, f"{words} words")

    pp = PAPER / "paper.pdf"
    log = (PAPER / "paper.log").read_text(errors="ignore") if (PAPER / "paper.log").exists() else ""
    ppages = None
    if pp.exists():
        info = subprocess.run(["pdfinfo", str(pp)], capture_output=True, text=True).stdout
        ppages = int(re.search(r"Pages:\s+(\d+)", info).group(1))
    undefined = re.findall(r"(?:Reference|Citation) `[^']+' .*undefined", log)
    check("C7 paper built, <= 4 pages, no undefined refs", pp.exists() and ppages is not None and ppages <= 4 and not undefined,
          f"pages {ppages}, undefined {undefined[:3]}")
    pp4 = PAPER4 / "paper.pdf"
    log4 = (PAPER4 / "paper.log").read_text(errors="ignore") if (PAPER4 / "paper.log").exists() else ""
    p4 = None
    if pp4.exists():
        info = subprocess.run(["pdfinfo", str(pp4)], capture_output=True, text=True).stdout
        p4 = int(re.search(r"Pages:\s+(\d+)", info).group(1))
    und4 = re.findall(r"(?:Reference|Citation) `[^']+' .*undefined", log4)
    check("C7 paper v4 built, <= 4 pages, no undefined refs", pp4.exists() and p4 is not None and p4 <= 4 and not und4,
          f"pages {p4}, undefined {und4[:3]}")

    internal = re.compile(r"\bv2\.1\b|\bv3\b|\bX\d+[a-z]?\b|\bE10\b|\bT[12]\b|PAGE_SCOPED|PAGE_BUFFER|\bPL[01m]\b|"
                          r"\bD[1-9]w?\b|\bA[12]\b|ROBUST|golden|\bQ2[0-9]\b")
    notes = "\n".join(sl.notes_slide.notes_text_frame.text for sl in prs.slides if sl.has_notes_slide)
    body = paper_tex[paper_tex.index("\\begin{document}"):]
    found = {}
    body4 = paper4_tex[paper4_tex.index("\\begin{document}"):]
    for name, txt in (("deck", deck_text), ("script", notes + (HERE / "SCRIPT.md").read_text()), ("paper", body),
                      ("paper v4", body4)):
        hits = sorted(set(m.group(0) for m in internal.finditer(txt)))
        if hits:
            found[name] = hits
    check("C8 public terms only (TERMS.md)", not found, str(found))

    layout_checks(prs)

    print(f"\n{len(FAIL)} check(s) failed" if FAIL else "\nall checks passed")
    sys.exit(1 if FAIL else 0)


if __name__ == "__main__":
    main()
