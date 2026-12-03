"""X131 (SPEC/experiments.md X131, fixed before download): same-configuration event agreement between the streaming
trigger and the fixed-start schedule on four more signal classes.

    cd host && python3 -P exp2/x131.py land|struct|infra|acoustic    # rows -> results/X131_rows.jsonl
    cd host && python3 -P exp2/x131.py report                         # -> results/X131_four_classes.md

Fixed start = the paper's schedule with m = 2 (stagger s = L*): runs start at pages c = s*i, each runs L* + s pages and
answers its last s pages, so every page has L*..L*+s-1 pages of warm-up and the same answer in every query.
"""
import sys as _s, pathlib as _p, json, glob, csv, math
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from datetime import datetime, timedelta, timezone
import numpy as np
from scipy.signal import firwin, decimate

import core
import dets as D
import seis
import steim_fast; steim_fast.patch()   # vectorized Steim (bit-exact vs mseed._steim, checked 12/4)
import x26
from x6 import golden
from sm13 import S, lstar, MERGE, A0, P

ROOT = _p.Path(__file__).resolve().parents[2]
R = ROOT / "host" / "realdata"
RES = ROOT / "results"
OUT = RES / "X131_rows.jsonl"
KS = (3.0, 4.5, 6.0)
SNR_MIN = 5.0


def to16(x):
    s = 32767.0 / max(1e-30, np.abs(x).max())
    s = 2.0 ** math.floor(math.log2(s))
    return np.clip(np.rint(x * s), -32768, 32767).astype(np.int64)


def filt(xi, fs, band):
    h = x26.q15(firwin(16, band, pass_zero=False, fs=fs), safe=True)
    n = len(xi) // P
    return golden.filter_y(xi[:n * P], h, 0, n).astype(float)


def schedule(y, Tb, Ts):
    """page j answered by the run started at page max(0, s*floor((j-L)/s)), s = L (m = 2)."""
    L = lstar(Ts)
    s = L
    n = len(y) // P
    z = np.full(n * P, np.nan); sc = np.full(n * P, np.nan)
    c = 0
    while True:
        lo, hi = c, min(n, c + L + s)
        a = 0 if c == 0 else c + L
        if a >= n:
            break
        zz, ss, _ = D.d2_running_pagestart(y[lo * P:hi * P], Tb, Ts)
        z[a * P:hi * P] = zz[(a - lo) * P:]; sc[a * P:hi * P] = ss[(a - lo) * P:]
        c += s
    assert not np.isnan(z).any()
    return z, sc


def match(a, b, tol):
    if len(a) == 0 or len(b) == 0:
        return 0
    i = np.clip(np.searchsorted(b, a), 1, len(b) - 1)
    d = np.minimum(np.abs(b[i - 1] - a), np.abs(b[i] - a)) if len(b) > 1 else np.abs(b[0] - a)
    return int((d <= tol).sum())


def unit_rows(cls, unit, y, fs, truth, tol):
    """truth: list of (a, b) sample windows. Rows per (structure, k)."""
    n = len(y)
    tru = [(a, b) for a, b in truth if a >= A0 and b <= n]
    rows = []
    for Tb, Ts in S:
        ev = {}
        for nm, fn in (("str", lambda: D.d2_running(y, Tb, Ts)[:2]), ("fix", lambda: schedule(y, Tb, Ts)),
                       ("loc", lambda: D.per_page(D.d2_running_pageinit)(y, Tb=Tb, Ts=Ts)[:2])):
            z, sc = fn()
            for k in KS:
                e = core.events_paged(z, sc, k, k, 0, MERGE)
                ev[(nm, k)] = np.sort(e[e >= A0])
            del z, sc
        for k in KS:
            es, ef, el = ev[("str", k)], ev[("fix", k)], ev[("loc", k)]
            det = lambda e: sum(bool(((e >= a) & (e < b)).any()) for a, b in tru)  # noqa: E731
            rows.append(dict(cls=cls, unit=unit, Tb=Tb, Ts=Ts, k=k, n_str=len(es), n_fix=len(ef), n_loc=len(el),
                             m_fix=min(match(ef, es, tol), match(es, ef, tol)), m_loc=min(match(el, es, tol), match(es, el, tol)),
                             n_truth=len(tru), d_str=det(es), d_fix=det(ef), d_loc=det(el)))
    with open(RES / f"X131_rows_{cls}.jsonl", "a") as fh:   # one file per class (two workers)
        for r in rows:
            fh.write(json.dumps(r) + "\n")
    print(cls, unit, "truth", len(tru), "J(median over configs)",
          float(np.median([r["m_fix"] / max(r["n_str"] + r["n_fix"] - r["m_fix"], 1) for r in rows])), flush=True)


