"""X2: recall vs bytes for all first-stage detectors over structure x knob grids (SPEC v2.1).

    cd host && python exp2/run_x2.py [--variant main|snr3|snr4|snr6|snr8|L32] [--jobs 2]

Output: results/X2_curves[_<variant>].csv.gz (one row per trial x detector structure x knob)
        results/X2_d0[_<variant>].csv (D0: per-trial fixed tau with the truth)
Also checks PACT float against the bit-exact golden (X3 rule: F1 within 0.005 at k = 3.5).
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _jobs import JOBS  # noqa: E402  (2 processes max)


import argparse
import csv
import gzip
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "host"))
sys.path.insert(0, str(HERE))
from isp import defs, golden  # noqa: E402
import core  # noqa: E402
import dets as D  # noqa: E402
import trials as T  # noqa: E402

P = defs.PAGE_SAMPLES
import os
PILOT = os.environ.get("X2_PILOT") == "1"
COLS = ["signal", "trial", "group", "curve_only", "det", "struct", "knob", "n_truth", "M", "tp", "tp64",
        "bytes", "bytes_list", "M_nomerge", "bytes_nomerge", "ideal", "n"]
VARIANTS = {"main": (5.0, 16, 0, True), "snr3": (3.0, 16, 0, False), "snr4": (4.0, 16, 0, False),
            "snr6": (6.0, 16, 0, False), "snr8": (8.0, 16, 0, False), "L32": (5.0, 32, 0, False),
            "rep1": (5.0, 16, 1, False), "rep2": (5.0, 16, 2, False),
            "domain": (5.0, 16, 0, True), "paged": (5.0, 16, 0, True),     # X16, X17 (2026-11-29)
            "pagereset": (5.0, 16, 0, True),                                # X18 (2026-11-29)
            "x23": (5.0, 16, 0, True),                                      # X23 (2026-11-30)
            "x28": (5.0, 16, 0, True),                                      # X28 (2026-11-30): HW RUNNING mode
            "x31": (5.0, 16, 0, True),                                      # X31 (2026-11-30): HW integer PACT
            "x35": (5.0, 16, 0, True),                                      # X35 (2026-11-30): fixed warm-up
            "x37": (5.0, 16, 0, True),                                      # X37 (2026-11-30): cost decomposition, G_L
            "x39": (5.0, 16, 0, True),                                      # X39 (2026-11-30): periodic restart
            "x42": (5.0, 16, 0, True),                                      # X42 (2026-11-30): fair stateful start
            "x44": (5.0, 16, 0, True),                                      # X44 (2026-11-30): write-time sketch start
            "x46": (5.0, 16, 0, True),                                      # X46a (2026-11-30): zero-read reverse start
            "x46snr3": (3.0, 16, 0, False), "x46snr8": (8.0, 16, 0, False), # X46b: SNR sensitivity of the lookback family
            "x47w4": (5.0, 16, 0, True), "x47w16": (5.0, 16, 0, True),      # X47: score from page 4 / 16 only
            "x48": (5.0, 16, 0, True),                                      # X48: figure families, from page 16
            "x109": (5.0, 16, 0, True),                                     # X109: finite-window baseline, from page 16
            "x50": (5.0, 16, 0, True), "x50w0": (5.0, 16, 0, True),         # X50: datapath backward start (RBh)
            "x61": (5.0, 16, 0, True),                                      # X61: block-trimmed own-page start
            "x62": (5.0, 16, 0, True),                                      # X62: stored-sketch start
            "sm2": (5.0, 16, 0, True),                                      # SM2 smoke: adaptive lookback
            "sm5": (5.0, 16, 0, True),                                      # SM5 smoke: recency-weighted sketch
            "x65": (5.0, 16, 3, False),                                     # X65: Sp confirmatory, fresh injection seed
            "x40rep1": (5.0, 16, 1, False), "x40rep2": (5.0, 16, 2, False), # X40 (2026-11-30): seed repeats
            "x27rep1": (5.0, 16, 1, False), "x27rep2": (5.0, 16, 2, False)} # X27 (2026-11-30)
VARIANT = "main"
PAGED_DETS = ("P", "A1", "R2", "R3", "R4", "R5", "R6", "C1", "R2w", "R2h", "PH", "F1", "F2", "F4",
              "D2p", "HB", "HS", "G1", "G2", "G4", "GH1", "GH2", "K2", "K3", "K5", "S0", "S1", "RB", "RBh", "B1", "B2", "B4", "Rt", "Sa", "Sk", "A12", "A15", "A20", "Sr", "Sp", "FW2", "FWs")   # X17 / X18 / X23: page-local, page-scoped events


def run_trial(tr):
    y = golden.filter_y(tr["x"], tr["h"], 0, len(tr["x"]) // P).astype(float)
    n = len(y)
    truth = tr["truth"]
    a0 = {"x47w4": 4, "x47w16": 16, "x48": 16, "x109": 16, "x50": 16, "x61": 16, "x62": 16, "sm2": 16, "sm5": 16, "x65": 16}.get(VARIANT, 0) * P   # X47 / X48 / X50: score from page W only
    if a0:
        truth = np.asarray(truth)[np.asarray(truth) >= a0] - a0
    n_s = n - a0
    ideal = core.ideal_bytes(truth, n_s)
    base = [tr["sig"], tr["tid"], tr["group"], int(tr["curve_only"])]
    rows = []
    grid = D.grid_pilot() if PILOT else (D.grid_domain() if VARIANT == "domain" else
                                         D.grid_pagereset() if VARIANT == "pagereset" else
                                         D.grid_x23() if VARIANT == "x23" else
                                         D.grid_x28() if VARIANT == "x28" else
                                         [("P", D.pact, {}), ("PH", D.pact_hw, {})] if VARIANT == "x31" else
                                         D.grid_x35() if VARIANT == "x35" else
                                         D.grid_x37() if VARIANT == "x37" else
                                         D.grid_x39() if VARIANT == "x39" else
                                         D.grid_x42() if VARIANT == "x42" else
                                         D.grid_x44() if VARIANT == "x44" else
                                         D.grid_x46() if VARIANT.startswith(("x46", "x47")) else
                                         D.grid_x48() if VARIANT == "x48" else
                                         D.grid_x109() if VARIANT == "x109" else
                                         D.grid_x61() if VARIANT == "x61" else
                                         D.grid_x62() if VARIANT == "x62" else
                                         D.grid_sm2() if VARIANT == "sm2" else
                                         D.grid_sm5() if VARIANT == "sm5" else
                                         D.grid_x65() if VARIANT == "x65" else
                                         D.grid_x50() if VARIANT.startswith("x50") else
                                         D.grid_x40() if VARIANT.startswith("x40") else
                                         D.grid_x27() if VARIANT.startswith("x27") else D.grid())
    for det, fn, kw in grid:
        z, s, kind = fn(y, x=tr["x"], h=tr["h"], **kw) if det in ("S0", "S1", "RBh", "Sa", "A12", "A15", "A20", "Sr", "Sp") else fn(y, **kw)   # X44 / X50: raw
        knobs = D.KGRID if kind == "k" else D.RGRID
        ext = kw.get("sta", 0)
        for kb in knobs:
            off = kb if kind == "k" else 1 + (kb - 1) / 2
            ev = core.events_paged if ((VARIANT in ("paged", "pagereset", "x23", "x28", "x31", "x35", "x37", "x39", "x42", "x44") or VARIANT.startswith(("x27", "x40", "x46", "x47", "x48", "x109", "x50", "x61", "x62", "sm2", "sm5", "x65"))) and det in PAGED_DETS) else core.events
            pos = ev(z, s, kb, off, ext, tr["dmerge"])
            pos0 = ev(z, s, kb, off, ext, 0)
            if a0:                                                          # X47: drop the first W pages
                pos = pos[pos >= a0] - a0
                pos0 = pos0[pos0 >= a0] - a0
            rows.append(base + [det, D.sname(det, kw), float(kb), len(truth), len(pos),
                                core.match(pos, truth, tr["tol"]), core.match(pos, truth, 64),
                                core.nbytes(pos, n_s), core.REC * len(pos), len(pos0), core.nbytes(pos0, n_s), ideal, n_s])
    # D0: fixed tau on y - mean(y), chosen per trial with the truth (fixed-threshold bound only)
    s = y - y.mean()
    d0 = {}
    for q in np.unique(np.quantile(s, np.r_[np.linspace(0.5, 0.999, 400), np.linspace(0.999, 0.99999, 200)])):
        pos = core.events(s, s, q, q, 0, tr["dmerge"])
        if a0:
            pos = pos[pos >= a0] - a0
        tp = core.match(pos, truth, tr["tol"])
        rec = tp / max(1, len(truth))
        b = core.nbytes(pos, n_s)
        for R in (0.95, 0.99):
            if rec >= R and b < d0.get(R, (np.inf,))[0]:
                d0[R] = (b, rec, tp, len(pos))
    d0row = base + [len(truth), ideal, n_s] + [v for R in (0.95, 0.99) for v in d0.get(R, (np.nan,) * 4)]
    # golden check (PACT only, no merge, k = 3.5, FIFO cap as in golden)
    K = golden.k_to_K(3.5)
    g = golden.detect(tr["x"], tr["h"], defs.MODE_ROBUST, K=K, npages=n // P)
    gpos = np.array(sorted(p for _, p, _ in g.events), np.int64)
    z, s, _ = D.pact(y)
    fpos = core.events(z, s, 3.5, 3.5, 0, 0)
    if a0:
        gpos, fpos = gpos[gpos >= a0] - a0, fpos[fpos >= a0] - a0
    chk = base + [len(truth), len(gpos), core.match(gpos, truth, tr["tol"]),
                  len(fpos), core.match(fpos, truth, tr["tol"]), g.drop]
    return rows, d0row, chk


def f1(tp, m, nt):
    pd = tp / nt if nt else 0.0
    pr = tp / m if m else 1.0
    return 2 * pd * pr / (pd + pr) if pd + pr else 0.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--variant", default="main", choices=list(VARIANTS))
    ap.add_argument("--jobs", type=int, default=JOBS)
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    snr, plen, rep, ecg = VARIANTS[a.variant]
    global VARIANT
    VARIANT = a.variant
    trs = T.all_trials(snr, plen, rep, ecg)
    if a.limit:
        trs = trs[::max(1, len(trs) // a.limit)]
    t0 = time.time()
    with Pool(a.jobs) as pool:
        out = pool.map(run_trial, trs, chunksize=1)
    sfx = ("" if a.variant == "main" else f"_{a.variant}") + ("_pilot" if PILOT else "")
    res = ROOT / "results"
    with gzip.open(res / f"X2_curves{sfx}.csv.gz", "wt", newline="") as f:
        w = csv.writer(f)
        w.writerow(COLS)
        for rows, _, _ in out:
            w.writerows(rows)
    with open(res / f"X2_d0{sfx}.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["signal", "trial", "group", "curve_only", "n_truth", "ideal", "n"] +
                   [f"{c}_R{r}" for r in (95, 99) for c in ("bytes", "recall", "tp", "M")])
        w.writerows(d for _, d, _ in out)
    if a.variant == "main" and not PILOT:
        with open(res / "X3_pact_float_vs_golden.csv", "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["signal", "trial", "group", "curve_only", "n_truth", "M_golden", "tp_golden",
                        "M_float", "tp_float", "golden_fifo_drop"])
            w.writerows(c for _, _, c in out)
        by = {}
        for *_, c in out:
            d = by.setdefault(c[0], [])
            d.append((f1(c[6], c[5], c[4]), f1(c[8], c[7], c[4]), c[9]))
        print("PACT float vs golden, k = 3.5, mean F1 (golden / float / |diff|, FIFO drops):")
        for sig, v in by.items():
            v = np.array(v)
            print(f"  {sig:12s} {v[:, 0].mean():.4f} {v[:, 1].mean():.4f} {abs(v[:, 0].mean() - v[:, 1].mean()):.4f} drops {int(v[:, 2].sum())}")
    print(f"{len(trs)} trials, {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
