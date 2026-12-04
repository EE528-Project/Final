"""X145: unit-cluster bootstrap 95% intervals for reported event-agreement J (rule X145, SPEC/experiments.md)."""
import json, pathlib
import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[2]
R = ROOT / "results"
B, SEED = 2000, 1


def load(p):
    return pd.DataFrame([json.loads(l) for l in open(p)])


def med_j(df):
    g = df.groupby(["Tb", "Ts", "k"])[["m_fix", "n_str", "n_fix"]].sum()
    return float(np.median(g.m_fix / (g.n_str + g.n_fix - g.m_fix).clip(lower=1)))


def pooled_j(df):
    m = df.m_fix.sum()
    return float(m / max(1, df.n_str.sum() + df.n_fix.sum() - m))


def boot(df, stat, rng):
    units = df.unit.unique()
    parts = {u: df[df.unit == u] for u in units}
    vals = []
    for _ in range(B):
        pick = rng.choice(units, size=len(units), replace=True)
        vals.append(stat(pd.concat([parts[u] for u in pick], ignore_index=True)))
    return np.percentile(vals, [2.5, 97.5])


def main():
    rng = np.random.default_rng(SEED)
    items = []
    for c in ["land", "infra", "struct", "acoustic"]:
        items.append((f"X131 {c} eps 0.05", R / f"x137/X131_rows_{c}.jsonl", med_j))
    items.append(("X138 acoustic eps 0.005", R / "x138/X131_rows_acoustic.jsonl", med_j))
    for w in ["aacse_w2", "blanco_w1", "blanco_w2"]:
        for e in ["0.005", "0.05"]:
            items.append((f"X144 {w} eps {e}", R / f"x144/X131_rows_{w}_e{e}.jsonl", med_j))
    items.append(("X127 pooled", R / "x137/X127_rows.jsonl", pooled_j))
    L = ["# X145: unit-cluster bootstrap 95 % intervals of event agreement J (registered)", "",
         f"Units resampled with replacement (B = {B}, seed {SEED}); statistic = median over configurations of pooled J "
         "(X127: pooled J). Point = original value.", "",
         "| quantity | units | point | 95 % interval | C1 (>= 0.99 claim, lower < 0.99) | C2 (< 0.99 claim, upper >= 0.99) |",
         "|---|---|---|---|---|---|"]
    for name, p, st in items:
        df = load(p)
        pt = st(df); lo, hi = boot(df, st, rng)
        c1 = "flag" if (pt >= 0.99 and lo < 0.99) else ""
        c2 = "flag" if (pt < 0.99 and hi >= 0.99) else ""
        L.append(f"| {name} | {df.unit.nunique()} | {pt:.4f} | [{lo:.4f}, {hi:.4f}] | {c1} | {c2} |")
        print(L[-1], flush=True)
    (R / "X145_j_ci.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
