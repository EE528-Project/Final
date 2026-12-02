"""X102 (SPEC/experiments.md X102, fixed before running): NBM with folds disjoint in recording chain.

    cd host && python3 -P exp2/x102.py realdata/nbm/x100            # -> results/X102_nbm_chainfold.md
    cd host && python3 -P exp2/x102.py realdata/nbm/x100 --analyse
Group = WAV LIST/INFO IART (casefold, stored only as a hash) if present, else the header signature
(sample rate, bits, channels, chunk order). Groups go whole to the fold with the fewest trials.
Reads untrusted downloaded files only as data.
"""
import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _jobs import JOBS  # noqa: E402

import csv
import gzip
import hashlib
import re
import struct
from collections import defaultdict
from multiprocessing import Pool

import numpy as np
import pandas as pd

import x52  # noqa: E402
import x62  # noqa: E402
import x100  # noqa: E402
from x52 import ROOT, tint  # noqa: E402
from x100c import cell  # noqa: E402

GROUPS = x100.GROUPS
CURVES = ROOT / "results" / "X102_curves.csv.gz"
GFILE = ROOT / "results" / "X102_groups.csv"


def chain(path):
    f = open(path, "rb"); f.read(12); ids, art, fmt = [], None, None
    while True:
        b = f.read(8)
        if len(b) < 8:
            break
        cid, sz = b[:4].decode("latin1"), struct.unpack("<I", b[4:])[0]
        d = f.read(sz) if cid in ("fmt ", "LIST") else None
        if d is None:
            f.seek(sz + (sz & 1), 1)
        elif sz & 1:
            f.read(1)
        if cid == "fmt ":
            fmt = (struct.unpack("<I", d[4:8])[0], struct.unpack("<H", d[14:16])[0], struct.unpack("<H", d[2:4])[0])
        if cid == "LIST" and d[:4] == b"INFO":
            i = 4
            while i + 8 <= len(d):
                k = d[i:i + 4].decode("latin1"); n = struct.unpack("<I", d[i + 4:i + 8])[0]
                v = d[i + 8:i + 8 + n].split(b"\0")[0].decode("latin1").strip()
                if k == "IART" and v:
                    art = v.casefold()
                i += 8 + n + (n & 1)
        ids.append(cid)
    return ("A:" + hashlib.sha1(art.encode()).hexdigest()[:6]) if art else f"F:{fmt}:{'-'.join(ids)}"


