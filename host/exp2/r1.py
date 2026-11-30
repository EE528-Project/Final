"""R1 (SPEC/experiments.md R1, re-analysis fixed before computing; exploratory): held-out recall interpolated at
exactly rho = 10 (and 3, 5, 20) on the upper envelope of each structure's knob curve, structure chosen on the other
units, with the stateful detector with page-scoped events (D2p) as the primary reference.

    cd host && python exp2/r1.py d2p   # D2 and D2p on the X62 segments -> results/R1_x62_d2p_curves.csv.gz
    cd host && python exp2/r1.py       # report -> results/R1_interpolated_budget.md
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _jobs import JOBS  # noqa: E402  (2 processes max)

import csv
import gzip
from collections import defaultdict
from multiprocessing import Pool

import numpy as np
import pandas as pd

import core  # noqa: E402
import dets as D  # noqa: E402
import x52  # noqa: E402
import x55  # noqa: E402
import x60  # noqa: E402
import x62  # noqa: E402
from x52 import P, UNITS, SIG, TOL, DMERGE, ROOT, golden, tint  # noqa: E402

A0 = 16 * P
RHOS = (10.0, 3.0, 5.0, 20.0)
D2P_X62 = ROOT / "results" / "R1_x62_d2p_curves.csv.gz"
SM5 = ROOT / "results" / "smoke" / "SM5_birdvox_curves.csv.gz"
NAMES = {"D2": "stateful, cross-page runs", "D2p": "stateful, page-scoped events (primary reference)",
         "R2w": "page-local, own-page start", "G1": "lookback L = 1", "G2": "lookback L = 2",
         "RB": "backward-pass start (float)", "RBh": "backward-pass start (datapath)", "M": "call-masked start (oracle)",
         "Rm": "robust median start", "P": "PACT", "Sk": "previous-page statistics (oracle)",
         "Sa": "stored 17-value page sketch", "Sr": "recency-weighted sketch, 54 values",
         "Sp": "recency-weighted sketch, 147 values"}


def run_trial(tr):
    y = golden.filter_y(tr["x"], tr["h"], 0, len(tr["x"]) // P).astype(float)
    n = len(y)
    truth = tr["truth"][tr["truth"] >= A0] - A0
    n_s = n - A0
    ideal = core.ideal_bytes(truth, n_s)
    acc = {}
    for a, b in x60.S9:
        z, s, _ = D.d2_running(y, a, b)
        for det, ev in (("D2", core.events), ("D2p", core.events_paged)):
            for kb in D.KGRID:
                pos = ev(z, s, kb, kb, 0, DMERGE)
                pos = pos[pos >= A0] - A0
                acc[(det, D.sname("D2", dict(Tb=a, Ts=b)), float(kb))] = np.array(
                    [len(truth), len(pos), core.match(pos, truth, TOL), core.match(pos, truth, 64),
                     core.nbytes(pos, n_s), ideal, n_s, 1], np.int64)
    return acc


def run_d2p():
    agg = defaultdict(lambda: np.zeros(8, np.int64))
    with Pool(JOBS) as pool:
        for u in UNITS:
            trs = x62.unit_trials(u)
            for acc in pool.imap_unordered(run_trial, trs, chunksize=2):
                for k, v in acc.items():
                    agg[(u,) + k] += v
            print(f"unit {u}: {len(trs)} trials", flush=True)
            del trs
    with gzip.open(D2P_X62, "wt", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(x62.COLS)
        for (u, det, sname, kb), v in sorted(agg.items()):
            w.writerow([SIG, u, det, sname, kb, *v.tolist()])


def envelope_at(rho, rec, R):
    """Upper envelope of the knob points plus (0, 0), linear in rho; the last value beyond the largest rho."""
    o = np.argsort(rho, kind="stable")
    r = np.concatenate(([0.0], np.asarray(rho, float)[o]))
    v = np.maximum.accumulate(np.concatenate(([0.0], np.asarray(rec, float)[o])))
    return float(v[-1]) if R >= r[-1] else float(np.interp(R, r, v))


def interp_held_out(G, det, R):
    """Per unit: structure chosen on the other units by the mean interpolated recall at R, held-out unit's value."""
    gd = G[G.det == det]
    tab = {(s, u): envelope_at(g.rho.to_numpy(), g.recall.to_numpy(), R) for (s, u), g in gd.groupby(["struct", "group"])}
    structs = sorted({s for s, _ in tab})
    out = []
    for u in UNITS:
        sc = {s: np.mean([tab[(s, v)] for v in UNITS if v != u and (s, v) in tab]) for s in structs}
        best = max(structs, key=lambda s: (sc[s], s))
        out.append(tab.get((best, u), np.nan))
    return np.array(out)


def _norm(df):
    """Structure names differ between files (X60 labels every family R2w(...)): keep the (Tb,Ts) part."""
    df = df.copy()
    df["struct"] = df.struct.str.replace(r"^[A-Za-z0-9]+(?=\()", "", regex=True)
    return df


