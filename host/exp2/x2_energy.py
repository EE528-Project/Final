"""X2/X4 energy table: no first stage (raw, lossless) vs first stages (SPEC v2.1, 1.5).

    cd host && python exp2/x2_energy.py      # -> results/X2_energy.csv, X2_energy.md

Per signal, per 64-page query and per 1-page query (datasheet estimates, SPI 2-KB NAND):
  radio   = 8 * bytes * e_b                 bytes: raw, lossless (2nd diff + Rice per page), or the
                                            detector's held-out bytes at the shared-knob rho <= 2 point
  read    = array reads + page output (+ SRAM)   from x3.simulate (PACT as built: 3 passes;
                                            running: 1 pass + warm-up pages; others: 1 pass)
  compute = core cycles * e_c, measured only for PACT (E10: firmware 361,203, HW 3,040 cycles/page);
            baselines and the codec are left out (X4, LJH) and the table says so.
"""

import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import trials as T  # noqa: E402
import x3  # noqa: E402

P = 2048
EB = 14.4e-9
EC = 156e-12
CH = x3.CHIPS["SPI-2KB (MX35LF/W25N class, ECC on)"]
SIGS = ["ECG", "NSTDB-ECG", "Noise+inj", "EEG+inj", "Seismic+inj", "Audio+inj", "Vib+inj"]


def rice_bits(v):
    u = np.where(v >= 0, 2 * v, -2 * v - 1).astype(np.int64)
    return min(int(np.sum(u >> k)) + len(u) * (1 + k) for k in range(16)) + 4


def lossless_frac():
    out = {}
    for tr in T.all_trials():
        if tr["curve_only"]:
            continue
        x = tr["x"]
        bits = sum(rice_bits(np.diff(x[j:j + P], 2)) + 32 for j in range(0, len(x), P))
        out.setdefault(tr["sig"], {}).setdefault(tr["group"], []).append(bits / 8 / (2 * len(x)))
    return {s: np.mean([np.mean(v) for v in g.values()]) for s, g in out.items()}


def read_uJ(Q, mode):
    Lb = Q * 2 * P
    if mode == "pact3":
        r, o, b = x3.simulate(CH, 2 * P, 0, Lb, 3, False)
    elif mode == "warm1":
        r = CH["planes"] * math.ceil((Lb + 2 * P) / (CH["planes"] * CH["Pc"]))
        o, b = Lb + 2 * P, 0
    else:
        r, o, b = x3.simulate(CH, 2 * P, 0, Lb, 1, False)
    return (r * CH["E_tR"] + o * CH["e_o"] + b * x3.E_SRAM) * 1e6


def main():
    lo = pd.read_csv(ROOT / "results" / "X2_loso_R95.csv")
    op = lo[(lo["mode"] == "rho2") & lo.feasible].pivot(index="signal", columns="det", values="pct")
    rec = lo[(lo["mode"] == "rho2") & lo.feasible].pivot(index="signal", columns="det", values="recall")
    ll = lossless_frac()
    rows = []
    for Q in (64, 1):
        raw_b = Q * 2 * P
        for s in SIGS:
            def add(method, frac, read, comp, recall):
                radio = 8 * frac * raw_b * EB * 1e6
                rows.append(dict(Q=Q, signal=s, method=method, bytes_pct=100 * frac, recall=recall,
                                 radio_uJ=radio, read_uJ=read, compute_uJ=comp, total_uJ=radio + read + (comp or 0)))
            add("raw", 1.0, read_uJ(Q, "1"), None, 1.0)
            add("lossless", ll[s], read_uJ(Q, "1"), None, 1.0)
            add("running (D2)", op.loc[s, "D2"] / 100, read_uJ(Q, "warm1" if Q == 1 else "1"), None, rec.loc[s, "D2"])
            add("CA-CFAR (D5)", op.loc[s, "D5"] / 100, read_uJ(Q, "1"), None, rec.loc[s, "D5"])
            add("PACT firmware", op.loc[s, "P"] / 100, read_uJ(Q, "pact3"), 361203 * Q * EC * 1e6, rec.loc[s, "P"])
            add("PACT HW", op.loc[s, "P"] / 100, read_uJ(Q, "pact3"), 3040 * Q * EC * 1e6, rec.loc[s, "P"])
    df = pd.DataFrame(rows)
    df.to_csv(ROOT / "results" / "X2_energy.csv", index=False)
    L = ["# Node energy per query: no first stage vs first stages (datasheet estimates, SPI 2-KB NAND, BLE)", "",
         "Detector bytes: held-out shared-knob point (rho <= 2). Compute measured only for PACT (E10); baseline",
         "firmware and the codec are not counted (X4 pending), so their totals are lower bounds.", ""]
    for Q in (64, 1):
        d = df[df.Q == Q]
        L += [f"## {Q}-page query, mean of 7 signals (total uJ; radio / read / compute)", "",
              "| method | bytes % of raw | recall | radio | read | compute | total | vs raw |", "|---|---|---|---|---|---|---|---|"]
        raw_t = d[d.method == "raw"].total_uJ.mean()
        for m in ["raw", "lossless", "running (D2)", "CA-CFAR (D5)", "PACT firmware", "PACT HW"]:
            x = d[d.method == m]
            comp = "n/c" if x.compute_uJ.isna().all() else f"{x.compute_uJ.mean():.1f}"
            L.append(f"| {m} | {x.bytes_pct.mean():.1f} | {x.recall.mean():.3f} | {x.radio_uJ.mean():.1f} | {x.read_uJ.mean():.1f} | {comp} | "
                     f"{x.total_uJ.mean():.1f} | {raw_t / x.total_uJ.mean():.1f}x |")
        L.append("")
    d = df[(df.Q == 64)]
    L += ["## 64-page query, PACT HW energy reduction vs raw / lossless, per signal", "",
          "| signal | vs raw | vs lossless | PACT bytes % | lossless % |", "|---|---|---|---|---|"]
    for s in SIGS:
        x = d[d.signal == s].set_index("method")
        L.append(f"| {s} | {x.loc['raw', 'total_uJ'] / x.loc['PACT HW', 'total_uJ']:.1f}x | "
                 f"{x.loc['lossless', 'total_uJ'] / x.loc['PACT HW', 'total_uJ']:.1f}x | {x.loc['PACT HW', 'bytes_pct']:.1f} | {x.loc['lossless', 'bytes_pct']:.1f} |")
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X2_energy.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
