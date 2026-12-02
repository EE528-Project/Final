"""SM13 (SPEC/experiments.md SM13, fixed before the data were fetched): E3 smoke on AVO Iliamna volcano-tectonic events.

    cd host && python3 -P exp2/sm13.py [--jobs 1]      # -> results/smoke/SM13_avo.md, results/smoke/SM13_curves.csv.gz
Reads untrusted downloaded miniSEED and QuakeML only as data (own decoder, xml.etree).
"""
import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _jobs import JOBS  # noqa: E402  (2 processes max)

import csv
import glob
import gzip
import math
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from multiprocessing import Pool

import numpy as np
import pandas as pd
from scipy.signal import firwin, lfilter

import core  # noqa: E402
import dets as D  # noqa: E402
import seis  # noqa: E402
import x26  # noqa: E402
from r1 import envelope_at  # noqa: E402
from x6 import golden  # noqa: E402
from x13 import ROOT  # noqa: E402

RD = ROOT / "host" / "realdata" / "avo"
OUT = ROOT / "results" / "smoke"
STATIONS = [("ILS", "BHZ"), ("ILW", "SHZ"), ("ILNE", "BHZ")]
FS = 50
P = 2048
T0 = datetime(2026, 10, 1, tzinfo=timezone.utc)
DAYS = 7
TOL = 50
MERGE = 50
A0 = 16 * P
R10 = 10.0
S = [(a, b) for a in (32, 128, 512) for b in (512, 2048, 8192)]
NS = {"q": "http://quakeml.org/xmlns/bed/1.2"}
VC = "--c" in _s.argv                    # SM13c: match window [P - 1 s, P + 5 s]
VB = ("--b" in _s.argv) or VC                    # SM13b: X29a-style gain, truth = picks with station SNR >= 5, dropped picks masked
SNR_MIN = 5.0
EXCL = 5 * FS


def lstar(T):
    return max(1, math.ceil(T / P * math.log(20)))


def picks(sta):
    """Manual P picks of AVO ('av') earthquakes at the station, as sample indices from T0."""
    cat = {r["id"] for r in csv.DictReader(open(RD / "catalog.csv")) if r["net"] == "av" and r["type"] == "earthquake"}
    out = []
    for f in sorted(glob.glob(str(RD / "qml" / "*.xml"))):
        eid = _p.Path(f).stem
        if eid not in cat:
            continue
        root = ET.parse(f).getroot()
        phase = {a.findtext("q:pickID", namespaces=NS): a.findtext("q:phase", namespaces=NS)
                 for a in root.iterfind(".//q:arrival", NS)}
        best = None
        for p in root.iterfind(".//q:pick", NS):
            w = p.find("q:waveformID", NS)
            if w is None or w.get("stationCode") != sta:
                continue
            if p.findtext("q:evaluationMode", namespaces=NS) != "manual":
                continue
            if (phase.get(p.get("publicID")) or "").upper() != "P":
                continue
            t = datetime.fromisoformat(p.findtext("q:time/q:value", namespaces=NS)).replace(tzinfo=timezone.utc)
            i = int(round((t - T0).total_seconds() * FS))
            best = i if best is None else min(best, i)
        if best is not None:
            out.append(best)
    return np.array(sorted(out), np.int64)


