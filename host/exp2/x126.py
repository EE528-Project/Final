"""X126 (SPEC/experiments.md X126, fixed before download): Cape Cod Bay 2019 re-test of X125 (5 channels x 15 days).

    cd host && python3 -P exp2/x126.py cand    # candidates per (day pair, channel) -> results/X126_cand.csv.gz (2 processes)
    cd host && python3 -P exp2/x126.py         # policies with the X125 settings -> results/X126_ccb_retrieval.md

Settings frozen from X125: candidate detector, tau, session 2 h, N = 24 (N/2, 2N), policies, 24 h latency.
Reviewer: the published Koogu detections with score >= 0.75 on the same channel (item true if within [begin-1, end+1] s).
"""
import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _jobs import JOBS  # noqa: E402

import csv
import datetime as dt
import json
import re
import subprocess
from multiprocessing import Pool

import numpy as np
import pandas as pd
import scipy.ndimage

import x125  # noqa: E402  (scores, simulate, constants)

ROOT = _p.Path(__file__).resolve().parents[2]
RES = ROOT / "results"
D = ROOT / "host" / "realdata" / "narw_ccb2019"
CAND = RES / "X126_cand.csv.gz"
ROWS = RES / "X126_rows.jsonl"
TAU, N0 = 347.13, 24
THR = 0.75
FS = 2000
DAYS = []
_d = dt.date(2019, 2, 18)
while _d <= dt.date(2019, 6, 11):
    DAYS.append(_d); _d += dt.timedelta(8)
H = x125.HOUR


def ep(t):
    return (t - dt.datetime(1970, 1, 1)).total_seconds()


def fstart(name):
    m = re.search(r"_(\d{8})_(\d{6})Z", name)
    return ep(dt.datetime.strptime(m.group(1) + m.group(2), "%Y%m%d%H%M%S"))


