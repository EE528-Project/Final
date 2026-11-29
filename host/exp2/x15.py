"""X15: node energy of exact random-range queries after a front-end re-task; extra reads q + L + M + H
(SPEC/experiments.md X15, rules fixed before results). Datasheet values + X2 energy + X6b; no board measurement.

    cd host && python exp2/x15.py      # -> results/X15_energy.csv, X15_report.md
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))

import math
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
import x3  # noqa: E402

CH = x3.CHIPS["SPI-2KB (MX35LF/W25N class, ECC on)"]
E_TR, E_O, PC = CH["E_tR"], CH["e_o"], CH["Pc"]           # J per chip-page read, J/B output, chip page bytes
LP = 4096                                                  # logical page bytes (2,048 int16 samples)
E_PROG = 25e-3 * 3.3 * 250e-6                              # W25N01GV ICC3 typ x V x tPP typ = 20.6 uJ
E_IN = E_O                                                 # data input energy per byte (assumed = output)
HIST_B = 30                                                # 15 samples of 16-tap filter history
STATE_B = 16                                               # running-mean state per page (D2)
L_D2 = 2                                                   # X6b: D2 exact with 2 warm-up pages
NS = [256, 4096]
QS = [1, 4, 16, 64]
QN = [1, 4, 16, 64, 256, 1024]


def e_lp(n):
    """Read n whole logical pages, aligned: 2 chip-page tR each + full output."""
    return n * (LP // PC) * E_TR + n * LP * E_O


def e_hist(start):
    return 0.0 if start == 0 else E_TR + HIST_B * E_O


def per_page_radio_compute():
    d = pd.read_csv(ROOT / "results" / "X2_energy.csv")
    d = d[(d.Q == 1) & (d.method == "PACT HW")]
    return d.radio_uJ.mean() * 1e-6, d.compute_uJ.mean() * 1e-6


def e_misaligned(q):
    r, out, buf = x3.simulate(CH, LP, LP // 2, q * LP, 3, True)
    return r * E_TR + out * E_O + buf * x3.E_SRAM


def main():
    radio, comp = per_page_radio_compute()
    rng = np.random.default_rng(0)
    rows = []
    for N in NS:
        for q in QS:
            starts = rng.integers(0, N - q + 1, size=1024)
            pl0 = e_lp(q)
            pl1 = e_lp(q) + np.mean([e_hist(s) for s in starts])
            plm = e_misaligned(q)
            d2w = np.mean([e_lp(q + min(L_D2, s)) for s in starts])           # warm-up cannot go before page 0
            d3w = d2w                                                         # same reads, approximate answer
            scan = e_lp(N)
            npg_state = math.ceil(N * STATE_B / PC)
            writes = npg_state * (E_PROG + PC * E_IN)
            sc_q = e_lp(q) + E_TR + STATE_B * E_O
            sr = np.mean([e_lp(s + q) for s in starts])
            pages_read = {"PL0": q, "PL1": q, "PLm": q + 1, "D2w": q + L_D2, "D3w": q + L_D2, "SC": q, "SR": None}
            for Qn in QN:
                flash = {"PL0": pl0, "PL1": pl1, "PLm": plm, "D2w": d2w, "D3w": d3w,
                         "SC": (scan + writes) / Qn + sc_q, "SR": sr}
                for radio_mode, rr in (("BLE", radio), ("local", 0.0)):
                    tot = {}
                    for m, ef in flash.items():
                        npr = pages_read[m] if pages_read[m] is not None else None
                        c = comp * (npr if npr is not None else (sr / e_lp(1)))
                        if m == "SC":
                            c += comp * N / Qn                                 # re-scan compute amortized
                        tot[m] = ef + rr * q + c
                    best = min(tot["D2w"], tot["SC"], tot["SR"])
                    for m in tot:
                        rows.append(dict(N=N, q=q, Q=Qn, radio=radio_mode, method=m, flash_uJ=flash[m] * 1e6,
                                         total_uJ=tot[m] * 1e6, flash_share=flash[m] / tot[m],
                                         g_vs_best_exact=(1 - tot[m] / best) if m in ("PL0", "PL1", "PLm") else np.nan,
                                         exact=m != "D3w"))
    df = pd.DataFrame(rows)
    df.to_csv(ROOT / "results" / "X15_energy.csv", index=False)

    L = ["# X15 node energy per exact query after a front-end re-task (datasheet values; SPEC X15)", "",
         f"E_tR {E_TR*1e6:.2f} uJ, e_o {E_O*1e9:.2f} nJ/B, E_prog {E_PROG*1e6:.1f} uJ/chip page, radio (BLE, PACT bytes) "
         f"{radio*1e6:.1f} uJ and compute {comp*1e6:.2f} uJ per logical page (X2 energy). X3 simulate() did not count H; it is counted here.", "",
         "g = 1 - E(page-local) / min(E(D2 warm-up 2), E(re-scan + checkpoint), E(replay)); '-' marks g < 5 % (no gain).", ""]
    for radio_mode in ("BLE", "local"):
        for N in NS:
            L += [f"## {radio_mode}, N = {N} pages", "",
                  "| q | Q | PL0 total uJ | PL1 total uJ | D2w | SC | SR | g PL0 | g PL1 | g PLm |", "|---|---|---|---|---|---|---|---|---|---|"]
            d = df[(df.radio == radio_mode) & (df.N == N)]
            for q in QS:
                for Qn in QN:
                    x = d[(d.q == q) & (d.Q == Qn)].set_index("method")
                    f = lambda v: "-" if v < 0.05 else f"{100*v:.0f} %"
                    L.append(f"| {q} | {Qn} | {x.total_uJ.PL0:.1f} | {x.total_uJ.PL1:.1f} | {x.total_uJ.D2w:.1f} | {x.total_uJ.SC:.1f} | "
                             f"{x.total_uJ.SR:.1f} | {f(x.g_vs_best_exact.PL0)} | {f(x.g_vs_best_exact.PL1)} | {f(x.g_vs_best_exact.PLm)} |")
            L.append("")
    k = df[(df.radio == "BLE") & (df.N == 4096) & (df.q == 1) & (df.Q <= 64)]
    g1 = k[k.method == "PL1"].g_vs_best_exact
    g0 = k[k.method == "PL0"].g_vs_best_exact
    verdict = ("ESL stop criterion met (PL1 g < 5 % for all Q <= 64)" if (g1 < 0.05).all() else
               f"ESL stop criterion not met (PL1 g {100*g1.min():.0f}-{100*g1.max():.0f} %)")
    if (g1 < 0.05).all() and (g0 >= 0.05).any():
        verdict += "; PL0 >= 5 % -> self-contained page needed"
    L += [f"Verdict (BLE, N = 4,096, q = 1, Q <= 64): {verdict}", ""]
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X15_report.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
