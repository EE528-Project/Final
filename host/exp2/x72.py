"""X72 (SPEC/experiments.md X72, rules fixed before the audio was downloaded; confirmatory prediction test): five further
Antarctic blue whale site-years, within-unit time-split selection (2-fold) at a budget of 10x.

    cd host && python3 -P exp2/x72.py run   # per-file curves
    cd host && python3 -P exp2/x72.py       # report -> results/X72_abz_sites.md
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _jobs import JOBS  # noqa: E402  (2 processes max)

import csv
import gzip
from multiprocessing import Pool

import numpy as np
import pandas as pd

import r1b  # noqa: E402
import sm8  # noqa: E402
import sm10  # noqa: E402
import x67c  # noqa: E402
from x52 import ROOT, tint  # noqa: E402

SITES = ["kerguelen2014", "kerguelen2015", "casey2017", "ballenyislands2015", "maudrise2014"]
CURVES = ROOT / "results" / "X72_abz_file_curves.csv.gz"
DETS = ["D2p", "D2", "R2w", "G1", "G2", "RB", "Sp"]


def run_file(args):
    site, path = args
    acc = {}
    for tr in sm10.file_trials(site, path):
        for r in sm8.run_trial(tr):
            k = (r[3], r[4], r[5])
            acc[k] = acc.get(k, 0) + np.array(r[6:13], np.int64)
    return site, path.name, acc


def run():
    tasks = [(s, f) for s in SITES for f in sorted(sm10.site_dir(s).glob("*.wav"))]
    with Pool(JOBS) as pool, gzip.open(CURVES, "wt", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["group", "file", "det", "struct", "knob", "n_truth", "M", "tp", "tp64", "bytes", "ideal", "n"])
        for site, name, acc in pool.imap_unordered(run_file, tasks, chunksize=2):
            for (det, s, kb), v in sorted(acc.items()):
                w.writerow([site, name, det, s, kb, *v.tolist()])


def main():
    if len(_s.argv) > 1 and _s.argv[1] == "run":
        return run()
    df = pd.read_csv(CURVES)
    val = {d: {} for d in DETS}
    slope, notes = {}, []
    for u in SITES:
        du = df[df.group == u]
        files = sorted(du.file.unique())
        A, B = files[:len(files) // 2], files[len(files) // 2:]
        pa, pb = x67c.pooled(du[du.file.isin(A)]), x67c.pooled(du[du.file.isin(B)])
        na = int(pa[pa.det == "D2p"].n_truth.max()) if len(pa) else 0
        nb = int(pb[pb.det == "D2p"].n_truth.max()) if len(pb) else 0
        allp = x67c.pooled(du)
        q = allp[allp.det == "D2p"]
        r5 = q[q.rho <= 5].recall.max() if (q.rho <= 5).any() else np.nan
        r20 = q[q.rho <= 20].recall.max() if (q.rho <= 20).any() else np.nan
        slope[u] = r20 - r5
        if min(na, nb) < 10:
            notes.append(f"{u}: excluded ({na} / {nb} calls in the halves)")
            continue
        for d in DETS:
            v = [x67c.fold(pa, pb, d), x67c.fold(pb, pa, d)]
            val[d][u] = np.nanmean(v) if not all(np.isnan(v)) else np.nan
    units = [u for u in SITES if u in val["D2p"] and not np.isnan(val["D2p"][u]) and not np.isnan(val["R2w"].get(u, np.nan))]
    L = ["# X72: Antarctic blue whale, five further site-years, within-unit time-split selection (2026-12-01, confirmatory)", "",
         f"Units used: {', '.join(units)}. " + "; ".join(notes), "",
         "| detector | recall (mean) | minus D2p (95 % t; sign-flip p) |", "|---|---|---|"]
    res = {}
    for d in DETS:
        dd = np.array([val[d].get(u, np.nan) - val["D2p"][u] for u in units])
        dd = dd[~np.isnan(dd)]
        m, lo, hi, _ = tint(dd) if len(dd) > 1 else (np.nan,) * 4
        p = r1b.signflip(dd) if d != "D2p" and len(dd) else 1.0
        res[d] = (m, lo, hi, p, dd)
        L.append(f"| {d} | {np.nanmean([val[d].get(u, np.nan) for u in units]):.3f} | {m:+.3f} ({lo:+.3f} to {hi:+.3f}; p = {p:.3f}) |")
    m, lo, hi, p, dd = res["R2w"]
    allneg = len(dd) == 5 and (dd < 0).all()
    v = ("loss on blue whale sites (prediction correct)" if (hi < 0 and allneg) else
         "no loss (prediction wrong, as at casey2014)" if lo > -0.03 else "inconclusive")
    L += ["", f"**Decision (fixed before the audio was downloaded): {v}** (page-local minus D2p {m:+.3f}, {lo:+.3f} to {hi:+.3f}, {len(dd)} units)", "",
          "Per unit (D2p / R2w / G2 / Sp; slope of D2p recall 5x to 20x): " + "; ".join(
              f"{u}: {val['D2p'][u]:.2f} / {val['R2w'][u]:.2f} / {val['G2'].get(u, np.nan):.2f} / {val['Sp'].get(u, np.nan):.2f}; {slope[u]:+.2f}" for u in units)]
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X72_abz_sites.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
