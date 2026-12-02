"""X98 (SPEC/experiments.md X98, fixed before running): fresh segments, one page-scoped stateful reference (D2p),
recall at exactly 10x the true-event bytes (interpolated held-out), page-local vs write-time sketch vs lookback.

    cd host && python3 -P exp2/x98.py            # curves (unit by unit) + report -> results/X98_matched_bytes.md
    cd host && python3 -P exp2/x98.py --analyse
"""
import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _jobs import JOBS  # noqa: E402  (2 processes max)

import csv
import gzip
import itertools
from collections import defaultdict
from multiprocessing import Pool

import numpy as np
import pandas as pd

import core  # noqa: E402
import dets as D  # noqa: E402
import x52  # noqa: E402
import x62  # noqa: E402
import x81  # noqa: E402
from x52 import P, FS, UNITS, NTR, NPG, TOL, DMERGE, SIG, BV, ROOT, golden, tint  # noqa: E402
from r1 import interp_held_out  # noqa: E402

A0 = 16 * P
NEW = 300
R = 10.0
S = [(a, b) for a in (32, 128, 512) for b in (512, 2048, 8192)]
NAMES = {"D2p": "stateful, page-scoped events (reference)", "R2w": "page-local", "Sa": "stored 17-value sketch",
         "G1": "lookback L = 1", "G2": "lookback L = 2", "Sk": "previous-page statistics (oracle)",
         "D2": "stateful, events across pages (report)"}
PAGED = ("D2p", "R2w", "Sa", "G1", "G2", "Sk")
CURVES = ROOT / "results" / "X98_curves.csv.gz"


def grid():
    return D.grid_x62() + [("D2p", D.d2_running, dict(Tb=a, Ts=b)) for a, b in S]


def unit_trials(u):
    f = BV / f"BirdVox-full-night_flac-audio_unit{u}.flac"
    ann = pd.read_csv(BV / f"BirdVox-full-night_csv-annotations_unit{u}.csv", skipinitialspace=True)
    t_ann = ann.iloc[:, 0].to_numpy(float)
    n = NPG * P
    nseg = int(x52.duration(f) * FS) // n
    used52 = set(np.random.default_rng(5200 + int(u)).choice(nseg, NTR, replace=False).tolist())
    cand55 = np.array(sorted(set(range(nseg)) - used52))
    used55 = set(np.random.default_rng(5500 + int(u)).choice(cand55, NTR, replace=False).tolist())
    cand62 = np.array(sorted(set(range(nseg)) - used52 - used55))
    used62 = set(np.random.default_rng(6200 + int(u)).choice(cand62, x62.NEW, replace=False).tolist())
    cand81 = np.array(sorted(set(range(nseg)) - used52 - used55 - used62))
    used81 = set(np.random.default_rng(8100 + int(u)).choice(cand81, x81.NEW, replace=False).tolist())
    cand = np.array(sorted(set(range(nseg)) - used52 - used55 - used62 - used81))
    idx = np.sort(np.random.default_rng(9800 + int(u)).choice(cand, NEW, replace=False))
    assert not (set(idx.tolist()) & (used52 | used55 | used62 | used81))
    h = x52.front_end()
    out = []
    for i in idx:
        x = x52.segment(f, int(i))
        if len(x) < n:
            continue
        x = x[:n]
        t0 = i * n / FS
        tr = np.rint((t_ann[(t_ann >= t0) & (t_ann < t0 + n / FS)] - t0) * FS).astype(np.int64)
        out.append(dict(tid=f"unit{u}:{int(i)}", group=u, x=x, h=list(h), truth=np.sort(tr[(tr >= 0) & (tr < n)])))
    return out