def read5(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "s16le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, "<i2").reshape(-1, 5).astype(np.int64)


def pair_files(d0):
    tags = [d0.strftime("%Y%m%d"), (d0 + dt.timedelta(1)).strftime("%Y%m%d")]
    return sorted((p for p in (D / "audio").glob("*.flac") if any(f"_{t}_" in p.name for t in tags)), key=lambda p: fstart(p.name))


def pair_cand(d0):
    out = []
    prev, prev_end = None, None
    for p in pair_files(d0):
        x = read5(p)
        t0 = fstart(p.name)
        pre = 0
        if prev is not None and abs(prev_end - t0) < 0.5:
            x = np.concatenate([prev, x]); pre = len(prev)
        for c in range(5):
            t, sc = x125.scores(x[:, c])
            mx = scipy.ndimage.maximum_filter1d(sc, x125.PEAK, mode="nearest")
            k = np.flatnonzero((sc == mx) & (sc > 0) & (t * FS >= pre))
            out += [(d0.isoformat(), c + 1, t0 + t[i] - pre / FS, float(sc[i])) for i in k]
        n = len(x) - pre
        prev, prev_end = x[-60 * FS:], t0 + n / FS
    print(d0, len(out), flush=True)
    return out


def cand():
    with Pool(JOBS) as pool:
        res = pool.map(pair_cand, DAYS, chunksize=1)
    with pd.io.common.get_handle(CAND, "w", compression="gzip") as h:
        w = csv.writer(h.handle)
        w.writerow(["day", "ch", "t", "score"])
        for r in res:
            w.writerows(r)


def labels(d0):
    rows = []
    for dd in (d0, d0 + dt.timedelta(1)):
        f = D / "labels" / f"{dd.strftime('%Y%m%d')}.selections.txt"
        with open(f, newline="", encoding="utf-8", errors="replace") as fh:
            for r in csv.DictReader(fh, delimiter="\t"):
                if float(r["Score"]) < THR:
                    continue
                b = fstart(r["Begin File"]) + float(r["File Offset (s)"])
                rows.append((int(r["Channel"]), b, b + float(r["End Time (s)"]) - float(r["Begin Time (s)"])))
    return np.array(rows).reshape(-1, 3)


def unit(cd, lab, d0, ch):
    c = cd[(cd.day == d0.isoformat()) & (cd.ch == ch)].sort_values("t")
    t, sc = c.t.to_numpy(), c.score.to_numpy()
    L = lab[lab[:, 0] == ch]
    o = np.argsort(L[:, 1]); a, b = L[o, 1], L[o, 2]
    # item true if inside any [a-1, b+1]; intervals sorted by start
    i = np.searchsorted(a - 1, t, side="right") - 1
    bmax = np.maximum.accumulate(b + 1) if len(b) else b
    tr = (i >= 0) & (bmax[np.clip(i, 0, None)] >= t) if len(a) else np.zeros(len(t), bool)
    day0 = ep(dt.datetime.combine(d0, dt.time()))
    hrs = np.arange(int(day0 // H), int(day0 // H) + 24)
    return dict(t=t, sc=sc, tr=tr, h=np.floor(t / H).astype(int), hrs=hrs, pres=np.ones(24, bool),
                onlyp=np.zeros(24, bool), t1=day0 + 24 * H)


def main():
    cd = pd.read_csv(CAND)
    pols = [("F", x125.SESSION), ("R1", x125.SESSION), ("D", x125.SESSION), ("S0", x125.SESSION), ("S", x125.SESSION),
            ("S", 24 * H)]
    ROWS.unlink(missing_ok=True)
    for d0 in DAYS:
        lab = labels(d0)
        for ch in range(1, 6):
            U = unit(cd, lab, d0, ch)
            m = U["sc"] >= TAU
            det = set(np.unique(U["h"][m & U["tr"]]).tolist()) & set(U["hrs"].tolist())
            for nn, tag in ((N0, "N"), (N0 // 2, "N/2"), (2 * N0, "2N")):
                for pol, Tr in pols:
                    got, _ = x125.simulate(U, TAU, nn, pol, Tr)
                    row = dict(day=d0.isoformat(), ch=ch, Nlab=tag, pol=pol + ("" if Tr == x125.SESSION else "(Tr=24h)"),
                               detectable=len(det), conf=len(got & det),
                               cands_day=int((m & (U["t"] < U["t1"])).sum()))
                    with open(ROWS, "a") as fh:
                        fh.write(json.dumps(row) + "\n")
        print(d0, flush=True)
    report()


def report():
    df = pd.DataFrame([json.loads(l) for l in open(ROWS)])
    L = ["# X126: Cape Cod Bay 2019 re-test of link-capped retrieval (2026-12-03, registered)", "",
         f"X125 settings frozen (tau = {TAU}, 2-h sessions). Reviewer: published Koogu detections, score >= {THR}. "
         "Recall = hours confirmed within 24 h / hours with a true candidate (uncapped), pooled over node-days (channel x day).", ""]
    for tag in ("N", "N/2", "2N"):
        d = df[df.Nlab == tag]
        g = d.groupby("pol", sort=False)[["conf", "detectable"]].sum()
        rec = (g.conf / g.detectable).to_dict()
        L += [f"## {tag}", "", "| | " + " | ".join(g.index) + " |", "|---|" + "---|" * len(g),
              "| recall (pooled) | " + " | ".join(f"{v:.3f}" for v in rec.values()) + " |",
              "| missed hours | " + " | ".join(str(int(r.detectable - r.conf)) for r in g.itertuples()) + " |", ""]
        if tag == "N":
            byday = d.pivot_table(index=["day", "ch"], columns="pol", values="conf", aggfunc="sum")
            worse = float((byday["S"] < byday["F"]).mean())
            missF_h = int(g.loc["F"].detectable - g.loc["F"].conf)
            mF, mS = 1 - rec["F"], 1 - rec["S"]
            per_day = d[d.pol == "F"].groupby("day").cands_day.median()
            L += ["## Decisions (fixed before download; N)", "",
                  f"- Node-days: {len(byday)}; detectable hours {int(g.loc['F'].detectable)}; candidates per node-day median {int(d[d.pol == 'F'].cands_day.median())} "
                  f"(range of daily medians {int(per_day.min())}-{int(per_day.max())})",
                  f"- Feasible (F missed hours >= 30): {missF_h} -> **{'yes' if missF_h >= 30 else 'not feasible'}**"]
            if missF_h >= 30:
                L += [f"- G (F miss >= 0.05): {mF:.3f} -> **{'supported' if mF >= 0.05 else 'not supported'}**"]
                if mF >= 0.05:
                    L += [f"- P1 (S miss <= 0.5 x F miss): {mS:.3f} vs {0.5 * mF:.3f} -> **{'supported' if mS <= 0.5 * mF else 'not supported'}**",
                          f"- P2 (S >= R1): {rec['S']:.3f} vs {rec['R1']:.3f} -> **{'supported' if rec['S'] >= rec['R1'] else 'not supported'}**",
                          f"- P3 (S Tr=24h >= F): {rec['S(Tr=24h)']:.3f} vs {rec['F']:.3f} -> **{'supported' if rec['S(Tr=24h)'] >= rec['F'] else 'not supported'}**",
                          f"- P4 (node-days with S < F <= 10 %): {100 * worse:.1f} % -> **{'supported' if worse <= 0.10 else 'not supported'}**"]
            L += [f"- Report: D {rec['D']:.3f}, S0 {rec['S0']:.3f}", ""]
    txt = "\n".join(L) + "\n"
    (RES / "X126_ccb_retrieval.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    if len(_s.argv) > 1 and _s.argv[1] == "cand":
        cand()
    else:
        main()
