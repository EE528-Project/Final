"""X52: natural events on non-stationary backgrounds, BirdVox-full-night flight calls from six autonomous recording
units (SPEC/experiments.md X52, rules and decision criteria fixed before the audio was downloaded; confirmatory).

    cd host && python exp2/x52.py            # trials + runs + report -> results/X52_birdvox.md, X52_birdvox_curves.csv.gz
    cd host && python exp2/x52.py --analyse  # report from the saved curves
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _jobs import JOBS  # noqa: E402  (2 processes max)

import csv
import gzip
import subprocess
from multiprocessing import Pool

import numpy as np
import pandas as pd
import scipy.signal
from scipy import stats

import core  # noqa: E402
import dets as D  # noqa: E402
import x2_report as XR  # noqa: E402
import x41  # noqa: E402
from trials import RD, ROOT, golden, defs  # noqa: E402
import stress  # noqa: E402  (host/realdata on sys.path via trials)

P = defs.PAGE_SAMPLES
FS = 24000
UNITS = ["01", "02", "03", "05", "07", "10"]
NTR = 60                                           # trials per unit
NPG = 64                                           # pages per trial
TOL = DMERGE = 1200                                # 50 ms
WS = (0, 16)                                       # scoring windows (first scored page)
SIG = "BirdVox"
DETS = ["D2", "R2w", "G1", "G2", "RB", "RBh"]
NAMES = {"D2": "stateful", "R2w": "page-local (L = 0)", "G1": "lookback L = 1", "G2": "lookback L = 2",
         "RB": "backward-pass start, float model", "RBh": "backward-pass start, datapath definition"}
PAGED = ("R2w", "G1", "G2", "RB", "RBh")
BV = RD / "birdvox"
CURVES = ROOT / "results" / "X52_birdvox_curves.csv.gz"
COLS = ["W", "signal", "trial", "group", "det", "struct", "knob", "n_truth", "M", "tp", "tp64", "bytes", "ideal", "n"]


def front_end():
    return stress.quantize(scipy.signal.firwin(16, [2000, 9000], pass_zero=False, fs=FS))


def grid():
    S = [(a, b) for a in (32, 128, 512) for b in (512, 2048, 8192)]
    g = [x for x in D.grid() if x[0] == "D2"]
    g += [("R2w", D.per_page(D.d2_running_pageinit), dict(Tb=a, Ts=b)) for a, b in S]
    g += [(f"G{L}", D.lookback(D.d2_running_pagestart, L), dict(Tb=a, Ts=b)) for L in (1, 2) for a, b in S]
    g += [("RB", D.per_page(D.d2_running_revstart), dict(Tb=a, Ts=b)) for a, b in S]
    g += [("RBh", D.r2h_revstart_hw, dict(Tb=a, Ts=b)) for a, b in S]
    return g


def duration(f):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                         capture_output=True, text=True, check=True).stdout
    return float(out.strip())


def segment(f, i):
    n = NPG * P
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{i * n / FS:.6f}", "-i", str(f), "-t", f"{n / FS:.6f}",
                          "-f", "s16le", "-ac", "1", "-ar", str(FS), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, "<i2").astype(np.int64)


def unit_trials(u):
    f = BV / f"BirdVox-full-night_flac-audio_unit{u}.flac"
    ann = pd.read_csv(BV / f"BirdVox-full-night_csv-annotations_unit{u}.csv", skipinitialspace=True)
    t_ann = ann.iloc[:, 0].to_numpy(float)
    n = NPG * P
    nseg = int(duration(f) * FS) // n
    idx = np.sort(np.random.default_rng(5200 + int(u)).choice(nseg, NTR, replace=False))
    h = front_end()
    out = []
    for i in idx:
        x = segment(f, int(i))
        if len(x) < n:                                # end of the file: not expected for the sampled segments
            continue
        x = x[:n]
        t0 = i * n / FS
        tr = np.rint((t_ann[(t_ann >= t0) & (t_ann < t0 + n / FS)] - t0) * FS).astype(np.int64)
        tr = tr[(tr >= 0) & (tr < n)]
        out.append(dict(sig=SIG, tid=f"unit{u}:{int(i)}", group=u, x=x, h=list(h), truth=np.sort(tr), tol=TOL,
                        dmerge=DMERGE, curve_only=False))
    return out


def run_trial(tr):
    y = golden.filter_y(tr["x"], tr["h"], 0, len(tr["x"]) // P).astype(float)
    n = len(y)
    rows = []
    outs = []
    for det, fn, kw in grid():
        z, s, kind = fn(y, x=tr["x"], h=tr["h"], **kw) if det == "RBh" else fn(y, **kw)
        outs.append((det, D.sname(det, kw), z, s, kind, kw))
    for W in WS:
        a0 = W * P
        truth = tr["truth"][tr["truth"] >= a0] - a0
        n_s = n - a0
        ideal = core.ideal_bytes(truth, n_s)
        for det, sname, z, s, kind, kw in outs:
            knobs = D.KGRID if kind == "k" else D.RGRID
            ext = kw.get("sta", 0)
            ev = core.events_paged if det in PAGED else core.events
            for kb in knobs:
                off = kb if kind == "k" else 1 + (kb - 1) / 2
                pos = ev(z, s, kb, off, ext, tr["dmerge"])
                pos = pos[pos >= a0] - a0
                rows.append([W, tr["sig"], tr["tid"], tr["group"], det, sname, float(kb), len(truth), len(pos),
                             core.match(pos, truth, tr["tol"]), core.match(pos, truth, 64), core.nbytes(pos, n_s),
                             ideal, n_s])
    return rows


def run():
    trs = [t for u in UNITS for t in unit_trials(u)]
    with Pool(JOBS) as pool:
        out = pool.map(run_trial, trs, chunksize=1)
    with gzip.open(CURVES, "wt", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(COLS)
        for r in out:
            w.writerows(r)
    return trs


def tint(v):
    v = np.asarray(v, float)
    v = v[~np.isnan(v)]
    if len(v) < 2:
        return np.nan, np.nan, np.nan, len(v)
    hw = stats.t.ppf(0.975, len(v) - 1) * v.std(ddof=1) / np.sqrt(len(v))
    return v.mean(), v.mean() - hw, v.mean() + hw, len(v)


def group_pooled(df):
    """Deviation (SPEC/CHANGELOG, decided before any comparison was seen): 63 % of the trials have no call, so recall
    and rho are pooled over the trials of each held-out unit instead of averaging per-trial ratios."""
    G = df.groupby(["signal", "group", "det", "struct", "knob"], sort=False)[
        ["tp", "tp64", "n_truth", "M", "bytes", "ideal", "n"]].sum().reset_index()
    G["recall"] = G.tp / G.n_truth.clip(lower=1)
    G["prec"] = np.where(G.M > 0, G.tp / G.M.clip(lower=1), 1.0)
    G["pct"] = 100 * G.bytes / (2 * G.n)
    G["rho"] = G.bytes / G.ideal.clip(lower=1)
    G["recall64"] = G.tp64 / G.n_truth.clip(lower=1)
    return G


def analyse(W):
    df = pd.read_csv(CURVES, dtype={"group": str})
    df = df[df.W == W].copy()
    XR.SIGS, XR.DETS = [SIG], DETS
    G = group_pooled(df)
    ps95 = XR.per_signal(G, 0.95)
    q2 = ps95[(ps95["mode"] == "rho2") & ps95.feasible.astype(bool)]
    rec = q2.set_index(["det", "group"]).recall if len(q2) else pd.Series(dtype=float)
    pts = []
    for R in x41.RS:
        ps = XR.per_signal(G, R)
        q = ps[(ps["mode"] == "R") & ps.feasible.astype(bool)]
        if len(q):
            pts += [dict(det=r.det, group=r.group, R=R, recall=r.recall, pct=r.pct) for r in q.itertuples()]
    pts = pd.DataFrame(pts)

    def at95(d):
        return x41.at95(d)[0] if len(d) else np.nan
    byt = {(d, g): at95(pts[(pts.det == d) & (pts.group == g)]) if len(pts) else np.nan for d in DETS for g in UNITS}
    return rec, byt


def report(trs=None):
    L = ["# X52: natural flight calls on non-stationary backgrounds, BirdVox-full-night (2026-11-30, confirmatory)", "",
         "Six autonomous recording units (groups), 60 trials of 64 pages each per unit (24 kHz, 5.46 s), 16-tap 2-9 kHz "
         "band-pass, match +-1,200 samples, merge 1,200 samples; knob chosen leaving one unit out. Per held-out unit: "
         "recall at a budget of twice the true-event bytes, and bytes at matched recall 0.95 where reached. Differences "
         "and ratios to the stateful running mean: mean over units with a 95 % t interval.", ""]
    c = pd.read_csv(CURVES, usecols=["W", "trial", "group", "det", "n_truth"], dtype={"group": str})
    c = c[(c.W == 0) & (c.det == "D2")].drop_duplicates("trial")
    c16 = pd.read_csv(CURVES, usecols=["W", "trial", "det", "n_truth"])
    c16 = c16[(c16.W == 16) & (c16.det == "D2")].drop_duplicates("trial")
    L += [f"Trials: {len(c)} ({c.groupby('group').size().min()}-{c.groupby('group').size().max()} per unit); true calls "
          f"per trial: mean {c.n_truth.mean():.2f}, trials without calls {int((c.n_truth == 0).sum())}; calls scored from page "
          f"16: {int(c16.n_truth.sum())}. Recall, bytes and rho are pooled over the trials of each held-out unit "
          "(deviation, SPEC/CHANGELOG).", ""]
    dec = {}
    for W in WS:
        rec, byt = analyse(W)
        L += [f"## Scored from page {W}", "",
              "| detector | budget recall (mean over units) | difference to stateful (95 % t) | units | bytes at recall 0.95, "
              "ratio to stateful (95 % t) | units |", "|---|---|---|---|---|---|"]
        res = {}
        for d in DETS:
            r = np.array([rec.get((d, g), np.nan) for g in UNITS])
            r0 = np.array([rec.get(("D2", g), np.nan) for g in UNITS])
            m, lo, hi, k = tint(r - r0)
            b = np.array([byt[(d, g)] for g in UNITS])
            b0 = np.array([byt[("D2", g)] for g in UNITS])
            bm, blo, bhi, bk = tint(np.log(b / b0))
            res[d] = (m, lo, hi, bm, blo, bhi, bk)
            L.append(f"| {NAMES[d]} | {np.nanmean(r):.3f} | {m:+.3f} ({lo:+.3f} to {hi:+.3f}) | {k} | "
                     + (f"{np.exp(bm):.3f} ({np.exp(blo):.2f}-{np.exp(bhi):.2f})" if bk >= 2 else "-") + f" | {bk} |")
        L.append("")
        if W == 16:
            m, lo, hi, bm, blo, bhi, bk = res["R2w"]
            if hi < 0 or (bk >= 2 and blo > 0):
                c2 = "cost"
            elif lo >= -0.01 and hi <= 0.01:
                c2 = "no cost (within 0.01)"
            else:
                c2 = "inconclusive"
            g = res["G2"]
            c1 = "confirmed" if (g[1] >= -0.02 and g[2] <= 0.02) else "not confirmed"
            c3 = ("supported" if abs(res["RBh"][0]) < abs(m) / 2 else "not supported") if c2 == "cost" else "not applicable"
            dec = dict(c2=c2, c1=c1, c3=c3)
    L += ["## Decisions (criteria fixed before the audio was downloaded; scored from page 16)", "",
          f"- C2', page-local cost on natural non-stationary backgrounds: **{dec['c2']}**",
          f"- C1, two pages of lookback within 0.02 of the stateful detector's budget recall: **{dec['c1']}**",
          f"- C3, the backward-pass start removes more than half of the page-local cost: **{dec['c3']}**"]
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X52_birdvox.md").write_text(txt)
    print(txt)


def main():
    trs = None if "--analyse" in _s.argv else run()
    report(trs)


if __name__ == "__main__":
    main()
