"""SM12 smoke (SPEC/experiments.md SM12, rules fixed before the audio was downloaded): feasibility on DCLDE 2018 HARP
WAT-OC_01 right whale upcalls, 1 kHz working rate, in-sample budget-10x recall.

    cd host && python3 -P exp2/sm12.py   # -> results/smoke/SM12_watoc.md
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _jobs import JOBS  # noqa: E402  (2 processes max)

import csv
import datetime as dt
import gzip
import subprocess
from multiprocessing import Pool

import numpy as np
import pandas as pd
import scipy.signal

import sm8  # noqa: E402
import x52  # noqa: E402
from x52 import P, ROOT  # noqa: E402

FS = 1000
L = 64 * P
DATA = ROOT / "host" / "realdata" / "watoc"
OUT = ROOT / "results" / "smoke"


def labels():
    out = []
    with open(DATA / "WAT_OC_LF_full.csv", newline="", encoding="utf-8-sig", errors="replace") as fh:
        for r in csv.reader(fh):
            if len(r) >= 5 and r[2] == "Eg":
                a, b = dt.datetime.fromisoformat(r[3]), dt.datetime.fromisoformat(r[4])
                out.append(a + (b - a) / 2)
    return np.array(sorted(out), dtype="datetime64[ms]")


def front_end():
    return x52.stress.quantize(scipy.signal.firwin(16, [50, 250], pass_zero=False, fs=FS))


def read(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "s16le", "-ac", "1", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, "<i2").astype(float)
    return np.rint(scipy.signal.resample_poly(x, 1, 2)).astype(np.int64)


def main():
    OUT.mkdir(exist_ok=True)
    lab = labels()
    h = list(front_end())
    trs, spans = [], []
    for f in sorted(DATA.glob("*.flac")):
        x = read(f)
        t0 = np.datetime64(dt.datetime.strptime(f.name[10:23], "%y%m%d_%H%M%S"), "ms")
        spans.append((t0, t0 + np.timedelta64(int(len(x) * 1000 / FS), "ms")))
        for k in range(len(x) // L):
            s0 = t0 + np.timedelta64(int(k * L * 1000 / FS), "ms")
            rel = (lab[(lab >= s0) & (lab < s0 + np.timedelta64(int(L * 1000 / FS), "ms"))] - s0) / np.timedelta64(1, "ms") * FS / 1000
            trs.append(dict(sig="WATOC", tid=f"{f.name}:{k}", group="watoc", x=x[k * L:(k + 1) * L], h=h,
                            truth=np.sort(np.rint(rel).astype(np.int64)), tol=2048, dmerge=2048))
        del x
    inside = sum(any(a <= t < b for a, b in spans) for t in lab)
    with Pool(JOBS) as pool:
        out = pool.map(sm8.run_trial, trs, chunksize=4)
    df = pd.DataFrame([r for o in out for r in o], columns=sm8.COLS)
    with gzip.open(OUT / "SM12_curves.csv.gz", "wt", newline="") as fh:
        df.to_csv(fh, index=False)
    G = x52.group_pooled(df.assign(group="all"))
    nt = int(df[df.det == "D2"].groupby("trial").n_truth.first().sum())
    Lr = ["# SM12 smoke: DCLDE 2018 HARP WAT-OC_01 right whale upcalls (2026-12-01, feasibility)", "",
          f"{len(trs)} segments of 64 pages at 1 kHz; {len(lab)} labels, {inside} inside a file span; {nt} scored calls; "
          "in-sample best recall within 10x the true-event bytes.", "",
          "| detector | best recall at rho <= 10 | rho | precision |", "|---|---|---|---|"]
    res = {}
    for d in sm8.DETS:
        r = sm8.best(G, d)
        res[d] = r.recall if r is not None else np.nan
        Lr.append(f"| {d} | " + ("-" if r is None else f"{r.recall:.3f} | {r.rho:.1f} | {r.prec:.3f}") + " |")
    go = res["D2p"] >= 0.3
    Lr += ["", f"Feasibility (D2p >= 0.3): {res['D2p']:.3f}; page-local minus D2p (report only): {res['R2w'] - res['D2p']:+.3f}.", "",
           f"**Go/no-go (fixed before running): {'GO (HARP LF feasible)' if go else 'NO-GO'}**"]
    txt = "\n".join(Lr) + "\n"
    (OUT / "SM12_watoc.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
