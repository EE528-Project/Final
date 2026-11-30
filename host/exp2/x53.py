"""X53: two-level bootstrap of the page-16 ratios against the stateful running mean (SPEC/experiments.md X53, rules
fixed before results; exploratory). Held-out group results of the X48 run (selection unchanged); signals are resampled,
then groups within each sampled signal.

    cd host && python exp2/x53.py      # -> results/X53_bootstrap.md
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))

import numpy as np
import pandas as pd

import x2_report as XR  # noqa: E402
import x41  # noqa: E402
import x48  # noqa: E402
from x13 import ROOT  # noqa: E402
from x37 import SIGS, tint  # noqa: E402

DETS = ["SE33", "PL", "G1", "G2", "RB"]
NAMES = {"PL": "page-local (L = 0)", "G1": "lookback L = 1", "G2": "lookback L = 2", "RB": "backward-pass start"}
NB, SEED = 10000, 53


def per_group():
    """(det, signal, group) -> (bytes at matched recall 0.95, bytes at the knob selected for recall 0.95)."""
    df = x48.frame()
    XR.DETS = list(DETS)
    G = XR.group_level(df[df.det.isin(DETS)])
    pts = []
    for R in x41.RS:
        ps = XR.per_signal(G, R)
        q = ps[(ps["mode"] == "R") & ps.feasible.astype(bool)]
        pts += [dict(det=r.det, signal=r.signal, group=r.group, R=R, recall=r.recall, pct=r.pct) for r in q.itertuples()]
    pts = pd.DataFrame(pts)
    out = {}
    for (d, s, g), q in pts.groupby(["det", "signal", "group"]):
        sel = q[q.R == 0.95].pct
        out[(d, s, g)] = (x41.at95(q)[0], float(sel.iloc[0]) if len(sel) else np.nan)
    return out


def boot(vals, groups, k):
    """vals[(det, sig, g)] -> value k; geometric-mean ratio det / SE33 over resampled signals and groups."""
    rng = np.random.default_rng(SEED)
    res = {d: [] for d in DETS[1:]}
    arr = {(d, s): np.array([vals.get((d, s, g), (np.nan, np.nan))[k] for g in groups[s]]) for d in DETS for s in SIGS}

    def ratio_set(sig_idx, grp_idx):
        r = {d: [] for d in DETS[1:]}
        for s, gi in zip(sig_idx, grp_idx):
            ref = arr[("SE33", SIGS[s])][gi]
            for d in DETS[1:]:
                v = arr[(d, SIGS[s])][gi]
                ok = np.isfinite(v) & np.isfinite(ref)
                if ok.any():
                    r[d].append(np.log(v[ok].mean() / ref[ok].mean()))
        return {d: float(np.exp(np.mean(x))) if x else np.nan for d, x in r.items()}

    point = ratio_set(range(len(SIGS)), [np.arange(len(groups[s])) for s in SIGS])
    for _ in range(NB):
        si = rng.integers(0, len(SIGS), len(SIGS))
        gi = [rng.integers(0, len(groups[SIGS[s]]), len(groups[SIGS[s]])) for s in si]
        rr = ratio_set(si, gi)
        for d in DETS[1:]:
            res[d].append(rr[d])
    return point, {d: np.nanpercentile(v, [2.5, 97.5]) for d, v in res.items()}


def main():
    vals = per_group()
    groups = {s: sorted({g for (d, ss, g) in vals if ss == s and d == "SE33"}) for s in SIGS}
    B = pd.read_csv(ROOT / "results" / "X48_matched_bytes.csv", index_col="signal").reindex(SIGS)
    L = ["# X53: two-level bootstrap of the page-16 ratios (2026-11-30, exploratory)", "",
         f"Held-out group results of the X48 run (selection unchanged). Bootstrap: {NB:,} replicates, signals resampled, "
         "then groups within each sampled signal; ratio = per-signal mean bytes over the sampled groups, detector / stateful "
         "(all T_s), geometric mean over sampled signals; 95 % percentile interval. Matched recall here is interpolated per "
         "group (X48 interpolates the group-mean curve), so the point values differ slightly from X48.", "",
         "Groups per signal: " + ", ".join(f"{s} {len(groups[s])}" for s in SIGS) + ".", "",
         "| detector | matched recall: point | bootstrap 95 % | X48 t interval | selected knob: point | bootstrap 95 % |",
         "|---|---|---|---|---|---|"]
    pm, bm = boot(vals, groups, 0)
    ps, bs = boot(vals, groups, 1)
    ref = B["SE33"]
    for d in DETS[1:]:
        m, lo, hi = tint(np.log(B[d] / ref))
        L.append(f"| {NAMES[d]} | {pm[d]:.3f} | {bm[d][0]:.2f}-{bm[d][1]:.2f} | {np.exp(m):.3f} ({np.exp(lo):.2f}-{np.exp(hi):.2f}) | "
                 f"{ps[d]:.3f} | {bs[d][0]:.2f}-{bs[d][1]:.2f} |")
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X53_bootstrap.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
