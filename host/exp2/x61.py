"""X61: block-trimmed own-page start (SPEC/experiments.md X61, rules fixed before running; confirmatory).

A. BirdVox (X55 segments): B1, B2, B4, Rt run here; D2, R2w, M, Sk, Sa, G1, G2 taken from the X60 curves (same segments,
   same scoring, each family selected on its own). Diagnostic: mean / (1.1829 x median) absolute deviation on
   event-free pages.
B. The seven design signals: `python exp2/run_x2.py --variant x61` writes results/X2_curves_x61.csv.gz; bytes at
   matched held-out recall 0.95 (X48 method).

    cd host && python exp2/x61.py birdvox     # part A curves
    cd host && python exp2/x61.py             # report -> results/X61_trimmed_start.md
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _jobs import JOBS  # noqa: E402  (2 processes max)

import csv
import gzip
import json
from multiprocessing import Pool

import numpy as np
import pandas as pd

import core  # noqa: E402
import dets as D  # noqa: E402
import x52  # noqa: E402
import x55  # noqa: E402
import x60  # noqa: E402
from x52 import P, UNITS, ROOT, golden, tint  # noqa: E402

A0 = x60.A0
S9 = x60.S9
NEW = [("B1", D.d2_running_blocktrim, dict(k=1)), ("B2", D.d2_running_blocktrim, dict(k=2)),
       ("B4", D.d2_running_blocktrim, dict(k=4)), ("Rt", D.d2_running_sampletrim, dict(q=0.10))]
NAMES = dict(x60.NAMES, B1="block-trimmed start, k = 1", B2="block-trimmed start, k = 2 (primary)",
             B4="block-trimmed start, k = 4", Rt="sample-trimmed start, 10 % (control)")
CURVES = ROOT / "results" / "X61_birdvox_curves.csv.gz"
DIAG = ROOT / "results" / "X61_birdvox_diag.json"


def run_trial(tr):
    y = golden.filter_y(tr["x"], tr["h"], 0, len(tr["x"]) // P).astype(float)
    n = len(y)
    truth = tr["truth"][tr["truth"] >= A0] - A0
    n_s = n - A0
    ideal = core.ideal_bytes(truth, n_s)
    rows = []
    for det, fn, extra in NEW:
        for a, b in S9:
            kw = dict(Tb=a, Ts=b, **extra)
            z, s, kind = D.per_page(fn)(y, **kw)
            for kb in D.KGRID:
                pos = core.events_paged(z, s, kb, kb, 0, tr["dmerge"])
                pos = pos[pos >= A0] - A0
                rows.append([tr["sig"], tr["tid"], tr["group"], det, D.sname("R2w", dict(Tb=a, Ts=b)), float(kb),
                             len(truth), len(pos), core.match(pos, truth, tr["tol"]), core.match(pos, truth, 64),
                             core.nbytes(pos, n_s), ideal, n_s])
    busy = set()
    for t in tr["truth"]:
        k = int(t) // P
        busy.update((k - 1, k, k + 1))
    ratios = []
    for k in range(n // P):
        if k in busy:
            continue
        seg = y[k * P:(k + 1) * P]
        mad_med = np.median(np.abs(seg - np.median(seg)))
        if mad_med > 0:
            ratios.append(float(np.abs(seg - seg.mean()).mean() / (x60.K_MAD * mad_med)))
    return rows, ratios


def run_birdvox():
    trs = [t for u in UNITS for t in x55.unit_trials(u)]
    with Pool(JOBS) as pool:
        out = pool.map(run_trial, trs, chunksize=1)
    with gzip.open(CURVES, "wt", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(x60.COLS)
        for rows, _ in out:
            w.writerows(rows)
    r = [v for _, rs in out for v in rs]
    DIAG.write_text(json.dumps(dict(ratio_median=float(np.median(r)), ratio_q25=float(np.quantile(r, 0.25)),
                                    ratio_q75=float(np.quantile(r, 0.75)), pages=len(r))))


def part_a():
    df = pd.concat([pd.read_csv(x60.CURVES, dtype={"group": str}), pd.read_csv(CURVES, dtype={"group": str})])
    G = x52.group_pooled(df)
    fams = ["D2", "R2w", "B1", "B2", "B4", "Rt", "M", "Sk", "Sa", "G1", "G2"]
    rec = {d: np.array([np.nan if r is None else r.recall for r in x55.held_out(G, d, x55.budget).values()]) for d in fams}
    L = ["## A. BirdVox (X55 segments, scored from page 16, budget-10x held-out recall, 6 units)", "",
         f"Stateful recall {np.nanmean(rec['D2']):.3f}.", "",
         "| detector | recall (mean) | difference to stateful (95 % t) |", "|---|---|---|"]
    res = {}
    for f in fams[1:]:
        m, lo, hi, _ = tint(rec[f] - rec["D2"])
        res[f] = (m, lo, hi)
        L.append(f"| {NAMES[f]} | {np.nanmean(rec[f]):.3f} | {m:+.3f} ({lo:+.3f} to {hi:+.3f}) |")
    t1b = tint(rec["B2"] - rec["R2w"])
    dg = json.loads(DIAG.read_text())
    return L + [""], res, t1b, dg


def part_b():
    import x2_report as XR
    import x41
    import x48
    from x36 import LIMITS
    from x37 import SIGS
    f = ROOT / "results" / "X2_curves_x61.csv.gz"
    if not f.exists():
        return ["## B. Seven design signals", "", "Not run.", ""], None
    df, _ = XR.load("x61")
    df = df[df.curve_only == 0]
    lab, ts, _ = [lim for lim in LIMITS if lim[0] == "SE33"][0]      # stateful with every T_s (X48 reference)
    parts = [df[df.det != "D2"]]
    d = df[(df.det == "D2") & df.struct.str.contains("|".join(f"Ts={t}\\)" for t in ts), regex=True)].copy()
    d["det"] = "SE"
    parts.append(d)
    df = pd.concat(parts, ignore_index=True)
    dets = ["SE", "R2w", "B1", "B2", "B4", "Rt", "G2"]
    pts = x48.curves(df, dets)
    B = {}
    for dd in dets:
        B[dd] = pd.Series([x41.at95(pts[(pts.det == dd) & (pts.signal == s)])[0] for s in SIGS], index=SIGS)
    nm = {"SE": "stateful (reference)", "R2w": "page-local, own-page start", "B1": NAMES["B1"], "B2": NAMES["B2"],
          "B4": NAMES["B4"], "Rt": NAMES["Rt"], "G2": "lookback L = 2"}
    L = ["## B. Seven design signals (bytes at matched held-out recall 0.95, scored from page 16)", "",
         "| family | " + " | ".join(SIGS) + " | / stateful (95 % t) | / own-page start (95 % t) |",
         "|---|" + "---|" * (len(SIGS) + 2)]
    res = {}
    for dd in dets:
        a = B[dd]
        ok = a.notna() & B["SE"].notna()
        m, lo, hi, _ = tint(np.log(a[ok] / B["SE"][ok]))
        ok2 = a.notna() & B["R2w"].notna()
        m2, lo2, hi2, _ = tint(np.log(a[ok2] / B["R2w"][ok2]))
        res[dd] = ((np.exp(m), np.exp(lo), np.exp(hi)), (np.exp(m2), np.exp(lo2), np.exp(hi2)))
        L.append(f"| {nm[dd]} | " + " | ".join("-" if np.isnan(x) else f"{x:.2f}" for x in a) +
                 f" | {np.exp(m):.3f} ({np.exp(lo):.2f}-{np.exp(hi):.2f}) | {np.exp(m2):.3f} ({np.exp(lo2):.2f}-{np.exp(hi2):.2f}) |")
    return L + [""], res


def main():
    if len(_s.argv) > 1 and _s.argv[1] == "birdvox":
        return run_birdvox()
    La, ra, t1b, dg = part_a()
    Lb, rb = part_b()
    eq = lambda r: r[1] >= -0.05 and r[2] <= 0.05
    t1 = ("block trimming removes the loss (within 0.05)" if eq(ra["B2"]) else "loss not removed within 0.05")
    t1 += f"; B2 minus own-page start {t1b[0]:+.3f} ({t1b[1]:+.3f} to {t1b[2]:+.3f})" + (
        " -> recovers part of the loss" if t1b[1] > 0 else "")
    t3 = "sample trimming fails (statistic mismatch)" if ra["Rt"][2] < 0 else "sample trimming does not fail"
    L = ["# X61: block-trimmed own-page start (2026-11-30, confirmatory)", ""] + La + Lb + [
        "## Decisions (fixed before running)", "",
        f"- T1 (BirdVox): **{t1}**",
        (f"- T2 (seven signals): B2 / own-page start {rb['B2'][1][0]:.3f} ({rb['B2'][1][1]:.2f}-{rb['B2'][1][2]:.2f}) -> **"
         + ("not worse than the own-page start (margin 5 %)" if rb["B2"][1][2] < 1.05 else "not shown") + "**; B2 / stateful "
         f"{rb['B2'][0][0]:.3f} ({rb['B2'][0][1]:.2f}-{rb['B2'][0][2]:.2f}) -> **"
         + ("at the stateful level (margin 5 %)" if rb["B2"][0][2] <= 1.05 else "not shown") + "**") if rb else
        "- T2 (seven signals): **not run yet**",
        f"- T3 (statistic principle, BirdVox): Rt {ra['Rt'][0]:+.3f} ({ra['Rt'][1]:+.3f} to {ra['Rt'][2]:+.3f}) -> **{t3}**",
        f"- Diagnostic: mean / (1.1829 x median) absolute deviation on {dg['pages']} event-free pages: median "
        f"{dg['ratio_median']:.3f} (IQR {dg['ratio_q25']:.3f}-{dg['ratio_q75']:.3f})"]
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X61_trimmed_start.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
