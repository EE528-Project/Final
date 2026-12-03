"""SM16 (SPEC/experiments.md SM16, fixed before download): earthquakes on autonomous OBS (Cascadia Initiative 7D).
Same truth, detectors and metrics as SM15; groups = stations.

    cd host && python3 -P exp2/sm16.py [--jobs 2]   # -> results/smoke/SM16_obs_eq.md, SM16_curves.csv.gz, SM16_truth.csv
"""
import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _jobs import JOBS  # noqa: E402

import csv
import glob
import gzip
import json
import math
from datetime import datetime, timezone
from multiprocessing import Pool

import numpy as np
import pandas as pd
from scipy.signal import firwin, lfilter, resample_poly

import core  # noqa: E402
import dets as D  # noqa: E402
import seis  # noqa: E402
import sm15  # noqa: E402
import x26  # noqa: E402
from r1 import envelope_at  # noqa: E402
from sm13 import grid_sm13, at95, held_out, P, MERGE, A0, R10  # noqa: E402
from x6 import golden  # noqa: E402
from x13 import ROOT  # noqa: E402

import os  # noqa: E402
DD = _p.Path(os.environ["OBS_DIR"]) if "OBS_DIR" in os.environ else ROOT / "host" / "realdata" / "obs7d"


def _records(path):
    """seis.records with two reader fixes for this data (SM16 first run read only 2 of 4 stations):
    SEED rate with factor > 0 and multiplier < 0 is -factor / multiplier (seis.records returned 1 / rate), and
    encoding 3 (32-bit integers, word order from blockette 1000) is decoded."""
    import struct
    from datetime import timedelta
    raw = open(path, "rb").read()
    off = 0
    while off + 64 <= len(raw):
        yr, doy, hh, mm, ss, _, fr = struct.unpack(">HHBBBBH", raw[off + 20:off + 30])
        nsamp = struct.unpack(">H", raw[off + 30:off + 32])[0]
        fac, mul = struct.unpack(">hh", raw[off + 32:off + 36])
        data_off = struct.unpack(">H", raw[off + 44:off + 46])[0]
        b = struct.unpack(">H", raw[off + 46:off + 48])[0]
        enc, reclen, wo = None, 512, 1
        while b:
            btype, nxt = struct.unpack(">HH", raw[off + b:off + b + 4])
            if btype == 1000:
                enc, wo, reclen = raw[off + b + 4], raw[off + b + 5], 1 << raw[off + b + 6]
            b = nxt
        if fac > 0 and mul > 0:
            sr = fac * mul
        elif fac > 0 and mul < 0:
            sr = -fac / mul
        elif fac < 0 and mul > 0:
            sr = -mul / fac
        else:
            sr = 1.0 / (fac * mul)
        t = datetime(yr, 1, 1, hh, mm, ss, tzinfo=timezone.utc) + timedelta(days=doy - 1, microseconds=fr * 100)
        if nsamp and enc in (10, 11):
            yield t, float(sr), seis.mseed._steim(raw[off + data_off:off + reclen], nsamp, enc == 11)
        elif nsamp and enc == 3:
            yield t, float(sr), np.frombuffer(raw[off + data_off:off + data_off + 4 * nsamp], dtype=">i4" if wo else "<i4").astype(np.int64)
        off += reclen


seis.records = _records
OUT = ROOT / "results" / "smoke"
FS, BAND, SNR_MIN, RMAX = 50, [3, 20], 5.0, 200.0
SEL = json.loads((DD / "select.json").read_text())
T0 = datetime.fromisoformat(SEL["start"]).replace(tzinfo=timezone.utc)
SECONDS = SEL["days"] * 86400


def catalog():
    out = []
    for r in csv.DictReader(open(DD / "comcat_m1.csv")):
        t = datetime.strptime(r["time"][:23], "%Y-%m-%dT%H:%M:%S.%f").replace(tzinfo=timezone.utc)
        out.append((t, float(r["latitude"]), float(r["longitude"]), float(r["depth"] or 0), float(r["mag"]), r["id"]))
    return out


