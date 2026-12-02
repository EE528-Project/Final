"""X109: finite-window baseline (SPEC/experiments.md X109, rules fixed before results).

    cd host && python exp2/run_x2.py --variant x109     # -> results/X2_curves_x109.csv.gz
    cd host && python exp2/x109.py                      # -> results/X109_finite_window.md, results/X109_matched_bytes.csv

Q1 gate: FW2 (finite window with lookback L = 2) and FWs (stream finite window) must give the same events on the scored
pages (same knob, same structure, every trial). Q2: FW2 / SE33 geometric mean in [0.90, 1.10]. Q3: G2 / FW2 (95 % t).
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))

import numpy as np
import pandas as pd

import x2_report as XR  # noqa: E402
import x41  # noqa: E402
import x48  # noqa: E402
from x13 import ROOT  # noqa: E402
from x36 import LIMITS  # noqa: E402
from x37 import SIGS, tint, gm  # noqa: E402

NAMES = {"SE33": "stateful D2, all T_s (reference)", "PL": "page-local R2w", "G2": "recursive lookback L = 2 (G2)",
         "FW2": "finite window, lookback L = 2 (FW2)", "FWs": "finite window, stream (FWs)"}


def frame():
    df, _ = XR.load("x109")
    df = df[df.curve_only == 0]
    parts = [df[df.det != "D2"].replace({"det": {"R2w": "PL"}})]
    lab, ts, _ = LIMITS[-1]
    d = df[(df.det == "D2") & df.struct.str.contains("|".join(f"Ts={t}\\)" for t in ts), regex=True)].copy()
    d["det"] = lab
    parts.append(d)
    return pd.concat(parts, ignore_index=True), df


def gate(raw):
    a = raw[raw.det == "FW2"].copy()
    b = raw[raw.det == "FWs"].copy()
    a["struct"] = a.struct.str.replace("FW2", "FW", regex=False)
    b["struct"] = b.struct.str.replace("FWs", "FW", regex=False)
    key = ["signal", "trial", "struct", "knob"]
    m = a.merge(b, on=key, suffixes=("_2", "_s"))
    cols = [c for c in ("M", "tp", "tp64", "bytes") if f"{c}_2" in m.columns]
    diff = sum((m[f"{c}_2"] != m[f"{c}_s"]).sum() for c in cols)
    return len(m), int(diff), cols


def main():
    df, raw = frame()
    nrows, ndiff, cols = gate(raw)
    dets = list(NAMES)
    pts = x48.curves(df, dets)
    B, flags = {}, []
    for d in dets:
        v = []
        for s in SIGS:
            b, f = x41.at95(pts[(pts.det == d) & (pts.signal == s)])
            v.append(b)
            if f:
                flags.append(f"{d} {s}: {f}")
        B[d] = pd.Series(v, index=SIGS)
    out = pd.DataFrame(B)
    out.index.name = "signal"
    out.to_csv(ROOT / "results" / "X109_matched_bytes.csv")

    def ratio(num, den):
        a, r = B[num], B[den]
        ok = a.notna() & r.notna()
        m, lo, hi = tint(np.log(a[ok] / r[ok]))
        worst = float((a[ok] / r[ok]).max())
        return np.exp(m), np.exp(lo), np.exp(hi), worst, int(ok.sum())

    L = ["# X109: finite-window baseline (2026-12-02, rules fixed before results)", "",
         "Seven design signals, scored from page 16, structure and knob chosen leaving one group out; bytes (% of raw) at "
         "held-out recall 0.95 (X41). FW: b = mean of the last W samples, s = C x mean of the last W values of |y - b|, "
         "W in {256, 512, 1,024, 2,048}.", "",
         f"Q1 gate (FW2 events equal FWs events on the scored pages, columns {', '.join(cols)}): "
         f"{nrows} trial x structure x knob rows compared, {ndiff} differing values -> "
         f"**{'passed' if ndiff == 0 else 'FAILED (not judged)'}**", "",
         "| detector | " + " | ".join(SIGS) + " | geo. mean |", "|---|" + "---|" * (len(SIGS) + 1)]
    for d in dets:
        a = B[d]
        L.append(f"| {NAMES[d]} | " + " | ".join("-" if np.isnan(x) else f"{x:.2f}" for x in a) +
                 f" | {gm(a.dropna()):.2f} |")
    L += ["", "| ratio | geo. mean (95 % t) | worst signal | signals |", "|---|---|---|---|"]
    res = {}
    for num, den in (("PL", "SE33"), ("G2", "SE33"), ("FW2", "SE33"), ("FWs", "SE33"), ("G2", "FW2")):
        m, lo, hi, w, n = ratio(num, den)
        res[(num, den)] = (m, lo, hi)
        L.append(f"| {num} / {den} | {m:.3f} ({lo:.2f}-{hi:.2f}) | {w:.2f} | {n} |")
    if flags:
        L += ["", "Out of interpolation range: " + "; ".join(flags) + "."]
    if ndiff == 0:
        m2 = res[("FW2", "SE33")][0]
        q2 = "competitive (within 0.90-1.10)" if 0.90 <= m2 <= 1.10 else "outside 0.90-1.10"
        _, lo3, hi3 = res[("G2", "FW2")]
        q3 = ("recursive lookback not worse than the finite window" if hi3 <= 1.05 else
              "finite window better" if lo3 > 1.05 else "inconclusive")
        L += ["", "## Decisions (fixed before the results)", "",
              f"- Q2 (FW2 / SE33 geometric mean in [0.90, 1.10]): {m2:.3f} -> **{q2}**",
              f"- Q3 (G2 / FW2: upper 95 % <= 1.05 not worse; lower > 1.05 finite window better): "
              f"{res[('G2', 'FW2')][0]:.3f} ({lo3:.2f}-{hi3:.2f}) -> **{q3}**"]
    L += ["", "## State and reads (analysis, fixed in the rule)", "",
          "- reads per query: q + L for both (L = 2)",
          "- state per stream: recursive = two registers (b, s); finite window = W samples of y and W values of |y - b| "
          "(2W x 16 bit = 8 KB at W = 2,048) plus the subtract path for the samples leaving the window"]
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X109_finite_window.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
