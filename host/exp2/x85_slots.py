"""X85 (SPEC/experiments.md X85, fixed before running): area and timing of isp_accel for m = 1-4 state slots
(out-of-context Vivado builds, three place directives) and the reads-per-query table of the programmable stagger.

    python3 -P host/exp2/x85_slots.py   # parses hw/vivado/reports_ooc_slots/m*/ -> results/X85_slots_pareto.md
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))

import math
import re

from x52 import ROOT  # noqa: E402

RD = ROOT / "hw" / "vivado" / "reports_ooc_slots"
DIRS = ["Default", "ExtraNetDelay_high", "AltSpreadLogic_high"]


def util(path):
    t = path.read_text()
    g = lambda pat: int(re.search(pat, t).group(1).replace(",", "")) if re.search(pat, t) else -1
    return dict(lut=g(r"\|\s*Slice LUTs\*?\s*\|\s*([\d,]+)"), ff=g(r"\|\s*Slice Registers\s*\|\s*([\d,]+)"),
                dsp=g(r"\|\s*DSPs\s*\|\s*([\d,]+)"), bram=float(re.search(r"\|\s*Block RAM Tile\s*\|\s*([\d.]+)", t).group(1))
                if re.search(r"\|\s*Block RAM Tile\s*\|\s*([\d.]+)", t) else -1)


def wns(path):
    t = path.read_text()
    m = re.search(r"WNS\(ns\)\s+TNS\(ns\).*?\n\s*-+.*?\n\s*([-\d.]+)", t, re.S)
    return float(m.group(1)) if m else float("nan")


def reads(m, L, q=1):
    if m == 1:
        return q * (L + 1)
    if m == 4 and L > 3:
        return None                        # no no-load value in the 2-bit LOAD field
    s = max(1, math.ceil(L / (m - 1)))
    return q + L + s - 1


def main():
    rows = {}
    for m in (1, 2, 3, 4):
        d = RD / f"m{m}"
        if not (d / "util_synth.rpt").exists():
            continue
        u = util(d / "util_synth.rpt")
        w = [wns(d / f"timing_{x}.rpt") for x in DIRS if (d / f"timing_{x}.rpt").exists()]
        rows[m] = dict(u, wns=w)
    L = ["# X85: state slots m = 1-4, isp_accel out-of-context on XC7A100T at 50 MHz, and reads per query (2026-12-01)", "",
         "| slots m | LUT | FF | DSP | BRAM | WNS (ns), three place directives | LUT per extra slot |", "|---|---|---|---|---|---|---|"]
    prev = None
    for m, r in rows.items():
        inc = "" if prev is None else f"{(r['lut'] - rows[prev]['lut']) / (m - prev):+.0f}"
        L.append(f"| {m} | {r['lut']} | {r['ff']} | {r['dsp']} | {r['bram']} | " + ", ".join(f"{x:.2f}" for x in r["wns"]) + f" | {inc} |")
        prev = m
    L += ["", "Reads for one contiguous query of q pages (worst case), programmable stagger s = max(1, ceil(L/(m-1))); m = 1 is the keep-bit path:", "",
          "| L | " + " | ".join(f"m = {m}" for m in (1, 2, 3, 4)) + " |", "|---|---|---|---|---|"]
    for Lb in range(1, 7):
        cells = []
        for m in (1, 2, 3, 4):
            r1 = reads(m, Lb, 1)
            r64 = reads(m, Lb, 64)
            cells.append("-" if r1 is None else f"{r1} / {r64}")
        L.append(f"| {Lb} | " + " | ".join(cells) + " |")
    L += ["", "(cells: q = 1 / q = 64)"]
    luts = [rows[m]["lut"] for m in sorted(rows)]
    if len(luts) >= 3:
        incs = [luts[i + 1] - luts[i] for i in range(len(luts) - 1)]
        p1 = max(incs[1:]) <= 1.3 * min(incs[1:]) and min(incs[1:]) >= 0.7 * max(incs[1:]) if len(incs) > 1 else False
        p2 = all(min(r["wns"]) >= 0 for r in rows.values() if r["wns"])
        L += ["", f"P1 (LUT nearly linear in m for m >= 2, increments within +-30 %): {'met' if p1 else 'not met'} (increments {incs});",
              f"P2 (all builds meet 50 MHz, WNS >= 0): {'met' if p2 else 'not met'};",
              "P3 (Pareto): see the two tables — for a given L, m = 2 reads more and costs less area than m = 3."]
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X85_slots_pareto.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
