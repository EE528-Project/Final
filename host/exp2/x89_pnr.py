"""X89 (SPEC/experiments.md X89, fixed before running): sky130 place and route of the default and folded 3-slot builds.
Reads hw/asic/reports/{par,fold}/ (copied from the ORFS work dirs) and writes results/X89_sky130_pnr.md.

    python3 -P host/exp2/x89_pnr.py
"""
import re, sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from x52 import ROOT  # noqa: E402

REP = ROOT / "hw" / "asic" / "reports"
X73_LOGIC = 524736.0          # X73 yosys logic area, three slots (small arrays kept as memories)
LOGIC = ("Sequential cell", "Multi-Input combinational cell", "Inverter", "Buffer", "Timing Repair Buffer",
         "Clock buffer", "Clock inverter", "Antenna cell")


def parse(v):
    t = (REP / v / "final_report.txt").read_text()
    r = {"cells": {}}
    for name, cnt, area in re.findall(r"^\s{2}(\w[\w -]*?)\s{2,}(\d+)\s+([\d.]+)\s*$", t, re.M):
        r["cells"][name.strip()] = (int(cnt), float(area))
    r["design"] = float(re.search(r"Design area (\d+)", t).group(1))
    r["die"] = float(re.search(r"die_um2 ([\d.]+)", t).group(1))
    r["wns"] = float(re.search(r"worst slack max ([-\d.]+)", t).group(1))
    r["whs"] = float(re.search(r"worst slack min ([-\d.]+)", t).group(1))
    p = {}
    for g in ("Sequential", "Combinational", "Clock", "Macro", "Total"):
        m = re.search(rf"^{g}\s+([\d.e+-]+)\s+([\d.e+-]+)\s+([\d.e+-]+)\s+([\d.e+-]+)", t, re.M)
        p[g] = float(m.group(4)) * 1e3
    r["power_mw"] = p
    r["leak_uw"] = float(re.search(r"^Total\s+[\d.e+-]+\s+[\d.e+-]+\s+([\d.e+-]+)", t, re.M).group(1)) * 1e6
    r["logic"] = sum(a for k, (c, a) in r["cells"].items() if k in LOGIC)
    r["macro"] = r["cells"].get("Macro", (0, 0.0))[1]
    r["ff"] = r["cells"].get("Sequential cell", (0, 0))[0]
    r["drc"] = int(re.search(r"= (\d+)", (REP / v / "route_drc_count.txt").read_text()).group(1))
    r["psm"] = int((REP / v / "psm_shorts_count.txt").read_text().split()[0])
    return r


def main():
    a, b = parse("par"), parse("fold")
    L = ["# X89: sky130 place and route, default (three parallel slots) and folded builds (2026-12-01)", "",
         "OpenROAD-flow-scripts (docker `openroad/orfs:latest`), sky130hd, 20 ns clock, core utilization 40 %; pbuf on one OpenRAM "
         "macro (`ISP_ASIC_SRAM`, unit regression 110 / 0 with the macro model). Numbers from `6_final.odb` with "
         "`hw/asic/orfs/final_report.tcl` (typical corner, SPEF parasitics, propagated clock).", "",
         "| | default (parallel) | folded | change |", "|---|---|---|---|"]
    def row(name, x, y, fmt="{:,.0f}", rel=True):
        ch = f"{(y - x) / x * 100:+.1f} %" if rel and x else f"{y - x:+.2f}"
        L.append(f"| {name} | {fmt.format(x)} | {fmt.format(y)} | {ch} |")
    row("logic cells (um^2; seq + comb + buffers + antenna)", a["logic"], b["logic"])
    row("SRAM macro (um^2)", a["macro"], b["macro"])
    row("placed design incl. tap cells (um^2)", a["design"], b["design"])
    row("die (um^2)", a["die"], b["die"])
    row("flip-flops (incl. small arrays as flops)", a["ff"], b["ff"])
    row("setup WNS at 20 ns (ns)", a["wns"], b["wns"], "{:.2f}", rel=False)
    row("hold WNS (ns)", a["whs"], b["whs"], "{:.2f}", rel=False)
    row("detailed-route DRC violations", a["drc"], b["drc"], "{:d}", rel=False)
    row("PDN shorts at the macro's met3 ground pins (PSM-0043)", a["psm"], b["psm"], "{:d}", rel=False)
    for g in ("Sequential", "Combinational", "Clock", "Macro", "Total"):
        row(f"power, {g.lower()} (mW, vectorless default activity)", a["power_mw"][g], b["power_mw"][g], "{:.1f}")
    row("leakage (uW)", a["leak_uw"], b["leak_uw"], "{:.1f}")
    q1 = a["wns"] >= 0 and b["wns"] >= 0 and a["drc"] == 0 and b["drc"] == 0
    q2 = abs(a["logic"] - X73_LOGIC) / X73_LOGIC <= 0.30
    q3 = b["logic"] < a["logic"]
    L += ["", "## Judgement (predictions fixed in SPEC/experiments.md X89)", "",
          f"- Q1 (WNS >= 0 at 20 ns, routing DRC 0, both builds): **{'partly met' if q1 else 'not met'}**: timing and signal routing met; "
          f"the layout is **not clean**: the macro straps added for the OpenRAM macro land vias next to its met3 ground pins "
          f"({a['psm']} / {b['psm']} shorts reported by the IR-drop connectivity check, which stops the ORFS report step). "
          "IR drop is not analysed.",
          f"- Q2 (logic within +-30 % of X73's {X73_LOGIC:,.0f} um^2): **{'met' if q2 else 'not met'}** "
          f"({a['logic']:,.0f} um^2, {(a['logic'] - X73_LOGIC) / X73_LOGIC * 100:+.0f} %). Cause: X73 kept the small arrays "
          "(event FIFO, coefficient and location tables) out as memories; here they are flip-flops "
          f"({a['ff']:,} flip-flops against 3,777 in X73), and the flow adds timing-repair and clock buffers.",
          f"- Q3 (folded logic smaller): **{'met' if q3 else 'not met'}** ({(b['logic'] - a['logic']) / a['logic'] * 100:+.1f} %, "
          f"{b['logic'] - a['logic']:+,.0f} um^2); on the FPGA the same change saved 21 % of LUTs (X87).",
          "", "## Reading", "",
          f"- The 4 KB page buffer macro is {a['macro'] / a['design'] * 100:.0f} % of the placed area: the slot family and folding "
          "change the accelerator's silicon area by a few per cent, so the area cost of the state slots is small next to the "
          "page buffer that any replay design needs.",
          "- Power here assumes the default activity on every net and is an upper-style estimate, not a measurement; "
          "an activity-based figure needs simulation activity (X90).",
          "- Post-layout estimate in an open 130 nm PDK with a compiler-generated SRAM macro, not silicon."]
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X89_sky130_pnr.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
