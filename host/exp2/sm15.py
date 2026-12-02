"""SM15 (SPEC/experiments.md SM15, fixed before detector results): X112 feasibility - earthquakes on the X75 HARP files.

    cd host && python3 -P exp2/sm15.py [--jobs 1]   # -> results/smoke/SM15_harp_eq.md, SM15_curves.csv.gz, SM15_truth.csv
Reads the downloaded ComCat CSV only as data (csv module).
"""
import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _jobs import JOBS  # noqa: E402  (2 processes max)

import csv
import glob
import gzip
import math
import re
from datetime import datetime
from multiprocessing import Pool

import numpy as np
import pandas as pd
from scipy.signal import firwin, lfilter, resample_poly

import core  # noqa: E402
import dets as D  # noqa: E402
import x26  # noqa: E402
from r1 import envelope_at  # noqa: E402
from sm13 import grid_sm13, at95, held_out, P, MERGE, A0, R10  # noqa: E402
from x6 import golden  # noqa: E402
from x13 import ROOT  # noqa: E402

RD = ROOT / "host" / "realdata"
OUT = ROOT / "results" / "smoke"
FS0, FS = 500, 50
BAND = [3, 20]
SNR_MIN = 5.0
RMAX = 200.0
SITE = {"CINMS-B_18": (34.28, -120.03), "CINMS-B_19": (34.29, -120.02), "DCPP-A_01": (35.61, -121.24),
        "DCPP-A_02": (35.61, -121.24), "DCPP-C_01": (35.40, -121.56)}
FILES = [(u, f) for u in SITE for f in sorted(glob.glob(str(RD / "dec" / "pcm" / u / "*.s16")))]


def hav(a, b, c, d):
    a, b, c, d = map(math.radians, (a, b, c, d))
    return 6371.0 * 2 * math.asin(math.sqrt(math.sin((c - a) / 2) ** 2 + math.cos(a) * math.cos(c) * math.sin((d - b) / 2) ** 2))


def catalog():
    out, seen = [], set()
    for f in sorted(glob.glob(str(RD / "harp_eq" / "m1_*.csv"))):
        for r in csv.DictReader(open(f)):
            if r["type"] != "earthquake" or r["id"] in seen:
                continue
            seen.add(r["id"])
            t = datetime.strptime(r["time"][:23], "%Y-%m-%dT%H:%M:%S.%f")
            out.append((t, float(r["latitude"]), float(r["longitude"]), float(r["depth"] or 0), float(r["mag"]), r["id"]))
    return out


def file_start(name):
    m = re.search(r"_(\d{6})_(\d{6})", name)
    return datetime.strptime(m.group(1) + m.group(2), "%y%m%d%H%M%S")


