"""X99 (SPEC/experiments.md X99, fixed before running): extended Ts grid, converged reference (96-page warm-up),
aligned block normalization, fixed threshold and an L sweep, scored on pages 96-127 of 128-page trials.

    cd host && python3 -P exp2/x99.py            # curves + report -> results/X99_extended.md
    cd host && python3 -P exp2/x99.py --analyse
"""
import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _jobs import JOBS  # noqa: E402  (2 processes max)

import csv
import gzip
import itertools
import subprocess
from collections import defaultdict
from multiprocessing import Pool

import numpy as np
import pandas as pd

import core  # noqa: E402
import dets as D  # noqa: E402
import x52  # noqa: E402
import x55  # noqa: E402
import x62  # noqa: E402
import x81  # noqa: E402
from x52 import P, FS, UNITS, NTR, NPG, TOL, DMERGE, SIG, BV, ROOT, golden, tint  # noqa: E402
from r1 import interp_held_out  # noqa: E402

NPG2 = 2 * NPG                      # 128 pages per trial
SC0 = 96                            # first scored page
A0 = SC0 * P
NEW = 150
R = 10.0
S = [(a, b) for a in (32, 128) for b in (512, 2048, 8192, 32768, 65536)]
DETS = ["REF", "R2w", "B2", "B4", "G1", "G2", "G4", "G8", "FX"]
NAMES = {"REF": "stateful, 96-page warm-up (reference)", "R2w": "page-local", "B2": "aligned 2-page block",
         "B4": "aligned 4-page block", "G1": "lookback L = 1", "G2": "lookback L = 2", "G4": "lookback L = 4",
         "G8": "lookback L = 8", "FX": "fixed threshold (per-unit noise level)"}
CURVES = ROOT / "results" / "X99_curves.csv.gz"
C = D.C
EPS = D.EPS


def used_sets(u, nseg):
    used52 = set(np.random.default_rng(5200 + int(u)).choice(nseg, NTR, replace=False).tolist())
    c55 = np.array(sorted(set(range(nseg)) - used52))
    used55 = set(np.random.default_rng(5500 + int(u)).choice(c55, NTR, replace=False).tolist())
    c62 = np.array(sorted(set(range(nseg)) - used52 - used55))
    used62 = set(np.random.default_rng(6200 + int(u)).choice(c62, x62.NEW, replace=False).tolist())
    c81 = np.array(sorted(set(range(nseg)) - used52 - used55 - used62))
    used81 = set(np.random.default_rng(8100 + int(u)).choice(c81, x81.NEW, replace=False).tolist())
    c98 = np.array(sorted(set(range(nseg)) - used52 - used55 - used62 - used81))
    used98 = set(np.random.default_rng(9800 + int(u)).choice(c98, 300, replace=False).tolist())
    return used52 | used55 | used62 | used81 | used98


def unit_trials(u):
    f = BV / f"BirdVox-full-night_flac-audio_unit{u}.flac"
    ann = pd.read_csv(BV / f"BirdVox-full-night_csv-annotations_unit{u}.csv", skipinitialspace=True)
    t_ann = ann.iloc[:, 0].to_numpy(float)
    n = NPG * P
    nseg = int(x52.duration(f) * FS) // n
    used = used_sets(u, nseg)
    cand = np.array([i for i in range(nseg - 1) if i not in used and (i + 1) not in used])
    idx = np.sort(np.random.default_rng(9900 + int(u)).choice(cand, NEW, replace=False))
    h = x52.front_end()
    out = []
    for i in idx:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{i * n / FS:.6f}", "-i", str(f), "-t",
                              f"{2 * n / FS:.6f}", "-f", "s16le", "-ac", "1", "-ar", str(FS), "-"],
                             capture_output=True, check=True).stdout
        x = np.frombuffer(raw, "<i2").astype(np.int64)
        if len(x) < 2 * n:
            continue
        x = x[:2 * n]
        t0 = i * n / FS
        tr = np.rint((t_ann[(t_ann >= t0) & (t_ann < t0 + 2 * n / FS)] - t0) * FS).astype(np.int64)
        out.append(dict(tid=f"unit{u}:{int(i)}", group=u, x=x, h=list(h), truth=np.sort(tr[(tr >= 0) & (tr < 2 * n)])))
    # FX: per-unit noise level = median over trials of the first 8 pages' mean |y| (exogenous to the scored pages)
    lv = [np.abs(golden.filter_y(t["x"][:8 * P], t["h"], 0, 8).astype(float)).mean() for t in out]
    sig = float(np.median(lv))
    for t in out:
        t["sig_u"] = sig
    return out


