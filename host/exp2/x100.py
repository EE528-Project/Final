"""X100 (SPEC/experiments.md X100, fixed before fetching audio): independent confirmation on NBM community recordings.

    cd host && python3 -P exp2/x100.py <dir with fetched NBM files>      # -> results/X100_nbm.md
    cd host && python3 -P exp2/x100.py <dir> --analyse
Reads untrusted downloaded files only as data (ffmpeg decode, text parse).
"""
import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _jobs import JOBS  # noqa: E402  (2 processes max)

import csv
import gzip
import itertools
import re
import subprocess
from collections import defaultdict
from multiprocessing import Pool

import numpy as np
import pandas as pd

import core  # noqa: E402
import dets as D  # noqa: E402
import x52  # noqa: E402
import x62  # noqa: E402
from x52 import P, FS, TOL, DMERGE, ROOT, golden, tint  # noqa: E402
from r1 import envelope_at  # noqa: E402

A0 = 16 * P
R = 10.0
GROUPS = ["g1", "g2", "g3", "g4", "g5", "g6"]
S = [(a, b) for a in (32, 128, 512) for b in (512, 2048, 8192)]
DETS = ["D2p", "R2w", "Sa", "Sk", "P2", "G1", "G2"]
NAMES = {"D2p": "stateful, page-scoped events (reference)", "R2w": "page-local", "Sa": "stored 17-value sketch",
         "Sk": "page j-1 statistics (no read)", "P2": "page j-2 statistics (no read, one-page gap)",
         "G1": "lookback L = 1", "G2": "lookback L = 2"}
PAGED = ("D2p", "R2w", "Sa", "Sk", "P2", "G1", "G2")
CURVES = ROOT / "results" / "X100_curves.csv.gz"
SPECIES = re.compile(r"^[A-Z][a-z]+ [a-z]+$")


