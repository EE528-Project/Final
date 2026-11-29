"""X15d (post hoc, revision round 1): where page-locality saves energy, firmware vs accelerator, fixed per-query costs,
leakage, and the daily significance (answers R-emb W1-W3). Inputs: results/X15_energy.csv (datasheet model, SPI-2KB
NAND, 4 KB logical page), results/T2_bench_page.md (SoC simulation), results/T3_estimates.md (Cortex-M4 estimate),
results/X9_accel_yosys_generic.txt (gate count). Estimates only; nothing here was measured on the board.

    python host/exp2/x15d.py      # -> results/X15d_posthoc.md
"""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RES = ROOT / "results"
EC = 156e-12                       # J per core cycle (Cortex-M4-class MCU, X15 model)
P = 2048


def main():
    e = pd.read_csv(RES / "X15_energy.csv")
    e = e[(e.N == 4096) & (e.Q == 64) & (e.q == 1)]
    loc = e[e.radio == "local"].set_index("method")
    ble = e[e.radio == "BLE"].set_index("method")
    f_p, f_rm = loc.loc["PL1", "flash_uJ"], loc.loc["D2w", "flash_uJ"]          # flash reads of an exact 1-page query
    radio = ble.loc["PL1", "total_uJ"] - loc.loc["PL1", "total_uJ"]
    acc = 2998 * EC * 1e6                                                       # core share per page, accelerator
    # Cortex-M4 compiled C (T3): PACT 209-268 k, running mean 156-199 k cycles per page
    fw_p, fw_rm = (209e3 * EC * 1e6, 268e3 * EC * 1e6), (156e3 * EC * 1e6, 199e3 * EC * 1e6)
    fw_p_all = (121e3 * EC * 1e6, fw_p[1])          # incl. the hand-written dual-MAC filter (as Fig. 4 and Table II)
    # firmware statistics with the FIR offloaded to an MCU filter unit (FMAC / LEA class): residual 24-26, block sums
    # 5-7, event scan 9-19, copy 1 cycles per sample (T3 hot loops)
    stats = (P * (24 + 5 + 9 + 1) * EC * 1e6, P * (26 + 7 + 19 + 1) * EC * 1e6)
    # accelerator dynamic energy, ASIC estimate: logic 0.02-0.2 uJ (T3) + flip-flop clocking 7,718 FF x 5-20 fJ x 3,122 cycles
    ff = 3472 + 1387 + 1856 + 32 + 934 + 17 + 20
    clk = (ff * 5e-15 * 3122 * 1e6, ff * 20e-15 * 3122 * 1e6)
    acc_asic = (0.02 + clk[0], 0.2 + clk[1])

    rows = [("Accelerator (core share, SoC sim.)", f_p + acc, f_rm + 3 * acc),
            ("Firmware, Cortex-M4 (est.; PACT 121-268 k cycles incl. a dual-MAC filter)", (f_p + fw_p_all[0], f_p + fw_p_all[1]),
             (f_rm + 3 * fw_rm[0], f_rm + 3 * fw_rm[1]))]
    sv_acc = (f_rm + 3 * acc) - (f_p + acc)
    sv_fw = ((f_rm + 3 * fw_rm[0]) - (f_p + fw_p_all[1]), (f_rm + 3 * fw_rm[1]) - (f_p + fw_p_all[0]))

    pages_day_ecg = 360 * 86400 / P
    write_page = 2 * (20.6 + P * 2 * 0.95e-3 / 2)                              # two 2 KB programs + data in, uJ (T3)
    day_ecg = pages_day_ecg * write_page * 1e-6                                 # J / day of flash writes
    L = ["# X15d (post hoc): where page-locality saves energy (2026-11-29; estimates, not measurements)", "",
         "Exact 1-page query on SPI-2KB NAND (4 KB logical page = two 2 KB physical pages). Page-local = PACT with the",
         "buffer (1 page + the 15-sample history read); stateful = running mean with L = 2 warm-up pages (exact, X6b).", "",
         "## 1. Firmware vs accelerator (no radio), uJ per query", "",
         "| compute | page-local (PACT) | stateful (running mean, L = 2) | saving from page-locality |", "|---|---|---|---|",
         f"| {rows[0][0]} | {rows[0][1]:.1f} | {rows[0][2]:.1f} | {sv_acc:.1f} |",
         f"| {rows[1][0]} | {rows[1][1][0]:.0f}-{rows[1][1][1]:.0f} | {rows[1][2][0]:.0f}-{rows[1][2][1]:.0f} | {sv_fw[0]:.0f}-{sv_fw[1]:.0f} |",
         "", f"Flash reads: page-local {f_p:.1f} uJ, stateful {f_rm:.1f} uJ. The stateful detector must also filter and update its",
         "state over the warm-up pages, so in firmware page-locality saves more than with the accelerator. Table III of the",
         "letter charges the running mean the accelerator's compute per page (a running-mean accelerator, not built).", "",
         "## 2. What the accelerator adds over an MCU filter unit, uJ per page", "",
         f"- firmware statistics after an FMAC / LEA-class FIR unit (Cortex-M4 est.): {stats[0]:.1f}-{stats[1]:.1f} (FIR unit energy not counted)",
         f"- accelerator, core share (SoC sim.): {acc:.2f}; accelerator dynamic energy, ASIC est. incl. {ff:,} flip-flops clocked "
         f"for 3,122 cycles: {acc_asic[0]:.2f}-{acc_asic[1]:.2f}", "",
         "## 3. Fixed per-query costs (BLE), saving of an exact 1-page query as a share of the stateful query", "",
         "| fixed cost per query (wake-up, connection event; assumed) | share saved |", "|---|---|"]
    base = loc.loc["D2w", "total_uJ"] + radio
    for fx in (0, 20, 100):
        L.append(f"| {fx} uJ | {100 * sv_acc / (base + fx):.1f} % |")
    L += ["", f"Radio for one page's events: {radio:.1f} uJ (BLE 14.4 nJ/bit, no protocol overhead).", "",
          "## 4. Daily significance and leakage", "",
          f"- 360 Hz ECG node: {pages_day_ecg:,.0f} pages / day x {write_page:.1f} uJ = {day_ecg:.2f} J / day of flash writes "
          "(a lower bound on the node's daily energy)",
          f"- saving with the accelerator: {sv_acc:.1f} uJ per query -> 1 % of the flash-write energy at "
          f"{0.01 * day_ecg / (sv_acc * 1e-6):.0f} queries / day; in firmware ({sv_fw[0]:.0f}-{sv_fw[1]:.0f} uJ) at "
          f"{0.01 * day_ecg / (sv_fw[1] * 1e-6):.0f}-{0.01 * day_ecg / (sv_fw[0] * 1e-6):.0f} queries / day",
          f"- leakage: every 1 uW left on costs 86.4 mJ / day, the saving of {86.4e-3 / (sv_acc * 1e-6):,.0f} one-page queries; "
          "the accelerator and its 4 KB buffer must be power-gated between queries (wake-up cost goes into the fixed cost above)",
          f"- reads per exact 1-page query: page-local 1 page + one history read; stateful 3 pages", ""]
    # 5. long scans (q = 64, per page) and re-scans of a 4,096-page archive (revision round 2)
    e64 = pd.read_csv(RES / "X15_energy.csv")
    e64 = e64[(e64.N == 4096) & (e64.Q == 64) & (e64.q == 64) & (e64.radio == "local")].set_index("method")
    fpg = e64.loc["PL1", "flash_uJ"] / 64
    awake = 8621 * EC * 1e6
    r = lambda c: (c[0] / fpg, c[1] / fpg)
    L += ["## 5. Long scans: detection energy relative to the flash read of a page (q = 64)", "",
          f"Flash read per page (page-local, history read amortized): {fpg:.2f} uJ.", "",
          "| detection | uJ per page | relative to the read |", "|---|---|---|",
          f"| PACT firmware, Cortex-M4 compiled C | {fw_p[0]:.1f}-{fw_p[1]:.1f} | {r(fw_p)[0]:.1f}-{r(fw_p)[1]:.1f}x |",
          f"| PACT firmware, Cortex-M4 hand-written dual-MAC filter (121-160 k cycles) | {121e3 * EC * 1e6:.1f}-{160e3 * EC * 1e6:.1f} | "
          f"{121e3 * EC * 1e6 / fpg:.1f}-{160e3 * EC * 1e6 / fpg:.1f}x |",
          f"| running-mean firmware, Cortex-M4 compiled C | {fw_rm[0]:.1f}-{fw_rm[1]:.1f} | {r(fw_rm)[0]:.1f}-{r(fw_rm)[1]:.1f}x |",
          f"| PACT firmware statistics after an FMAC / LEA-class FIR unit | {stats[0]:.1f}-{stats[1]:.1f} | {r(stats)[0]:.1f}-{r(stats)[1]:.1f}x |",
          f"| accelerator, core active (2,998 cycles) | {acc:.2f} | {100 * acc / fpg:.1f} % |",
          f"| accelerator, core awake while polling (8,621 cycles) | {awake:.2f} | {100 * awake / fpg:.1f} % |",
          f"| accelerator own dynamic energy, ASIC est. | {acc_asic[0]:.2f}-{acc_asic[1]:.2f} | {100 * acc_asic[0] / fpg:.1f}-{100 * acc_asic[1] / fpg:.1f} % |", "",
          "Re-scan of a 4,096-page archive after a filter change (flash + detection, no radio), mJ:", ""]
    N = 4096
    mj = lambda c: (N * (fpg + c[0]) * 1e-3, N * (fpg + c[1]) * 1e-3)
    L += [f"- accelerator: {N * (fpg + acc) * 1e-3:.1f} (core active) to {N * (fpg + awake + acc_asic[1]) * 1e-3:.1f} (awake + ASIC upper)",
          f"- firmware PACT: {mj(fw_p)[0]:.0f}-{mj(fw_p)[1]:.0f}; firmware running mean: {mj(fw_rm)[0]:.0f}-{mj(fw_rm)[1]:.0f}; "
          f"firmware PACT after an FIR unit: {mj(stats)[0]:.0f}-{mj(stats)[1]:.0f}", ""]
    # 6. raw-domain sufficient statistics stored at write time (R-emb N7)
    write_b = write_page / 4096                                   # uJ per byte written
    extra = 136 * 4 * write_b
    day = pages_day_ecg * extra * 1e-3
    L += ["## 6. Storing raw-domain sufficient statistics instead (16-tap filter: 136 lag products, 4 B each)", "",
          f"- 544 B per 4 KB page; write energy {write_b * 1e3:.1f} nJ/B -> {extra:.1f} uJ per page; 360 Hz ECG node: {day:.0f} mJ / day",
          f"- equals the page-local saving of {day * 1e-3 / (sv_acc * 1e-6):,.0f} one-page queries per day (accelerator case); "
          "it also supports only squared-deviation statistics", ""]
    # 7. batches of scattered pages (post hoc, 2026-11-30): the per-query overhead L + M + H is paid per contiguous run
    # of requested pages, so m scattered pages cost m one-page queries; one radio connection serves the whole batch
    L += ["", "## 7. A batch of m scattered pages in one request (accelerator; each page is its own run)", "",
          "Array reads: stateful 3m (L = 2 per run), page-local 2m (page + 15-sample history read; m with the history "
          "stored with each page). Energy per requested page, uJ; BLE includes the page's events and a 100 uJ "
          "connection cost shared by the batch.", "",
          "| m | page-local, no radio | stateful, no radio | saved, no radio | saved with BLE (100 uJ / batch) |",
          "|---|---|---|---|---|"]
    pl, st = f_p + acc, f_rm + 3 * acc
    for m in (1, 4, 10, 100):
        sh = 100.0 / m
        L.append(f"| {m} | {pl:.1f} | {st:.1f} | {100 * (st - pl) / st:.0f} % | {100 * (st - pl) / (st + radio + sh):.1f} % |")
    L += ["", f"A contiguous {4}-page query saves {sv_acc:.1f} uJ in all ({100 * sv_acc / (4 * (fpg + acc) + (f_rm - f_p) + 2 * acc + radio * 4 + 100):.1f} % "
          "with BLE and one connection); 4 scattered pages save 4 x that amount.", ""]

    # 8. warm-up L of the accuracy-setting running-mean configurations (X32): one-page query cost versus L
    L += ["", "## 8. Exact one-page query versus the stateful detector's warm-up L (X32: L = 2 for Ts = 512, 8-16 for Ts = 2,048, "
          ">= 32 for Ts = 8,192)", "",
          "| L | stateful page reads | stateful, accelerator uJ | page-local uJ | saved (no radio) | saved with BLE | stateful, firmware uJ (Cortex-M4) |",
          "|---|---|---|---|---|---|---|"]
    rd_page = (f_rm - f_p + fpg) / 3 if False else None
    page_read = (f_rm) / 3.0                                     # one 4 KB page read in the stateful query (datasheet model)
    for Lw in (2, 4, 8, 16, 32):
        st_acc = (1 + Lw) * (page_read + acc)
        st_fw = ((1 + Lw) * (page_read + fw_rm[0]), (1 + Lw) * (page_read + fw_rm[1]))
        L.append(f"| {Lw} | {1 + Lw} | {st_acc:.1f} | {f_p + acc:.1f} | {100 * (1 - (f_p + acc) / st_acc):.0f} % | "
                 f"{100 * (st_acc - (f_p + acc)) / (st_acc + radio):.0f} % | {st_fw[0]:.0f}-{st_fw[1]:.0f} |")

    (RES / "X15d_posthoc.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
