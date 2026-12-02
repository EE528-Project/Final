"""X113 (SPEC/experiments.md X113, fixed before computing): one pre-deployment theta cannot serve both users of one
hydrophone archive. 2 x 2 (user x theta) on the X112 files, stream D2p.

    cd host && python3 -P exp2/x113.py [--jobs 1]     # -> results/X113_cross_theta.md, results/X113_curves.csv.gz
"""
import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _jobs import JOBS  # noqa: E402

import csv
import gzip
from multiprocessing import Pool

import numpy as np
import pandas as pd
import scipy.signal

import core  # noqa: E402
import dets as D  # noqa: E402
import x112  # noqa: E402  (registers the X112 units)
import x75  # noqa: E402
import x52  # noqa: E402
import sm15  # noqa: E402
from r1 import envelope_at  # noqa: E402
from sm13 import grid_sm13, at95, held_out, MERGE, A0, R10, P  # noqa: E402
from x6 import golden  # noqa: E402
from x13 import ROOT  # noqa: E402

RES = ROOT / "results"
HALF_W = 4.096                     # s, X75 TOL 2,048 samples at 500 Hz


def theta_signal(path, which, xi50):
    """Detector input y for theta_s (50 Hz, SM15 path, gain-adjusted xi50) or theta_w (500 Hz, X75 path)."""
    if which == "s":
        h = sm15.x26.q15(scipy.signal.firwin(16, sm15.BAND, pass_zero=False, fs=sm15.FS), safe=True)
        return golden.filter_y(xi50, h, 0, len(xi50) // P).astype(float), sm15.FS
    x = np.fromfile(path, dtype="<i2").astype(np.int64)
    x = x[:(len(x) // P) * P]
    h = list(x52.stress.quantize(scipy.signal.firwin(16, [20, 100], pass_zero=False, fs=500)))
    return golden.filter_y(x, h, 0, len(x) // P).astype(float), 500


def run(uf):
    u, path = uf
    name = _p.Path(path).name
    xi50, ev = sm15.load(uf)                       # earthquake rows in 50 Hz samples
    t0 = x75.file_start(name)
    lab, _ = x75.labels(u)
    rows = []
    for which in ("s", "w"):
        y, fs = theta_signal(path, which, xi50)
        r = fs / sm15.FS
        n_s = len(y) - A0
        users = {}
        vis = [e for e in ev if e["snr"] >= sm15.SNR_MIN]
        exc = [e for e in ev if not (e["snr"] >= sm15.SNR_MIN)]
        users["eq"] = ([(int(e["a"] * r) - A0, int(e["b"] * r) - A0) for e in vis if e["a"] * r >= A0],
                       [(int(e["a"] * r) - A0, int(e["b"] * r) - A0) for e in exc],
                       [int(e["tp"] * r) - A0 for e in vis if e["a"] * r >= A0])
        sec = (lab - t0) / np.timedelta64(1, "ms") / 1000.0
        mid = [float(s_) * fs for s_ in sec if 0 <= s_ * fs < len(y)]
        users["wh"] = ([(int(m - HALF_W * fs) - A0, int(m + HALF_W * fs) - A0) for m in mid if m - HALF_W * fs >= A0], [],
                       [int(m) - A0 for m in mid if m - HALF_W * fs >= A0])
        for det, fn, kw in grid_sm13():
            if det != "D2p":
                continue
            z, s, _ = fn(y, **kw)
            for k in D.KGRID:
                pos0 = core.events_paged(z, s, k, k, 0, MERGE)
                pos0 = pos0[pos0 >= A0] - A0
                for usr, (win, xw, tru) in users.items():
                    pos = pos0
                    for a, b in xw:
                        pos = pos[~((pos >= a) & (pos < b))]
                    tp = sum(1 for a, b in win if ((pos >= a) & (pos < b)).any())
                    truth = np.array(sorted(tru), np.int64)
                    rows.append([name, f"{usr}|{which}", D.sname(det, kw), float(k), len(truth), len(pos), tp,
                                 core.nbytes(pos, n_s), core.ideal_bytes(truth, n_s), n_s])
        del y
    return rows


COLS = ["group", "det", "struct", "knob", "n_truth", "M", "tp", "bytes", "ideal", "n"]


def main():
    jobs = int(_s.argv[_s.argv.index("--jobs") + 1]) if "--jobs" in _s.argv else JOBS
    with Pool(min(jobs, JOBS)) as pool:
        res = pool.map(run, x112.eq_files(), chunksize=1)
    rows = [r for rs in res for r in rs]
    with gzip.open(RES / "X113_curves.csv.gz", "wt", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(COLS)
        w.writerows(rows)
    df = pd.DataFrame(rows, columns=COLS)
    df["recall"] = df.tp / df.n_truth.clip(lower=1)
    df["rho"] = df.bytes / df.ideal.clip(lower=1)
    rec10 = lambda g: envelope_at(g.rho.to_numpy(), g.recall.to_numpy(), R10)  # noqa: E731
    out = {}
    for usr, mn in (("eq", 3), ("wh", 10)):
        files = sorted(df[(df.det == f"{usr}|s")].groupby("group").n_truth.first().loc[lambda v: v >= mn].index)
        for th in ("s", "w"):
            d = df[(df.det == f"{usr}|{th}") & df.group.isin(files)]
            out[(usr, th)] = (held_out(d, f"{usr}|{th}", at95), held_out(d, f"{usr}|{th}", rec10), files)
    L = ["# X113: one pre-deployment theta for two users of one hydrophone archive (2026-12-03, confirmatory)", "",
         "X112 files; stream D2p; theta_s = 50 Hz [3, 20] Hz, theta_w = 500 Hz [20, 100] Hz. (a) bytes at held-out recall 0.95, "
         "(b) held-out recall at 10 x the true-event bytes; structure chosen on the other files.", "",
         "| user | theta | files | (a) per file | (b) per file | (b) mean |", "|---|---|---|---|---|---|"]
    for (usr, th), (a, b, files) in out.items():
        L.append(f"| {usr} | {th} | {len(files)} | " + ", ".join("-" if np.isnan(v) else f"{v:.0f}" for v in a) + " | " +
                 ", ".join(f"{v:.3f}" for v in b) + f" | {np.nanmean(b):.3f} |")

    def gm(a, b):
        r = np.asarray(a, float) / np.asarray(b, float)
        r = r[np.isfinite(r) & (r > 0)]
        return float(np.exp(np.mean(np.log(r)))) if len(r) else np.nan
    b_ws, b_ww = np.nanmean(out[("wh", "s")][1]), np.nanmean(out[("wh", "w")][1])
    a_es, a_ew = out[("eq", "s")][0], out[("eq", "w")][0]
    q1 = b_ws <= 0.5 * b_ww
    reach = ~np.isnan(a_ew)
    q2 = (not reach.all()) or gm(a_ew, a_es) >= 2.0
    L += ["", "## Decisions (fixed before computing)", "",
          f"- Q1 (whale user: (b) under theta_s <= half of (b) under theta_w): {b_ws:.3f} vs {b_ww:.3f} -> **{'supported' if q1 else 'not supported'}**",
          f"- Q2 (earthquake user: (a) under theta_w >= 2 x theta_s, or theta_w does not reach 0.95): reached in "
          f"{int(reach.sum())} of {len(reach)} files, geometric ratio {gm(a_ew, a_es):.2f} -> **{'supported' if q2 else 'not supported'}**",
          f"- **Overall: {'supported' if (q1 and q2) else 'not supported'}**"]
    txt = "\n".join(L) + "\n"
    (RES / "X113_cross_theta.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