def load(sta):
    v = SEL["stations"][sta]
    sr = float(v["rate"])
    x0, m0 = seis.grid(sorted(glob.glob(str(DD / f"{sta}_{v['cha']}_*.mseed"))), T0, SECONDS, sr)
    if sr != FS:
        g = math.gcd(int(sr), FS)
        x = resample_poly(x0 - np.median(x0[m0]), FS // g, int(sr) // g)
        m = m0[np.minimum((np.arange(len(x)) * sr / FS).astype(np.int64), len(m0) - 1)]
    else:
        x, m = x0 - np.median(x0[m0]), m0
    x[~m] = 0.0
    n = (len(x) // P) * P
    x, m = x[:n], m[:n]
    ev = []
    for t, ela, elo, dep, mag, eid in catalog():
        r = sm15.hav(v["lat"], v["lon"], ela, elo)
        dt = (t - T0).total_seconds()
        if r > RMAX or dt < 0 or dt * FS >= n:
            continue
        h = math.hypot(r, dep)
        tp, ts_ = dt + h / 6.0, dt + h / 3.5
        ev.append((eid, mag, r, h, int(round((tp - 3) * FS)), int(round((ts_ + 10) * FS)), int(round(tp * FS))))
    yb = lfilter(firwin(16, BAND, pass_zero=False, fs=FS), 1, x)
    e = np.sqrt(np.convolve(yb * yb, np.ones(FS) / FS, mode="same"))
    rows = []
    for eid, mag, r, h, a, b, ip in ev:
        pre = e[max(0, a - 60 * FS):max(0, a)]
        seg = e[max(0, a):min(n, b)]
        gap = not m[max(0, a - 60 * FS):min(n, b)].all()
        snr = float("nan") if gap else (seg.max() / max(np.median(pre), 1e-12) if len(pre) >= 30 * FS and len(seg) else float("nan"))
        rows.append(dict(file=sta, unit=sta, id=eid, mag=mag, km=r, hypo_km=h, a=a, b=b, tp=ip, snr=snr, gap=gap))
    s = 32767.0 / max(1e-30, np.abs(x).max())
    s = 2.0 ** math.floor(math.log2(s))
    xi = np.clip(np.rint(x * s), -32768, 32767).astype(np.int64)
    hq = x26.q15(firwin(16, BAND, pass_zero=False, fs=FS))
    y = golden.filter_y(xi, hq, 0, n // P).astype(np.int64).reshape(-1, P)
    n0 = float(np.median(np.abs(y - (y.sum(1) >> 11)[:, None]).mean(1)))
    g = int(round(np.log2(64.0 / max(n0, 1e-3))))
    xi = np.clip(np.rint(x * s * 2.0 ** g), -32768, 32767).astype(np.int64)
    return xi, rows, float(m.mean())


def run(sta):
    xi, ev, fill = load(sta)
    h = x26.q15(firwin(16, BAND, pass_zero=False, fs=FS), safe=True)
    y = golden.filter_y(xi, h, 0, len(xi) // P).astype(float)
    n_s = len(y) - A0
    tru = [r for r in ev if r["snr"] >= SNR_MIN and r["a"] >= A0]
    exc = [r for r in ev if not (r["snr"] >= SNR_MIN) and r["b"] >= A0]
    win = np.array([(r["a"] - A0, r["b"] - A0) for r in tru], np.int64).reshape(-1, 2)
    xwin = np.array([(r["a"] - A0, r["b"] - A0) for r in exc], np.int64).reshape(-1, 2)
    truth = np.array(sorted(r["tp"] - A0 for r in tru), np.int64)
    ideal = core.ideal_bytes(truth, n_s)
    out = []
    for det, fn, kw in grid_sm13():
        z, s, _ = fn(y, **kw)
        for k in D.KGRID:
            pos = core.events_paged(z, s, k, k, 0, MERGE)
            pos = pos[pos >= A0] - A0
            if len(xwin):
                keep = np.ones(len(pos), bool)
                for a, b in xwin:
                    keep &= ~((pos >= a) & (pos < b))
                pos = pos[keep]
            tp = sum(1 for a, b in win if ((pos >= a) & (pos < b)).any())
            out.append([sta, det, D.sname(det, kw), float(k), len(truth), len(pos), tp, core.nbytes(pos, n_s), ideal, n_s])
    return out, ev, fill


def main():
    jobs = int(_s.argv[_s.argv.index("--jobs") + 1]) if "--jobs" in _s.argv else JOBS
    with Pool(min(jobs, JOBS)) as pool:
        res = pool.map(run, list(SEL["stations"]), chunksize=1)
    rows = [r for rs, _, _ in res for r in rs]
    evs = pd.DataFrame([e for _, es, _ in res for e in es])
    fills = {s: f for s, (_, _, f) in zip(SEL["stations"], res)}
    evs.to_csv(OUT / "SM16_truth.csv", index=False)
    with gzip.open(OUT / "SM16_curves.csv.gz", "wt", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(sm15.COLS)
        w.writerows(rows)
    df = pd.DataFrame(rows, columns=sm15.COLS)
    df = df[df.n_truth > 0].copy()
    df["recall"] = df.tp / df.n_truth.clip(lower=1)
    df["rho"] = df.bytes / df.ideal.clip(lower=1)
    vis = evs[(evs.snr >= SNR_MIN) & (evs.a >= A0)]
    per = vis.groupby("file").size()
    n_vis, n_s3 = len(vis), int((per >= 3).sum())
    L = ["# SM16: smoke, earthquakes on autonomous OBS (Cascadia Initiative 7D) (2026-12-03, exploratory)", "",
         f"Window {SEL['start']} + {SEL['days']} days (M>=2 within 150 km of 40.5N 125.5W: {SEL['n_m2']}); stations "
         + ", ".join(f"{s} ({v['cha']}, {v['rate']:.0f} Hz, {v['km']:.0f} km, fill {fills[s]:.3f})" for s, v in SEL["stations"].items())
         + f". ComCat M>=1 within 200 km: {len(evs)} station-event pairs; truth (SNR >= 5): {n_vis}; per station: "
         + ", ".join(f"{s} {int(per.get(s, 0))}" for s in SEL["stations"]) + ".", ""]
    dets = ["D2p", "R2w", "G2", "GLs", "FW2"]
    A, B = {}, {}
    if len(df.group.unique()) >= 2:
        rec10 = lambda g: envelope_at(g.rho.to_numpy(), g.recall.to_numpy(), R10)  # noqa: E731
        A = {d: held_out(df, d, at95) for d in dets}
        B = {d: held_out(df, d, rec10) for d in dets}
        units = sorted(df.group.unique())
        nraw = {u: 2 * df[df.group == u].n.iloc[0] for u in units}
        L += [f"Groups: {', '.join(units)}. (a) bytes at held-out recall 0.95, (c) (a) / raw bytes, (b) held-out recall at 10 x.", "",
              "| detector | (a) per station | (c) per station | (a) geo. ratio to D2p | (b) per station | (b) mean |", "|---|---|---|---|---|---|"]
        for d in dets:
            c = [A[d][i] / nraw[u] for i, u in enumerate(units)]
            r = np.asarray(A[d]) / np.asarray(A["D2p"])
            r = r[np.isfinite(r) & (r > 0)]
            L.append(f"| {d} | " + ", ".join("-" if np.isnan(v) else f"{v:.0f}" for v in A[d]) + " | " +
                     ", ".join("-" if np.isnan(v) else f"{100 * v:.2f} %" for v in c) +
                     f" | {np.exp(np.mean(np.log(r))) if len(r) else float('nan'):.3f} | " +
                     ", ".join(f"{v:.2f}" for v in B[d]) + f" | {np.nanmean(B[d]):.3f} |")
        cD = np.array([A["D2p"][i] / nraw[u] for i, u in enumerate(units)])
    feas = n_vis >= 15 and n_s3 >= 3 and bool(A) and not np.all(np.isnan(A["D2p"]))
    budget = bool(A) and np.nanmedian(cD) <= 0.05 if feas else False
    L += ["", "## GO rule (fixed before download)", "",
          f"- feasible (truth >= 15, >= 3 stations with >= 3, D2p reaches (a)): {n_vis}, {n_s3} stations -> {'yes' if feas else 'no'}",
          f"- within budget (D2p (c) median <= 5 %): {100 * np.nanmedian(cD) if A else float('nan'):.2f} % -> {'yes' if budget else 'no'}",
          f"- **{'GO' if (feas and budget) else 'NO-GO'}**"]
    txt = "\n".join(L) + "\n"
    (OUT / "SM16_obs_eq.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
