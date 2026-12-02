"""X100b / X98b (SPEC/experiments.md, fixed before computing): starts compared at fixed structures (Tb = 32, each Ts).

    cd host && python3 -P exp2/x100b.py   # -> results/X100b_fixed_structure.md
"""
import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
import re
import numpy as np
import pandas as pd
import x52  # noqa: E402
from r1 import envelope_at  # noqa: E402
from x52 import ROOT, tint, P  # noqa: E402

R = 10.0
SETS = [("NBM (X100)", ROOT / "results/X100_curves.csv.gz", "D2p", ["R2w", "Sa", "Sk", "P2", "G1", "G2"]),
        ("BirdVox fresh (X98)", ROOT / "results/X98_curves.csv.gz", "D2p", ["R2w", "Sa", "Sk", "G1", "G2"]),
        ("BirdVox converged reference (X99b)", ROOT / "results/X99b_curves_hwgrid.csv.gz", "REF",
         ["R2w", "B4", "G1", "G2", "G4", "G8"])]
LOFF = {"G1": 1, "G2": 2, "G4": 4, "G8": 8}


def per_group(G, det, tb, ts):
    out = {}
    for g, d in G[(G.det == det)].groupby("group"):
        d = d[d.struct.str.contains(f"Tb={tb},Ts={ts})", regex=False)]
        if len(d):
            out[g] = envelope_at(d.rho.to_numpy(), d.recall.to_numpy(), R)
    return out


def main():
    L = ["# X100b / X98b: starts at fixed structures (Tb = 32), recall at exactly 10 x the true-event bytes on each group's own envelope (2026-12-02)", ""]
    for name, f, ref, dets in SETS:
        df = pd.read_csv(f, dtype={"group": str})
        G = x52.group_pooled(df)
        tss = sorted({int(m.group(1)) for m in (re.search(r"Ts=(\d+)", s) for s in df.struct.unique()) if m})
        L += [f"## {name}", "", "| Ts | reference | " + " | ".join(f"{d} - ref (95 % t), units lower" for d in dets) + " |",
              "|---|---|" + "---|" * len(dets)]
        for ts in tss:
            r = per_group(G, ref, 32, ts)
            if not r:
                continue
            row = f"| {ts} | {np.mean(list(r.values())):.3f} |"
            for d in dets:
                v = per_group(G, d, 32, ts)
                ks = [k for k in r if k in v]
                if len(ks) < 3:
                    row += " - |"; continue
                x = np.array([v[k] - r[k] for k in ks])
                m, lo, hi, _ = tint(x)
                c = f" (c={(1 - 1 / ts) ** (LOFF[d] * P):.2f})" if d in LOFF else ""
                row += f" {m:+.3f} ({lo:+.3f} to {hi:+.3f}), {int((x < 0).sum())}/{len(x)}{c} |"
            L.append(row)
        if "Sa" in dets and "G2" in dets:
            L.append("")
            for ts in tss:
                if ts < 2048:
                    continue
                a, b = per_group(G, "Sa", 32, ts), per_group(G, "G2", 32, ts)
                ks = [k for k in a if k in b]
                if len(ks) >= 3:
                    x = np.array([a[k] - b[k] for k in ks]); m, lo, hi, _ = tint(x)
                    L.append(f"- sketch - lookback L = 2 at Ts = {ts}: {m:+.3f} ({lo:+.3f} to {hi:+.3f}), {int((x < 0).sum())}/{len(x)} groups lower -> **{'lookback better' if hi < 0 else 'not shown'}**")
        L.append("")
    L += ["c: contraction factor (1 - 1/Ts)^(L P) of the start error over the L lookback pages."]
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X100b_fixed_structure.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