def comcat(path, lat, lon, reviewed):
    out = []
    with open(path, newline="") as fh:
        for r in csv.DictReader(fh):
            if reviewed and r.get("status") != "reviewed":
                continue
            out.append((datetime.fromisoformat(r["time"].replace("Z", "+00:00")), float(r["latitude"]), float(r["longitude"]),
                        float(r["depth"] or 0)))
    return out


def hav(la1, lo1, la2, lo2):
    p = math.pi / 180
    a = math.sin((la2 - la1) * p / 2) ** 2 + math.cos(la1 * p) * math.cos(la2 * p) * math.sin((lo2 - lo1) * p / 2) ** 2
    return 12742 * math.asin(math.sqrt(a))


def seismic_truth(x, fs, ev, t0, sla, slo, band):
    """windows [P - 3 s, S + 10 s] (6 / 3.5 km/s) for events with envelope SNR >= 5 (as SM16)."""
    from scipy.signal import lfilter
    yb = lfilter(firwin(16, band, pass_zero=False, fs=fs), 1, x)
    e = np.sqrt(np.convolve(yb * yb, np.ones(int(fs)) / fs, mode="same"))
    out = []
    for t, la, lo, dep in ev:
        h = math.hypot(hav(sla, slo, la, lo), dep)
        dt = (t - t0).total_seconds()
        a, b = int((dt + h / 6.0 - 3) * fs), int((dt + h / 3.5 + 10) * fs)
        if a - 60 * fs < 0 or b > len(x):
            continue
        pre, seg = e[a - int(60 * fs):a], e[a:b]
        if seg.max() / max(np.median(pre), 1e-12) >= SNR_MIN:
            out.append((a, b))
    return out


def stations(path):
    st = {}
    for line in open(path).read().splitlines()[1:]:
        f = line.split("|")
        st[f[1]] = (float(f[4]), float(f[5]), float(f[14]))
    return st


def seismic_class(cls, d, pattern, t0, days, band, reviewed):
    st = stations(d / "stations.txt")
    ev = comcat(d / "comcat.csv", 0, 0, reviewed)
    for sta, (la, lo, fs) in st.items():
        paths = sorted(glob.glob(str(d / pattern.format(sta=sta))))
        paths = [p for p in paths if _p.Path(p).stat().st_size > 0]
        if not paths:
            continue
        x, m = seis.grid(paths, t0, days * 86400, fs)
        if m.mean() < 0.9:
            print(cls, sta, "fill", m.mean(), "skipped"); continue
        x = x - np.median(x[m]); x[~m] = 0.0
        truth = seismic_truth(x, fs, ev, t0, la, lo, band)
        del m
        x = to16(x)
        y = filt(x, fs, band)
        del x                                   # 21 days at 100 Hz: keep only y during the runs (memory)
        unit_rows(cls, sta, y, fs, truth, int(fs))
        del y


