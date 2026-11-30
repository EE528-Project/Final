"""X67 (SPEC/experiments.md X67, rules fixed before the remaining audio was downloaded; confirmatory): page-local loss
on independent recordings - right whale upcalls in 11 units (five further DCLDE 2013 days, six NEFSC deployments).

    cd host && python3 -P exp2/x67.py check   # label alignment per unit (labels outside every file span)
    cd host && python3 -P exp2/x67.py run     # curves (sums per unit)
    cd host && python3 -P exp2/x67.py         # report -> results/X67_narw_confirm.md
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _jobs import JOBS  # noqa: E402  (2 processes max)

import csv
import datetime as dt
import gzip
import re
import subprocess
import wave
from collections import defaultdict
from multiprocessing import Pool

import numpy as np
import pandas as pd
import scipy.signal

import core  # noqa: E402
import dets as D  # noqa: E402
import r1b  # noqa: E402
import sm8  # noqa: E402
import x52  # noqa: E402
import x55  # noqa: E402
from x52 import P, ROOT, golden, tint  # noqa: E402

FS = 2000
L = 64 * P
A0 = 16 * P
DC = ROOT / "host" / "realdata" / "narw2013"
NE = ROOT / "host" / "realdata" / "narw_nefsc"
CURVES = ROOT / "results" / "X67_narw_curves.csv.gz"
DAYS = ["20090330", "20090331", "20090401", "20090402", "20090403"]
DEPS = {"GA2016": "nefsc_ga_201510_ch1_20160108_narw", "MARI2016": "nefsc_ma-ri_201512_ch4_20160218_narw",
        "NC2018": "nefsc_nc_201712_hatteras_ch2_20180121_narw", "SBNMS2008": "nefsc_sbnms_200712_nopp1_ch10_20080127_narw",
        "GB2018": "nefsc_georges-bank_201806_wat-hz_narw", "NEOFF2014": "nefsc_ne-offshore_201406_rwm1_20140926_narw"}
NEFSC = list(DEPS)
UNITS = [f"d{d[4:]}" for d in DAYS] + NEFSC
EST = dt.timedelta(hours=5)


def utc(s):
    t = dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
    return np.datetime64(t.astimezone(dt.timezone.utc).replace(tzinfo=None), "ms")


def labels(unit):
    f = next(DC.glob("*detection_log*.csv")) if unit.startswith("d") else next((NE / DEPS[unit]).glob("*upcall-detection-log.csv"))
    with open(f, newline="", encoding="utf-8", errors="replace") as fh:
        t = [utc(r["Start_DateTime_ISO8601"]) for r in csv.DictReader(fh) if r["Species"] == "RIWH"]
    return np.sort(np.array(t, dtype="datetime64[ms]")) + np.timedelta64(500, "ms")


def file_start(unit, name):
    """UTC start of a file from its name (MARU names and the DCLDE week are in UTC-5; HARP and AUH names in UTC)."""
    if unit.startswith("d") or unit in ("GA2016", "MARI2016", "NC2018", "SBNMS2008"):
        m = re.search(r"(\d{8})_(\d{6})", name)
        return np.datetime64(dt.datetime.strptime(m.group(1) + m.group(2), "%Y%m%d%H%M%S") + EST, "ms")
    m = re.search(r"(\d{6})[_-](\d{6})", name)
    return np.datetime64(dt.datetime.strptime(m.group(1) + m.group(2), "%y%m%d%H%M%S"), "ms")


def read(path):
    """Whole file as int64 samples at 2 kHz (10 kHz decimated by 5; FLAC through ffmpeg)."""
    if path.suffix == ".flac":
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "s16le", "-ac", "1", "-"],
                             capture_output=True, check=True).stdout
        return np.frombuffer(raw, "<i2").astype(np.int64)
    with wave.open(str(path)) as w:
        fs, n = w.getframerate(), w.getnframes()
        x = np.frombuffer(w.readframes(n), "<i2").astype(np.int64)
    if fs == 10000:
        x = np.rint(scipy.signal.resample_poly(x.astype(float), 1, 5)).astype(np.int64)
    elif fs != FS:
        raise ValueError(f"{path.name}: {fs} Hz")
    return x


def files(unit):
    if unit.startswith("d"):
        return sorted((DC / "audio").glob(f"NOPP6_EST_2009{unit[1:]}_*_CH10.wav"))
    return sorted(p for p in (NE / DEPS[unit] / "audio").iterdir() if p.suffix in (".wav", ".flac"))


def tasks():
    out = []
    for i, u in enumerate(UNITS):
        fl = files(u)
        if u.startswith("d"):
            cand = [(f, k) for f in fl for k in range(1_800_000 // L)]
            idx = np.random.default_rng(6700 + i).choice(len(cand), 400, replace=False)
            sel = defaultdict(list)
            for j in idx:
                sel[cand[j][0]].append(cand[j][1])
            out += [(u, f, sorted(ks)) for f, ks in sel.items()]
        else:
            out += [(u, f, None) for f in fl]
    return out


def run_file(task):
    u, f, ks = task
    x = read(f)
    lab = labels(u)
    t0 = file_start(u, f.name)
    h = list(sm8.front_end())
    acc = {}
    nseg = len(x) // L
    for k in (range(nseg) if ks is None else ks):
        seg = x[k * L:(k + 1) * L]
        if len(seg) < L:
            continue
        s0 = t0 + np.timedelta64(int(k * L * 1000 / FS), "ms")
        rel = (lab[(lab >= s0) & (lab < s0 + np.timedelta64(int(L * 1000 / FS), "ms"))] - s0) / np.timedelta64(1, "ms") * FS / 1000
        tr = dict(sig="NARW", tid=f"{f.name}:{k}", group=u, x=seg, h=h, truth=np.sort(np.rint(rel).astype(np.int64)),
                  tol=sm8.TOL, dmerge=sm8.DMERGE)
        for r in sm8.run_trial(tr):
            key = (r[3], r[4], r[5])
            v = np.array(r[6:13], np.int64)
            acc[key] = acc.get(key, 0) + v
    return u, acc, nseg


def check():
    for u in UNITS:
        lab = labels(u)
        spans = []
        for f in files(u):
            with (wave.open(str(f)) if f.suffix == ".wav" else open(f, "rb")) as w:
                if f.suffix == ".wav":
                    n = w.getnframes() / w.getframerate()
                else:
                    n = len(read(f)) / FS
            t0 = file_start(u, f.name)
            spans.append((t0, t0 + np.timedelta64(int(n * 1000), "ms")))
        inside = sum(any(a <= t < b for a, b in spans) for t in lab)
        print(f"{u}: {len(files(u))} files, {len(lab)} labels, {inside} inside a file span, {len(lab) - inside} outside")


FILE_CURVES = ROOT / "results" / "X67c_file_curves.csv.gz"


def run_files():
    """X67c: the same runs with sums kept per file (for within-unit time splits)."""
    with Pool(JOBS) as pool, gzip.open(FILE_CURVES, "wt", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["group", "file", "det", "struct", "knob", "n_truth", "M", "tp", "tp64", "bytes", "ideal", "n"])
        for (u, acc, ns), (_, f, _) in zip(pool.imap(run_file, tasks(), chunksize=1), tasks()):
            for (det, s, kb), v in sorted(acc.items()):
                w.writerow([u, f.name, det, s, kb, *v.tolist()])


def run():
    agg = defaultdict(lambda: np.zeros(7, np.int64))
    nseg = defaultdict(int)
    with Pool(JOBS) as pool:
        for u, acc, ns in pool.imap_unordered(run_file, tasks(), chunksize=1):
            nseg[u] += ns
            for k, v in acc.items():
                agg[(u,) + k] += v
    with gzip.open(CURVES, "wt", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["signal", "group", "det", "struct", "knob", "n_truth", "M", "tp", "tp64", "bytes", "ideal", "n"])
        for (u, det, s, kb), v in sorted(agg.items()):
            w.writerow(["NARW", u, det, s, kb, *v.tolist()])


def analyse():
    df = pd.read_csv(CURVES, dtype={"group": str})
    G = x52.group_pooled(df)
    calls = G[(G.det == "D2p")].groupby("group").n_truth.first()
    keep = [u for u in UNITS if calls.get(u, 0) >= 20]
    r1b.UNITS = UNITS                                     # selection over all units, as fixed in the rule
    x55.UNITS = UNITS
    dets = ["D2", "D2p", "R2w", "G1", "G2", "RB", "Sp"]
    val = {d: dict(zip(UNITS, r1b.held_out(G, d, 10.0)[0])) for d in dets}
    reg = {d: {u: (np.nan if r is None else r.recall) for u, r in x55.held_out(G, d, x55.budget).items()} for d in dets}

    def diff(d, units, src):
        return np.array([src[d][u] - src["D2p"][u] for u in units])
    L = ["# X67: right whale upcalls on independent recordings (2026-12-01, confirmatory)", "",
         "Units: " + ", ".join(f"{u} ({int(calls.get(u, 0))} calls)" for u in UNITS) +
         f". Units with fewer than 20 scored calls are left out of the unit analysis (kept in selection): "
         f"{', '.join(u for u in UNITS if u not in keep) or 'none'}.", "",
         "| detector | R1b recall (mean) | minus D2p, all units (95 % t; sign-flip p) | minus D2p, NEFSC only | registered recall | registered minus D2p |",
         "|---|---|---|---|---|---|"]
    res = {}
    nk = [u for u in keep if u in NEFSC]
    for d in dets:
        a = diff(d, keep, val)
        m, lo, hi, _ = tint(a)
        p = r1b.signflip(a) if d != "D2p" else 1.0
        b = diff(d, nk, val)
        mb, lob, hib, _ = tint(b)
        pb = r1b.signflip(b) if d != "D2p" else 1.0
        c = diff(d, keep, reg)
        res[d] = (m, lo, hi, p, mb, lob, hib, pb)
        L.append(f"| {d} | {np.nanmean([val[d][u] for u in keep]):.3f} | {m:+.3f} ({lo:+.3f} to {hi:+.3f}; p = {p:.3f}) | "
                 f"{mb:+.3f} ({lob:+.3f} to {hib:+.3f}; p = {pb:.3f}) | {np.nanmean([reg[d][u] for u in keep]):.3f} | {np.nanmean(c):+.3f} |")
    feas = np.nanmean([val["D2p"][u] for u in keep]) >= 0.3
    r = res["R2w"]
    n1 = ("page-local loss replicated on independent recordings" if (r[2] < 0 and r[3] <= 0.05) else
          "no loss (within 0.03)" if r[1] > -0.03 else "inconclusive") if feas else "not testable"
    n1b = ("replicated" if (r[6] < 0 and r[7] <= 0.05) else "no loss (within 0.03)" if r[5] > -0.03 else "inconclusive") if feas else "not testable"
    eq = lambda q: -0.05 <= q[1] and q[2] <= 0.05
    L += ["", "## Decisions (fixed before running)", "",
          f"- Feasibility (D2p mean R1b recall >= 0.3): **{'met' if feas else 'not met'}** ({np.nanmean([val['D2p'][u] for u in keep]):.3f})",
          f"- N1: page-local minus D2p {r[0]:+.3f} ({r[1]:+.3f} to {r[2]:+.3f}), p = {r[3]:.3f} -> **{n1}**",
          f"- N1b (NEFSC only, {len(nk)} units): {r[4]:+.3f} ({r[5]:+.3f} to {r[6]:+.3f}), p = {r[7]:.3f} -> **{n1b}**",
          f"- N2: L = 1 {res['G1'][0]:+.3f} ({res['G1'][1]:+.3f} to {res['G1'][2]:+.3f}) -> **{'equivalent' if eq(res['G1']) else 'not shown'}**; "
          f"L = 2 {res['G2'][0]:+.3f} ({res['G2'][1]:+.3f} to {res['G2'][2]:+.3f}) -> **{'equivalent' if eq(res['G2']) else 'not shown'}**",
          f"- N3: backward start {res['RB'][0]:+.3f} ({res['RB'][1]:+.3f} to {res['RB'][2]:+.3f}) -> **{'does not remove the loss' if res['RB'][2] < 0 else 'not shown'}**",
          f"- N4: recency sketch {res['Sp'][0]:+.3f} ({res['Sp'][1]:+.3f} to {res['Sp'][2]:+.3f}) -> **{'equivalent' if eq(res['Sp']) else 'not shown'}**",
          "", "Per unit R1b recall (D2p / R2w / G2 / Sp): " + "; ".join(
              f"{u}: {val['D2p'][u]:.2f} / {val['R2w'][u]:.2f} / {val['G2'][u]:.2f} / {val['Sp'][u]:.2f}" for u in UNITS)]
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X67_narw_confirm.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    a = _s.argv[1] if len(_s.argv) > 1 else ""
    check() if a == "check" else run() if a == "run" else run_files() if a == "files" else analyse()