def run_trial(tr):
    y = golden.filter_y(tr["x"], tr["h"], 0, len(tr["x"]) // P).astype(float)
    n = len(y)
    truth = tr["truth"][tr["truth"] >= A0] - A0
    n_s = n - A0
    ideal = core.ideal_bytes(truth, n_s)
    acc = {}
    for det, fn, kw in grid():
        z, s, kind = fn(y, x=tr["x"], h=tr["h"], **kw) if det == "Sa" else fn(y, **kw)
        ev = core.events_paged if det in PAGED else core.events
        sname = D.sname(det, kw)
        for kb in (D.KGRID if kind == "k" else D.RGRID):
            off = kb if kind == "k" else 1 + (kb - 1) / 2
            pos = ev(z, s, kb, off, 0, DMERGE)
            pos = pos[pos >= A0] - A0
            acc[(det, sname, float(kb))] = np.array([len(truth), len(pos), core.match(pos, truth, TOL),
                                                     core.match(pos, truth, 64), core.nbytes(pos, n_s), ideal, n_s, 1],
                                                    np.int64)
    return acc


def run():
    agg = defaultdict(lambda: np.zeros(8, np.int64))
    with Pool(JOBS) as pool:
        for u in UNITS:
            trs = unit_trials(u)
            for acc in pool.imap_unordered(run_trial, trs, chunksize=2):
                for k, v in acc.items():
                    agg[(u,) + k] += v
            print(f"unit {u}: {len(trs)} trials", flush=True)
            del trs
    with gzip.open(CURVES, "wt", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(x62.COLS)
        for (u, det, sname, kb), v in sorted(agg.items()):
            w.writerow([SIG, u, det, sname, kb, *v.tolist()])


def signflip(v):
    v = np.asarray(v, float)
    obs = abs(v.mean())
    return float(np.mean([abs(np.mean(v * np.array(s))) >= obs - 1e-12 for s in itertools.product((1, -1), repeat=len(v))]))


def main():
    if "--analyse" not in _s.argv:
        run()
    df = pd.read_csv(CURVES, dtype={"group": str})
    G = x52.group_pooled(df)
    rec = {d: interp_held_out(G, d, R) for d in NAMES}
    calls = df[df.det == "D2p"].groupby("group").n_truth.first()
    L = ["# X98: matched bytes, one reference, page-local vs sketch vs lookback on fresh segments (2026-12-02)", "",
         "BirdVox-full-night, 300 fresh 64-page segments per unit (disjoint from X52, X55, X62, X81), scored from page 16. "
         "Primary metric: recall at exactly 10 x the true-event bytes (held-out structure, upper envelope interpolated). "
         "Reference: stateful running mean with page-scoped events (D2p), run from the segment start (16 pages of "
         "warm-up before scoring).", "",
         f"Calls scored per unit: {', '.join(f'{u}: {int(calls[u])}' for u in UNITS)}.", "",
         "| detector | recall per unit | mean | difference to reference (95 % t), sign-flip p |", "|---|---|---|---|"]
    for d in NAMES:
        line = f"| {NAMES[d]} | " + ", ".join(f"{x:.2f}" for x in rec[d]) + f" | {np.nanmean(rec[d]):.3f} |"
        if d != "D2p":
            v = rec[d] - rec["D2p"]
            m, lo, hi, _ = tint(v)
            line += f" {m:+.3f} ({lo:+.3f} to {hi:+.3f}), p = {signflip(v):.3f} |"
        else:
            line += " - |"
        L.append(line)
    v1 = rec["R2w"] - rec["D2p"]; m1, lo1, hi1, _ = tint(v1)
    v2 = rec["Sa"] - rec["G2"]; m2, lo2, hi2, _ = tint(v2)
    v3 = rec["G2"] - rec["D2p"]; m3, lo3, hi3, _ = tint(v3)
    q1 = "loss confirmed (matched bytes)" if hi1 < 0 else "not confirmed"
    q2 = ("sketch as good as lookback (within 0.05)" if (lo2 > -0.05 and hi2 < 0.05) else
          "sketch better" if lo2 > 0 else "lookback better" if hi2 < 0 else "inconclusive")
    q3 = "lookback equivalent to the reference (0.05)" if (lo3 > -0.05 and hi3 < 0.05) else "equivalence not shown"
    L += ["", "## Judgement (fixed in SPEC/experiments.md X98)", "",
          f"- Q1 page-local - reference: {m1:+.3f} ({lo1:+.3f} to {hi1:+.3f}), p = {signflip(v1):.3f} -> **{q1}**",
          f"- Q2 sketch - lookback L = 2: {m2:+.3f} ({lo2:+.3f} to {hi2:+.3f}), p = {signflip(v2):.3f} -> **{q2}**",
          f"- Q3 lookback L = 2 - reference: {m3:+.3f} ({lo3:+.3f} to {hi3:+.3f}), p = {signflip(v3):.3f} -> **{q3}**"]
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X98_matched_bytes.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
