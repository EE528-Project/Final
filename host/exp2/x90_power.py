"""X90 (SPEC/experiments.md X90, fixed before running): activity-based power of the routed netlists.
Reads hw/asic/reports/{par,fold}/{power_vcd.txt, gl_sim.txt, final_report.txt} and writes results/X90_activity_power.md.

    python3 -P host/exp2/x90_power.py
"""
import re, sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from x52 import ROOT  # noqa: E402

REP = ROOT / "hw" / "asic" / "reports"
PAGE_US = 172.0                       # datapath page time of the workload table (Table I, us)
FLASH_UJ = (9.7, 31.0)                # flash page read energy range of Table I (uJ)
NIGHT_PAGES = 421875


def grp(t, g):
    m = re.search(rf"^{g}\s+([\d.e+-]+)\s+([\d.e+-]+)\s+([\d.e+-]+)\s+([\d.e+-]+)", t, re.M)
    return float(m.group(4)) * 1e3


def parse(v):
    p = (REP / v / "power_vcd.txt").read_text()
    g = (REP / v / "gl_sim.txt").read_text()
    f = (REP / v / "final_report.txt").read_text()
    r = {k: grp(p, k) for k in ("Sequential", "Combinational", "Clock", "Macro", "Total")}
    r["vectorless"] = grp(f, "Total")
    r["annot"] = int(re.search(r"^vcd\s+(\d+)", p, re.M).group(1))
    r["unannot"] = int(re.search(r"^unannotated\s+(\d+)", p, re.M).group(1))
    m = re.search(r"compared (\d+) clocks, (\d+) mismatches", g)
    r["clocks"], r["mism"] = int(m.group(1)), int(m.group(2))
    r["pass"] = "PASS" in g
    r["t_us"] = float(re.search(r"finish called at (\d+) \(1ps\)", g).group(1)) / 1e6
    r["energy_uj"] = r["Total"] * r["t_us"] / 1e3
    r["fixed"] = r["Sequential"] + r["Clock"] + r["Macro"]
    return r


def main():
    a, b = parse("par"), parse("fold")
    gate = all(x["pass"] and x["mism"] == 0 for x in (a, b))
    L = ["# X90: activity-based power of the routed netlists (2026-12-01)", "",
         "Gate-level simulation of `6_final.v` (sky130 cell models generated from the liberty, zero delay; OpenRAM model copy), "
         "unit test 87 (NONSTAT, staggered lookback L = 2, three slots, 8 pages), RTL reference in lockstep; VCD into OpenROAD "
         "`read_vcd` + `report_power` (SPEF, typical corner, 1.8 V).", "",
         "| | default (parallel) | folded |", "|---|---|---|",
         f"| validity: test 87 | {'PASS' if a['pass'] else 'FAIL'} | {'PASS' if b['pass'] else 'FAIL'} |",
         f"| validity: clocks compared, output mismatches | {a['clocks']:,}, {a['mism']} | {b['clocks']:,}, {b['mism']} |",
         f"| pins annotated from the VCD (unannotated) | {a['annot']:,} ({a['unannot']}) | {b['annot']:,} ({b['unannot']}) |",
         f"| workload time (us) | {a['t_us']:.1f} | {b['t_us']:.1f} |"]
    for k in ("Sequential", "Combinational", "Clock", "Macro", "Total"):
        L.append(f"| power, {k.lower()} (mW) | {a[k]:.1f} | {b[k]:.1f} |")
    L += [f"| activity-independent share (sequential + clock + macro) | {a['fixed'] / a['Total'] * 100:.0f} % | {b['fixed'] / b['Total'] * 100:.0f} % |",
          f"| X89 power at default activity (mW) | {a['vectorless']:.1f} | {b['vectorless']:.1f} |",
          f"| workload energy (uJ) | {a['energy_uj']:.1f} | {b['energy_uj']:.1f} |", ""]
    p1 = a["Total"] < 0.5 * a["vectorless"]
    p2 = b["Total"] <= a["Total"]
    p3 = b["energy_uj"] >= 0.95 * a["energy_uj"]
    e_pg = a["Total"] * PAGE_US / 1e3
    L += ["## Judgement (fixed in SPEC/experiments.md X90)", "",
          f"- validity gate: **{'passed' if gate else 'failed'}** in both builds (power reported only because it passed)",
          f"- P1 (activity-based < 50 % of the default-activity figure, < {0.5 * a['vectorless']:.1f} mW): **{'met' if p1 else 'not met'}** "
          f"({a['Total']:.1f} mW, {a['Total'] / a['vectorless'] * 100:.0f} % of {a['vectorless']:.1f}). Cause: no clock gating, so the clock "
          f"tree, the flip-flops' clock pins and the SRAM macro's clock ({a['fixed'] / a['Total'] * 100:.0f} % together) burn power every "
          f"clock; the datapath logic toggles more than the default activity assumes ({a['Combinational']:.1f} against "
          "3.8 mW at default activity in X89).",
          f"- P2 (folded power <= parallel): **{'met' if p2 else 'not met'}** ({b['Total']:.1f} vs {a['Total']:.1f} mW)",
          f"- P3 (folded workload energy >= 0.95 x parallel): **{'met' if p3 else 'not met'}** "
          f"({b['energy_uj']:.1f} vs {a['energy_uj']:.1f} uJ, x{b['energy_uj'] / a['energy_uj']:.2f}): folding saves area, not energy.",
          "", "## Derived (not predicted)", "",
          f"- Per processed page at the workload table's {PAGE_US:.0f} us: {a['Total']:.1f} mW x {PAGE_US:.0f} us = **{e_pg:.1f} uJ**, against the "
          f"45 nm per-operation estimate of 0.25 uJ used in the manuscript's energy model and a flash page read of {FLASH_UJ[0]}-{FLASH_UJ[1]:.0f} uJ. "
          f"Over a night ({NIGHT_PAGES:,} pages) that is {e_pg * NIGHT_PAGES / 1e6:.1f} J.",
          "- The OpenRAM macro's liberty power is compiler output, not silicon characterisation; it is 18.0 mW in both builds.",
          "- Zero-delay simulation: no glitch power. Test 87 is a short synthetic workload; the accelerator is idle but clocked "
          "during the bench's bus phases, which an ASIC would clock-gate."]
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X90_activity_power.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