def snr_of(xf, tr):
    """0.5 s RMS envelope of the 2-15 Hz float trace: max over [P, P + 5 s] / median over [P - 25 s, P)."""
    y = lfilter(firwin(16, [2, 15], pass_zero=False, fs=FS), 1, xf)
    e = np.sqrt(np.convolve(y * y, np.ones(FS // 2) / (FS // 2), mode="same"))
    out = []
    for i in tr:
        pre = e[max(0, i - 25 * FS):i]
        out.append(e[i:i + 5 * FS].max() / max(np.median(pre), 1e-12) if len(pre) else 0.0)
    return np.array(out)


def load(sta, cha):
    paths = sorted(glob.glob(str(RD / "wf" / f"AV.{sta}.{cha}.*.mseed")))
    x, m = seis.grid(paths, T0, DAYS * 86400, float(FS))
    x = x - (np.median(x[m]) if m.any() else 0.0)
    x[~m] = 0.0
    xf = x.copy()
    s = 32767.0 / max(1e-30, np.abs(x).max())
    s = 2.0 ** math.floor(math.log2(s))
    xi = np.clip(np.rint(x * s), -32768, 32767).astype(np.int64)
    n = (len(xi) // P) * P
    if VB:                               # X29a: page noise (median mean absolute deviation, 2-15 Hz) to about 64 counts
        h = x26.q15(firwin(16, [2, 15], pass_zero=False, fs=FS))
        y = golden.filter_y(xi[:n], h, 0, n // P).astype(np.int64).reshape(-1, P)
        n0 = float(np.median(np.abs(y - (y.sum(1) >> 11)[:, None]).mean(1)))
        g = int(round(np.log2(64.0 / max(n0, 1e-3))))
        xi = np.clip(np.rint(x * s * 2.0 ** g), -32768, 32767).astype(np.int64)
    tr = picks(sta)
    have = m[:n]
    tr = tr[(tr > 0) & (tr < n)]
    tr = tr[[have[max(0, i - 5 * FS):i + FS].all() for i in tr]] if len(tr) else tr
    drop = np.zeros(0, np.int64)
    if VB:
        snr = snr_of(xf[:n], tr)
        drop, tr = tr[snr < SNR_MIN], tr[snr >= SNR_MIN]
    return xi[:n], tr, float(m[:n].mean()), drop


def grid_sm13():
    g = [("D2p", D.d2_running, dict(Tb=a, Ts=b)) for a, b in S]
    g += [("R2w", D.per_page(D.d2_running_pageinit), dict(Tb=a, Ts=b)) for a, b in S]
    g += [("G2", D.lookback(D.d2_running_pagestart, 2), dict(Tb=a, Ts=b)) for a, b in S]
    g += [("GLs", D.lookback(D.d2_running_pagestart, lstar(b)), dict(Tb=a, Ts=b)) for a, b in S]
    g += [("FW2", D.lookback(D.fw_window, 2), dict(W=w)) for w in (256, 512, 1024, 2048)]
    return g


def run(sc):
    sta, cha = sc
    x, tr, fill, drop = load(sta, cha)
    dropped = drop[drop >= A0] - A0
    h = x26.q15(firwin(16, [2, 15], pass_zero=False, fs=FS), safe=True)
    y = golden.filter_y(x, h, 0, len(x) // P).astype(float)
    truth = tr[tr >= A0] - A0
    n_s = len(y) - A0
    ideal = core.ideal_bytes(truth, n_s)
    rows = []
    for det, fn, kw in grid_sm13():
        z, s, _ = fn(y, **kw)
        for k in D.KGRID:
            pos = core.events_paged(z, s, k, k, 0, MERGE)
            pos = pos[pos >= A0] - A0
            if len(dropped):
                keep = np.ones(len(pos), bool)
                for d in dropped:
                    keep &= np.abs(pos - d) > EXCL
                pos = pos[keep]
            tp = core.match(pos - 2 * FS, truth, 3 * FS) if VC else core.match(pos, truth, TOL)   # [P - 1 s, P + 5 s]
            rows.append([sta, det, D.sname(det, kw), float(k), len(truth), len(pos), tp,
                         core.nbytes(pos, n_s), ideal, n_s, fill])
    return rows


COLS = ["group", "det", "struct", "knob", "n_truth", "M", "tp", "bytes", "ideal", "n", "fill"]


def at95(g):
    """Bytes at recall 0.95 on one curve (log-linear in bytes over the recall envelope); nan if not reached."""
    g = g.sort_values("bytes")
    r = np.maximum.accumulate(g.recall.to_numpy())
    b = g.bytes.to_numpy().astype(float)
    if r.max() < 0.95 or (b <= 0).any() and r[b > 0].max(initial=0) < 0.95:
        return np.nan
    ok = b > 0
    r, b = r[ok], b[ok]
    i = np.searchsorted(r, 0.95)
    if i == 0:
        return b[0]
    return float(np.exp(np.interp(0.95, r[i - 1:i + 1], np.log(b[i - 1:i + 1]))))


def held_out(df, det, fn):
    """Per station: structure chosen on the other stations by the mean of fn over them (lower bytes / higher recall),
    held-out station's value."""
    gd = df[df.det == det]
    units = sorted(df.group.unique())
    tab = {(s_, u): fn(g) for (s_, u), g in gd.groupby(["struct", "group"])}
    structs = sorted({s_ for s_, _ in tab})
    out = []
    for u in units:
        sc = {}
        for s_ in structs:
            v = [tab[(s_, w)] for w in units if w != u]
            sc[s_] = np.nanmean(v) if not np.all(np.isnan(v)) else np.nan
        cand = {k: v for k, v in sc.items() if not np.isnan(v)}
        if not cand:
            out.append(np.nan)
            continue
        best = (min(cand, key=lambda k: (cand[k], k)) if fn is at95 else max(cand, key=lambda k: (cand[k], k)))
        out.append(tab.get((best, u), np.nan))
    return np.array(out)


def main():
    jobs = int(_s.argv[_s.argv.index("--jobs") + 1]) if "--jobs" in _s.argv else JOBS
    OUT.mkdir(parents=True, exist_ok=True)
    with Pool(min(jobs, JOBS)) as pool:
        out = pool.map(run, STATIONS, chunksize=1)
    rows = [r for rs in out for r in rs]
    tag = "SM13c" if VC else "SM13b" if VB else "SM13"
    with gzip.open(OUT / f"{tag}_curves.csv.gz", "wt", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(COLS)
        w.writerows(rows)
    df = pd.DataFrame(rows, columns=COLS)
    df["recall"] = df.tp / df.n_truth.clip(lower=1)
    df["rho"] = df.bytes / df.ideal.clip(lower=1)
    rec10 = lambda g: envelope_at(g.rho.to_numpy(), g.recall.to_numpy(), R10)  # noqa: E731
    dets = ["D2p", "R2w", "G2", "GLs", "FW2"]
    A = {d: held_out(df, d, at95) for d in dets}
    B = {d: held_out(df, d, rec10) for d in dets}
    units = sorted(df.group.unique())
    nt = df[df.det == "D2p"].groupby("group").n_truth.first()
    fill = df.groupby("group").fill.first()
    L = [f"# {tag}: smoke, AVO Iliamna volcano-tectonic events (2026-12-02, exploratory)" +
         (" - gain to ~64 counts of page noise, truth = picks with station SNR >= 5" if VB else "") + (", window [P - 1 s, P + 5 s]" if VC else ""), "",
         f"Stations {', '.join(units)}; 7 days at 50 Hz from 2026-10-01; manual P picks of AVO earthquakes (truth per station: "
         + ", ".join(f"{u} {int(nt[u])}" for u in units) + "); data coverage " + ", ".join(f"{u} {100 * fill[u]:.1f} %" for u in units)
         + ". Scored from page 16. (a) bytes at held-out recall 0.95 (structure from the other stations), (b) held-out recall "
         "at 10 x the true-event bytes.", "",
         "| detector | (a) bytes at recall 0.95 per station | (a) ratio to D2p (mean) | (b) recall per station | (b) mean | (b) minus D2p |",
         "|---|---|---|---|---|---|"]
    for d in dets:
        ra = A[d] / A["D2p"]
        L.append(f"| {d} | " + ", ".join("-" if np.isnan(v) else f"{v:.0f}" for v in A[d]) +
                 f" | {np.nanmean(ra) if not np.all(np.isnan(ra)) else float('nan'):.3f} | " +
                 ", ".join(f"{v:.2f}" for v in B[d]) + f" | {np.nanmean(B[d]):.3f} | " +
                 ("-" if d == "D2p" else f"{np.nanmean(B[d] - B['D2p']):+.3f}") + " |")
    feas_a = not np.all(np.isnan(A["D2p"]))
    feas_b = np.nanmean(B["D2p"]) >= 0.3
    feas = feas_a or feas_b
    L += ["", "## GO rule (fixed before the data were fetched)", "",
          f"- feasible (D2p reaches recall 0.95 in (a), or (b) >= 0.3): (a) {'yes' if feas_a else 'no'}, (b) {np.nanmean(B['D2p']):.3f} "
          f"-> **{'feasible' if feas else 'not feasible'}**"]
    if feas:
        rl = np.nanmean(A["GLs"] / A["D2p"]) if feas_a else np.nan
        rp = np.nanmean(A["R2w"] / A["D2p"]) if feas_a else np.nan
        db = np.nanmean(B["R2w"] - B["D2p"])
        s1 = (rl <= 1.05) if not np.isnan(rl) else False
        loss = ((rp >= 1.10) if not np.isnan(rp) else False) or db <= -0.03
        L += [f"- S1 for G_L* ((a) ratio <= 1.05): {rl:.3f} -> {'met' if s1 else 'not met / not measurable'}",
              f"- page-local reference loses ((a) ratio >= 1.10 or (b) difference <= -0.03): (a) {rp:.3f}, (b) {db:+.3f} -> "
              f"{'yes' if loss else 'no'}",
              f"- **{'GO' if (s1 and loss) else 'NO-GO'}**"]
    txt = "\n".join(L) + "\n"
    (OUT / f"{tag}_avo.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
