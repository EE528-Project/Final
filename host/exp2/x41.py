"""X41: bytes at matched held-out recall 0.95 (SPEC/experiments.md X41, rules fixed before results; re-analysis).

For recall targets R = 0.90 ... 0.99 the X2 per-signal selection (leave one group out) is repeated; per signal the
held-out recall and bytes (group means) give a curve, and the bytes at held-out recall 0.95 are interpolated linearly in
log bytes (bytes made monotone in recall by a running maximum).

    cd host && python exp2/x41.py      # -> results/X41_matched_recall.md
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))

import numpy as np
import pandas as pd

import x2_report as XR  # noqa: E402
from x13 import ROOT  # noqa: E402
from x37 import SIGS, tint, gm  # noqa: E402

RS = [round(0.90 + 0.01 * i, 2) for i in range(10)]
NAMES = {"D2": "stateful (converged)", "R2w": "page-local (L = 0)", "G1": "lookback L = 1", "G2": "lookback L = 2",
         "G4": "lookback L = 4", "K3": "restart every 3 pages"}


def curves(variant, dets):
    df, _ = XR.load(variant)
    df = df[(df.curve_only == 0) & df.det.isin(dets)]
    XR.DETS = list(dets)
    G = XR.group_level(df)
    pts = []
    for R in RS:
        ps = XR.per_signal(G, R)
        q = ps[(ps["mode"] == "R") & ps.feasible.astype(bool)]
        for (det, sig), d in q.groupby(["det", "signal"]):
            pts.append(dict(det=det, signal=sig, R=R, recall=d.recall.mean(), pct=d.pct.mean(), n=len(d)))
    return pd.DataFrame(pts)


def at95(d):
    d = d.sort_values("recall")
    r, b = d.recall.to_numpy(), np.maximum.accumulate(d.pct.to_numpy())
    if r.min() > 0.95 or r.max() < 0.95:
        return np.nan, "out of range"
    return float(np.exp(np.interp(0.95, r, np.log(b)))), ""


def main():
    pts = pd.concat([curves("x37", ["D2", "R2w", "G1", "G2", "G4"]), curves("x39", ["K3"])], ignore_index=True)
    pts.to_csv(ROOT / "results" / "X41_curves.csv", index=False)
    B = {}
    flags = []
    for det in NAMES:
        v = []
        for sig in SIGS:
            b, f = at95(pts[(pts.det == det) & (pts.signal == sig)])
            v.append(b)
            if f:
                flags.append(f"{det} {sig}: {f}")
        B[det] = pd.Series(v, index=SIGS)
    st = B["D2"]
    L = ["# X41: bytes at matched held-out recall 0.95 (re-analysis of the X37 / X39 curves, 2026-11-30)", "",
         "Bytes (% of raw) interpolated at held-out recall 0.95 from selections with recall targets 0.90-0.99 (knob per "
         "signal, leave one group out). Ratio = detector / stateful, geometric mean over signals with a 95 % t interval.", "",
         "| detector | " + " | ".join(SIGS) + " | geo. mean | detector / stateful |", "|---|" + "---|" * (len(SIGS) + 2)]
    for det, name in NAMES.items():
        a = B[det]
        ok = a.notna() & st.notna()
        m, lo, hi = tint(np.log(a[ok] / st[ok]))
        L.append(f"| {name} | " + " | ".join("-" if np.isnan(v) else f"{v:.2f}" for v in a) +
                 f" | {gm(a[ok]):.2f} | {np.exp(m):.3f} ({np.exp(lo):.2f}-{np.exp(hi):.2f}) |")
    # realized held-out recall of the original table (selection target 0.95)
    r95 = pts[pts.R == 0.95].groupby("det").recall.mean()
    L += ["", "Realized held-out recall when the selection targets 0.95 (mean over signals): " +
          ", ".join(f"{NAMES[d]} {r95[d]:.3f}" for d in NAMES if d in r95.index) + "."]
    if flags:
        L += ["", "Out of interpolation range: " + "; ".join(flags) + "."]
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X41_matched_recall.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
