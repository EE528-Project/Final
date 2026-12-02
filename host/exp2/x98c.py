"""X98c (SPEC/experiments.md X98c, fixed before computing): transferred threshold and budget curve, report only.

    cd host && python3 -P exp2/x98c.py   # -> results/X98c_budget_metric.md
"""
import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
import numpy as np
import pandas as pd
import x52  # noqa: E402
from r1 import envelope_at  # noqa: E402
from x52 import ROOT, tint  # noqa: E402

SETS = [("BirdVox (X98)", ROOT / "results/X98_curves.csv.gz", ["R2w", "Sa", "G1", "G2"]),
        ("NBM (X100)", ROOT / "results/X100_curves.csv.gz", ["R2w", "Sa", "G1", "G2"])]
RS = (3.0, 5.0, 10.0, 20.0)


def interp(G, det, groups, R):
    gd = G[G.det == det]
    tab = {(s, u): envelope_at(g.rho.to_numpy(), g.recall.to_numpy(), R) for (s, u), g in gd.groupby(["struct", "group"])}
    structs = sorted({s for s, _ in tab})
    out = []
    for u in groups:
        sc = {s: np.mean([tab[(s, v)] for v in groups if v != u and (s, v) in tab]) for s in structs}
        best = max(structs, key=lambda s: (sc[s], s))
        out.append(tab.get((best, u), np.nan))
    return np.array(out)


def transferred(G, det, groups, R):
    gd = G[G.det == det]
    out = []
    for u in groups:
        sel = gd[gd.group != u].groupby(["struct", "knob"])[["recall", "pct", "rho"]].mean().reset_index()
        ok = sel[sel.rho <= R]
        if ok.empty:
            out.append(np.nan); continue
        ch = ok.sort_values(["recall", "pct"], ascending=[False, True]).iloc[0]
        h = gd[(gd.group == u) & (gd.struct == ch.struct) & (gd.knob == ch.knob)]
        out.append(h.iloc[0].recall if len(h) else np.nan)
    return np.array(out)


def main():
    L = ["# X98c: transferred threshold and budget curve (2026-12-02, report only)", ""]
    for name, f, dets in SETS:
        df = pd.read_csv(f, dtype={"group": str})
        G = x52.group_pooled(df)
        groups = sorted(df.group.unique())
        L += [f"## {name}", "", "| metric | R | reference | " + " | ".join(f"{d} - ref (95 % t), lower" for d in dets) + " |",
              "|---|---|---|" + "---|" * len(dets)]
        for mname, fn in (("(a) own operating point", interp), ("(b) transferred threshold", transferred)):
            for R in RS:
                r = fn(G, "D2p", groups, R)
                row = f"| {mname} | {R:g} | {np.nanmean(r):.3f} |"
                for d in dets:
                    x = fn(G, d, groups, R) - r
                    m, lo, hi, _ = tint(x)
                    row += f" {m:+.3f} ({lo:+.3f} to {hi:+.3f}), {int((x < 0).sum())}/{int(np.isfinite(x).sum())} |"
                L.append(row)
        L.append("")
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X98c_budget_metric.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
