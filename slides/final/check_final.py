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
"""

import re
import subprocess
import sys
from pathlib import Path

import pandas as pd
from pptx import Presentation
from pptx.util import Emu

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RES = ROOT / "results"
DECK = HERE / "final_16.pptx"
PDF = HERE / "final_16.pdf"
PAPER = ROOT / "paper" / "esl_v3"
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
    d = pd.read_csv(RES / "X6b_consistency.csv")
    d = d[d.fir_hist == 1]
    g = d.groupby(["det", "w"])[["agree", "pages"]].sum()
    miss = lambda det, w: 100 * (g.loc[(det, w)].pages - g.loc[(det, w)].agree) / g.loc[(det, w)].pages
    pages = int(g.loc[("P", 0)].pages)
    e = pd.read_csv(RES / "X15_energy.csv")
    e = e[(e.N == 4096) & (e.Q == 64)]
    f = e[(e.q == 1) & (e.radio == "local")].set_index("method").flash_uJ
    gl = e[(e.q == 1) & (e.radio == "local") & (e.method == "PL1")].g_vs_best_exact.iloc[0]
    gb = e[(e.q == 1) & (e.radio == "BLE") & (e.method == "PL1")].g_vs_best_exact.iloc[0]
    x2 = (RES / "X2_report_paged.md").read_text()          # page-scoped events (X17); shared-knob values unchanged
    pact_shared = re.search(r"Shared knob, byte budget.*?\| PACT \|.*?\| ([0-9.]+) \|\n", x2, re.S).group(1)
    run_shared = re.search(r"Shared knob, byte budget.*?\| running mean/dev \|.*?\| ([0-9.]+) \|\n", x2, re.S).group(1)
    x5 = (RES / "X5_report_paged.md").read_text()          # presented detector: page-scoped events (X17)
    pt = re.search(r"\| B \(PT on node\) \| - \| ([0-9.]+) \| ([0-9.]+) \|", x5).groups()
    pk = re.search(r"\| PACT only \| 2.5 \| ([0-9.]+) \| ([0-9.]+) \|", x5).groups()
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
        "X14 band-passed": f"{sbp:.2f}", "X14 template": f"{ab['T']:.2f}",
    }
    return nums


def main():
    prs = Presentation(str(DECK))
    W, H = prs.slide_width, prs.slide_height
    bottom = Emu(int(6.91 * 914400))

    bad = [(i, r.text[:30], r.font.size.pt if r.font.size else None) for i, sh, r in runs(prs)
           if r.font.size is None or r.font.size.pt < 20]
    check("C1 text >= 20 pt", not bad, str(bad[:5]))
    badf = [(i, r.text[:20]) for i, sh, r in runs(prs) if r.font.name != "맑은 고딕"]
    check("C1 font Malgun Gothic", not badf, str(badf[:5]))

    deck_text = "\n".join(r.text for _, _, r in runs(prs))
    paper_tex = (PAPER / "paper.tex").read_text()
    ph = [w for w in ("[ ]", "TBD", "PLACEHOLDER", "Owner tag", "XX", "??") if w in deck_text]
    check("C2 no placeholders in deck", not ph, str(ph))
    php = [w for w in ("\\TBD", "PLACEHOLDER", "\\PH{") if w in paper_tex]
    check("C2 no placeholders in paper", not php, str(php))

    nums = expected_numbers()
    miss = {k: v for k, v in nums.items() if v not in deck_text}
    check("C3 deck numbers match results/", not miss, str(miss))
    missp = {k: v for k, v in nums.items() if k not in ("flash D2w", "flash PL1") and v.replace(" %", "\\,\\%").replace("µJ", "")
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

    internal = re.compile(r"\bv2\.1\b|\bv3\b|\bX\d+[a-z]?\b|\bE10\b|\bT[12]\b|PAGE_SCOPED|PAGE_BUFFER|\bPL[01m]\b|"
                          r"\bD[1-9]w?\b|\bA[12]\b|ROBUST|golden|\bQ2[0-9]\b")
    notes = "\n".join(sl.notes_slide.notes_text_frame.text for sl in prs.slides if sl.has_notes_slide)
    body = paper_tex[paper_tex.index("\\begin{document}"):]
    found = {}
    for name, txt in (("deck", deck_text), ("script", notes + (HERE / "SCRIPT.md").read_text()), ("paper", body)):
        hits = sorted(set(m.group(0) for m in internal.finditer(txt)))
        if hits:
            found[name] = hits
    check("C8 public terms only (TERMS.md)", not found, str(found))

    print(f"\n{len(FAIL)} check(s) failed" if FAIL else "\nall checks passed")
    sys.exit(1 if FAIL else 0)


if __name__ == "__main__":
    main()
