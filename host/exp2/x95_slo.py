"""X95 (SPEC/experiments.md X95, fixed before computing): SLO analysis - re-query throughput (from R1), session
sensitivity and point-query latency, from the corrected X80 inputs (no new measurement).

    cd host && python3 -P exp2/x95_slo.py   # -> results/X95_slo.md
"""
import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))

import x80  # noqa: E402
from x52 import ROOT  # noqa: E402

T_AVAIL_H = 24 - x80.HOURS                    # hours a day the node is not recording
SHARES = (0.10, 0.20, 0.40)                   # share of the daily budget available for queries (0.20 primary)
SESS_MIN = (1, 5, 15, 30)
DESIGNS = {"firmware RV32IM (meas.)": "firmware, SoC RV32IM 50 MHz (measured)",
           "firmware Cortex-M4 (est.)": "firmware, Cortex-M4 64 MHz (estimate)",
           "firmware Cortex-M4, optimized bound": "firmware, Cortex-M4 64 MHz, optimized (static bound)",
           "datapath, 45 nm estimate": "accelerator, running mean, board cycles; 45 nm estimate",
           "datapath, sky130 post-layout": "accelerator, running mean, board cycles; sky130 (X90), gated idle"}
# one-page query compute time (s): firmware per page; datapath board one-page cycles (Table IV: L=0 8,951, L=2 16,430)
POINT = {"firmware RV32IM (meas.)": (465782 / 50e6, 3 * 465782 / 50e6),
         "firmware Cortex-M4 (est.)": (199e3 / 64e6, 3 * 199e3 / 64e6),
         "firmware Cortex-M4, optimized bound": (94e3 / 64e6, 3 * 94e3 / 64e6),
         "datapath, 45 nm estimate": (8951 / 50e6, 16430 / 50e6),
         "datapath, sky130 post-layout": (8951 / 50e6, 16430 / 50e6)}


def rng(a, b, f="{:.0f}"):
    return f.format(a) if abs(a - b) < 1e-9 * max(1.0, abs(a)) else f"{f.format(min(a, b))}-{f.format(max(a, b))}"


def main():
    P = x80.PAGES
    rad_e = P * x80.P * 2 * 8 * x80.BYTES_FRAC * x80.E_BIT
    L = ["# X95: SLO analysis - re-query throughput, sessions, point queries (2026-12-02)", "",
         f"Night archive: {P:,} pages (10 h at 24 kHz). Scan time = pages x max(flash read, processing) (pipelined). Nodes "
         f"record 10 h a day, so {T_AVAIL_H} h remain for queries. Energy per scan from the corrected X80 inputs (flash + "
         f"processing + sending the detected events, {rad_e:.1f} J). Daily budget {x80.DAY_J:.0f} J.", ""]
    out = {}
    for fk, ((ft0, ft1), (fe0, fe1)) in x80.FLASH.items():
        L += [f"## Flash: {fk}", "",
              "| design | scan time (min) | re-queries a day, time-limited | energy per scan (J) | re-queries a day, "
              "energy-limited at 10 / 20 / 40 % of the budget | sessions met (1 / 5 / 15 / 30 min) |",
              "|---|---|---|---|---|---|"]
        for name, key in DESIGNS.items():
            (ct0, ct1), (ce0, ce1) = x80.COMPUTE[key]
            ts0, ts1 = P * max(ft0, ct0), P * max(ft1, ct1)
            e0, e1 = P * (fe0 + ce0) + rad_e, P * (fe1 + ce1) + rad_e
            nq0, nq1 = T_AVAIL_H * 3600 / ts1, T_AVAIL_H * 3600 / ts0
            ne = [(sh * x80.DAY_J / e1, sh * x80.DAY_J / e0) for sh in SHARES]
            sess = ["yes" if ts1 <= m * 60 else ("partly" if ts0 <= m * 60 else "no") for m in SESS_MIN]
            out[(fk, name)] = dict(ts=(ts0, ts1), nq=(nq0, nq1), e=(e0, e1), ne20=ne[1])
            L.append(f"| {name} | {rng(ts0 / 60, ts1 / 60, '{:.1f}')} | {rng(nq0, nq1)} | {rng(e0, e1, '{:.1f}')} | "
                     + " / ".join(rng(a, b, '{:.1f}') for a, b in ne) + f" | {' / '.join(sess)} |")
        L.append("")
    L += ["## Point queries (one page; with two pages of lookback), quad SPI 104 MHz", "",
          "| design | one page, L = 0 (ms) | one page, L = 2 (ms) |", "|---|---|---|"]
    ft = x80.FLASH["quad SPI 104 MHz"][0][1]
    for name, (c0, c2) in POINT.items():
        L.append(f"| {name} | {(ft + c0) * 1e3:.2f} | {(3 * ft + c2) * 1e3:.2f} |")
    fk = "quad SPI 104 MHz"
    m4, acc = out[(fk, "firmware Cortex-M4 (est.)")], out[(fk, "datapath, sky130 post-layout")]
    rv = out[(fk, "firmware RV32IM (meas.)")]
    r_e = (acc["ne20"][0] / m4["ne20"][0], acc["ne20"][1] / m4["ne20"][1])
    L += ["", "## Against the predictions (fixed in SPEC/experiments.md X95; quad SPI 104 MHz unless noted)", "",
          f"- re-queries a day, time-limited: RV32 {rng(*rv['nq'])} (predicted about 13), Cortex-M4 {rng(*m4['nq'])} "
          f"(predicted 38-49), datapath {rng(*acc['nq'])} (predicted >= 300)",
          f"- energy-limited re-queries at 20 % of the budget, datapath (sky130) / Cortex-M4: {rng(*r_e, '{:.2f}')} "
          "(predicted 1.3-1.7)",
          "- sessions and point queries: see the tables (predicted: firmware RV32 meets no session, Cortex-M4 only 30 min, "
          "datapath 5 min and longer; every design answers a point query within 1 s)",
          "", "Reading: the speed requirement comes from query-time configuration (R1) - each re-configured query rescans "
          "the night - so the service level is the number of re-queries a day and whether one fits a host session, not "
          "point-query latency, which firmware already meets. Energy bounds the number of re-queries about equally for "
          "the post-layout datapath and an optimized Cortex-M4."]
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X95_slo.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
