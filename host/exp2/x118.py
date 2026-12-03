"""X118 (SPEC/experiments.md X118, fixed before computing): 15-min blue-whale presence within the SBD share -
write-time seismic-band log (theta_s) vs query-time whale theta (theta_w), on the X112 HARP files.

    cd host && systemd-run --user --scope -p MemoryMax=20G python3 -P exp2/x118.py   # -> results/X118_presence.md
"""
import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from multiprocessing import Pool  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import core  # noqa: E402
import dets as D  # noqa: E402
import x112  # noqa: E402
import x113  # noqa: E402
import x75  # noqa: E402
import sm15  # noqa: E402
from sm13 import grid_sm13, MERGE, A0  # noqa: E402
from x13 import ROOT  # noqa: E402

RES = ROOT / "results"
PER_S = 900.0
CS = (1, 2, 3, 5, 10, 20)


def run(uf):
    u, path = uf
    name = _p.Path(path).name
    xi50, _ = sm15.load(uf)
    t0 = x75.file_start(name)
    lab, _ = x75.labels(u)
    sec = (lab - t0) / np.timedelta64(1, "ms") / 1000.0
    rows = []
    for which, dets in (("s", ("D2p",)), ("w", ("D2p", "R2w", "GLs"))):
        y, fs = x113.theta_signal(path, which, xi50)
        n = len(y)
        per = int(PER_S * fs)
        j0, j1 = -(-A0 // per), n // per                 # complete periods after A0
        if j1 <= j0:
            continue
        ls = np.array([s_ for s_ in sec if 0 <= s_ * fs < n])
        nlab = len(ls)
        truth = np.zeros(j1, bool)
        for s_ in ls:
            j = int(s_ * fs) // per
            if j < j1:
                truth[j] = True
        tr = truth[j0:j1]
        P, N = int(tr.sum()), int((~tr).sum())
        for det, fn, kw in grid_sm13():
            if det not in dets:
                continue
            z, s, _ = fn(y, **kw)
            for k in D.KGRID:
                pos = core.events_paged(z, s, k, k, 0, MERGE)
                cnt = np.bincount(pos // per, minlength=j1)[j0:j1]
                for c in CS:
                    pr = cnt >= c
                    rows.append(dict(file=name, theta=which, det=det, struct=D.sname(det, kw), k=float(k), c=c,
                                     TP=int((pr & tr).sum()), FP=int((pr & ~tr).sum()), P=P, N=N, nlab=nlab, nper=j1 - j0))
            del z, s
        del y
    return rows


def main():
    files = x112.eq_files()
    with Pool(2) as pool:
        res = pool.map(run, files, chunksize=1)
    df = pd.DataFrame([r for rs in res for r in rs])
    df.to_csv(RES / "X118_rows.csv.gz", index=False)
    info = df.groupby("file")[["P", "N", "nlab", "nper"]].first()
    elig = sorted(info[(info.nlab >= 10) & (info.P >= 2) & (info.N >= 2)].index)
    feas = len(elig) >= 3
    df["J"] = df.TP / df.P.clip(lower=1) - df.FP / df.N.clip(lower=1)
    out = {}
    for th, det in (("s", "D2p"), ("w", "D2p"), ("w", "R2w"), ("w", "GLs")):
        d = df[(df.theta == th) & (df.det == det) & df.file.isin(elig)]
        tab = d.pivot_table(index=["struct", "k", "c"], columns="file", values="J")
        vals, ch = [], []
        for f in elig:
            best = tab[[g for g in elig if g != f]].mean(axis=1).idxmax()
            vals.append(float(tab.loc[best, f])); ch.append(best)
        out[(th, det)] = (np.array(vals), ch)
    m = lambda a: float(np.nanmean(a))  # noqa: E731
    v1 = m(out[("w", "D2p")][0]) - m(out[("s", "D2p")][0]) >= 0.20
    v2 = m(out[("w", "D2p")][0]) >= 0.30
    f = lambda x: ("supported" if x else "not supported") if feas else "not judged (not feasible)"  # noqa: E731
    L = ["# X118: 15-min blue-whale presence within the SBD share - write-time theta_s log vs query-time theta_w (2026-12-03, confirmatory)", "",
         "X112 HARP files; period 15 min; present = >= 1 Bm label. theta_s: 50 Hz [3, 20] Hz stream D2p; theta_w: 500 Hz [20, 100] Hz. "
         "Presence = trigger count >= c. (structure, k, c) chosen on the other files (held-out Youden J = TPR - FPR). "
         "Answer size: 96 bits/day = 12 B/day.", "",
         "| file | labels | periods (present / absent) |", "|---|---|---|"]
    for fl, r in info.iterrows():
        L.append(f"| {fl} | {r.nlab} | {r.P} / {r.N}{'' if fl in elig else ' (not eligible)'} |")
    L += ["", "| theta | start | held-out J per eligible file | mean J |", "|---|---|---|---|"]
    for (th, det), (v, ch) in out.items():
        L.append(f"| {th} | {det} | " + ", ".join(f"{x:.2f}" for x in v) + f" | {m(v):.3f} |")
    L += ["", "Choices: " + "; ".join(f"{th}/{det}: " + ", ".join(f"{c[0]} k={c[1]} c={c[2]}" for c in ch) for (th, det), (v, ch) in out.items()), "",
          "## Decisions (fixed before computing)", "",
          f"- feasible: eligible files {len(elig)} (>= 3 needed)",
          f"- V1 (J theta_w - theta_s >= 0.20): {m(out[('w', 'D2p')][0]) - m(out[('s', 'D2p')][0]):+.3f} -> **{f(v1)}**",
          f"- V2 (J theta_w >= 0.30): {m(out[('w', 'D2p')][0]):.3f} -> **{f(v2)}**",
          f"- report: theta_w R2w {m(out[('w', 'R2w')][0]):.3f}, GLs {m(out[('w', 'GLs')][0]):.3f}",
          f"- **Overall: {f(v1 and v2)}**"]
    txt = "\n".join(L) + "\n"
    (RES / "X118_presence.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
