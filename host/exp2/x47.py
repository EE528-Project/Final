"""X47: score every detector only from page W of each trial (W = 4, 16), so the stateful reference is warmed up
before scoring starts (SPEC/experiments.md X47, rules fixed before results; exploratory). W = 0 is the X46 run of
the same detectors and grid.

    cd host && python exp2/x47.py      # -> results/X47_warm_reference.md
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))

import numpy as np
import pandas as pd

import x36 as X36  # noqa: E402
import x41  # noqa: E402
import x2_report as XR  # noqa: E402
from x13 import ROOT  # noqa: E402
from x37 import SIGS, tint, gm  # noqa: E402

_s.path.insert(0, str(ROOT / "host"))
from isp import defs  # noqa: E402

DETS = ["D2", "R2w", "G1", "G2", "RB"]
NAMES = {"D2": "stateful", "R2w": "page-local (L = 0)", "G1": "lookback L = 1", "G2": "lookback L = 2",
         "RB": "page-local, backward-pass start"}
INJ = ["Noise+inj", "EEG+inj", "Seismic+inj", "Audio+inj", "Vib+inj"]
RUNS = [("x46", 0), ("x47w4", 4), ("x47w16", 16)]


def ratio(B, d, sigs):
    a, st = B[d].reindex(sigs), B["D2"].reindex(sigs)
    ok = a.notna() & st.notna()
    m, lo, hi = tint(np.log(a[ok] / st[ok]))
    return f"{np.exp(m):.3f} ({np.exp(lo):.2f}-{np.exp(hi):.2f})" + ("" if ok.all() else f" [{int(ok.sum())} sig.]")


def false_alarms(v):
    """False alarms (M - tp) per scored page at the knob selected for recall 0.95, mean over held-out groups."""
    df, _ = XR.load(v)
    df = df[(df.curve_only == 0) & df.det.isin(DETS)].copy()
    df["fa"] = (df.M - df.tp) / (df.n / defs.PAGE_SAMPLES)
    fa = df.groupby(["signal", "group"] + XR.CFG).fa.mean()
    XR.DETS = list(DETS)
    ps = XR.per_signal(XR.group_level(df), 0.95)
    q = ps[(ps["mode"] == "R") & ps.feasible.astype(bool)]
    q = q.assign(fa=[fa.loc[(r.signal, r.group, r.det, r.struct, r.knob)] for r in q.itertuples()])
    return q.groupby(["det", "signal"]).fa.mean().unstack("signal").reindex(index=DETS, columns=SIGS)


# one-page query (a page with a predecessor): (page reads, history reads, processed pages); RB charges its backward
# pass over the buffered page as one more processed page (not built, estimate)
ONE_PAGE = {"R2w": (1, 1, 1), "RB": (1, 1, 2), "G1": (2, 1, 2), "G2": (3, 1, 3)}


def energy(res):
    """One-page query energy with the X36 model at the matched-recall bytes of each W (exploratory, point values)."""
    fams = ["R2w", "RB", "G1", "G2"]
    L = ["", "## One-page query energy at matched recall (X36 model, point values, no bootstrap)", "",
         f"Flash and core: page read {X36.E_PAGE} uJ, history read {X36.E_HIST} uJ, core {X36.E_PROC} uJ per processed "
         "page; the backward-pass start (not built) is charged one more processed page. Radio: bytes at matched recall x "
         f"{X36.PAGE_B} B x 8 x e; the connection cost (the same for every family) is left out. e* = extra flash and core "
         "energy / payload bits saved.", ""]
    for W in res:
        mb = res[W]["mb"]
        geo = {d: gm(mb[d].dropna()) for d in fams}
        ari = {d: float(mb[d].mean()) for d in fams}
        loc = {d: X36.energy(ONE_PAGE[d], 1, 1, 0.0, 0.0) for d in fams}
        L += [f"### W = {W}", "", "| family | bytes % (geo.) | bytes % (arith.) | flash + core uJ | " +
              " | ".join(n for n, e in X36.RADIOS if e > 0) + " |", "|---|---|---|---|" + "---|" * (len(X36.RADIOS) - 1)]
        for d in fams:
            L.append(f"| {NAMES[d]} | {geo[d]:.2f} | {ari[d]:.2f} | {loc[d]:.2f} | " +
                     " | ".join(f"{loc[d] + geo[d] / 100 * X36.PAGE_B * 8 * e * 1e6:,.1f}" for n, e in X36.RADIOS if e > 0) + " |")
        pairs = [("R2w", d) for d in ("RB", "G1", "G2")] + [("RB", "G2")]
        L += ["", "| cheaper family | costlier family | e* (geo. bytes, nJ/bit) | e* (arith. bytes, nJ/bit) |", "|---|---|---|---|"]
        for lo_, hi_ in pairs:
            cells = []
            for B in (geo, ari):
                saved = (B[lo_] - B[hi_]) / 100 * X36.PAGE_B * 8
                cells.append(f"{(loc[hi_] - loc[lo_]) * 1e3 / saved:.1f}" if saved > 0 else "never")
            L.append(f"| {NAMES[lo_]} | {NAMES[hi_]} | " + " | ".join(cells) + " |")
        lora = [e for n, e in X36.RADIOS if n.startswith("LoRa")][0]
        tot = {d: loc[d] + geo[d] / 100 * X36.PAGE_B * 8 * lora * 1e6 for d in fams}
        L += ["", "LoRa, energy saved against page-local (geo. bytes): " +
              ", ".join(f"{NAMES[d]} {100 * (1 - tot[d] / tot['R2w']):.1f} %" for d in fams[1:]) + ".", ""]
    return L


def folds(v="x47w16", sig="Noise+inj"):
    """Post hoc diagnostic (after review N): the knob chosen for each held-out fold of one signal, and the bytes when the
    knob is chosen on the fold itself (oracle, fewest bytes with recall >= 0.95 on that fold)."""
    df, _ = XR.load(v)
    df = df[(df.curve_only == 0) & df.det.isin(DETS) & (df.signal == sig)]
    XR.DETS = list(DETS)
    G = XR.group_level(df)
    ps = XR.per_signal(G, 0.95)
    q = ps[(ps["mode"] == "R") & ps.feasible.astype(bool) & (ps.signal == sig)]
    L = ["", f"## Post hoc diagnostic: folds of {sig} (scored from page 16, knob selected for recall 0.95)", "",
         "| detector | held-out fold | structure, knob chosen on the other folds | held-out recall | bytes % |",
         "|---|---|---|---|---|"]
    for r in q.itertuples():
        L.append(f"| {NAMES[r.det]} | {r.group} | {r.struct}, {r.knob:g} | {r.recall:.3f} | {r.pct:.2f} |")
    L += ["", "| detector | bytes % with the knob chosen on each fold itself (mean over folds) | ratio to stateful |",
          "|---|---|---|"]
    orc = {}
    for d in DETS:
        o = [gd[gd.recall >= 0.95].pct.min() for _, gd in G[G.det == d].groupby("group")]
        orc[d] = float(np.nanmean(o))
    for d in DETS:
        L.append(f"| {NAMES[d]} | {orc[d]:.2f} | {orc[d] / orc['D2']:.2f} |")
    return L


def main():
    res = {}
    for v, W in RUNS:
        pts = x41.curves(v, DETS)
        mb = {d: pd.Series([x41.at95(pts[(pts.det == d) & (pts.signal == s)])[0] for s in SIGS], index=SIGS) for d in DETS}
        p95 = pts[pts.R == 0.95]
        sb = {d: p95[p95.det == d].set_index("signal").pct.reindex(SIGS) for d in DETS}
        rr = {d: p95[p95.det == d].recall.mean() for d in DETS}
        res[W] = dict(mb=mb, sb=sb, rr=rr, fa=false_alarms(v))
    Ws = [W for _, W in RUNS]
    L = ["# X47: stateful reference warmed up before scoring (2026-11-30, exploratory)", "",
         "Every detector runs over the whole trial; events, truths and bytes count only from page W (W = 0 is the X46 "
         "run, the same detectors and grid). Trials have 35-64 pages, so W = 16 leaves 19-48 scored pages. Ratio = "
         "detector / stateful running mean, geometric mean over signals with a 95 % t interval.", ""]
    for key, title in (("mb", "Bytes at matched held-out recall 0.95 (X41 method)"),
                       ("sb", "Bytes at the knob selected for recall 0.95 (leave one group out)")):
        L += [f"## {title}", "", "| detector | " + " | ".join(f"7 signals, W = {W}" for W in Ws) + " | " +
              " | ".join(f"5 injected, W = {W}" for W in Ws) + " |", "|---|" + "---|" * (2 * len(Ws))]
        for d in DETS[1:]:
            L.append(f"| {NAMES[d]} | " + " | ".join(ratio(res[W][key], d, SIGS) for W in Ws) + " | " +
                     " | ".join(ratio(res[W][key], d, INJ) for W in Ws) + " |")
        L.append("")
    L += ["Realized held-out recall at the selected knob (mean over signals): " +
          "; ".join(f"W = {W}: " + ", ".join(f"{NAMES[d]} {res[W]['rr'][d]:.3f}" for d in DETS) for W in Ws) + ".", ""]
    for W in Ws:
        L += [f"## Per signal, W = {W}: bytes (% of raw) at matched recall 0.95", "",
              "| detector | " + " | ".join(SIGS) + " | geo. mean |", "|---|" + "---|" * (len(SIGS) + 1)]
        for d in DETS:
            b = res[W]["mb"][d]
            L.append(f"| {NAMES[d]} | " + " | ".join("-" if np.isnan(x) else f"{x:.2f}" for x in b) +
                     f" | {gm(b.dropna()):.2f} |")
        L.append("")
    L += ["## False alarms per scored page at the knob selected for recall 0.95", "",
          "| W | detector | " + " | ".join(SIGS) + " | mean | mean / stateful |", "|---|---|" + "---|" * (len(SIGS) + 2)]
    for W in Ws:
        fa = res[W]["fa"]
        for d in DETS:
            L.append(f"| {W} | {NAMES[d]} | " + " | ".join(f"{x:.3f}" for x in fa.loc[d]) +
                     f" | {fa.loc[d].mean():.3f} | {fa.loc[d].mean() / fa.loc['D2'].mean():.2f} |")
    L += energy(res)
    L += folds()
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X47_warm_reference.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
