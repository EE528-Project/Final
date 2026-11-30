"""X48: the letter's figure families scored from page 16, bytes at matched held-out recall 0.95 (SPEC/experiments.md
X48, rules fixed before results; exploratory). Writes the per-signal bytes that Figs. 2 and 3 of the letter use.

    cd host && python exp2/x48.py      # -> results/X48_figure_family.md, results/X48_matched_bytes.csv
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))

import numpy as np
import pandas as pd

import x2_report as XR  # noqa: E402
import x41  # noqa: E402
from x13 import ROOT  # noqa: E402
from x36 import LIMITS  # noqa: E402
from x37 import SIGS, tint, gm  # noqa: E402

NAMES = {"SE33": "stateful, all T_s (reference)", "SE16": "stateful, T_s <= 2,048", "SE4": "stateful, T_s <= 512",
         "PL": "page-local (L = 0)", "RB": "page-local, backward-pass start (no extra read)",
         "G1": "lookback L = 1, page-statistics start", "G2": "lookback L = 2, page-statistics start",
         "G4": "lookback L = 4, page-statistics start", "F1": "lookback L = 1, first-block start",
         "F2": "lookback L = 2, first-block start", "F4": "lookback L = 4, first-block start",
         "K2": "restart every 2 pages", "K3": "restart every 3 pages", "K5": "restart every 5 pages"}


def frame():
    df, _ = XR.load("x48")
    df = df[df.curve_only == 0]
    parts = [df[df.det != "D2"].replace({"det": {"R2w": "PL"}})]
    for lab, ts, _ in LIMITS:                     # stateful limited to the time constants that converge in L pages
        d = df[(df.det == "D2") & df.struct.str.contains("|".join(f"Ts={t}\\)" for t in ts), regex=True)].copy()
        d["det"] = lab
        parts.append(d)
    return pd.concat(parts, ignore_index=True)


def curves(df, dets, G_out=None):
    XR.DETS = list(dets)
    G = XR.group_level(df[df.det.isin(dets)])
    if G_out is not None:
        G_out.append(G)
    pts = []
    for R in x41.RS:
        ps = XR.per_signal(G, R)
        q = ps[(ps["mode"] == "R") & ps.feasible.astype(bool)]
        for (det, sig), d in q.groupby(["det", "signal"]):
            pts.append(dict(det=det, signal=sig, R=R, recall=d.recall.mean(), pct=d.pct.mean()))
    return pd.DataFrame(pts)


def main():
    dets = list(NAMES)
    Gs = []
    pts = curves(frame(), dets, Gs)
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
    out.to_csv(ROOT / "results" / "X48_matched_bytes.csv")
    ref = B["SE33"]
    L = ["# X48: figure families scored from page 16, bytes at matched held-out recall 0.95 (2026-11-30, exploratory)", "",
         "Every detector runs over the whole trial; events, truths and bytes count from page 16 (X47 window). Bytes (% of "
         "raw) interpolated at held-out recall 0.95 (X41 method). Ratio = family / stateful with all T_s, geometric mean "
         "over the seven signals with a 95 % t interval.", "",
         "| family | " + " | ".join(SIGS) + " | geo. mean | family / stateful |", "|---|" + "---|" * (len(SIGS) + 2)]
    for d in dets:
        a = B[d]
        ok = a.notna() & ref.notna()
        m, lo, hi = tint(np.log(a[ok] / ref[ok]))
        L.append(f"| {NAMES[d]} | " + " | ".join("-" if np.isnan(x) else f"{x:.2f}" for x in a) +
                 f" | {gm(a[ok]):.2f} | {np.exp(m):.3f} ({np.exp(lo):.2f}-{np.exp(hi):.2f}) |")
    if flags:
        L += ["", "Out of interpolation range: " + "; ".join(flags) + "."]
    # added 2026-11-30 (review O): the pre-specified primary metric (knob selected for recall 0.95) and the secondary
    # metric (held-out recall at a budget of twice the true-event bytes) from the same selections
    p95 = pts[pts.R == 0.95]
    sel = {d: p95[p95.det == d].set_index("signal").pct.reindex(SIGS) for d in dets}
    rr = {d: p95[p95.det == d].recall.mean() for d in dets}
    ps = XR.per_signal(Gs[0], 0.95)
    r2 = ps[(ps["mode"] == "rho2") & ps.feasible.astype(bool)].groupby(["det", "signal"]).recall.mean()
    rec2 = {d: pd.Series([r2.get((d, s), np.nan) for s in SIGS], index=SIGS) for d in dets}
    L += ["", "## Knob selected for recall 0.95 (pre-specified primary metric) and budget recall (secondary metric)", "",
          "| family | selected knob: bytes (geo. mean) | / stateful | realized recall | budget recall (mean over signals) | "
          "difference to stateful (95 % t) |", "|---|---|---|---|---|---|"]
    for d in dets:
        a, b = sel[d], sel["SE33"]
        ok = a.notna() & b.notna()
        m, lo, hi = tint(np.log(a[ok] / b[ok]))
        dr = (rec2[d] - rec2["SE33"]).dropna()
        dm, dlo, dhi = tint(dr) if len(dr) > 1 else (np.nan, np.nan, np.nan)
        L.append(f"| {NAMES[d]} | {gm(a[ok]):.2f} | {np.exp(m):.3f} ({np.exp(lo):.2f}-{np.exp(hi):.2f}) | {rr[d]:.3f} | "
                 f"{rec2[d].mean():.3f} | {dm:+.3f} ({dlo:+.3f} to {dhi:+.3f}) |")
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X48_figure_family.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