def infra():
    d = R / "x131_infra"
    st = stations(d / "stations.txt")
    t0 = datetime(2016, 7, 27, 4, 25, 30, tzinfo=timezone.utc)
    sec = int((datetime(2016, 8, 1, 22, 1, tzinfo=timezone.utc) - t0).total_seconds())
    for sta, (la, lo, fs) in st.items():
        paths = [p for p in sorted(glob.glob(str(d / f"{sta}_CDF_*.mseed"))) if _p.Path(p).stat().st_size > 0]
        x, m = seis.grid(paths, t0, sec, fs)
        if m.mean() < 0.9:
            print("infra", sta, "fill", m.mean(), "skipped"); continue
        x = x - np.median(x[m]); x[~m] = 0.0
        x = decimate(x, int(fs // 40), ftype="fir")
        y = filt(to16(x), 40.0, [0.8, 10.0])
        unit_rows("infra", sta, y, 40.0, [], 40)
        del x, y


def acoustic():
    from scipy.io import wavfile
    d = R / "x131_acoustic" / "x"
    wavs = sorted(glob.glob(str(d / "**" / "*.wav"), recursive=True) + glob.glob(str(d / "**" / "*.WAV"), recursive=True))
    anns = sorted(glob.glob(str(d / "**" / "*.txt"), recursive=True)) + sorted(glob.glob(str(d / "**" / "*.csv"), recursive=True))
    for rec in (_s.argv[2:] or ("Recording_1", "Recording_2", "Recording_4")):
        segs = sorted([w for w in wavs if _p.Path(w).name.startswith(rec + "_Segment")], key=lambda w: int(_p.Path(w).stem.split("_")[-1]))
        if not segs:
            print("acoustic", rec, "no files"); continue
        xs, boxes, off = [], [], 0
        fs0 = None
        for w in segs:
            fs, x = wavfile.read(w)
            fs0 = fs0 or fs
            x = x.astype(float) if x.ndim == 1 else x[:, 0].astype(float)
            stem = _p.Path(w).stem
            for a in anns:
                if stem in _p.Path(a).name:
                    with open(a, newline="", encoding="utf-8", errors="replace") as fh:
                        rd = csv.DictReader(fh, delimiter="\t" if a.endswith(".txt") else ",")
                        for r in rd:
                            try:
                                b0, b1 = float(r["Begin Time (s)"]), float(r["End Time (s)"])
                            except (KeyError, ValueError):
                                continue
                            boxes.append((off + int(b0 * fs), off + int(b1 * fs)))
            xs.append(x); off += len(x)
        x = np.concatenate(xs); del xs
        U = 30 * 60 * fs0                    # 30-min units (memory)
        for i in range(0, len(x), U):
            seg = x[i:i + U]
            if len(seg) < 64 * P:
                continue
            y = filt(to16(seg - seg.mean()), float(fs0), [640.0, 8000.0])
            tr = [(a - i, b - i) for a, b in boxes if i <= a and b <= i + len(y)]
            unit_rows("acoustic", f"{rec}_u{i // U}", y, float(fs0), tr, int(0.1 * fs0))
            del y


def report():
    import pandas as pd
    df = pd.DataFrame([json.loads(l) for f in sorted(RES.glob("X131_rows_*.jsonl")) for l in open(f)])
    g = df.groupby(["cls", "Tb", "Ts", "k"]).sum(numeric_only=True).reset_index()
    g["J"] = g.m_fix / (g.n_str + g.n_fix - g.m_fix).clip(lower=1)
    g["Jloc"] = g.m_loc / (g.n_str + g.n_loc - g.m_loc).clip(lower=1)
    g["dd"] = (g.d_fix - g.d_str) / g.n_truth.clip(lower=1)
    g["ddloc"] = (g.d_loc - g.d_str) / g.n_truth.clip(lower=1)
    L = ["# X131: same-configuration event agreement on four more signal classes (2026-12-03, registered)", "",
         "Per configuration (structure x k), units pooled. J = pairs / union against the streaming trigger. Fixed start = schedule, m = 2.", "",
         "| class | units | configs | J median | J min | share J >= 0.95 | truth | median abs detection diff | page-local J median | page-local detection diff median |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    dec = []
    for c, h in g.groupby("cls"):
        nu = df[df.cls == c].unit.nunique()
        nt = int(df[(df.cls == c)].groupby("unit").n_truth.first().sum())
        p1, p2 = h.J.median() >= 0.99, (h.J >= 0.95).mean() >= 0.90
        p3 = (h.dd.abs().median() <= 0.02) if nt > 0 else None
        L.append(f"| {c} | {nu} | {len(h)} | {h.J.median():.4f} | {h.J.min():.4f} | {(h.J >= 0.95).mean():.2f} | {nt} | "
                 f"{'-' if nt == 0 else f'{h.dd.abs().median():.4f}'} | {h.Jloc.median():.4f} | {'-' if nt == 0 else f'{h.ddloc.median():+.4f}'} |")
        dec.append(f"- {c}: P1 (J median >= 0.99) **{'supported' if p1 else 'not supported'}**; P2 (>= 90 % of configs J >= 0.95) "
                   f"**{'supported' if p2 else 'not supported'}**" + ("" if p3 is None else f"; P3 (median |detection diff| <= 0.02) **{'supported' if p3 else 'not supported'}**"))
    L += ["", "## Decisions (fixed before download)", ""] + dec
    txt = "\n".join(L) + "\n"
    (RES / "X131_four_classes.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    c = _s.argv[1]
    if c == "land":
        seismic_class("land", R / "x131_land", "{sta}_HHZ_*.mseed", datetime(2021, 8, 20, tzinfo=timezone.utc), 21, [2.0, 25.0], True)
    elif c == "struct":
        seismic_class("struct", R / "x131_struct", "{sta}_HNZ_*.mseed", datetime(2024, 8, 5, tzinfo=timezone.utc), 21, [2.0, 25.0], False)
    elif c == "infra":
        infra()
    elif c == "acoustic":
        acoustic()
    elif c == "report":
        report()
