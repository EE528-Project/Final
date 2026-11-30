"""X65 (SPEC/experiments.md X65, rules fixed before running; confirmatory): the pair-exact recency-weighted write-time
sketch (Sp, 147 values per page) on data disjoint from the SM5 smoke.

A. BirdVox X62 fresh segments (1,800): Sp and Sr here; D2, R2w, G1, G2 from the X62 curves, D2p from the R1 run.
B. Five injected design signals with a fresh injection seed (rep = 3): `python exp2/run_x2.py --variant x65`.
C. (report only) X49 unseen set (SVDB-ECG, Spike-pos, Spike-neg), X49 protocol.

    cd host && python exp2/x65.py birdvox   # A curves (sums per unit)
    cd host && python exp2/x65.py unseen    # C curves
    cd host && python exp2/x65.py           # report -> results/X65_recency_sketch_confirm.md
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
import r1  # noqa: E402
import x52  # noqa: E402
import x55  # noqa: E402
import x62  # noqa: E402
from x52 import P, UNITS, SIG, TOL, DMERGE, ROOT, golden, tint  # noqa: E402

A0 = 16 * P
FN = {"Sr": D.d2_running_recency, "Sp": D.d2_running_recency_pair}
NAMES = {"D2": "stateful", "D2p": "stateful, page-scoped events", "R2w": "page-local, own-page start",
         "G1": "lookback L = 1", "G2": "lookback L = 2", "Sr": "recency-weighted sketch, 54 values",
         "Sp": "recency-weighted sketch, 147 values (pair-exact)"}
CURVES_A = ROOT / "results" / "X65_birdvox_curves.csv.gz"
CURVES_C = ROOT / "results" / "X65_unseen_curves.csv.gz"
SIGS_B = ["Noise+inj", "EEG+inj", "Seismic+inj", "Audio+inj", "Vib+inj"]
SIGS_C = ["SVDB-ECG", "Spike-pos", "Spike-neg"]
COLS_C = ["signal", "trial", "group", "det", "struct", "knob", "n_truth", "M", "tp", "tp64", "bytes", "ideal", "n"]


def run_trial_a(tr):
    y = golden.filter_y(tr["x"], tr["h"], 0, len(tr["x"]) // P).astype(float)
    n = len(y)
    truth = tr["truth"][tr["truth"] >= A0] - A0
    n_s = n - A0
    ideal = core.ideal_bytes(truth, n_s)
    acc = {}
    for det, fn in FN.items():
        for a, b in r1.x60.S9:
            z, s, _ = fn(y, a, b, x=tr["x"], h=tr["h"])
            for kb in D.KGRID:
                pos = core.events_paged(z, s, kb, kb, 0, DMERGE)
                pos = pos[pos >= A0] - A0
                acc[(det, D.sname(det, dict(Tb=a, Ts=b)), float(kb))] = np.array(
                    [len(truth), len(pos), core.match(pos, truth, TOL), core.match(pos, truth, 64),
                     core.nbytes(pos, n_s), ideal, n_s, 1], np.int64)
    return acc


def run_birdvox():
    agg = defaultdict(lambda: np.zeros(8, np.int64))
    with Pool(JOBS) as pool:
        for u in UNITS:
            trs = x62.unit_trials(u)
            for acc in pool.imap_unordered(run_trial_a, trs, chunksize=2):
                for k, v in acc.items():
                    agg[(u,) + k] += v
            print(f"unit {u}: {len(trs)} trials", flush=True)
            del trs
    with gzip.open(CURVES_A, "wt", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(x62.COLS)
        for (u, det, sname, kb), v in sorted(agg.items()):
            w.writerow([SIG, u, det, sname, kb, *v.tolist()])


def run_trial_c(tr):
    y = golden.filter_y(tr["x"], tr["h"], 0, len(tr["x"]) // P).astype(float)
    n = len(y)
    truth = np.asarray(tr["truth"], np.int64)
    truth = truth[truth >= A0] - A0
    n_s = n - A0
    ideal = core.ideal_bytes(truth, n_s)
    rows = []
    for det, fn, kw in D.grid_x65():
        if det not in ("D2", "R2w", "G1", "Sr", "Sp"):
            continue
        z, s, _ = fn(y, x=tr["x"], h=tr["h"], **kw) if det in FN else fn(y, **kw)
        ev = core.events if det == "D2" else core.events_paged
        for kb in D.KGRID:
            pos = ev(z, s, kb, kb, 0, tr["dmerge"])
            pos = pos[pos >= A0] - A0
            rows.append([tr["sig"], tr["tid"], tr["group"], det, D.sname(det, kw), float(kb), len(truth), len(pos),
                         core.match(pos, truth, tr["tol"]), core.match(pos, truth, 64), core.nbytes(pos, n_s), ideal, n_s])
    return rows


def run_unseen():
    import x1b
    trs = x1b.svdb_trials() + x1b.spike_trials()
    with Pool(JOBS) as pool:
        out = pool.map(run_trial_c, trs, chunksize=1)
    with gzip.open(CURVES_C, "wt", newline="") as f:
        w = csv.writer(f)
        w.writerow(COLS_C)
        for r in out:
            w.writerows(r)


def part_a():
    a = r1._norm(pd.read_csv(x62.CURVES, dtype={"group": str}))
    b = r1._norm(pd.read_csv(r1.D2P_X62, dtype={"group": str}))
    c = r1._norm(pd.read_csv(CURVES_A, dtype={"group": str}))
    G = x52.group_pooled(pd.concat([a[a.det.isin(["D2", "R2w", "G1", "G2"])], b[b.det == "D2p"], c], ignore_index=True))
    fams = ["D2", "D2p", "R2w", "G1", "G2", "Sr", "Sp"]
    rec = {d: np.array([np.nan if r is None else r.recall for r in x55.held_out(G, d, x55.budget).values()])
           for d in fams}
    itp = {d: r1.interp_held_out(G, d, 10.0) for d in fams}
    L = [f"## A. BirdVox X62 fresh segments (1,800), scored from page 16; stateful recall {np.nanmean(rec['D2']):.3f}", "",
         "| detector | budget-10x recall | minus stateful (95 % t) | interpolated recall at 10x | minus D2p, interpolated (95 % t) |",
         "|---|---|---|---|---|"]
    res = {}
    for f in fams:
        m, lo, hi, _ = tint(rec[f] - rec["D2"])
        mi, loi, hii, _ = tint(itp[f] - itp["D2p"])
        res[f] = (m, lo, hi)
        L.append(f"| {NAMES[f]} | {np.nanmean(rec[f]):.3f} | {m:+.3f} ({lo:+.3f} to {hi:+.3f}) | {np.nanmean(itp[f]):.3f} | "
                 f"{mi:+.3f} ({loi:+.3f} to {hii:+.3f}) |")
    L += ["", "Per unit, budget-10x recall (D2 / Sp / G1): " + "; ".join(
        f"{u}: {rec['D2'][i]:.2f} / {rec['Sp'][i]:.2f} / {rec['G1'][i]:.2f}" for i, u in enumerate(UNITS)), ""]
    return L, res, np.nanmean(rec["D2"])


def part_b():
    if not (ROOT / "results" / "X2_curves_x65.csv.gz").exists():
        return ["## B. Fresh injection seed", "", "Not run.", ""], None
    import x2_report as XR
    import x41
    import x48
    d7, _ = XR.load("x65")
    d7 = d7[d7.curve_only == 0]
    d = d7[d7.det == "D2"].copy()                  # SE33: every Ts, as in X62
    d["det"] = "SE"
    d7 = pd.concat([d7[d7.det != "D2"], d], ignore_index=True)
    dets = ["SE", "D2p", "R2w", "G1", "G2", "Sr", "Sp"]
    pts = x48.curves(d7, dets)
    B = {dd: pd.Series([x41.at95(pts[(pts.det == dd) & (pts.signal == s)])[0] for s in SIGS_B], index=SIGS_B)
         for dd in dets}
    L = ["## B. Five injected design signals, fresh injection seed (rep = 3): bytes (% of raw) at matched held-out "
         "recall 0.95, scored from page 16", "",
         "| detector | " + " | ".join(SIGS_B) + " | / stateful (95 % t) | / L = 1 |", "|---|" + "---|" * (len(SIGS_B) + 2)]
    res = {}
    for dd in dets:
        a = B[dd]
        ok = a.notna() & B["SE"].notna()
        m, lo, hi, _ = tint(np.log(a[ok] / B["SE"][ok]))
        ok2 = a.notna() & B["G1"].notna()
        g1 = np.exp(np.mean(np.log(a[ok2] / B["G1"][ok2])))
        res[dd] = (np.exp(m), np.exp(lo), np.exp(hi))
        L.append(f"| {NAMES.get(dd, 'stateful (reference)')} | " + " | ".join("-" if np.isnan(v) else f"{v:.2f}" for v in a)
                 + f" | {np.exp(m):.3f} ({np.exp(lo):.2f}-{np.exp(hi):.2f}) | {g1:.3f} |")
    return L + [""], res


def part_c():
    if not CURVES_C.exists():
        return ["## C. Unseen data (report only)", "", "Not run.", ""]
    import x2_report as XR
    import x41
    df = pd.read_csv(CURVES_C, dtype={"group": str})
    df["recall"] = df.tp / df.n_truth.clip(lower=1)
    df["prec"] = np.where(df.M > 0, df.tp / df.M.clip(lower=1), 1.0)
    df["pct"] = 100 * df.bytes / (2 * df.n)
    df["rho"] = df.bytes / df.ideal
    df["recall64"] = df.tp64 / df.n_truth.clip(lower=1)
    dets = ["D2", "R2w", "G1", "Sr", "Sp"]
    XR.SIGS, XR.DETS = SIGS_C, dets
    G = XR.group_level(df)
    pts = []
    for R in x41.RS:
        ps = XR.per_signal(G, R)
        q = ps[(ps["mode"] == "R") & ps.feasible.astype(bool)]
        for (det, sig), d in q.groupby(["det", "signal"]):
            pts.append(dict(det=det, signal=sig, R=R, recall=d.recall.mean(), pct=d.pct.mean()))
    pts = pd.DataFrame(pts)

    def at95(d):
        return x41.at95(d)[0] if len(d) else np.nan
    B = {d: [at95(pts[(pts.det == d) & (pts.signal == s)]) if len(pts) else np.nan for s in SIGS_C] for d in dets}
    ps95 = XR.per_signal(G, 0.95)
    r2 = ps95[(ps95["mode"] == "rho2") & ps95.feasible.astype(bool)].groupby(["det", "signal"]).recall.mean()
    L = ["## C. Unseen data, X49 protocol (report only)", "",
         "| detector | " + " | ".join(f"bytes at 0.95, {s}" for s in SIGS_C) + " | "
         + " | ".join(f"budget-2x recall, {s}" for s in SIGS_C) + " |", "|---|" + "---|" * (2 * len(SIGS_C))]
    for d in dets:
        L.append(f"| {NAMES[d]} | " + " | ".join("-" if np.isnan(v) else f"{v:.2f}" for v in B[d]) + " | "
                 + " | ".join(f"{r2.get((d, s), np.nan):.3f}" for s in SIGS_C) + " |")
    return L + [""]


def main():
    if len(_s.argv) > 1 and _s.argv[1] == "birdvox":
        return run_birdvox()
    if len(_s.argv) > 1 and _s.argv[1] == "unseen":
        return run_unseen()
    La, ra, r0 = part_a()
    Lb, rb = part_b()
    Lc = part_c()
    feas = r0 >= 0.3
    s = ra["Sp"]
    f1 = (("stateful level on fresh segments (margin 0.05)" if (s[1] >= -0.05 and s[2] <= 0.05) else
           "not recovered" if s[2] < 0 else "inconclusive") if feas else "not testable (feasibility not met)")
    if rb:
        q = rb["Sp"]
        f2 = (f"Sp / stateful {q[0]:.3f} ({q[1]:.2f}-{q[2]:.2f}) -> **"
              + ("stateful level on the fresh seed (margin 5 %)" if q[2] <= 1.05 else "not shown") + "**; page-local "
              f"{rb['R2w'][0]:.3f} ({rb['R2w'][1]:.2f}-{rb['R2w'][2]:.2f})")
    else:
        f2 = "**not run yet**"
    L = ["# X65: pair-exact recency-weighted write-time sketch, confirmatory (2026-12-01)", ""] + La + Lb + Lc + [
        "## Decisions (fixed before running)", "",
        f"- Feasibility (A, stateful recall >= 0.3): **{'met' if feas else 'not met'}** ({r0:.3f})",
        f"- F1 (A): Sp minus stateful {s[0]:+.3f} ({s[1]:+.3f} to {s[2]:+.3f}) -> **{f1}**",
        f"- F2 (B): {f2}"]
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X65_recency_sketch_confirm.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
