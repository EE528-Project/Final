"""Supplement tables of the re-framed letter (bounded lookback): paper/esl_v4/supp_lookback.tex from results/*.md.

    cd host && python exp2/supp_v4.py      # \\input by paper/esl_v4/supplement.tex (xelatex)
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))

from pathlib import Path

import supp_tables as ST  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "paper" / "esl_v4" / "supp_lookback.tex"


def main():
    parts = [
        ST.md_table("X37_decomposition.md", "## 1. Bytes per signal",
                    "Bytes (% of raw) at held-out recall >= 0.95 per signal, knob per signal (leave one group out); geometric "
                    "mean over the seven signals and held-out recall at the byte budget. Lookback detectors start page j - L from "
                    "its page statistics; HW fixed point = the datapath's integer arithmetic."),
        ST.md_table("X37_decomposition.md", "## 2. Decomposition",
                    "Where page-local detection loses: bytes ratio of restarting the baseline, the scale, and closing events at "
                    "page ends (geometric mean over signals, 95 % t interval; baseline and scale averaged over both orders)."),
        ST.md_table("X37_decomposition.md", "## 3. Lookback family",
                    "Bytes versus lookback L, with the two starts of page j - L, against page-local detection and the stateful "
                    "running mean read to convergence (ratios > 1: the row needs fewer bytes)."),
        ST.md_table("X37_decomposition.md", "## 4. HW fixed point",
                    "Datapath integer arithmetic versus floating point, same knobs."),
        ST.md_table("X34_frontier.md", "| stateful restricted to",
                    "Stateful running mean restricted by its scale time constant (exact warm-up from the page-agreement test) "
                    "against page-local detection.") if False else "",
        ST.md_table("X36_energy_lookback.md", "## one page",
                    "Energy per requested page (uJ), one-page query (energy model; radio cases include a 100 uJ connection)."),
        ST.md_table("X36_energy_lookback.md", "## 64-page scan",
                    "Energy per requested page (uJ), 64-page scan."),
        ST.md_table("X36_energy_lookback.md", "## catalog pick batches",
                    "Energy per requested page (uJ), catalog-driven review of the seismic data (the page of every analyst P "
                    "pick, hourly batches)."),
        ST.md_table("X36_energy_lookback.md", "## Break-even radio cost",
                    "Break-even radio cost per payload bit against page-local detection, one-page query (per-signal range "
                    "uses each signal's bytes)."),
    ]
    for path, head, cap in (("X41_matched_recall.md", "| detector", "Bytes at matched held-out recall 0.95, interpolated "
                             "from selections at recall targets 0.90-0.99, and the ratio to the converged stateful running mean."),
                            ("X42_X44.md", "## X42", "Reference started from page statistics (the same start as lookback): bytes at "
                             "the selected knob and at matched recall."),
                            ("X42_X44.md", "## X44", "Write-time sketch starts (raw mean and 16 autocovariance lags of the page or "
                             "of the previous page) against restarting and lookback."),
                            ("X43_seismic_lookback.md", "## planned", "Natural seismic events (Ridgecrest 1-9 Hz, gain for about "
                             "64 counts), planned +-20-sample match: held-out recall (leave one station out)."),
                            ("X43_seismic_lookback.md", "## auxiliary", "The same with the auxiliary +-64-sample match, segments "
                             "with picks only."),
                            ("X47_warm_reference.md", "## Bytes at matched held-out recall 0.95", "Stateful reference warmed "
                             "up: every detector scored from page W (W = 0 is the run from page 0); bytes at matched held-out "
                             "recall 0.95 relative to the stateful running mean."),
                            ("X47_warm_reference.md", "## Bytes at the knob selected", "The same at the knob selected for "
                             "recall 0.95 (leave one group out)."),
                            ("X47_warm_reference.md", "## False alarms per scored page", "False alarms per scored page at the "
                             "knob selected for recall 0.95 (mean over held-out groups)."),
                            ("X48_figure_family.md", "| family", "Figure families scored from page 16: bytes at matched "
                             "held-out recall 0.95 relative to the stateful running mean with all time constants (Figs. 2 and 3)."),
                            ("X49_unseen_lookback.md", "## Bytes at matched", "Data not used in design (SVDB, simulated "
                             "spikes), unchanged protocol scored from page 16: bytes at matched held-out recall 0.95 (- = not "
                             "reached); criteria fixed before the run."),
                            ("X49_unseen_lookback.md", "## Held-out recall at a budget", "The same: held-out recall at a budget "
                             "of twice the true-event bytes."),
                            ("X36_energy_lookback_x48.md", "## catalog pick batches", "Energy per requested page (uJ) with the "
                             "X48 bytes, catalog-driven review of the seismic data."),
                            ("X36_energy_lookback_x48.md", "## 64-page scan", "Energy per requested page (uJ) with the X48 bytes, "
                             "64-page scan."),
                            ("X46_backward_snr.md", "## X46a", "Zero-read start from a backward pass over the buffered page "
                             "(bytes at matched held-out recall 0.95)."),
                            ("X46_backward_snr.md", "## X46b: injection SNR 3", "Lookback family at injection SNR 3 (five "
                             "injected signals; - = recall 0.95 not reached)."),
                            ("X46_backward_snr.md", "## X46b: injection SNR 8", "Lookback family at injection SNR 8."),
                            ("X46_backward_snr.md", "## Shared knob", "Shared knob (leave one signal out) for the lookback family."),
                            ("X39_periodic.md", "| detector", "Restarting every K pages against sliding lookback and "
                             "the converged stateful running mean (bytes at recall 0.95; reads = mean over page offsets)."),
                            ("X40_seeds.md", "| detector", "Injection-seed repeats (five injected signals): bytes at recall "
                             "0.95 and ratio to the stateful running mean of the same seed."),
                            ("X38_rtl_lookback_L1.md", "| signal", "Full-SoC RTL simulation, lookback L = 1: whole "
                             "requests against the reference model and one-page requests against the whole request."),
                            ("X38_rtl_lookback_L2.md", "| signal", "Full-SoC RTL simulation, lookback L = 2."),
                            ("board_v3/X38_board_lookback_L1.md", "| signal", "FPGA board, lookback L = 1."),
                            ("board_v3/X38_board_lookback_L2.md", "| signal", "FPGA board, lookback L = 2."),
                            ("board_v3/X38c_cycles.md", "| L |", "FPGA board: cycles of a one-page running-mean query versus "
                             "lookback L (t_dev from the command to the end of processing, 50 MHz)."),
                            ("X45_rtl_staggered_L1.md", "| signal", "Full-SoC RTL simulation, three state slots, L = 1: whole "
                             "requests on the three-slot path against the reference model; one-page requests on the keep-bit path."),
                            ("X45_rtl_staggered_L2.md", "| signal", "Full-SoC RTL simulation, three state slots, L = 2."),
                            ("board_v3/X45_board_staggered_L1.md", "| signal", "FPGA board, three state slots, L = 1."),
                            ("board_v3/X45_board_staggered_L2.md", "| signal", "FPGA board, three state slots, L = 2."),
                            ("board_v3/X45c_cycles.md", "| L |", "FPGA board: cycles of contiguous queries from page 8, three "
                             "state slots against the keep bit (q = 1 always takes the keep-bit path).")):
        if (ROOT / "results" / path).exists():
            parts.append(ST.md_table(path, head, cap))
    import re
    body = "\n".join(p for p in parts if p)
    body = "\n".join(ln for ln in body.splitlines() if not re.fullmatch(r"\s*-+\s*(&\s*-+\s*)*\\\\\s*", ln))   # second-table separators
    OUT.write_text("% generated by host/exp2/supp_v4.py from results/*.md; do not edit\n" + body)
    print(f"wrote {OUT} ({len(parts)} tables)")


if __name__ == "__main__":
    main()