def assign(trs, d):
    key = {t["tid"]: chain(_p.Path(d) / t["tid"]) for t in trs}
    cnt = defaultdict(int)
    for t in trs:
        cnt[key[t["tid"]]] += 1
    load = {g: 0 for g in GROUPS}; fold = {}
    for k in sorted(cnt, key=lambda k: (-cnt[k], k)):
        g = min(GROUPS, key=lambda g: (load[g], GROUPS.index(g)))
        fold[k] = g; load[g] += cnt[k]
    with open(GFILE, "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["group_key", "trials", "fold"])
        for k in sorted(cnt, key=lambda k: (-cnt[k], k)):
            w.writerow([k, cnt[k], fold[k]])
    for t in trs:
        t["group"] = fold[key[t["tid"]]]
    return trs


def run(d):
    trs = assign(x100.trials(d), d)
    agg = defaultdict(lambda: np.zeros(8, np.int64))
    with Pool(JOBS) as pool:
        for acc in pool.imap_unordered(x100.run_trial, trs, chunksize=2):
            for k, v in acc.items():
                agg[k] += v
    with gzip.open(CURVES, "wt", newline="") as fh:
        w = csv.writer(fh); w.writerow(x62.COLS)
        for (g, det, sname, kb), v in sorted(agg.items()):
            w.writerow(["NBM", g, det, sname, kb, *v.tolist()])
    return len(trs)


def main():
    d = _s.argv[1]
    if "--analyse" not in _s.argv:
        run(d)
    df = pd.read_csv(CURVES, dtype={"group": str})
    G = x52.group_pooled(df)
    ra = {k: x100.interp(G, k) for k in x100.DETS}
    rb = {k: x100.transferred(G, k) for k in x100.DETS}
    calls = df[df.det == "D2p"].groupby("group").n_truth.first()
    trialsn = df[df.det == "D2p"].groupby("group").trials.first()
    gk = pd.read_csv(GFILE)
    L = ["# X102: NBM with folds disjoint in recording chain (2026-12-02)", "",
         f"X100 trials ({int(trialsn.sum())}); {len(gk)} recording-chain groups (WAV IART hash or header signature) assigned whole "
         "to six folds. Metric (a): structure from the other folds, each fold's own operating point at 10 x the true-event bytes; "
         "(b) threshold transferred.", "",
         "Trials per fold: " + ", ".join(f"{g}: {int(trialsn.get(g, 0))}" for g in GROUPS) + "; calls per fold: " +
         ", ".join(f"{g}: {int(calls.get(g, 0))}" for g in GROUPS) + "; groups per fold: " +
         ", ".join(f"{g}: {int((gk.fold == g).sum())}" for g in GROUPS), "",
         "| detector | (a) recall per fold | (a) mean | (a) diff to reference (95 % t), p | (b) mean | (b) diff (95 % t) |",
         "|---|---|---|---|---|---|"]
    for k in x100.DETS:
        line = f"| {x100.NAMES[k]} | " + ", ".join(f"{x:.2f}" for x in ra[k]) + f" | {np.nanmean(ra[k]):.3f} |"
        if k != "D2p":
            v = ra[k] - ra["D2p"]; m, lo, hi, _ = tint(v)
            w = rb[k] - rb["D2p"]; mb, lob, hib, _ = tint(w)
            line += f" {m:+.3f} ({lo:+.3f} to {hi:+.3f}), p = {x100.signflip(v):.3f} | {np.nanmean(rb[k]):.3f} | {mb:+.3f} ({lob:+.3f} to {hib:+.3f}) |"
        else:
            line += f" - | {np.nanmean(rb[k]):.3f} | - |"
        L.append(line)
    feas = np.nanmean(ra["D2p"]) >= 0.3 and all(trialsn.get(g, 0) >= 20 for g in GROUPS)
    L += ["", "## Judgement (fixed in SPEC/experiments.md X102)", "",
          f"- feasibility (every fold >= 20 trials, reference mean recall >= 0.3): **{'feasible' if feas else 'not judged'}** "
          f"({np.nanmean(ra['D2p']):.3f}, min trials {int(trialsn.min())})"]
    if feas:
        v1 = ra["R2w"] - ra["D2p"]; m1, lo1, hi1, _ = tint(v1)
        v2 = ra["G2"] - ra["D2p"]; m2, lo2, hi2, _ = tint(v2)
        n1 = "loss replicated" if hi1 < 0 else ("no loss (within 0.03)" if lo1 > -0.03 else "inconclusive")
        n2 = "equivalent (0.05)" if (lo2 > -0.05 and hi2 < 0.05) else "equivalence not shown"
        L += [f"- Q1 page-local - reference: {m1:+.3f} ({lo1:+.3f} to {hi1:+.3f}), {int((v1 < 0).sum())}/6 folds lower, p = {x100.signflip(v1):.3f} -> **{n1}**",
              f"- Q2 lookback L = 2 - reference: {m2:+.3f} ({lo2:+.3f} to {hi2:+.3f}), p = {x100.signflip(v2):.3f} -> **{n2}**"]
    L += ["", "## Report: every (Tb, Ts) (no verdict)", "",
          "| Tb | Ts | page-local - ref | sketch - ref | L=2 - ref | sketch - L=2 |", "|---|---|---|---|---|---|"]
    pairs = sorted({(int(m.group(1)), int(m.group(2))) for m in (re.search(r"Tb=(\d+),Ts=(\d+)", s) for s in df.struct.unique()) if m})
    for tb, ts in pairs:
        cs = [cell(G, "R2w", "D2p", tb, ts), cell(G, "Sa", "D2p", tb, ts), cell(G, "G2", "D2p", tb, ts), cell(G, "Sa", "G2", tb, ts)]
        if cs[0] is None:
            continue
        L.append(f"| {tb} | {ts} |" + "".join(" - |" if c is None else f" {c[0]:+.3f} ({c[1]:+.3f} to {c[2]:+.3f}), {c[3]}/{c[4]} |" for c in cs))
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X102_nbm_chainfold.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
