"""X15b (post-hoc, 2026-11-29): flash and node energy of an exact 1-page query for the CURRENT 3-pass hardware.

X15 (rules 667476d) named its PL1 row "current HW" but priced each page with one read (2 tR + 4,096 B output for
SPI-2KB), i.e., a page-local detector that reads each page once (1 pass + 4 KB SRAM buffer). The current PACT
hardware re-reads the page register three times; on a chip whose page register is smaller than the 4 KB window
it must reload the array (X3). This script prices the current design per chip with X3's model. Post-hoc: it does
not replace the X15 verdict, it corrects the label.

    cd host && python exp2/x15b.py      # -> results/X15b_posthoc.md
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))

import math
from pathlib import Path

import pandas as pd

import x3  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
LP = 4096                 # logical page = detection window (2,048 int16 samples)
HIST_B = 30               # 16-tap filter history (15 samples)


def main():
    d = pd.read_csv(ROOT / "results" / "X2_energy.csv")
    d = d[(d.Q == 1) & (d.method == "PACT HW")]
    radio, comp = d.radio_uJ.mean() * 1e-6, d.compute_uJ.mean() * 1e-6
    L = ["# X15b (post-hoc): exact 1-page query, current 3-pass hardware vs one read per page", "",
         "X15's PL1 ('current HW') was priced as one read per page. The current PACT hardware makes 3 passes over the page "
         "register; with a register smaller than the 4 KB window it reloads the array (X3 model). Energies in uJ; "
         "g = node-energy saving vs running mean + 2 warm-up pages (same compute and radio for all; X2 energy values).", "",
         "| chip | page register (B) | 3-pass (current HW) + H | 1 pass + 4 KB buffer + H | self-contained, 1 pass | "
         "running mean + 2 warm-up | g 3-pass local / BLE | g 1-pass local / BLE |",
         "|---|---|---|---|---|---|---|---|"]
    for name, ch in x3.CHIPS.items():
        U = ch["planes"] * ch["Pc"]

        def run(passes, buf):
            r, o, b = x3.simulate(ch, LP, 0, LP, passes, buf)
            return r * ch["E_tR"] + o * ch["e_o"] + b * x3.E_SRAM

        H = ch["planes"] * ch["E_tR"] + HIST_B * ch["e_o"]
        p3, p1, p0 = run(3, False) + H, run(3, True) + H, run(3, True)
        rw = ch["planes"] * math.ceil(3 * LP / U) * ch["E_tR"] + 3 * LP * ch["e_o"]
        g = lambda a, rr: 1 - (a + comp + rr) / (rw + comp + rr)
        L.append(f"| {name} | {U} | {p3*1e6:.1f} | {p1*1e6:.1f} | {p0*1e6:.1f} | {rw*1e6:.1f} | "
                 f"{100*g(p3, 0):+.0f} % / {100*g(p3, radio):+.0f} % | {100*g(p1, 0):+.0f} % / {100*g(p1, radio):+.0f} % |")
    L += ["", "Reading: the energy gain of page-locality needs one read per page: a 4 KB SRAM buffer, or a page register "
          "that holds the whole window. On the 2 KB-register SPI NAND used by X15, the current 3-pass design is slightly "
          "worse than a running mean with warm-up.", ""]
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X15b_posthoc.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
