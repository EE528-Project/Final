"""X100c (SPEC/experiments.md X100c, fixed before computing): starts at every (Tb, Ts), report only.

    cd host && python3 -P exp2/x100c.py   # -> results/X100c_full_structure.md
"""
import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
import re
import numpy as np
import pandas as pd
import x52  # noqa: E402
from x52 import ROOT, tint, P  # noqa: E402
from x100b import SETS, LOFF, per_group  # noqa: E402


def cell(G, a, b, tb, ts):
    va, vb = per_group(G, a, tb, ts), per_group(G, b, tb, ts)
    ks = [k for k in vb if k in va]
    if len(ks) < 3:
        return None
    x = np.array([va[k] - vb[k] for k in ks]); m, lo, hi, _ = tint(x)
    return m, lo, hi, int((x < 0).sum()), len(x)


def fmt(c):
    return " - |" if c is None else f" {c[0]:+.3f} ({c[1]:+.3f} to {c[2]:+.3f}), {c[3]}/{c[4]} |"


def main():
    L = ["# X100c: starts at every (Tb, Ts), recall at 10 x true-event bytes on each group's own envelope (2026-12-02, report only)", ""]
    summ = []
    for name, f, ref, dets in SETS:
        df = pd.read_csv(f, dtype={"group": str})
        G = x52.group_pooled(df)
        pairs = sorted({(int(m.group(1)), int(m.group(2))) for m in (re.search(r"Tb=(\d+),Ts=(\d+)", s) for s in df.struct.unique()) if m})
        cols = dets + (["Sa-G2"] if "Sa" in dets else [])
        L += [f"## {name}", "", "| Tb | Ts | reference | " + " | ".join(f"{d} - ref" if d != "Sa-G2" else "sketch - L=2" for d in cols) + " |",
              "|---|---|---|" + "---|" * len(cols)]
        for tb, ts in pairs:
            r = per_group(G, ref, tb, ts)
            if not r:
                continue
            row = f"| {tb} | {ts} | {np.mean(list(r.values())):.3f} |"
            for d in cols:
                c = cell(G, "Sa", "G2", tb, ts) if d == "Sa-G2" else cell(G, d, ref, tb, ts)
                row += fmt(c)
                if c is not None and ts >= 2048 and tb < ts:
                    summ.append((name, d, tb, ts, c))
            L.append(row)
        L.append("")
    L += ["## Judgements (Ts >= 2,048, Tb < Ts)", ""]
    for name, f, ref, dets in SETS:
        for d in ["R2w", "Sa-G2", "G2"]:
            cs = [(tb, ts, c) for (n, dd, tb, ts, c) in summ if n == name and dd == d]
            if not cs:
                continue
            neg = sum(c[2] < 0 for _, _, c in cs); pos = sum(c[1] > 0 for _, _, c in cs)
            L.append(f"- {name}, {d}: {len(cs)} cells; interval below 0 in {neg}, above 0 in {pos}; means "
                     + ", ".join(f"Tb{tb}/Ts{ts} {c[0]:+.3f}" for tb, ts, c in cs))
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X100c_full_structure.md").write_text(txt)
    print("\n".join(L[-12:]))


if __name__ == "__main__":
    main()