def load_x55():
    a = _norm(pd.read_csv(x55.CURVES, dtype={"group": str}))
    a = a[a.W == 16].drop(columns="W")
    b = _norm(pd.read_csv(x60.CURVES, dtype={"group": str}))
    for d in ("D2", "R2w", "G1", "G2"):                            # same segments and scoring: must agree exactly
        s1 = a[a.det == d].groupby(["struct", "knob"])[["tp", "M", "bytes"]].sum()
        s2 = b[b.det == d].groupby(["struct", "knob"])[["tp", "M", "bytes"]].sum()
        assert s1.equals(s2.loc[s1.index]), d
    parts = [a, b[b.det.isin(["M", "Rm", "P", "Sk", "Sa"])]]
    if SM5.exists():
        c = _norm(pd.read_csv(SM5, dtype={"group": str}))
        s1 = a[a.det == "D2p"].groupby(["struct", "knob"])[["tp", "M", "bytes"]].sum()
        s2 = c[c.det == "D2p"].groupby(["struct", "knob"])[["tp", "M", "bytes"]].sum()
        assert s1.equals(s2.loc[s1.index]), "D2p"
        parts.append(c[c.det.isin(["Sr", "Sp"])])
    return x52.group_pooled(pd.concat(parts, ignore_index=True))


def load_x62():
    a = _norm(pd.read_csv(x62.CURVES, dtype={"group": str}))
    b = _norm(pd.read_csv(D2P_X62, dtype={"group": str}))
    k = ["group", "struct", "knob"]
    s1 = a[a.det == "D2"].set_index(k)[["tp", "M", "bytes", "n_truth"]].sort_index()
    s2 = b[b.det == "D2"].set_index(k)[["tp", "M", "bytes", "n_truth"]].sort_index()
    assert s1.equals(s2), "D2 on the X62 segments differs from the X62 curves"
    return x52.group_pooled(pd.concat([a, b[b.det == "D2p"]], ignore_index=True))


def table(G, label):
    dets = [d for d in NAMES if d in set(G.det)]
    val = {(d, R): interp_held_out(G, d, R) for d in dets for R in RHOS}
    reg = {d: x55.held_out(G, d, x55.budget) for d in dets}
    L = [f"## {label}", "",
         "| detector | interpolated recall at 10x | minus D2p (95 % t) | minus D2 (95 % t) | minus D2p at 3x / 5x / 20x "
         "| registered metric: recall, realized rho, precision |", "|---|---|---|---|---|---|"]
    res = {}
    for d in dets:
        v = val[(d, 10.0)]
        m, lo, hi, _ = tint(v - val[("D2p", 10.0)])
        m2, lo2, hi2, _ = tint(v - val[("D2", 10.0)])
        res[d] = (m, lo, hi)
        sens = " / ".join(f"{np.nanmean(val[(d, R)] - val[('D2p', R)]):+.3f}" for R in (3.0, 5.0, 20.0))
        rr = [r for r in reg[d].values() if r is not None]
        regs = (f"{np.mean([r.recall for r in rr]):.3f}, {np.mean([r.rho for r in rr]):.1f}, "
                f"{np.mean([r.prec for r in rr]):.3f}") if rr else "-"
        L.append(f"| {NAMES[d]} | {np.nanmean(v):.3f} | {m:+.3f} ({lo:+.3f} to {hi:+.3f}) | "
                 f"{m2:+.3f} ({lo2:+.3f} to {hi2:+.3f}) | {sens} | {regs} |")
    L += ["", "Per unit at 10x (D2p / R2w / G1 / G2): " + "; ".join(
        f"{u}: " + " / ".join(f"{val[(d, 10.0)][i]:.2f}" for d in ("D2p", "R2w", "G1", "G2")) for i, u in enumerate(UNITS)), ""]
    return L, res


def main():
    if len(_s.argv) > 1 and _s.argv[1] == "d2p":
        return run_d2p()
    La, ra = table(load_x55(), "X55 segments (360, exploration set of X56, X60, X61, SM1, SM2, SM4, SM5)")
    Lb, rb = table(load_x62(), "X62 fresh segments (1,800)")

    def eq(r):
        return -0.05 <= r[1] and r[2] <= 0.05
    cost = ra["R2w"][2] < 0 and rb["R2w"][2] < 0
    L = ["# R1: interpolated budget recall with the page-scoped stateful reference (2026-12-01, exploratory)", "",
         "Definitions: SPEC/experiments.md R1 (upper envelope of each structure's knob curve plus (0, 0), linear in rho; "
         "structure chosen on the other units by the same value). Scored from page 16.", ""] + La + Lb + [
        "## Readings (criteria fixed before computing)", "",
        f"- Page-local cost (R2w - D2p upper bound < 0 on both sets): **{'holds' if cost else 'not shown on both'}** "
        f"(X55 {ra['R2w'][0]:+.3f}, {ra['R2w'][1]:+.3f} to {ra['R2w'][2]:+.3f}; "
        f"X62 {rb['R2w'][0]:+.3f}, {rb['R2w'][1]:+.3f} to {rb['R2w'][2]:+.3f})"]
    for d in ("G1", "G2"):
        L.append(f"- {NAMES[d]} vs D2p within +-0.05: X55 **{'yes' if eq(ra[d]) else 'no'}** "
                 f"({ra[d][0]:+.3f}, {ra[d][1]:+.3f} to {ra[d][2]:+.3f}); X62 **{'yes' if eq(rb[d]) else 'no'}** "
                 f"({rb[d][0]:+.3f}, {rb[d][1]:+.3f} to {rb[d][2]:+.3f})")
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "R1_interpolated_budget.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
