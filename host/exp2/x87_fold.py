"""X87 (SPEC/experiments.md X87, fixed before running): folding variant (02 3.6.5) - verification summary, area and
timing of the folded builds against the parallel ones (X85), and the cycle cost.

    python3 -P host/exp2/x87_fold.py   # -> results/X87_folding.md
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))

import x85_slots as X  # noqa: E402
from x52 import ROOT  # noqa: E402

PAR = ROOT / "hw" / "vivado" / "reports_ooc_slots"
FOLD = ROOT / "hw" / "vivado" / "reports_ooc_fold"
CYC = {"parallel": 6844, "folded": 8894}          # bench_page, staggered L = 2, cycles per page read (full-SoC Verilator)


def rows(base):
    out = {}
    for m in (1, 2, 3, 4):
        d = base / f"m{m}"
        if (d / "util_synth.rpt").exists():
            out[m] = dict(X.util(d / "util_synth.rpt"),
                          wns=[X.wns(d / f"timing_{x}.rpt") for x in X.DIRS if (d / f"timing_{x}.rpt").exists()])
    return out


def main():
    p, f = rows(PAR), rows(FOLD)
    L = ["# X87: folding variant (02 3.6.5), verification, area and cycles (2026-12-01)", "",
         "## Verification", "",
         "- default build, accelerator unit regression: 110 PASS, 0 FAIL (`results/X87_unit_default.log`)",
         "- folding build (RM_SLOTS = 3), full-SoC RTL on BirdVox: stagger X84 12 / 12, X84b 12 / 12, X74 four modes 24 / 24 bit-exact, "
         "same event counts as the parallel build (`results/X87_fold_*.log`)", "",
         "## Area and timing (isp_accel out of context, XC7A100T, 50 MHz)", "",
         "| slots m | parallel LUT / FF | folded LUT / FF | LUT saved | folded WNS (ns) |", "|---|---|---|---|---|"]
    for m in (2, 3, 4):
        if m in p and m in f:
            L.append(f"| {m} | {p[m]['lut']} / {p[m]['ff']} | {f[m]['lut']} / {f[m]['ff']} | {p[m]['lut'] - f[m]['lut']:+d} | " +
                     ", ".join(f"{x:.2f}" for x in f[m]["wns"]) + " |")
    if 1 in p:
        L.append(f"| 1 (reference) | {p[1]['lut']} / {p[1]['ff']} | - | - | - |")
    L += ["", "## Cycles (bench_page, staggered lookback L = 2, three slots, full-SoC Verilator)", "",
          f"- parallel: {CYC['parallel']} cycles per page read ({CYC['parallel'] / 50:.0f} us at 50 MHz); folded: {CYC['folded']} "
          f"({CYC['folded'] / 50:.0f} us); +{CYC['folded'] - CYC['parallel']} = the detect pass from 1,024 to 3,072 clocks",
          "- flash read of a 4 KB page: quad SPI 104 MHz 129-199 us, 32 MHz 306-376 us", ""]
    f1 = 3 in p and 3 in f and f[3]["lut"] < p[3]["lut"]
    f2 = bool(f) and all(min(r["wns"]) >= 0 for r in f.values() if r["wns"])
    L += [f"F1 (folded m = 3 smaller than parallel m = 3): {'met' if f1 else 'not met'};",
          f"F2 (50 MHz): {'met' if f2 else 'not met'};",
          "F3: detect pass about m times longer - met (+2,050 cycles); page time below the fastest flash read (129 us) - not met "
          f"({CYC['folded'] / 50:.0f} us): folding keeps R5 only for slower reads (tR 60 us, 199 us; 32 MHz QSPI)."]
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X87_folding.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
