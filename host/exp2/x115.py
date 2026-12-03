"""X115 (SPEC/experiments.md X115, fixed before computing): SBD-share operating point on Iliamna (SM13c pipeline, wider k).

    cd host && python3 -P exp2/x115.py [--jobs 2]   # -> results/X115_sbd_operating_point.md, X115_curves.csv.gz
"""
import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
if "--c" not in _s.argv:
    _s.argv.append("--c")
import csv
import gzip
from multiprocessing import Pool

import numpy as np
import pandas as pd

import dets as D  # noqa: E402
D.KGRID = np.round(np.concatenate([np.arange(1.0, 6.0001, 0.25), np.arange(6.5, 30.0001, 0.5)]), 2)
import sm13  # noqa: E402
from _jobs import JOBS  # noqa: E402
from x13 import ROOT  # noqa: E402

RES = ROOT / "results"
SBD = 9.0


def held_sbd(df, det):
    gd = df[df.det == det]
    units = sorted(df.group.unique())
    rec, perday = [], []
    for u in units:
        oth = gd[gd.group != u]
        ok = oth[oth.per_day <= SBD].groupby(["struct", "knob"])
        cnt = ok.group.nunique()
        mean = ok.recall.mean()[cnt == len(units) - 1]
        if mean.empty:
            rec.append(np.nan); perday.append(np.nan); continue
        best = max(mean.index, key=lambda i: (mean[i], i[1]))
        r = gd[(gd.group == u) & (gd.struct == best[0]) & (gd.knob == best[1])]
        rec.append(float(r.recall.iloc[0])); perday.append(float(r.per_day.iloc[0]))
    return np.array(rec), np.array(perday), units


def main():
    jobs = int(_s.argv[_s.argv.index("--jobs") + 1]) if "--jobs" in _s.argv else JOBS
    with Pool(min(jobs, JOBS)) as pool:
        out = pool.map(sm13.run, sm13.STATIONS, chunksize=1)
    rows = [r for rs in out for r in rs]
    with gzip.open(RES / "X115_curves.csv.gz", "wt", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(sm13.COLS)
        w.writerows(rows)
    df = pd.DataFrame(rows, columns=sm13.COLS)
    df["recall"] = df.tp / df.n_truth.clip(lower=1)
    df["per_day"] = df.M / (df.n / sm13.FS / 86400.0)
    L = ["# X115: SBD-share operating point (<= 9 candidates/day/stream) on Iliamna (2026-12-03, confirmatory, small)", "",
         "SM13c pipeline with k up to 30. Held-out: (structure, k) with <= 9 candidates/day on the other two stations and the "
         "highest mean recall there, applied to the held-out station.", "",
         "| detector | held-out recall per station | candidates/day per station | mean recall |", "|---|---|---|---|"]
    R = {}
    for det in ["D2p", "R2w", "GLs", "G2", "FW2"]:
        r, pdy, units = held_sbd(df, det)
        R[det] = r
        L.append(f"| {det} | " + ", ".join(f"{u} {v:.2f}" for u, v in zip(units, r)) + " | " +
                 ", ".join(f"{v:.1f}" for v in pdy) + f" | {np.nanmean(r):.3f} |")
    b1 = np.nanmean(R["D2p"]) >= 0.3
    d1, d2 = np.nanmean(R["R2w"] - R["D2p"]), np.nanmean(R["GLs"] - R["D2p"])
    b2 = d1 >= -0.05 and d2 >= -0.05
    L += ["", "## Decisions (fixed before computing)", "",
          f"- B1 (D2p held-out SBD recall >= 0.3): {np.nanmean(R['D2p']):.3f} -> **{'supported' if b1 else 'not supported'}**",
          f"- B2 (R2w - D2p >= -0.05 and GLs - D2p >= -0.05): {d1:+.3f}, {d2:+.3f} -> **{'supported' if b2 else 'not supported'}**"]
    txt = "\n".join(L) + "\n"
    (RES / "X115_sbd_operating_point.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