def gap2_starts(y):
    """P2: start of page k from page k-2's filter-output statistics (zero reads; one-page guard gap)."""
    own = [(y[k * P:(k + 1) * P].mean(), np.abs(y[k * P:(k + 1) * P] - y[k * P:(k + 1) * P].mean()).mean())
           for k in range(len(y) // P)]
    return own[:2] + own[:-2]


def d2_running_gap2(y, Tb, Ts, **_):
    return D._start_run(y, gap2_starts(y))(Tb, Ts)


def truth_of(txt):
    """Onsets (s) of bird-species labels whose frequency range overlaps 2.5-8.5 kHz."""
    lines = [ln.rstrip("\n") for ln in open(txt, encoding="utf-8", errors="replace")]
    out = []
    for i, ln in enumerate(lines):
        if ln.startswith("\\"):
            continue
        f = ln.split("\t")
        if len(f) < 3:
            continue
        try:
            t0 = float(f[0])
        except ValueError:
            continue
        lab = f[2].strip()
        if not SPECIES.match(lab):
            continue
        lo, hi = None, None
        if i + 1 < len(lines) and lines[i + 1].startswith("\\"):
            g = lines[i + 1].split("\t")
            try:
                lo, hi = float(g[1]), float(g[2])
            except (IndexError, ValueError):
                lo, hi = None, None
        if lo is None or (hi >= 2500 and lo <= 8500):
            out.append(t0)
    return np.sort(np.array(out))


def trials(d):
    d = _p.Path(d)
    wavs = sorted(d.glob("*.wav"))
    perm = np.random.default_rng(10000).permutation(len(wavs))
    grp = {w.name: GROUPS[k % 6] for k, w in zip(perm, wavs)}
    h = x52.front_end()
    out = []
    for w in wavs:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(w), "-f", "s16le", "-ac", "1", "-ar", str(FS), "-"],
                             capture_output=True).stdout
        x = np.frombuffer(raw, "<i2").astype(np.int64)
        npg = min(128, len(x) // P)
        if npg < 64:
            continue
        x = x[:npg * P]
        txt = w.with_suffix(".txt")
        if not txt.exists():
            continue
        tr = np.rint(truth_of(txt) * FS).astype(np.int64)
        tr = tr[(tr >= 0) & (tr < len(x))]
        out.append(dict(tid=w.name, group=grp[w.name], x=x, h=list(h), truth=tr))
    return out


def run_trial(tr):
    y = golden.filter_y(tr["x"], tr["h"], 0, len(tr["x"]) // P).astype(float)
    truth = tr["truth"][tr["truth"] >= A0] - A0
    n_s = len(y) - A0
    ideal = core.ideal_bytes(truth, n_s)
    acc = {}
    grid = [g for g in D.grid_x62() if g[0] in ("R2w", "Sa", "Sk", "G1", "G2")] + \
        [("D2p", D.d2_running, dict(Tb=a, Ts=b)) for a, b in S] + \
        [("P2", d2_running_gap2, dict(Tb=a, Ts=b)) for a, b in S]
    for det, fn, kw in grid:
        z, s, kind = fn(y, x=tr["x"], h=tr["h"], **kw) if det == "Sa" else fn(y, **kw)
        sname = D.sname(det, kw)
        for kb in D.KGRID:
            pos = core.events_paged(z, s, kb, kb, 0, DMERGE)
            pos = pos[pos >= A0] - A0
            acc[(tr["group"], det, sname, float(kb))] = np.array(
                [len(truth), len(pos), core.match(pos, truth, TOL), core.match(pos, truth, 64), core.nbytes(pos, n_s),
                 ideal, n_s, 1], np.int64)
    return acc


def run(d):
    trs = trials(d)
    agg = defaultdict(lambda: np.zeros(8, np.int64))
    with Pool(JOBS) as pool:
        for acc in pool.imap_unordered(run_trial, trs, chunksize=2):
            for k, v in acc.items():
                agg[k] += v
    with gzip.open(CURVES, "wt", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(x62.COLS)
        for (g, det, sname, kb), v in sorted(agg.items()):
            w.writerow(["NBM", g, det, sname, kb, *v.tolist()])
    return len(trs)


def interp(G, det):
    gd = G[G.det == det]
    tab = {(s, u): envelope_at(g.rho.to_numpy(), g.recall.to_numpy(), R) for (s, u), g in gd.groupby(["struct", "group"])}
    structs = sorted({s for s, _ in tab})
    out = []
    for u in GROUPS:
        sc = {s: np.mean([tab[(s, v)] for v in GROUPS if v != u and (s, v) in tab]) for s in structs}
        best = max(structs, key=lambda s: (sc[s], s))
        out.append(tab.get((best, u), np.nan))
    return np.array(out)


def transferred(G, det):
    gd = G[G.det == det]
    out = []
    for u in GROUPS:
        sel = gd[gd.group != u].groupby(["struct", "knob"])[["recall", "pct", "rho"]].mean().reset_index()
        ok = sel[sel.rho <= R]
        if ok.empty:
            out.append(np.nan)
            continue
        ch = ok.sort_values(["recall", "pct"], ascending=[False, True]).iloc[0]
        h = gd[(gd.group == u) & (gd.struct == ch.struct) & (gd.knob == ch.knob)]
        out.append(h.iloc[0].recall if len(h) else np.nan)
    return np.array(out)


def signflip(v):
    v = np.asarray(v, float)
    obs = abs(v.mean())
    return float(np.mean([abs(np.mean(v * np.array(s))) >= obs - 1e-12 for s in itertools.product((1, -1), repeat=len(v))]))


def main():
    d = _s.argv[1]
    ntr = None
    if "--analyse" not in _s.argv:
        ntr = run(d)
    df = pd.read_csv(CURVES, dtype={"group": str})
    G = x52.group_pooled(df)
    ra = {k: interp(G, k) for k in DETS}
    rb = {k: transferred(G, k) for k in DETS}
    calls = df[df.det == "D2p"].groupby("group").n_truth.first()
    trialsn = df[df.det == "D2p"].groupby("group").trials.first()
    L = ["# X100: independent confirmation on NBM community recordings (2026-12-02)", "",
         f"NBM (Zenodo 14039937) train_nbm_orig, 300 files drawn by rule; trials kept (>= 64 pages at 24 kHz): "
         f"{int(trialsn.sum()) if ntr is None else ntr}; six random file folds (not independent recorders). Truth: bird-species "
         "labels overlapping 2.5-8.5 kHz; label completeness not guaranteed. Scoring from page 16. Metric (a): structure "
         "from the other folds, each fold's own operating point at exactly 10 x the true-event bytes; (b) threshold "
         "transferred from the other folds.", "",
         "Calls scored per fold: " + ", ".join(f"{g}: {int(calls.get(g, 0))}" for g in GROUPS) + "; trials per fold: " +
         ", ".join(f"{g}: {int(trialsn.get(g, 0))}" for g in GROUPS), "",
         "| detector | (a) recall per fold | (a) mean | (a) diff to reference (95 % t), p | (b) mean | (b) diff (95 % t) |",
         "|---|---|---|---|---|---|"]
    for k in DETS:
        line = f"| {NAMES[k]} | " + ", ".join(f"{x:.2f}" for x in ra[k]) + f" | {np.nanmean(ra[k]):.3f} |"
        if k != "D2p":
            v = ra[k] - ra["D2p"]; m, lo, hi, _ = tint(v)
            w = rb[k] - rb["D2p"]; mb, lob, hib, _ = tint(w)
            line += f" {m:+.3f} ({lo:+.3f} to {hi:+.3f}), p = {signflip(v):.3f} | {np.nanmean(rb[k]):.3f} | {mb:+.3f} ({lob:+.3f} to {hib:+.3f}) |"
        else:
            line += f" - | {np.nanmean(rb[k]):.3f} | - |"
        L.append(line)
    feas = np.nanmean(ra["D2p"]) >= 0.3
    L += ["", "## Judgement (fixed in SPEC/experiments.md X100)", "",
          f"- feasibility (reference mean recall >= 0.3): **{'feasible' if feas else 'not testable'}** ({np.nanmean(ra['D2p']):.3f})"]
    if feas:
        v1 = ra["R2w"] - ra["D2p"]; m1, lo1, hi1, _ = tint(v1)
        v2 = ra["G2"] - ra["D2p"]; m2, lo2, hi2, _ = tint(v2)
        n1 = "loss replicated" if hi1 < 0 else ("no loss (within 0.03)" if lo1 > -0.03 else "inconclusive")
        n2 = "equivalent (0.05)" if (lo2 > -0.05 and hi2 < 0.05) else "equivalence not shown"
        L += [f"- N1 page-local - reference: {m1:+.3f} ({lo1:+.3f} to {hi1:+.3f}), p = {signflip(v1):.3f} -> **{n1}**",
              f"- N2 lookback L = 2 - reference: {m2:+.3f} ({lo2:+.3f} to {hi2:+.3f}), p = {signflip(v2):.3f} -> **{n2}**"]
        v3 = ra["P2"] - ra["G2"]; m3, lo3, hi3, _ = tint(v3)
        v4 = ra["P2"] - ra["Sk"]; m4, lo4, hi4, _ = tint(v4)
        n3 = ("gap start (no read) as good as lookback (0.05)" if (lo3 > -0.05 and hi3 < 0.05) else
              "lookback better" if hi3 < 0 else "gap start better" if lo3 > 0 else "inconclusive")
        n4 = "the gap helps" if lo4 > 0 else "not shown"
        L += [f"- N3 page j-2 start - lookback L = 2: {m3:+.3f} ({lo3:+.3f} to {hi3:+.3f}), p = {signflip(v3):.3f} -> **{n3}**",
              f"- N4 page j-2 start - page j-1 start: {m4:+.3f} ({lo4:+.3f} to {hi4:+.3f}), p = {signflip(v4):.3f} -> **{n4}**"]
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X100_nbm.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