def load(uf):
    u, f = uf
    la, lo = SITE[u]
    x0 = np.fromfile(f, dtype="<i2").astype(float)
    x = resample_poly(x0, 1, FS0 // FS)
    n = (len(x) // P) * P
    x = x[:n] - np.median(x[:n])
    t0 = file_start(_p.Path(f).name)
    # catalog events in the file span, <= 200 km
    ev = []
    for t, ela, elo, dep, mag, eid in catalog():
        r = hav(la, lo, ela, elo)
        dt = (t - t0).total_seconds()
        if r > RMAX or dt < 0 or dt * FS >= n:
            continue
        h = math.hypot(r, dep)
        tp, ts = dt + h / 6.0, dt + h / 3.5
        ev.append((eid, mag, r, h, int(round((tp - 3) * FS)), int(round((ts + 10) * FS)), int(round(tp * FS))))
    # SNR on the float trace
    yb = lfilter(firwin(16, BAND, pass_zero=False, fs=FS), 1, x)
    e = np.sqrt(np.convolve(yb * yb, np.ones(FS) / FS, mode="same"))
    rows = []
    for eid, mag, r, h, a, b, ip in ev:
        pre = e[max(0, a - 60 * FS):max(0, a)]
        seg = e[max(0, a):min(n, b)]
        snr = seg.max() / max(np.median(pre), 1e-12) if len(pre) >= 30 * FS and len(seg) else float("nan")
        rows.append(dict(file=_p.Path(f).name, unit=u, id=eid, mag=mag, km=r, hypo_km=h, a=a, b=b, tp=ip, snr=snr))
    # integer gain (X29a: page noise ~64 counts in band)
    s = 32767.0 / max(1e-30, np.abs(x).max())
    s = 2.0 ** math.floor(math.log2(s))
    xi = np.clip(np.rint(x * s), -32768, 32767).astype(np.int64)
    hq = x26.q15(firwin(16, BAND, pass_zero=False, fs=FS))
    y = golden.filter_y(xi, hq, 0, n // P).astype(np.int64).reshape(-1, P)
    n0 = float(np.median(np.abs(y - (y.sum(1) >> 11)[:, None]).mean(1)))
    g = int(round(np.log2(64.0 / max(n0, 1e-3))))
    xi = np.clip(np.rint(x * s * 2.0 ** g), -32768, 32767).astype(np.int64)
    return xi, rows


def run(uf):
    xi, ev = load(uf)
    name = _p.Path(uf[1]).name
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
            out.append([name, det, D.sname(det, kw), float(k), len(truth), len(pos), tp, core.nbytes(pos, n_s), ideal, n_s])
    return out, ev


COLS = ["group", "det", "struct", "knob", "n_truth", "M", "tp", "bytes", "ideal", "n"]


def main():
    jobs = int(_s.argv[_s.argv.index("--jobs") + 1]) if "--jobs" in _s.argv else JOBS
    OUT.mkdir(parents=True, exist_ok=True)
    with Pool(min(jobs, JOBS)) as pool:
        res = pool.map(run, FILES, chunksize=1)
    rows = [r for rs, _ in res for r in rs]
    evs = pd.DataFrame([e for _, es in res for e in es])
    evs.to_csv(OUT / "SM15_truth.csv", index=False)
    with gzip.open(OUT / "SM15_curves.csv.gz", "wt", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(COLS)
        w.writerows(rows)
    df = pd.DataFrame(rows, columns=COLS)
    df = df[df.n_truth > 0]
    df["recall"] = df.tp / df.n_truth.clip(lower=1)
    df["rho"] = df.bytes / df.ideal.clip(lower=1)
    vis = evs[(evs.snr >= SNR_MIN) & (evs.a >= A0)]
    per = vis.groupby("file").size()
    n_vis, n_f3 = len(vis), int((per >= 3).sum())
    L = ["# SM15: smoke, earthquakes on the X75 HARP files (X112 feasibility; 2026-12-03, exploratory)", "",
         f"ComCat earthquakes M >= 1.0 within {RMAX:.0f} km of the site and inside the files: {len(evs)}; "
         f"truth (hydrophone SNR >= {SNR_MIN:.0f} in [3, 20] Hz, scored part): {n_vis}. "
         "Per file: " + ", ".join(f"{f} {int(per.get(f, 0))} / {int((evs.file == f).sum())}" for f in sorted(evs.file.unique())) + ".", "",
         "SNR of the candidates (truth marked): ", ""]
    L += ["| file | M | epicentral km | SNR |", "|---|---|---|---|"]
    for r in evs.sort_values("snr", ascending=False).head(25).itertuples():
        L.append(f"| {r.file} | {r.mag:.2f} | {r.km:.0f} | {r.snr:.1f}{' *' if r.snr >= SNR_MIN else ''} |")
    feas_n = n_vis >= 15 and n_f3 >= 3
    dets = ["D2p", "R2w", "G2", "GLs", "FW2"]
    feas_d, A, B = False, {}, {}
    if len(df.group.unique()) >= 2:
        rec10 = lambda g: envelope_at(g.rho.to_numpy(), g.recall.to_numpy(), R10)  # noqa: E731
        A = {d: held_out(df, d, at95) for d in dets}
        B = {d: held_out(df, d, rec10) for d in dets}
        units = sorted(df.group.unique())
        L += ["", f"Groups with truth: {', '.join(units)}. (a) bytes at held-out recall 0.95, (b) held-out recall at 10 x the "
              "true-event bytes.", "", "| detector | (a) per file | (a) ratio to D2p | (b) per file | (b) mean | (b) minus D2p |",
              "|---|---|---|---|---|---|"]
        for d in dets:
            ra = A[d] / A["D2p"]
            L.append(f"| {d} | " + ", ".join("-" if np.isnan(v) else f"{v:.0f}" for v in A[d]) +
                     f" | {np.nanmean(ra) if not np.all(np.isnan(ra)) else float('nan'):.3f} | " +
                     ", ".join(f"{v:.2f}" for v in B[d]) + f" | {np.nanmean(B[d]):.3f} | " +
                     ("-" if d == "D2p" else f"{np.nanmean(B[d] - B['D2p']):+.3f}") + " |")
        feas_d = (not np.all(np.isnan(A["D2p"]))) or np.nanmean(B["D2p"]) >= 0.3
    feas = feas_n and feas_d
    L += ["", "## GO rule (fixed before detector results)", "",
          f"- truth >= 15 and >= 3 files with >= 3: {n_vis}, {n_f3} files -> {'yes' if feas_n else 'no'}",
          f"- D2p reaches (a) or (b) >= 0.3: {'yes' if feas_d else 'no'}",
          f"- **{'GO (feasible)' if feas else 'NO-GO (not feasible)'}**"]
    if A:
        rp = np.nanmean(A["R2w"] / A["D2p"]) if not np.all(np.isnan(A["D2p"])) else np.nan
        db = np.nanmean(B["R2w"] - B["D2p"])
        ok = (np.isnan(rp) or rp <= 1.10) and db >= -0.03
        L += [f"- (report) proposition P on earthquakes: (a) R2w / D2p {rp:.3f}, (b) R2w - D2p {db:+.3f} -> "
              f"{'consistent' if ok else 'not consistent'}"]
    txt = "\n".join(L) + "\n"
    (OUT / "SM15_harp_eq.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
