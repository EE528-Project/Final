"""X70 (SPEC/experiments.md X70, exploratory, fixed before computing): variables that move with the page-local loss size
across data sets, from saved curves and labels only.

    cd host && python3 -P exp2/x70.py   # -> results/X70_loss_predictors.md
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))

import csv
import datetime as dt

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

import r1  # noqa: E402
import sm10  # noqa: E402
import x52  # noqa: E402
import x67  # noqa: E402
from x52 import P, ROOT  # noqa: E402


def best(g, det, B):
    q = g[(g.det == det) & (g.rho <= B)]
    return (q.sort_values(["recall", "pct"], ascending=[False, True]).iloc[0]) if len(q) else None


def unit_row(data, unit, g, r=np.nan):
    a, b = best(g, "D2p", 10), best(g, "R2w", 10)
    if a is None or b is None:
        return None
    lo, hi = best(g, "D2p", 5), best(g, "D2p", 20)
    n = g[g.det == "D2p"].n_truth.max() / (g[g.det == "D2p"].n.max() / P)
    return dict(data=data, unit=unit, loss=b.recall - a.recall, recall=a.recall, prec=a.prec,
                slope=(hi.recall if hi is not None else np.nan) - (lo.recall if lo is not None else np.nan), n=n, r=r)


def label_len(rows, page_s):
    d = np.array(rows, float)
    return np.median(d) / page_s if len(d) else np.nan


def main():
    out = []
    G = r1.load_x55()
    for u in x52.UNITS:
        row = unit_row("BirdVox", u, G[G.group == u])
        if row: out.append(row)
    G = x52.group_pooled(pd.read_csv(x67.CURVES, dtype={"group": str}))
    for u in x67.UNITS:
        f = next(x67.DC.glob("*detection_log*.csv")) if u.startswith("d") else next((x67.NE / x67.DEPS[u]).glob("*upcall-detection-log.csv"))
        with open(f, newline="", encoding="utf-8", errors="replace") as fh:
            lens = [(dt.datetime.fromisoformat(r["End_DateTime_ISO8601"].replace("Z", "+00:00")) -
                     dt.datetime.fromisoformat(r["Start_DateTime_ISO8601"].replace("Z", "+00:00"))).total_seconds()
                    for r in csv.DictReader(fh) if r["Species"] == "RIWH"]
        row = unit_row("right whale", u, G[G.group == u], label_len(lens, P / 2000))
        if row: out.append(row)
    g = x52.group_pooled(pd.read_csv(ROOT / "results" / "smoke" / "SM10_curves.csv.gz").assign(signal="ABZ", group="casey2014"))
    with open(next(sm10.DATA.glob("*/annotations/casey2014.csv")), newline="") as fh:
        lens = [(dt.datetime.fromisoformat(r["end_datetime"]) - dt.datetime.fromisoformat(r["start_datetime"])).total_seconds()
                for r in csv.DictReader(fh) if r["annotation"] in sm10.POS]
    row = unit_row("blue whale", "casey2014", g, label_len(lens, P / 250))
    if row: out.append(row)
    df = pd.read_csv(ROOT / "results" / "X68_fin_curves.csv.gz", dtype={"group": str})
    G = x52.group_pooled(df)
    with open(next(x67.DC.glob("*detection_log*.csv")), newline="", encoding="utf-8", errors="replace") as fh:
        lens = [(dt.datetime.fromisoformat(r["End_DateTime_ISO8601"]) - dt.datetime.fromisoformat(r["Start_DateTime_ISO8601"])).total_seconds()
                for r in csv.DictReader(fh) if r["Species"] == "FIWH" and r["Detection_Confidence"] == "Detected"]
    rf = label_len(lens, P / 125)
    for u in sorted(G.group.unique()):
        row = unit_row("fin whale (control)", u, G[G.group == u], rf)
        if row: out.append(row)
    T = pd.DataFrame(out)
    L = ["# X70: variables that move with the page-local loss size (2026-12-01, exploratory)", "",
         "Loss = page-local minus page-scoped stateful, in-sample best recall within 10x (same oracle for both). r = median "
         "label length / page length (labels with end times only).", "",
         "| data | units | loss (mean) | D2p recall | slope 5x-20x | precision | n per page | r |", "|---|---|---|---|---|---|---|---|"]
    for d, q in T.groupby("data", sort=False):
        L.append(f"| {d} | {len(q)} | {q.loss.mean():+.3f} | {q.recall.mean():.3f} | {q.slope.mean():+.3f} | {q.prec.mean():.3f} | {q.n.mean():.4f} | {q.r.mean():.2f} |")
    L += ["", "| variable (hypothesised sign of correlation with loss) | Spearman over units (n) | over data-set means (4) |", "|---|---|---|"]
    M = T.groupby("data").mean(numeric_only=True)
    for v, sign in (("recall", "+"), ("slope", "-"), ("prec", "+"), ("n", "+"), ("r", "?")):
        q = T[["loss", v]].dropna()
        rho, p = spearmanr(q.loss, q[v]) if len(q) > 2 else (np.nan, np.nan)
        m = M[["loss", v]].dropna()
        rm = spearmanr(m.loss, m[v])[0] if len(m) > 2 else np.nan
        L.append(f"| {v} ({sign}) | {rho:+.2f} (p = {p:.3f}, n = {len(q)}) | {rm:+.2f} (n = {len(m)}) |")
    L += ["", "Loss is negative when page-local loses, so a hypothesised 'larger loss when recall is lower' is a positive correlation between loss and recall.", "",
          "Per unit: " + "; ".join(f"{r.data}/{r.unit}: {r.loss:+.3f} (recall {r.recall:.2f}, slope {r.slope:+.2f}, prec {r.prec:.3f})" for r in T.itertuples())]
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X70_loss_predictors.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
