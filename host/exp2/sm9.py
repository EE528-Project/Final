"""SM9 smoke (SPEC/experiments.md SM9, go/no-go fixed before running): fin whale 20 Hz pulses as the negative control,
DCLDE 2013 MARU, one day at 125 Hz; in-sample budget-3x recall. Also usable for more days (X68) via days=.

    cd host && python3 -P exp2/sm9.py   # -> results/smoke/SM9_fin_control.md
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _jobs import JOBS  # noqa: E402  (2 processes max)

import csv
import datetime as dt
import gzip
import wave
from multiprocessing import Pool

import numpy as np
import pandas as pd
import scipy.signal

import core  # noqa: E402
import dets as D  # noqa: E402
import sm8  # noqa: E402
import x52  # noqa: E402
from x52 import P, ROOT, golden  # noqa: E402

FS = 125
L = 64 * P
A0 = 16 * P
TOL = DMERGE = 64
DATA = ROOT / "host" / "realdata" / "narw2013"
OUT = ROOT / "results" / "smoke"
DETS = ["D2", "D2p", "R2w", "G1", "G2", "Sp"]


def front_end():
    return x52.stress.quantize(scipy.signal.firwin(16, [15, 30], pass_zero=False, fs=FS))


def fin_labels():
    f = next(DATA.glob("*detection_log*.csv"))
    out = []
    with open(f, newline="", encoding="utf-8", errors="replace") as fh:
        for r in csv.DictReader(fh):
            if r["Species"] == "FIWH" and r["Detection_Confidence"] == "Detected":
                out.append(dt.datetime.fromisoformat(r["Start_DateTime_ISO8601"]).replace(tzinfo=None) + dt.timedelta(seconds=0.5))
    return np.array(sorted(out), dtype="datetime64[ms]")


def day_trials(day):
    files = sorted((DATA / "audio").glob(f"NOPP6_EST_{day}_*_CH10.wav"))
    xs = []
    for f in files:
        with wave.open(str(f)) as w:
            xs.append(np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float))
    x = np.rint(scipy.signal.resample_poly(np.concatenate(xs), 1, 16)).astype(np.int64)
    t0 = np.datetime64(dt.datetime.strptime(day, "%Y%m%d"), "ms")
    lab = fin_labels()
    h = list(front_end())
    out = []
    for k in range(len(x) // L):
        s0 = t0 + np.timedelta64(int(k * L * 1000 / FS), "ms")
        rel = (lab[(lab >= s0) & (lab < s0 + np.timedelta64(int(L * 1000 / FS), "ms"))] - s0) / np.timedelta64(1, "ms") * FS / 1000
        out.append(dict(sig="FIN", tid=f"{day}:{k}", group=day, x=x[k * L:(k + 1) * L], h=h,
                        truth=np.sort(np.rint(rel).astype(np.int64)), tol=TOL, dmerge=DMERGE))
    return out


def run_trial(tr):
    return [r for r in sm8.run_trial(tr) if r[3] in DETS]


def run(days):
    trs = [t for d in days for t in day_trials(d)]
    with Pool(JOBS) as pool:
        out = pool.map(run_trial, trs, chunksize=1)
    return trs, pd.DataFrame([r for o in out for r in o], columns=sm8.COLS)


def main():
    OUT.mkdir(exist_ok=True)
    trs, df = run(["20090328"])
    with gzip.open(OUT / "SM9_curves.csv.gz", "wt", newline="") as fh:
        df.to_csv(fh, index=False)
    df = df.assign(group="all")
    G = x52.group_pooled(df)
    nt = int(df[df.det == "D2"].groupby("trial").n_truth.first().sum())
    Lr = ["# SM9 smoke: fin whale 20 Hz pulses, negative control (2026-12-01, exploratory)", "",
          f"{len(trs)} segments of 64 pages at 125 Hz (17.5 min), one day, scored from page 16; {nt} scored pulses; "
          "in-sample best recall within 3x the true-event bytes.", "",
          "| detector | best recall at rho <= 3 | rho | precision |", "|---|---|---|---|"]
    res = {}
    for d in DETS:
        r = sm8.best(G, d, 3.0)
        res[d] = r.recall if r is not None else np.nan
        Lr.append(f"| {d} | " + ("-" if r is None else f"{r.recall:.3f} | {r.rho:.2f} | {r.prec:.3f}") + " |")
    feas = res["D2p"] >= 0.3
    Lr += ["", f"Feasibility (D2p >= 0.3): {res['D2p']:.3f}; page-local minus D2p (report only): {res['R2w'] - res['D2p']:+.3f}.", "",
           f"**Go/no-go (fixed before running): {'GO' if feas else 'NO-GO'}**"]
    txt = "\n".join(Lr) + "\n"
    (OUT / "SM9_fin_control.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
