"""X49: the letter's lookback claims on data not used in design (SPEC/experiments.md X49, rules and decision criteria
fixed before results; confirmatory). Unchanged protocol: D2, R2w, G1, G2 and RB over the nine structures, every
detector run over the whole trial and scored from page 16, selection leaving one group out within each signal, bytes at
matched held-out recall 0.95 (X41 method) and held-out recall at a budget of twice the true-event bytes.

    cd host && python exp2/x49.py      # -> results/X49_unseen_lookback.md, results/X49_unseen_curves.csv.gz
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _jobs import JOBS  # noqa: E402  (2 processes max)

import csv
import gzip
from multiprocessing import Pool

import numpy as np
import pandas as pd

import core  # noqa: E402
import dets as D  # noqa: E402
import x1b  # noqa: E402
import x2_report as XR  # noqa: E402
import x41  # noqa: E402
from x1b import P, ROOT, golden  # noqa: E402

W = 16                                            # first scored page (X47 / X48 window)
SIGS = ["SVDB-ECG", "Spike-pos", "Spike-neg"]
DETS = ["D2", "R2w", "G1", "G2", "RB"]
NAMES = {"D2": "stateful", "R2w": "page-local (L = 0)", "G1": "lookback L = 1", "G2": "lookback L = 2",
         "RB": "page-local, backward-pass start"}
PAGED = ("R2w", "G1", "G2", "RB")                # page-scoped events, as in the design runs
COLS = ["signal", "trial", "group", "det", "struct", "knob", "n_truth", "M", "tp", "tp64", "bytes", "ideal", "n"]
CURVES = ROOT / "results" / "X49_unseen_curves.csv.gz"


def run_trial(tr):
    y = golden.filter_y(tr["x"], tr["h"], 0, len(tr["x"]) // P).astype(float)
    n = len(y)
    a0 = W * P
    truth = np.asarray(tr["truth"], np.int64)
    truth = truth[truth >= a0] - a0
    n_s = n - a0
    ideal = core.ideal_bytes(truth, n_s)
    rows = []
    for det, fn, kw in D.grid_x46():
        z, s, kind = fn(y, **kw)
        knobs = D.KGRID if kind == "k" else D.RGRID
        ext = kw.get("sta", 0)
        ev = core.events_paged if det in PAGED else core.events
        for kb in knobs:
            off = kb if kind == "k" else 1 + (kb - 1) / 2
            pos = ev(z, s, kb, off, ext, tr["dmerge"])
            pos = pos[pos >= a0] - a0
            rows.append([tr["sig"], tr["tid"], tr["group"], det, D.sname(det, kw), float(kb), len(truth), len(pos),
                         core.match(pos, truth, tr["tol"]), core.match(pos, truth, 64), core.nbytes(pos, n_s), ideal, n_s])
    return rows


def run():
    trs = x1b.svdb_trials() + x1b.spike_trials()
    with Pool(JOBS) as pool:
        out = pool.map(run_trial, trs, chunksize=1)
    with gzip.open(CURVES, "wt", newline="") as f:
        w = csv.writer(f)
        w.writerow(COLS)
        for r in out:
            w.writerows(r)
    return len(trs)


def load():
    df = pd.read_csv(CURVES, dtype={"group": str})
    df["recall"] = df.tp / df.n_truth.clip(lower=1)
    df["prec"] = np.where(df.M > 0, df.tp / df.M.clip(lower=1), 1.0)
    df["pct"] = 100 * df.bytes / (2 * df.n)
    df["rho"] = df.bytes / df.ideal
    df["recall64"] = df.tp64 / df.n_truth.clip(lower=1)
    return df


def main():
    import sys
    ntr = run() if "--analyse" not in sys.argv else None
    df = load()
    XR.SIGS, XR.DETS = SIGS, DETS
    G = XR.group_level(df)
    pts = []
    for R in x41.RS:
        ps = XR.per_signal(G, R)
        q = ps[(ps["mode"] == "R") & ps.feasible.astype(bool)]
        for (det, sig), d in q.groupby(["det", "signal"]):
            pts.append(dict(det=det, signal=sig, R=R, recall=d.recall.mean(), pct=d.pct.mean()))
    pts = pd.DataFrame(pts)
    def at95(d):                                  # no feasible selection at any target = recall 0.95 not reached
        return x41.at95(d)[0] if len(d) else np.nan
    B = {d: pd.Series([at95(pts[(pts.det == d) & (pts.signal == s)]) if len(pts) else np.nan for s in SIGS],
                      index=SIGS) for d in DETS}
    ps95 = XR.per_signal(G, 0.95)
    r2 = ps95[(ps95["mode"] == "rho2") & ps95.feasible.astype(bool)].groupby(["det", "signal"]).recall.mean()
    rec2 = {d: pd.Series([r2.get((d, s), np.nan) for s in SIGS], index=SIGS) for d in DETS}
    ngroups = df.groupby("signal").group.nunique().reindex(SIGS)
    ntrials = df.groupby("signal").trial.nunique().reindex(SIGS)

    L = ["# X49: lookback claims on data not used in design (2026-11-30, confirmatory, rules fixed before results)", "",
         "Unchanged protocol: every detector run over the whole trial and scored from page 16; selection leaving one group "
         "out within each signal; bytes (% of raw) at matched held-out recall 0.95 (X41 method; - = recall 0.95 not "
         "reached or out of interpolation range) and held-out recall at a budget of twice the true-event bytes.", "",
         "Trials (groups): " + ", ".join(f"{s} {ntrials[s]} ({ngroups[s]})" for s in SIGS) + ".", "",
         "## Bytes at matched held-out recall 0.95", "",
         "| detector | " + " | ".join(SIGS) + " | " + " | ".join(f"ratio to stateful, {s}" for s in SIGS) + " |",
         "|---|" + "---|" * (2 * len(SIGS))]
    for d in DETS:
        rat = B[d] / B["D2"]
        L.append(f"| {NAMES[d]} | " + " | ".join("-" if np.isnan(v) else f"{v:.2f}" for v in B[d]) + " | " +
                 " | ".join("-" if np.isnan(v) else f"{v:.3f}" for v in rat) + " |")
    L += ["", "## Held-out recall at a budget of twice the true-event bytes", "",
          "| detector | " + " | ".join(SIGS) + " |", "|---|" + "---|" * len(SIGS)]
    for d in DETS:
        L.append(f"| {NAMES[d]} | " + " | ".join("-" if np.isnan(v) else f"{v:.3f}" for v in rec2[d]) + " |")

    # decisions written before the results (SPEC X49)
    both = B["G2"].notna() & B["D2"].notna()
    r_g2 = (B["G2"] / B["D2"])[both]
    ok_rec = [(rec2["G2"][s] >= rec2["D2"][s] - 0.02) for s in SIGS if rec2["G2"].notna()[s] and rec2["D2"].notna()[s]]
    if both.sum() == 0:
        c1 = "not testable (no unseen signal where both reach recall 0.95)"
    elif ((r_g2 >= 0.95) & (r_g2 <= 1.05)).all() and all(ok_rec):
        c1 = "confirmed"
    else:
        c1 = "not confirmed"
    bp = B["R2w"].notna() & B["D2"].notna()
    r_pl = (B["R2w"] / B["D2"])[bp]
    if bp.sum() == 0:
        c2 = "not testable"
    elif (r_pl > 1.05).any() and not (r_pl < 0.95).any():
        c2 = "supported"
    elif (r_pl <= 1.00).all():
        c2 = "contradicted"
    else:
        c2 = "inconclusive"
    L += ["", "## Decisions (criteria fixed before the results)", "",
          f"- C1, two pages of lookback match the stateful detector (G2 / D2 bytes within 0.95-1.05 on every unseen signal "
          f"where both reach recall 0.95, and recall at the budget not more than 0.02 below): **{c1}** "
          f"(ratios: " + ", ".join(f"{s} {v:.3f}" for s, v in r_g2.items()) + ").",
          f"- C2, page-local detection costs bytes (R2w / D2 above 1.05 on at least one signal and below 0.95 on none; "
          f"contradicted if at most 1.00 on all): **{c2}** (ratios: " + ", ".join(f"{s} {v:.3f}" for s, v in r_pl.items()) + ")."]
    if ntr is not None:
        L += ["", f"{ntr} trials run."]
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X49_unseen_lookback.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
