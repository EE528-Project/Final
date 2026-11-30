"""X57: replication on DCASE 2024 Task 5 PB/PB24 Baltic flight calls (SPEC/experiments.md X57, rules fixed before
running; confirmatory). Primary: resampled to 24 kHz, same pipeline as X55; secondary: native 44.1 kHz.

    cd host && python exp2/x57.py prep             # decode the 9 recordings to .npy (24 kHz and 44.1 kHz)
    cd host && python exp2/x57.py run 24000        # curves, primary (all 64-page segments)
    cd host && python exp2/x57.py run 44100        # curves, secondary
    cd host && python exp2/x57.py analyse          # report -> results/X57_pb_replication.md
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _jobs import JOBS  # noqa: E402  (2 processes max)

import csv
import gzip
import subprocess
from collections import defaultdict
from multiprocessing import Pool

import numpy as np
import pandas as pd
import scipy.signal

import core  # noqa: E402
import dets as D  # noqa: E402
import x52  # noqa: E402
import x55  # noqa: E402
import x60  # noqa: E402  (start states M, Sk, Sa; amendment of 21:00, before running)
from x52 import P, RD, ROOT, golden, tint, stress  # noqa: E402

PBD = RD / "dcase_pb"
NPYD = RD / "dcase_pb_npy"
RECS = [("PB", "BUK1_20181011_001004"), ("PB", "BUK1_20181013_023504"), ("PB", "BUK4_20161011_000804"),
        ("PB", "BUK4_20171022_004304a"), ("PB", "BUK5_20161101_002104a"), ("PB", "BUK5_20180921_015906a"),
        ("PB24", "BUK4_20160925_231604"), ("PB24", "BUK4_20161031_232104a"), ("PB24", "BUK5_20181007_011905")]
NAMES = [n for _, n in RECS]
NPG = 64
SIG = "PB"
WS = (0, 16)
TOL = {24000: 1200, 44100: 2205}                    # 50 ms match window and merge distance
S9 = [(a, b) for a in (32, 128, 512) for b in (512, 2048, 8192)]
PAGED = ("D2p", "R2w", "RB", "G1", "G2", "G3")
STARTS = ["M", "Sk", "Sa"]
DETS = {24000: ["D2", "D2p", "R2w", "RB", "G1", "G2", "G3"] + STARTS, 44100: ["D2", "R2w", "G1", "G2", "G3"] + STARTS}
NAMES_D = {"D2": "stateful", "D2p": "stateful, page-scoped events (control)", "R2w": "page-local (L = 0)",
           "RB": "backward-pass start", "G1": "lookback L = 1", "G2": "lookback L = 2", "G3": "lookback L = 3",
           "M": "page-local, call-masked start (oracle)", "Sk": "page-local, previous-page statistics (oracle sketch)",
           "Sa": "page-local, stored 17-value sketch"}
COLS = ["W", "signal", "group", "recorder", "det", "struct", "knob", "n_truth", "M", "tp", "tp64", "bytes", "ideal", "n"]


def curves(fs):
    return ROOT / "results" / f"X57_pb_curves_{fs}.csv.gz"


def front_end(fs):
    return stress.quantize(scipy.signal.firwin(16, [2000, 9000], pass_zero=False, fs=fs))


def prep():
    NPYD.mkdir(exist_ok=True)
    for sub, name in RECS:
        for fs in (24000, 44100):
            out = NPYD / f"{name}_{fs}.npy"
            if out.exists():
                continue
            raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(PBD / sub / f"{name}.wav"), "-f", "s16le", "-ac", "1",
                                  "-ar", str(fs), "-"], capture_output=True, check=True).stdout
            np.save(out, np.frombuffer(raw, "<i2"))
            print(out.name, len(raw) // 2, flush=True)


def ann(sub, name, pos_only=True):
    a = pd.read_csv(PBD / sub / f"{name}.csv", skipinitialspace=True)
    return a[a.Q.str.strip() == "POS"] if pos_only else a


def trials(fs):
    n = NPG * P
    out = []
    for sub, name in RECS:
        L = np.load(NPYD / f"{name}_{fs}.npy", mmap_mode="r").shape[0]
        t = np.rint(ann(sub, name).Starttime.to_numpy(float) * fs).astype(np.int64)
        al = ann(sub, name, pos_only=False)
        iv = np.stack([np.rint((al.Starttime.to_numpy(float) - 0.010) * fs),
                       np.rint((al.Endtime.to_numpy(float) + 0.010) * fs)], 1).astype(np.int64)
        for k in range(L // n):
            a = k * n
            tr = t - a
            v = iv - a
            v = v[(v[:, 1] > 0) & (v[:, 0] < n)]
            out.append(dict(fs=fs, name=name, rec=name[:4], a=a, truth=np.sort(tr[(tr >= 0) & (tr < n)]), iv=v))
    return out


def grid(fs):
    g = [x for x in D.grid() if x[0] == "D2"]
    if fs == 24000:
        g += [("D2p", D.d2_running, dict(Tb=a, Ts=b)) for a, b in S9]
        g += [("RB", D.per_page(D.d2_running_revstart), dict(Tb=a, Ts=b)) for a, b in S9]
    g += [("R2w", D.per_page(D.d2_running_pageinit), dict(Tb=a, Ts=b)) for a, b in S9]
    g += [(f"G{L}", D.lookback(D.d2_running_pagestart, L), dict(Tb=a, Ts=b)) for L in (1, 2, 3) for a, b in S9]
    return g


def run_trial(tr):
    fs, n = tr["fs"], NPG * P
    x = np.asarray(np.load(NPYD / f"{tr['name']}_{fs}.npy", mmap_mode="r")[tr["a"]:tr["a"] + n], dtype=np.int64)
    h = list(front_end(fs))
    y = golden.filter_y(x, h, 0, NPG).astype(float)
    mask = np.zeros(n, bool)
    for lo, hi in tr["iv"]:
        mask[max(0, lo):max(0, hi)] = True
    st, _ = x60.starts(y, x, h, mask)
    tol = TOL[fs]
    acc = defaultdict(lambda: np.zeros(7, np.int64))
    runs = [(det, fn, kw, None) for det, fn, kw in grid(fs)]
    runs += [(f, None, dict(Tb=a, Ts=b), f) for f in STARTS for a, b in S9]
    for det, fn, kw, sf in runs:
        z, s, kind = fn(y, **kw) if sf is None else x60.run_start(y, kw["Tb"], kw["Ts"], st[sf])
        knobs = D.KGRID if kind == "k" else D.RGRID
        ext = kw.get("sta", 0)
        ev = core.events_paged if (det in PAGED or sf is not None) else core.events
        sname = D.sname(det if sf is None else "R2w", kw)
        for kb in knobs:
            off = kb if kind == "k" else 1 + (kb - 1) / 2
            pos0 = ev(z, s, kb, off, ext, tol)
            for W in WS:
                a0 = W * P
                truth = tr["truth"][tr["truth"] >= a0] - a0
                pos = pos0[pos0 >= a0] - a0
                n_s = n - a0
                acc[(W, det, sname, float(kb))] += [len(truth), len(pos), core.match(pos, truth, tol),
                                                    core.match(pos, truth, 64), core.nbytes(pos, n_s),
                                                    core.ideal_bytes(truth, n_s), n_s]
    return tr["name"], tr["rec"], dict(acc)


def run(fs):
    trs = trials(fs)
    print(f"{len(trs)} trials at {fs} Hz", flush=True)
    agg = defaultdict(lambda: np.zeros(7, np.int64))
    with Pool(JOBS) as pool:
        for i, (name, rec, acc) in enumerate(pool.imap_unordered(run_trial, trs, chunksize=4)):
            for (W, det, sname, kb), v in acc.items():
                agg[(W, name, rec, det, sname, kb)] += v
            if (i + 1) % 200 == 0:
                print(f"{i + 1}/{len(trs)}", flush=True)
    with gzip.open(curves(fs), "wt", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(COLS)
        for (W, name, rec, det, sname, kb), v in sorted(agg.items()):
            w.writerow([W, SIG, name, rec, det, sname, kb, *v.tolist()])


def held_out(G, det, pick):
    """Choose (struct, knob) on the recordings of the other two recorders; held-out row of the recording."""
    out = {}
    gd = G[G.det == det]
    for name in NAMES:
        sel = gd[gd.recorder != name[:4]].groupby(x55.CFG)[["recall", "pct", "rho"]].mean().reset_index()
        ch = pick(sel)
        h = None if ch is None else gd[(gd.group == name) & (gd.struct == ch.struct) & (gd.knob == ch.knob)]
        out[name] = None if h is None or not len(h) else h.iloc[0]
    return out


def analyse_fs(fs, W):
    df = pd.read_csv(curves(fs), dtype={"group": str})
    df = df[df.W == W]
    G = x52.group_pooled(df).merge(df[["group", "recorder"]].drop_duplicates(), on="group")
    res = {}
    for d in DETS[fs]:
        ho = held_out(G, d, x55.budget)
        rec = np.array([np.nan if ho[g] is None else ho[g].recall for g in NAMES])
        prec = np.array([np.nan if ho[g] is None else ho[g].prec for g in NAMES])
        cur = {g: [] for g in NAMES}
        for R in x55.RT:
            for g, row in held_out(G, d, x55.target(R)).items():
                if row is not None:
                    cur[g].append((row.recall, row.pct))
        byt = np.array([x55.at_r([c[0] for c in cur[g]], [c[1] for c in cur[g]]) if len(cur[g]) > 1 else np.nan
                        for g in NAMES])
        res[d] = (rec, prec, byt)
    return res


def table(fs, W, res):
    L = [f"### {fs / 1000:g} kHz, scored from page {W}", "",
         "| detector | budget-10x recall (mean) | difference to stateful (95 % t) | precision (mean) | bytes at recall 0.5, ratio (95 % t) |",
         "|---|---|---|---|---|"]
    out = {}
    r0, _, b0 = res["D2"]
    for d in DETS[fs]:
        rec, prec, byt = res[d]
        m, lo, hi, _ = tint(rec - r0)
        bm, blo, bhi, bk = tint(np.log(byt / b0))
        out[d] = (m, lo, hi, rec - r0)
        L.append(f"| {NAMES_D[d]} | {np.nanmean(rec):.3f} | {m:+.3f} ({lo:+.3f} to {hi:+.3f}) | {np.nanmean(prec):.3f} | "
                 + (f"{np.exp(bm):.3f} ({np.exp(blo):.2f}-{np.exp(bhi):.2f}), {bk} rec." if bk >= 2 else "-") + " |")
    return L + [""], out


def main():
    cmd = _s.argv[1] if len(_s.argv) > 1 else "analyse"
    if cmd == "prep":
        return prep()
    if cmd == "run":
        return run(int(_s.argv[2]))
    assert list(front_end(24000)) == list(x52.front_end())
    dur = pd.concat([ann(s, n) for s, n in RECS])
    dur = (dur.Endtime - dur.Starttime).to_numpy(float)
    c = pd.read_csv(curves(24000), dtype={"group": str})
    c = c[(c.det == "D2") & (c.knob == c.knob.min())].drop_duplicates(["W", "group", "struct"])
    calls = c[c.W == 16].groupby("group").n_truth.first()
    L = ["# X57: replication on DCASE 2024 PB/PB24 Baltic flight calls (2026-11-30/12-01, confirmatory)", "",
         "Nine distinct 30-min recordings (three SM2 recorders, 2016-2018); every 64-page segment used; knob chosen on "
         "the other two recorders; recall, bytes, rho and precision pooled over each recording's segments; difference "
         "to the stateful running mean per recording (mean, 95 % t over 9).", "",
         f"Calls (POS) scored from page 16 per recording: {', '.join(f'{g}: {int(calls[g])}' for g in NAMES)} "
         f"(total {int(calls.sum())}). Call duration (Endtime - Starttime): mean {dur.mean():.3f} s, median "
         f"{np.median(dur):.3f} s, 90 % quantile {np.quantile(dur, 0.9):.3f} s.", "", "## Primary: 24 kHz (page 85 ms)", ""]
    prim = {}
    for W in (16, 0):
        t, out = table(24000, W, analyse_fs(24000, W))
        L += t
        if W == 16:
            prim = out
    feas = np.nanmean(analyse_fs(24000, 16)["D2"][0]) >= 0.3
    m, lo, hi, _ = prim["R2w"]
    c2 = ("cost replicated" if hi < 0 else "no cost (within 0.03)" if lo > -0.03 else "inconclusive") if feas else "not testable"
    g = prim["G2"]
    c1 = ("equivalent (margin 0.05)" if (g[1] >= -0.05 and g[2] <= 0.05) else "equivalence not shown") if feas else "not testable"
    r = prim["RB"]
    c3 = ("does not remove the cost" if r[2] < 0 else "equivalent (margin 0.05)" if (r[1] >= -0.05 and r[2] <= 0.05)
          else "inconclusive") if feas else "not testable"
    p = prim["D2p"]
    ctl = ("page-end event closing is not the cause" if (p[1] >= -0.03 and p[2] <= 0.03)
           else f"control criterion not met (difference {p[0]:+.3f}, {p[1]:+.3f} to {p[2]:+.3f})") if feas else "not testable"
    rb55, _ = x55.analyse(16)
    comb = np.concatenate([rb55["G2"] - rb55["D2"], g[3]])
    cm, clo, chi, ck = tint(comb)
    cc = ("equivalent (margin 0.05)" if (clo >= -0.05 and chi <= 0.05) else "equivalence not shown") if feas else \
        "not testable (feasibility not met; values descriptive only)"
    m1 = tint(prim["M"][3] - prim["R2w"][3])
    NT = "not testable (feasibility not met; values descriptive only)"
    v1 = ("masking the calls recovers part of the loss (contamination supported)" if m1[1] > 0 else
          "masking does not recover the loss" if m1[2] < 0 else "inconclusive") if feas else NT
    v3 = lambda r: (("not recovered even with exact previous-page statistics: lookback needed" if r[2] < 0 else
                     "previous-page statistics suffice (margin 0.05)" if (r[1] >= -0.05 and r[2] <= 0.05)
                     else "inconclusive") if feas else NT)
    G60 = x52.group_pooled(pd.read_csv(x60.CURVES, dtype={"group": str}))
    r60 = {d: np.array([np.nan if q is None else q.recall for q in x55.held_out(G60, d, x55.budget).values()])
           for d in ("D2", "Sk", "Sa")}
    pool = {f: tint(np.concatenate([r60[f] - r60["D2"], prim[f][3]])) for f in ("Sk", "Sa")}
    L += ["## Decisions (criteria fixed before running; 24 kHz, scored from page 16)", "",
          f"- Feasibility (stateful budget-10x recall >= 0.3): **{'met' if feas else 'not met'}** "
          f"({np.nanmean(analyse_fs(24000, 16)['D2'][0]):.3f})",
          f"- C2, page-local cost: **{c2}**",
          f"- C1, two pages of lookback equivalent to the stateful detector (margin 0.05): **{c1}**",
          f"- C3, backward-pass start: **{c3}**",
          f"- Control, stateful with page-scoped events: **{ctl}**",
          f"- C1 pooled with X55 ({ck} units): G2 - D2 {cm:+.3f} ({clo:+.3f} to {chi:+.3f}) -> **{cc}**",
          f"- M1 (amendment), call contamination: masked minus own-page start {m1[0]:+.3f} ({m1[1]:+.3f} to {m1[2]:+.3f}) -> **{v1}**",
          f"- M3 (amendment), exact previous-page statistics {prim['Sk'][0]:+.3f} ({prim['Sk'][1]:+.3f} to {prim['Sk'][2]:+.3f}): **{v3(prim['Sk'])}**",
          f"- M4 (amendment), stored 17-value sketch {prim['Sa'][0]:+.3f} ({prim['Sa'][1]:+.3f} to {prim['Sa'][2]:+.3f}): **{v3(prim['Sa'])}**",
          "- M3/M4 pooled with X60 (6 units already seen + 9 recordings): " + "; ".join(
              f"{f} {pool[f][0]:+.3f} ({pool[f][1]:+.3f} to {pool[f][2]:+.3f}) -> **{v3(pool[f])}**" for f in ("Sk", "Sa")),
          f"- Design-rule prediction (report only): lookback L = 1 {prim['G1'][0]:+.3f} ({prim['G1'][1]:+.3f} to "
          f"{prim['G1'][2]:+.3f}), L = 2 {g[0]:+.3f}, L = 3 {prim['G3'][0]:+.3f} ({prim['G3'][1]:+.3f} to {prim['G3'][2]:+.3f})", ""]
    if curves(44100).exists():
        L += ["## Secondary: native 44.1 kHz (page 46 ms)", ""]
        for W in (16, 0):
            t, out = table(44100, W, analyse_fs(44100, W))
            L += t
            if W == 16:
                sec = out
        L += [f"- Prediction (report only): page-local {sec['R2w'][0]:+.3f} versus {m:+.3f} at 24 kHz; L = 1 upper limit "
              f"{sec['G1'][2]:+.3f} ({'below 0, as predicted' if sec['G1'][2] < 0 else 'not below 0'}); L = 3 "
              f"{sec['G3'][0]:+.3f} ({sec['G3'][1]:+.3f} to {sec['G3'][2]:+.3f})", ""]
    else:
        L += ["## Secondary: native 44.1 kHz", "", "Not run.", ""]
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X57_pb_replication.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