def run_from(y, a, Tb, Ts, m, s0):
    """Running mean over y[a:], baseline started at m, scale at s0 (z, location)."""
    yy = y[a:]
    b = D.ema(yy, Tb, m)
    dev = np.abs(yy - b)
    s = D.ema(dev, Ts, s0) * C + EPS
    return (yy - b) / s, yy - b


def scored_pages(y, kind, Tb, Ts, L=0, B=1):
    """z, loc on the scored pages (96-127) for page-local (L = 0), lookback L, or an aligned block of B pages."""
    zs, ls = [], []
    for j in range(SC0, NPG2):
        if B > 1:
            a = (j // B) * B
            blk = y[a * P:(a + B) * P]
            m = blk.mean(); s0 = np.abs(blk - m).mean()
            z, l = run_from(y[:(j + 1) * P], a * P, Tb, Ts, m, s0)
        else:
            a = j - L
            pg = y[a * P:(a + 1) * P]
            m = pg.mean(); s0 = np.abs(pg - m).mean()
            z, l = run_from(y[:(j + 1) * P], a * P, Tb, Ts, m, s0)
        zs.append(z[-P:]); ls.append(l[-P:])
    return np.concatenate(zs), np.concatenate(ls)


def run_trial(tr):
    y = golden.filter_y(tr["x"], tr["h"], 0, NPG2).astype(float)
    truth = tr["truth"][tr["truth"] >= A0] - A0
    n_s = len(y) - A0
    ideal = core.ideal_bytes(truth, n_s)
    acc = {}

    def emit(det, sname, z, l):
        for kb in D.KGRID:
            pos = core.events_paged(z, l, kb, kb, 0, DMERGE)
            acc[(det, sname, float(kb))] = np.array([len(truth), len(pos), core.match(pos, truth, TOL),
                                                     core.match(pos, truth, 64), core.nbytes(pos, n_s), ideal, n_s, 1],
                                                    np.int64)
    for tb, ts in S:
        sn = f"(Tb={tb},Ts={ts})"
        z, l, _ = D.d2_running(y, Tb=tb, Ts=ts)
        emit("REF", "REF" + sn, z[A0:], l[A0:])
        emit("R2w", "R2w" + sn, *scored_pages(y, "pl", tb, ts, L=0))
        emit("B2", "B2" + sn, *scored_pages(y, "b", tb, ts, B=2))
        emit("B4", "B4" + sn, *scored_pages(y, "b", tb, ts, B=4))
        for L in (1, 2, 4, 8):
            emit(f"G{L}", f"G{L}" + sn, *scored_pages(y, "lb", tb, ts, L=L))
    zf = y[A0:] / (tr["sig_u"] * C + EPS)
    emit("FX", "FX", zf, y[A0:])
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


def chosen_ts(G, det):
    """Structures chosen per held-out unit under metric (a)."""
    from r1 import envelope_at
    gd = G[G.det == det]
    tab = {(s, u): envelope_at(g.rho.to_numpy(), g.recall.to_numpy(), R) for (s, u), g in gd.groupby(["struct", "group"])}
    structs = sorted({s for s, _ in tab})
    out = []
    for u in UNITS:
        sc = {s: np.mean([tab[(s, v)] for v in UNITS if v != u and (s, v) in tab]) for s in structs}
        out.append(max(structs, key=lambda s: (sc[s], s)))
    return out


def main():
    if "--analyse" not in _s.argv:
        run()
    df = pd.read_csv(CURVES, dtype={"group": str})
    G = x52.group_pooled(df)
    ra = {d: interp_held_out(G, d, R) for d in DETS}
    rb = {}
    for d in DETS:
        ho = x55.held_out(G, d, x55.budget)
        rb[d] = np.array([np.nan if ho[g] is None else ho[g].recall for g in UNITS])
    calls = df[df.det == "REF"].groupby("group").n_truth.first()
    L = ["# X99: extended Ts grid, converged reference, block normalization, fixed threshold, L sweep (2026-12-02)", "",
         "BirdVox, 150 trials per unit of 128 pages (two adjacent unused 64-page segments), scored on pages 96-127 "
         "(32 pages) after a 96-page warm-up. Structures Tb 32/128 x Ts 512 ... 65,536. Metric (a): structure chosen on "
         "the other units, operating point read from the unit's own recall-bytes envelope at exactly 10 x the true-event "
         "bytes (per-unit oracle threshold). Metric (b): structure and knob chosen on the other units at rho <= 10 "
         "(threshold transferred).", "",
         f"Calls scored per unit: {', '.join(f'{u}: {int(calls[u])}' for u in UNITS)}.", "",
         "| detector | (a) recall per unit | (a) mean | (a) diff to REF (95 % t), p | (b) mean | (b) diff to REF (95 % t) |",
         "|---|---|---|---|---|---|"]
    for d in DETS:
        line = f"| {NAMES[d]} | " + ", ".join(f"{x:.2f}" for x in ra[d]) + f" | {np.nanmean(ra[d]):.3f} |"
        if d != "REF":
            v = ra[d] - ra["REF"]; m, lo, hi, _ = tint(v)
            line += f" {m:+.3f} ({lo:+.3f} to {hi:+.3f}), p = {signflip(v):.3f} |"
            w = rb[d] - rb["REF"]; mb, lob, hib, _ = tint(w)
            line += f" {np.nanmean(rb[d]):.3f} | {mb:+.3f} ({lob:+.3f} to {hib:+.3f}) |"
        else:
            line += f" - | {np.nanmean(rb[d]):.3f} | - |"
        L.append(line)
    ts = {d: chosen_ts(G, d) for d in DETS if d != "FX"}
    big = {d: sum(("Ts=32768" in s) or ("Ts=65536" in s) for s in v) for d, v in ts.items()}
    L += ["", "Structures chosen under (a), per unit: " + "; ".join(f"{d}: {', '.join(v)}" for d, v in ts.items()), "",
          f"Share of selections with Ts >= 32,768: {sum(big.values())} of {6 * len(big)}.", ""]
    v1 = ra["R2w"] - ra["REF"]; m1, lo1, hi1, _ = tint(v1)
    v3 = ra["B4"] - ra["G2"]; m3, lo3, hi3, _ = tint(v3)
    v4 = ra["FX"] - ra["REF"]; m4, lo4, hi4, _ = tint(v4)
    t1 = "loss confirmed (extended grid, converged reference)" if hi1 < 0 else "not confirmed"
    t3 = ("block normalization suffices (within 0.05)" if (lo3 > -0.05 and hi3 < 0.05) else
          "block better" if lo3 > 0 else "lookback better" if hi3 < 0 else "inconclusive")
    t4 = ("adaptive threshold not needed (R4 unsupported)" if lo4 > -0.05 else
          "adaptive threshold needed" if hi4 < -0.05 else "inconclusive")
    L += ["## Judgement (fixed in SPEC/experiments.md X99; metric (a))", "",
          f"- T1 page-local - REF: {m1:+.3f} ({lo1:+.3f} to {hi1:+.3f}), p = {signflip(v1):.3f} -> **{t1}**",
          f"- T3 4-page block - lookback L = 2: {m3:+.3f} ({lo3:+.3f} to {hi3:+.3f}), p = {signflip(v3):.3f} -> **{t3}**",
          f"- T4 fixed threshold - REF: {m4:+.3f} ({lo4:+.3f} to {hi4:+.3f}), p = {signflip(v4):.3f} -> **{t4}**",
          "- L sweep (a) vs REF: " + ", ".join(f"L = {L_} {np.nanmean(ra[f'G{L_}'] - ra['REF']):+.3f}" for L_ in (1, 2, 4, 8))]
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X99_extended.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
