"""X15c (post-hoc, 2026-11-29): exact-query node energy of the v3 hardware (one flash read per page via the page
buffer), including the buffer's SRAM energy, against running-mean baselines with 1 and 2 warm-up pages.

Answers two reviewer requests from gate D1: (1) price the design the paper presents, (2) report the sensitivity to
the baseline's warm-up length L (X6b: a running mean is exact at L = 2; L = 1 differs on 81 of 13,109 pages).
Same datasheet values as X15 (SPI-2KB NAND, W25N01GV program, BLE, measured compute). Archive 4,096 pages,
64 queries per filter change, uniform random query starts (seed 0).

    cd host && python exp2/x15c.py      # -> results/X15c_v3.md
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))

import numpy as np

import x15  # noqa: E402
import x3   # noqa: E402

N, QN = 4096, 64
SRAM_B = 4096 * 3          # buffer: written once, read twice per page (X3 accounting)


def main():
    radio, comp = x15.per_page_radio_compute()
    rng = np.random.default_rng(0)
    L = ["# X15c (post-hoc): v3 hardware (one read per page) vs running mean with L = 1 and L = 2 warm-up pages", "",
         "Datasheet model of X15 (SPI-2KB NAND). v3 = 1 pass + 4 KB buffer (SRAM energy included) + filter-history read H. "
         "Running mean with L = 2 is exact (X6b); with L = 1 it differs from the whole-log answer on 81 of 13,109 pages (0.6 %). "
         "Node energy per query in uJ; g = saving of v3.", "",
         "| q (pages) | radio | v3 HW | running mean L = 2 (exact) | running mean L = 1 (0.6 % pages differ) | g vs L = 2 | g vs L = 1 |",
         "|---|---|---|---|---|---|---|"]
    for q in (1, 4, 16, 64):
        starts = rng.integers(0, N - q + 1, size=1024)
        v3 = x15.e_lp(q) + np.mean([x15.e_hist(s) for s in starts]) + q * SRAM_B * x3.E_SRAM
        r2 = np.mean([x15.e_lp(q + min(2, s)) for s in starts])
        r1 = np.mean([x15.e_lp(q + min(1, s)) for s in starts])
        for rname, rr in (("none", 0.0), ("BLE", radio)):
            t = lambda f, pages: f + rr * q + comp * pages
            tv, t2, t1 = t(v3, q), t(r2, q + 2), t(r1, q + 1)
            L.append(f"| {q} | {rname} | {tv*1e6:.1f} | {t2*1e6:.1f} | {t1*1e6:.1f} | {100*(1-tv/t2):.0f} % | {100*(1-tv/t1):.0f} % |")
    L += ["", "Buffer SRAM energy per page: 4,096 B x 3 x 1.25 pJ/B = 15 nJ (0.1 % of a page read).", ""]
    txt = "\n".join(L) + "\n"
    (x15.ROOT / "results" / "X15c_v3.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
