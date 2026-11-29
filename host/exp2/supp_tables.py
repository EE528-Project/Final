"""Supplement tables generated from the result files (no hand transcription), revision round 1 (2026-11-30).

    python host/exp2/supp_tables.py      # -> paper/esl_v3/supp_tables.tex (\\input by supplement.tex, built with xelatex)
Each table is a markdown table copied from results/*.md (section chosen by heading); internal detector codes are mapped
to public names.
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RES = ROOT / "results"
OUT = ROOT / "paper" / "esl_v3" / "supp_tables.tex"
PUBLIC = [("running mean/dev", "running mean"), ("MAD (centred)", "centred MAD"), ("fixed (query-start cal.)", "fixed threshold"),
          ("abl: page MAD", "page median + MAD"), ("abl: sliding PACT", "sliding PACT"), ("Noise+inj", "Noise"),
          ("EEG+inj", "EEG"), ("Seismic+inj", "Seismic"), ("Audio+inj", "Audio"), ("Vib+inj", "Vibration"),
          ("NSTDB-ECG", "ECG+noise"), ("PACT-1P pooled", "one-pass variant (mean)"), ("PACT-1P median", "one-pass variant (median)"),
          ("A1'", "events to host threshold"), ("A2'", "events + windows to host PT"), ("B (PT on node)", "Pan-Tompkins on node"),
          ("C (lossless raw)", "lossless raw"), ("v2.1 event rule", "earlier event rule"), ("paged", "page-scoped events"),
          ("PT ", "Pan-Tompkins ")]


def esc(t):
    for a, b in PUBLIC:
        t = t.replace(a, b)
    t = re.sub(r"\bD[1-6]\(([^)]*)\)", r"(\1)", t)          # structure strings: keep the parameters only
    t = t.replace("\\", "/").replace("&", "\\&").replace("%", "\\%").replace("_", "\\_").replace("#", "\\#")
    t = t.replace("**", "")
    return t


def md_table(path, heading, caption, size="\\scriptsize", nth=0):
    txt = (RES / path).read_text()
    i = [m.start() for m in re.finditer(re.escape(heading), txt)][nth]
    seg = txt[i:].split("\n## ")[0]
    rows = [ln for ln in seg.splitlines() if ln.startswith("|")]
    head, body = rows[0], [r for r in rows[2:]]
    cells = lambda r: [esc(c.strip().replace("page-reset running mean, page-stat init", "page-restarted running mean"))
                       for c in r.strip().strip("|").split("|")]
    h = cells(head)
    n = len(h)
    rr = ">{\\raggedright\\arraybackslash}"
    spec = f"@{{}}{rr}p{{0.22\\linewidth}}" + "".join(f"{rr}p{{{0.76 / (n - 1):.3f}\\linewidth}}" for _ in range(n - 1)) + "@{}"
    L = ["\\begin{table}[H]", "\\centering", size, f"\\caption{{{esc(caption)}}}", f"\\begin{{tabular}}{{{spec}}}", "\\toprule",
         " & ".join(h) + " \\\\", "\\midrule"]
    L += [" & ".join(cells(r)) + " \\\\" for r in body]
    L += ["\\bottomrule", "\\end{tabular}", "\\end{table}", ""]
    return "\n".join(L)


def per_group_table():
    """Held-out recall per group for the signals with few groups (pre-registered: show per-group values when <= 6)."""
    import pandas as pd
    lg = pd.read_csv(RES / "X2_logo_paged_R95.csv", dtype={"group": str})
    x23 = pd.read_csv(RES / "X2_logo_x23_R95.csv", dtype={"group": str})
    d = pd.concat([lg, x23[x23.det == "R2w"]])
    d = d[(d["mode"] == "rho2") & d.feasible.astype(bool)]
    dets = [("P", "PACT"), ("D2", "running mean"), ("D4", "centred MAD"), ("R2w", "page-restarted RM")]
    sigs = [("NSTDB-ECG", "ECG+noise"), ("Noise+inj", "Noise"), ("EEG+inj", "EEG"), ("Vib+inj", "Vibration"), ("Seismic+inj", "Seismic")]
    L = ["\\begin{table}[H]", "\\centering", "\\scriptsize",
         "\\caption{Held-out recall per group (knob per signal, byte budget) for the signals with six or fewer groups (as pre-registered); "
         "-- = infeasible fold}", "\\begin{tabular}{@{}ll" + "r" * len(dets) + "@{}}", "\\toprule",
         "signal & group & " + " & ".join(n for _, n in dets) + " \\\\", "\\midrule"]
    for sk, sn in sigs:
        q = d[d.signal == sk]
        for g in sorted(q.group.unique()):
            cells = []
            for dk, _ in dets:
                v = q[(q.det == dk) & (q.group == g)].recall
                cells.append(f"{v.iloc[0]:.3f}" if len(v) else "--")
            L.append(f"{sn} & {esc(str(g))} & " + " & ".join(cells) + " \\\\")
    L += ["\\bottomrule", "\\end{tabular}", "\\end{table}", ""]
    return "\n".join(L)


def main():
    T = [
        ("X2_report_paged.md", "## Per-signal knob (LOGO): bytes % of raw at recall >= R",
         "Bytes at recall >= 0.95 (pre-registered primary metric), knob per signal, held-out bytes % of raw (held-out recall)"),
        ("X2_report_paged.md", "## Per-signal knob (LOGO): held-out recall at mean rho <= 2",
         "Held-out recall at the byte budget (rho <= 2 on the selection groups), knob per signal (held-out rho)"),
        ("X2_report_paged.md", "## Shared knob, byte budget",
         "Held-out recall with one shared knob (leave one signal out), byte budget (held-out rho)"),
        ("X2_report_pagereset.md", "## Per-signal knob (LOGO): held-out recall at mean rho <= 2",
         "Page-reset detectors: held-out recall at the byte budget, knob per signal (held-out rho)"),
        ("X2_report_pagereset.md", "## Shared knob, byte budget",
         "Page-reset detectors: held-out recall with one shared knob, byte budget (held-out rho)"),
        ("X21_reanalysis.md", "## 1.", "Bytes at recall >= 0.95, geometric mean over the seven signals (% of raw)"),
        ("X21_reanalysis.md", "## 2.", "Signal-equal-weight recall difference (baseline - PACT), knob per signal, budget rho <= 2; "
                                       "cluster bootstrap over groups"),
        ("X21_reanalysis.md", "## 3.", "Pre-registered sensitivity runs (earlier event rule): running mean - PACT"),
        ("X21_reanalysis.md", "## 4.", "Realized held-out rho for the selection constraint rho <= 2"),
        ("X21_reanalysis.md", "## 5.", "Mean held-out recall at rho <= 2: seven signals vs five non-ECG signals"),
        ("X21_reanalysis.md", "## 7.", "Page-reset detectors against PACT (same trials and protocol)"),
        ("X21_reanalysis.md", "## 6.", "Pages that differ from the whole-log answer (%), pooled vs trial-group-signal mean"),
        ("X1b_report.md", "## operating point (ii)", "Unseen data, operating point chosen on the design signals: byte budget"),
        ("X1b_report.md", "## operating point (i)", "Unseen data, operating point chosen on the design signals: recall >= 0.95"),
        ("X1b_diagnostic.md", "Operating point (ii)", "SVDB recall per beat-density tertile (post hoc diagnostic)"),
        ("X5_report_paged44.md", "# X5", "MIT-BIH, 44 records, scored from minute 5, +-150 ms, gross statistics"),
        ("X5_report_paged44.md", "## Record-averaged", "MIT-BIH, record-averaged statistics and worst records"),
        ("X15c_v3.md", "# X15c", "Energy per exact query (uJ): page-local datapath vs running mean with L warm-up pages"),
        ("X15d_posthoc.md", "## 1.", "Energy per exact one-page query (uJ, no radio): firmware vs accelerator"),
        ("X15d_posthoc.md", "## 3.", "Share saved by an exact one-page query (BLE) with a fixed per-query cost"),
        ("X2_report_x23.md", "## Per-signal knob (LOGO): held-out recall at mean rho <= 2",
         "One-candidate PACT and page-restarted running mean (whole-page initial state): held-out recall, knob per signal"),
        ("X2_report_x23.md", "## Shared knob, byte budget",
         "One-candidate PACT and page-restarted running mean: held-out recall with one shared knob"),
        ("X21_reanalysis.md", "## 8.", "One-candidate PACT and page-restarted running mean against PACT"),
        ("X23_unseen.md", "## operating point (ii)", "Unseen data, page-local detectors, operating point chosen on the design signals: byte budget"),
        ("X23_unseen.md", "## operating point (i)", "Unseen data, page-local detectors, operating point chosen on the design signals: recall >= 0.95"),
        ("X15d_posthoc.md", "## 5.", "Long scans: detection energy relative to the flash read of a page"),
        ("X24_rtl_pages.md", "| signal |", "Full-SoC RTL simulation: one-page request with the history read vs the whole request, evaluation trials"),
        ("board_v3/X25_board_pages.md", "| signal |", "FPGA board: whole-request bit-exactness and one-page vs whole request, one trial per group"),
        ("X26c_report.md", "## Byte budget rho <= 2, 6 stations",
         "Natural seismic events (Ridgecrest, 6 stations, 9,891 analyst P picks): held-out recall at the byte budget (per station), bytes % of raw"),
        ("X26c_report.md", "## Held-out recall vs held-out bytes",
         "Natural seismic events: held-out recall versus held-out bytes across budgets (mean of stations)"),
        ("X2_nonstat.md", "# X2 step FA", "Step false alarms on the non-stationary synthetic set at the pre-registered operating point (not used in the letter)"),
    ]
    parts = []
    for path, head, cap in T:
        parts.append(md_table(path, head, cap))
    parts.append(per_group_table())
    parts.append(md_table("X21_reanalysis.md", "## 9.", "Paired cost of page-locality on the design signals: stateful - page-local, knob per signal, byte budget"))
    parts.append(md_table("X21_reanalysis.md", "## 10.", "Paired cost of page-locality on natural seismic events (1-9 Hz), per station"))
    parts.append(md_table("X21_reanalysis.md", "## 11.", "Injection seeds: mean held-out recall over the five non-ECG signals (shared knob / knob per signal)"))
    parts.append(md_table("X21_reanalysis.md", "## 14.", "Recall difference across byte budgets (held-out, knob per signal)"))
    parts.append(md_table("X21_reanalysis.md", "## 12.", "Pre-registered test: Wilcoxon on log byte ratios at recall >= 0.95, Holm"))
    parts.append(md_table("X21_reanalysis.md", "## 13.", "Signal-level intervals (the seven signals as the unit)"))
    parts.append(md_table("X26c_report.md", "## Byte budget rho <= 2, the 3 stations", "Natural seismic events, the three stations of the original rule only"))
    parts.append(md_table("X21_reanalysis.md", "## 15.", "Recall difference at matched realized bytes (held-out curves, mean of seven signals)"))
    parts.append(md_table("X34_frontier.md", "| stateful restricted to |", "Accuracy versus warm-up (X34): page-restarted against a stateful running mean limited by its time constant"))
    parts.append(md_table("X34_frontier.md", "## Selection counts", "Time constants chosen by the stateful running mean in the per-signal held-out selections (74 folds)"))
    parts.append(md_table("X21_reanalysis.md", "## 16.", "Bytes at recall 0.95: page-restarted over stateful running mean per signal, with the signal-level interval"))
    parts.append(md_table("X21_reanalysis.md", "## 17.", "Paired cost of page-locality on the seismic data at a gain for about 64 counts, per station"))
    parts.append(md_table("X26x33_report.md", "## Byte budget rho <= 2, 6 stations", "Seismic scoring sensitivity (X33a): planned auxiliary tolerance of 64 samples, segments without picks excluded"))
    parts.append(md_table("X26x33b_report.md", "## Byte budget rho <= 2, 6 stations", "Seismic scoring sensitivity (X33b): 1 s tolerance, segments without picks excluded"))
    parts.append(md_table("X2_report_x31.md", "## Per-signal knob (LOGO): held-out recall at mean rho <= 2", "Hardware (integer) PACT against the floating-point model on the design signals (X31a), knob per signal"))
    parts.append(md_table("X30_batch_workload.md", "## hourly batches", "Catalog-driven batch queries on the seismic data: reads and energy (one page per analyst pick, hourly batches)"))
    # X28: the accelerator's RUNNING mode (page-restarted running mean in Q.16) against the float detector
    parts.append(md_table("X2_report_x28.md", "## Per-signal knob (LOGO): held-out recall at mean rho <= 2",
                          "RUNNING mode (HW fixed point) vs the float page-restarted running mean: held-out recall at the byte budget, knob per signal"))
    parts.append(md_table("X2_report_x28.md", "## Shared knob, byte budget",
                          "RUNNING mode vs the float page-restarted running mean: held-out recall, one shared knob"))
    for f, h, c in (("X32_warmup.md", "| structure |", "Warm-up pages for exact one-page answers by running-mean configuration (X32); folds = held-out selections that chose it"),
                    ("X15d_posthoc.md", "## 8.", "Exact one-page query energy versus the stateful running mean's warm-up L (datasheet model)"),
                    ("X26x29_report.md", "## Held-out recall vs held-out bytes across budgets", "Natural seismic events with a gain for about 64 counts of page noise (X29a): held-out recall @ bytes % of raw across budgets"),
                    ("X26x29_report.md", "## X29a gain per station", "X29a gain and clipping per station"),
                    ("X26x29b_report.md", "## Byte budget rho <= 2, 6 stations", "Original seismic scaling with the integer PACT added (X29b): integer PACT meets no byte budget, so it has no row"),
                    ("X28_rtl_running.md", "| signal |", "RUNNING mode in full-SoC RTL simulation: bit-exactness and one-page agreement"),
                    ("board_v3/X28_board_running.md", "| signal |", "RUNNING mode on the FPGA board: bit-exactness and one-page agreement")):
        if (RES / f).exists() and h in (RES / f).read_text():
            parts.append(md_table(f, h, c))
    OUT.write_text("% generated by host/exp2/supp_tables.py from results/*.md; do not edit\n" + "\n".join(parts))
    print(f"{OUT}: {len(parts)} tables")


if __name__ == "__main__":
    main()
