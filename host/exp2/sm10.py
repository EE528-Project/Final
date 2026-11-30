"""SM10 smoke (SPEC/experiments.md SM10, rules fixed before the audio was downloaded): Antarctic blue whale ABZ calls,
BioDCASE 2025 Task 2, casey2014, 250 Hz; in-sample budget-10x recall per detector. Helpers are reused by the
confirmatory test.

    cd host && python3 -P exp2/sm10.py   # -> results/smoke/SM10_abz.md
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _jobs import JOBS  # noqa: E402  (2 processes max)

import csv
import datetime as dt
import gzip
from multiprocessing import Pool

import numpy as np
import pandas as pd
import scipy.io.wavfile
import scipy.signal

import sm8  # noqa: E402
import x52  # noqa: E402
from x52 import P, ROOT  # noqa: E402

FS = 250
L = 64 * P
TOL = DMERGE = 2048
DATA = ROOT / "host" / "realdata" / "abz"
OUT = ROOT / "results" / "smoke"
POS = ("bma", "bmb", "bmz")


def front_end():
    return x52.stress.quantize(scipy.signal.firwin(16, [20, 30], pass_zero=False, fs=FS))


def site_dir(site):
    return next(p for p in DATA.glob(f"*/audio/{site}") if p.is_dir())


def labels(site):
    f = next(DATA.glob(f"*/annotations/{site}.csv"))
    out = []
    with open(f, newline="", encoding="utf-8", errors="replace") as fh:
        for r in csv.DictReader(fh):
            if r["annotation"] in POS:
                a = dt.datetime.fromisoformat(r["start_datetime"]).astimezone(dt.timezone.utc).replace(tzinfo=None)
                b = dt.datetime.fromisoformat(r["end_datetime"]).astimezone(dt.timezone.utc).replace(tzinfo=None)
                out.append(a + (b - a) / 2)
    return np.array(sorted(out), dtype="datetime64[ms]")


def file_start(name):
    return np.datetime64(dt.datetime.strptime(name[:19], "%Y-%m-%dT%H-%M-%S"), "ms")


def read(path):
    fs, x = scipy.io.wavfile.read(path)
    if fs != FS:
        raise ValueError(f"{path.name}: {fs} Hz")
    x = np.asarray(x)
    if x.dtype.kind == "f":
        x = np.clip(np.rint(x * 32767.0), -32768, 32767)
    return x.astype(np.int64)


def file_trials(site, path, lab=None):
    lab = labels(site) if lab is None else lab
    x = read(path)
    t0 = file_start(path.name)
    h = list(front_end())
    out = []
    for k in range(len(x) // L):
        s0 = t0 + np.timedelta64(int(k * L * 1000 / FS), "ms")
        rel = (lab[(lab >= s0) & (lab < s0 + np.timedelta64(int(L * 1000 / FS), "ms"))] - s0) / np.timedelta64(1, "ms") * FS / 1000
        out.append(dict(sig="ABZ", tid=f"{path.name}:{k}", group=site, x=x[k * L:(k + 1) * L], h=h,
                        truth=np.sort(np.rint(rel).astype(np.int64)), tol=TOL, dmerge=DMERGE, t0=str(s0)))
    return out


def run_file(args):
    site, path = args
    return [r for tr in file_trials(site, path) for r in sm8.run_trial(tr)]


def main():
    OUT.mkdir(exist_ok=True)
    site = "casey2014"
    files = sorted(site_dir(site).glob("*.wav"))
    with Pool(JOBS) as pool:
        out = pool.map(run_file, [(site, f) for f in files], chunksize=1)
    df = pd.DataFrame([r for o in out for r in o], columns=sm8.COLS)
    with gzip.open(OUT / "SM10_curves.csv.gz", "wt", newline="") as fh:
        df.to_csv(fh, index=False)
    df = df.assign(group="all")
    G = x52.group_pooled(df)
    nt = int(df[df.det == "D2"].groupby("trial").n_truth.first().sum())
    Lr = ["# SM10 smoke: Antarctic blue whale ABZ calls, casey2014 (2026-12-01, exploratory)", "",
          f"{df.trial.nunique()} segments of 64 pages (250 Hz, 8.7 min), scored from page 16; {nt} scored calls; in-sample "
          "best recall within 10x the true-event bytes.", "",
          "| detector | best recall at rho <= 10 | rho | precision | structure, knob |", "|---|---|---|---|---|"]
    res = {}
    for d in sm8.DETS:
        r = sm8.best(G, d)
        res[d] = r.recall if r is not None else np.nan
        Lr.append(f"| {d} | " + ("-" if r is None else f"{r.recall:.3f} | {r.rho:.1f} | {r.prec:.3f} | {r.struct}, {r.knob}") + " |")
    feas = res["D2p"] >= 0.3
    gap = res["D2p"] - res["R2w"]
    v = ("GO" if gap >= 0.05 else "differs from prediction (no loss)") if feas else "NO-GO (not feasible)"
    Lr += ["", f"Feasibility (D2p >= 0.3): {res['D2p']:.3f}; D2p minus page-local: {gap:+.3f}.", "",
           f"**Go/no-go (fixed before running): {v}**"]
    txt = "\n".join(Lr) + "\n"
    (OUT / "SM10_abz.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
