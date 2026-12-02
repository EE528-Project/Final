"""X80 (SPEC/experiments.md X80, analysis fixed before computing): one workload, the night archive of a BirdVox-like
recorder (24 kHz, 10 h), read-path bottleneck and service levels. All inputs are earlier measurements or datasheet values.

    cd host && python3 -P exp2/x80.py   # -> results/X80_birdvox_service.md
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))

from x52 import ROOT  # noqa: E402

FS, HOURS, P = 24000, 10, 2048
PAGES = FS * 3600 * HOURS // P                        # 421,875
FLASH = {"quad SPI 104 MHz": ((129e-6, 199e-6), (9.7e-6, 16.4e-6)),     # results/X64_energy_sources.md
         "quad SPI 32 MHz": ((306e-6, 376e-6), (23e-6, 31e-6))}
COMPUTE = {"firmware, SoC RV32IM 50 MHz (measured)": ((465782 / 50e6,) * 2, (72.7e-6,) * 2),   # results/T2_bench_page.md
           "firmware, Cortex-M4 64 MHz (estimate)": ((156e3 / 64e6, 199e3 / 64e6), (24e-6, 31e-6)),  # results/T3_estimates.md
           # 12/2 (J10 review): the optimized Cortex-M4 bound of X83 (61-94 k cycles per page, unrolled FIR, with / without
           # SIMD; static bound from instruction timings) at the same 156 pJ per cycle - the fair firmware baseline
           "firmware, Cortex-M4 64 MHz, optimized (static bound)": ((61e3 / 64e6, 94e3 / 64e6), (61e3 * 156e-12, 94e3 * 156e-12)),
           # 12/1 correction (J9 review): running-mean board cycles per page of a 32-page query (page-local / backward start;
           # Table IV), not PACT's 8,601 of T2. Energy: (a) 45 nm datapath estimate 0.25 uJ + waiting core 0.94 uJ;
           # (b) sky130 post-layout power from simulated activity (X90, 76.0 mW) while busy, clock gated while waiting
           "accelerator, running mean, board cycles; 45 nm estimate": ((6079 / 50e6, 7146 / 50e6), (1.19e-6, 1.19e-6)),
           "accelerator, running mean, board cycles; sky130 (X90), gated idle": ((6079 / 50e6, 7146 / 50e6),
                                                                          (76.0e-3 * 6079 / 50e6 + 0.94e-6,
                                                                           76.0e-3 * 7146 / 50e6 + 0.94e-6))}
P_ACC, P_IDLE = 76.0e-3, 60.4e-3                      # X90 parallel build: busy total, activity-independent part (seq + clock + macro)
BYTES_FRAC = 0.008                                    # natural BirdVox bytes, 0.8 % of raw (X71)
E_BIT, GOODPUT = 21.4e-9, 702.8e3                     # BLE with DLE (X64 sources)
DAY_J = 27000 / 365                                   # battery budget per day (x64_params)


def rng(a, b, f="{:.1f}"):
    return f.format(a) if abs(a - b) < 1e-12 * max(1, abs(a)) else f"{f.format(a)}–{f.format(b)}"


def main():
    rad_t = PAGES * P * 2 * 8 * BYTES_FRAC / GOODPUT
    rad_e = PAGES * P * 2 * 8 * BYTES_FRAC * E_BIT
    raw_t = PAGES * P * 2 * 8 / GOODPUT
    raw_e = PAGES * P * 2 * 8 * E_BIT
    L = ["# X80: BirdVox-like recorder night archive, read-path bottleneck and service levels (2026-12-01, analysis)", "",
         f"Workload: {FS // 1000} kHz, {HOURS} h = {PAGES:,} pages of 4 KB ({PAGES * 4096 / 1e9:.2f} GB). Radio: BLE with DLE, "
         f"{E_BIT * 1e9:.1f} nJ/bit, {GOODPUT / 1e3:.0f} kbit/s goodput.", "",
         "## Per page", "", "| part | time (µs) | energy (µJ) |", "|---|---|---|"]
    for k, ((t0, t1), (e0, e1)) in {**FLASH, **COMPUTE}.items():
        L.append(f"| {k} | {rng(t0 * 1e6, t1 * 1e6, '{:.0f}')} | {rng(e0 * 1e6, e1 * 1e6)} |")
    L.append(f"| radio, detected events only ({BYTES_FRAC * 100:.1f} % of raw) | {rad_t / PAGES * 1e6:.0f} | {rad_e / PAGES * 1e6:.1f} |")
    L.append(f"| radio, raw page | {raw_t / PAGES * 1e6:.0f} | {raw_e / PAGES * 1e6:.0f} |")
    W_UJ = (48.1e-6, 188.1e-6)                        # 4 KB page write, typical / maximum (X64b)
    rec_e = (PAGES * W_UJ[0], PAGES * W_UJ[1])
    L += ["", f"Recording itself (12/2, J11): writing the night's pages costs {rec_e[0]:.1f} J typical ({100 * rec_e[0] / DAY_J:.0f} % "
          f"of the {DAY_J:.0f} J daily budget; {rec_e[1]:.0f} J at the maximum write energy), before any query. The scan shares "
          "below are of the whole daily budget and leave recording, sensing and sleep out."]
    L += ["", "## Q1: whole-night scan", "",
          f"Raw upload instead: {raw_t / 3600:.1f} h of radio time and {raw_e:.0f} J ({raw_e / DAY_J:.1f} days of the battery budget).", "",
          "| flash | compute | scan time, pipelined (min) | bottleneck | energy (J) | share of the daily budget |", "|---|---|---|---|---|---|"]
    for fk, ((ft0, ft1), (fe0, fe1)) in FLASH.items():
        for ck, ((ct0, ct1), (ce0, ce1)) in COMPUTE.items():
            t0 = PAGES * max(ft0, ct0) / 60
            t1 = PAGES * max(ft1, ct1) / 60
            bott = "compute" if ct0 > ft1 else ("flash" if ft0 > ct1 else "both")
            ratio = f" ({ct0 / ft1:.0f}–{ct1 / ft0:.0f}x flash)" if bott == "compute" else f" (compute {ct1 / ft0:.2f}x flash at most)"
            e0 = PAGES * (fe0 + ce0) + rad_e
            e1 = PAGES * (fe1 + ce1) + rad_e
            L.append(f"| {fk} | {ck} | {rng(t0, t1)} | {bott}{ratio} | {rng(e0, e1)} | {rng(100 * e0 / DAY_J, 100 * e1 / DAY_J, '{:.0f}')} % |")
    L += ["", "Ungated clock (X90 design as built): while the accelerator waits for a slower read it still draws the "
          f"activity-independent {P_IDLE * 1e3:.1f} mW, so per page it costs " +
          ", ".join(f"{(P_ACC * 6079 / 50e6 + P_IDLE * max(0.0, ft - 6079 / 50e6)) * 1e6:.1f}" for ft in (129e-6, 199e-6, 306e-6, 376e-6)) +
          " uJ (page-local, + 0.94 uJ core) at reads of 129 / 199 / 306 / 376 us."]
    (mt0, mt1), _ = COMPUTE["firmware, Cortex-M4 64 MHz, optimized (static bound)"]
    (at0, at1), _ = COMPUTE["accelerator, running mean, board cycles; sky130 (X90), gated idle"]
    allf = [t for (tt, _) in FLASH.values() for t in tt]
    sp = {fk: (max(mt0, ft0) / max(at1, ft1), max(mt1, ft1) / max(at0, ft0)) for fk, ((ft0, ft1), _) in FLASH.items()}
    L += ["", f"Ratios (12/2, J15): optimized Cortex-M4 bound / flash page read {mt0 / max(allf):.1f}-{mt1 / min(allf):.1f}; "
          "night-scan speed-up of the datapath over that bound: " +
          "; ".join(f"{fk} {a:.1f}-{b:.1f}" for fk, (a, b) in sp.items()) + " (opposite extremes paired)."]
    L += ["", f"Radio stage (reported in addition to the rule's pipelined time): sending the detected events takes {rad_t / 60:.1f} min "
          f"for the night ({rad_t / PAGES * 1e6:.0f} µs per page), longer than the accelerated flash-bound scan; after acceleration the "
          "radio, not the read path, sets the scan time unless the events are kept on the node until requested."]
    L += ["", "## Q2: point queries (extra reads of lookback; quad SPI 104 MHz, accelerator, sky130 gated idle)", "",
          "| query | L = 0 time (ms) / energy (µJ) | L = 2 (three slots) | L = 2 extra |", "|---|---|---|---|"]
    (ft0, ft1), (fe0, fe1) = FLASH["quad SPI 104 MHz"]
    (ct, _), (ce, _) = COMPUTE["accelerator, running mean, board cycles; sky130 (X90), gated idle"]
    for name, q in (("one page (85 ms of audio)", 1), ("one minute (703 pages)", 703), ("one hour (42,188 pages)", 42188)):
        def cost(Lb):
            n = q + Lb
            return n * max(ft1, ct) * 1e3, n * (fe1 + ce) * 1e6
        a, b = cost(0), cost(2)
        L.append(f"| {name} | {a[0]:.2f} / {a[1]:.0f} | {b[0]:.2f} / {b[1]:.0f} | {100 * (b[1] - a[1]) / a[1]:.1f} % |")
    L += ["", "## Accuracy on this workload (registered tests, BirdVox, X55 / X62)", "",
          "At ten times the true-event bytes, page-local detection finds 0.22 / 0.21 (of calls) against 0.41 / 0.34 for the "
          "stateful detector and 0.45 / 0.38 for two pages of lookback: a page-local morning report misses about half of the calls "
          "the stateful detector finds, at the same bytes."]
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X80_birdvox_service.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
