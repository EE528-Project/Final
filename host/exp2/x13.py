"""X13: a telemetry-starved seismic node re-searches its stored archive with a 256-byte template bank and
returns picks (SPEC/experiments.md X13; rules committed in 5261b7b before results). Land stations as proxy.

    cd host && python exp2/x13.py        # -> results/X13_rows.csv.gz, X13_report.md
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _jobs import JOBS  # noqa: E402  (2 processes max)

import csv
import math
import sys
from datetime import datetime, timezone
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.signal import resample_poly

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RD = ROOT / "host" / "realdata" / "seis_x13"
sys.path.insert(0, str(ROOT / "host"))
sys.path.insert(0, str(HERE))
import core  # noqa: E402
import dets as D  # noqa: E402
import seis  # noqa: E402
import x8  # noqa: E402

FS = 20
T0 = datetime(2019, 7, 10, tzinfo=timezone.utc)
HOURS = 48
TP = 6 * 3600 * FS
TOL = 20
MERGE = 20
K_TPL = 8
PRE, POST = 4, 12            # template [pick - 0.2 s, pick + 0.6 s)
PICK_B, BANK_B = 8, 258
W_B = 240 * FS * 3
EB_IRIDIUM = 250.0           # B/s


def ts(s):
    t = datetime.fromisoformat(s.replace("Z", "+00:00"))
    return t if t.tzinfo else t.replace(tzinfo=timezone.utc)


def load(sta, gain_log2=0):
    """gain_log2 (X29): extra power-of-two gain on top of the full-scale scaling; samples clip to int16."""
    ev = {r["event"]: r for r in csv.DictReader(open(RD / "events.csv"))}
    picks = {}
    for r in csv.DictReader(open(RD / "picks.csv")):
        if r["sta"] != sta:
            continue
        t = (ts(r["time"]) - T0).total_seconds()
        if r["event"] not in picks or t < picks[r["event"]]:
            picks[r["event"]] = t
    paths = sorted((RD / sta).glob("*.mseed"))
    x100, m = seis.grid(paths, T0, HOURS * 3600, 100.0)
    x100 = x100 - np.median(x100[m]) if m.any() else x100
    x100[~m] = 0.0
    have = m[::5]                                   # 20-Hz mask: the node recorded this sample
    x = resample_poly(x100, 1, 5)
    s = 32767.0 / max(1e-30, np.abs(x).max())
    s = 2.0 ** (math.floor(math.log2(s)) + gain_log2)
    x = np.clip(np.rint(x * s), -32768, 32767).astype(np.int64)
    n = (len(x) // 2048) * 2048
    x = x[:n]
    truth = []
    have = have[:n]
    for e, t in picks.items():
        i = int(round(t * FS))
        if POST < i < n - POST and i - 5 * FS >= 0 and have[i - 5 * FS:i + FS].all():   # data around the pick
            truth.append((i, float(ev[e]["mag"]) if e in ev else float("nan")))
    truth.sort()
    return x, np.array([t for t, _ in truth], np.int64), np.array([mg for _, mg in truth])


def pair(det, truth):
    used = np.zeros(len(det), bool)
    got = np.zeros(len(truth), bool)
    lo = 0
    for i, w in enumerate(truth):
        while lo < len(det) and det[lo] < w - TOL:
            lo += 1
        best, bd, j = -1, TOL + 1, lo
        while j < len(det) and det[j] <= w + TOL:
            if not used[j] and abs(det[j] - w) < bd:
                best, bd = j, abs(det[j] - w)
            j += 1
        if best >= 0:
            used[best] = True
            got[i] = True
    return got


def merge(pos):
    pos = np.sort(np.asarray(pos, np.int64))
    if len(pos) == 0:
        return pos
    keep = [pos[0]]
    for p in pos[1:]:
        if p - keep[-1] > MERGE:
            keep.append(p)
    return np.array(keep, np.int64)


def stalta_onsets(r, on):
    off = 1 + (on - 1) / 2
    out, i, n = [], 0, len(r)
    while i < n:
        if r[i] > on:
            out.append(i)
            while i < n and r[i] > off:
                i += 1
        else:
            i += 1
    return np.array(out, np.int64)


def make_bank(x, truth):
    pre = truth[truth < TP]
    snr = []
    for p in pre:
        sig = x[p:p + 16].astype(float)
        noi = x[max(0, p - 100):max(1, p - 10)].astype(float)
        snr.append(np.sqrt(np.mean(sig ** 2)) / max(1e-9, np.sqrt(np.mean(noi ** 2))))
    order = np.argsort(snr)[::-1][:K_TPL]
    bank = []
    for j in order:
        p = pre[j]
        w = x[p - PRE:p + POST].astype(float)
        w = w - w.mean()
        if not np.any(w):
            continue
        hr = w[::-1] / np.abs(w).sum() * 32767
        h = [int(math.floor(abs(v) + 0.5)) * (1 if v >= 0 else -1) for v in hr]
        while sum(abs(v) for v in h) > 32767:
            i = max(range(16), key=lambda k: abs(h[k]))
            h[i] -= 1 if h[i] > 0 else -1
        bank.append(h)
    return bank


def template_dets(x, bank, a, b):
    """Per template: PACT on the filter output of [a, b); returns {k: merged pick estimates} for the k grid."""
    zs = []
    for h in bank:
        y = x8.filt(x, h, a, b)
        z, s, _ = D.pact(y)
        zs.append((z, s))
    out = {}
    for k in D.KGRID:
        pos = []
        for z, s in zs:
            ev = core.events(z, s, k, k, 0, MERGE)
            pos.append(ev - (POST - 1) + a)          # filter peak at the template end -> pick estimate
        out[float(k)] = merge(np.concatenate(pos) if pos else [])
    return out


def run(sta):
    x, truth, mags = load(sta)
    n = len(x)
    pre_t = truth < TP
    bank = make_bank(x, truth)
    # template detector: knob on the probe
    probe = template_dets(x, bank, 0, TP)
    best = None
    for k, pos in probe.items():
        rec = pair(pos, truth[pre_t]).mean() if pre_t.any() else 0.0
        key = (0 if rec >= 0.95 else 1, len(pos) if rec >= 0.95 else -rec, len(pos))
        if best is None or key < best[0]:
            best = (key, k)
    k_t = best[1]
    full = template_dets(x, bank, 0, n)[k_t]
    # STA/LTA on the raw 20 Hz signal
    r, _, _ = D.d3_stalta(x.astype(float), sta=20, lta=600)
    s_by = {float(q): merge(stalta_onsets(r, q)) for q in D.RGRID}
    best = None
    for q, pos in s_by.items():
        pp = pos[pos < TP]
        rec = pair(pp, truth[pre_t]).mean() if pre_t.any() else 0.0
        key = (0 if rec >= 0.95 else 1, len(pp) if rec >= 0.95 else -rec, len(pp))
        if best is None or key < best[0]:
            best = (key, q)
    q_s = best[1]
    S = s_by[q_s]
    F = merge(np.concatenate([S[S < TP], full[full >= TP]]))
    Rnew = full[full < TP]
    Rnew = np.array([p for p in Rnew if np.min(np.abs(S - p)) > MERGE] if len(S) else Rnew, np.int64)
    R = merge(np.concatenate([F, Rnew]))
    q_eq = min(s_by, key=lambda q: abs(len(s_by[q]) - len(R)))
    Seq = s_by[q_eq]
    rows = []
    bins = {"all": np.ones(len(truth), bool), "M<1.5": mags < 1.5, "1.5-2.5": (mags >= 1.5) & (mags < 2.5),
            "M>=2.5": mags >= 2.5, "before probe": pre_t}
    raw_b = n * 3
    for name, det, extra in (("S", S, 0), ("S=", Seq, 0), ("F", F, BANK_B), ("R", R, BANK_B)):
        got = pair(det, truth)
        byts = PICK_B * len(det) + extra
        row = dict(station=sta, method=name, knob=(q_eq if name == "S=" else q_s if name in ("S",) else k_t),
                   detections=len(det), det_per_h=len(det) / HOURS, n_truth=len(truth), bytes=byts,
                   airtime_s=byts / EB_IRIDIUM, raw_bytes=raw_b, templates=len(bank))
        for bn, msk in bins.items():
            row[f"rec_{bn}"] = got[msk].mean() if msk.any() else np.nan
            row[f"n_{bn}"] = int(msk.sum())
        rows.append(row)
    for name, byts in (("W", W_B * len(truth)), ("U", raw_b)):
        row = dict(station=sta, method=name, knob=np.nan, detections=len(truth), det_per_h=len(truth) / HOURS,
                   n_truth=len(truth), bytes=byts, airtime_s=byts / EB_IRIDIUM, raw_bytes=raw_b, templates=len(bank))
        for bn, msk in bins.items():
            row[f"rec_{bn}"] = 1.0 if msk.any() else np.nan
            row[f"n_{bn}"] = int(msk.sum())
        rows.append(row)
    return rows


def main():
    stas = [r["sta"] for r in csv.DictReader(open(RD / "stations.csv"))]
    with Pool(min(JOBS, len(stas))) as pool:
        out = pool.map(run, stas, chunksize=1)
    df = pd.DataFrame([r for o in out for r in o])
    df.to_csv(ROOT / "results" / "X13_rows.csv.gz", index=False)
    roles = {r["sta"]: r["role"] for r in csv.DictReader(open(RD / "stations.csv"))}
    L = ["# X13 seismic archive re-search with a template bank (rules 5261b7b; land stations as proxy)", ""]
    for sta in stas:
        d = df[df.station == sta]
        L += [f"## {sta} ({roles[sta]}): truth P picks {int(d.n_truth.iloc[0])}, templates {int(d.templates.iloc[0])}", "",
              "| method | knob | detections / h | recall all | M<1.5 | 1.5-2.5 | M>=2.5 | before probe | bytes | Iridium airtime |", "|---|---|---|---|---|---|---|---|---|---|"]
        for _, r in d.iterrows():
            L.append(f"| {r.method} | {r.knob} | {r.det_per_h:.1f} | {r['rec_all']:.3f} | {r['rec_M<1.5']:.3f} (n={r['n_M<1.5']}) | "
                     f"{r['rec_1.5-2.5']:.3f} | {r['rec_M>=2.5']:.3f} | {r['rec_before probe']:.3f} | {r.bytes:,.0f} | {r.airtime_s:,.0f} s |")
        g = d.set_index("method")
        c1 = g.loc["R", "rec_M<1.5"] - g.loc["S=", "rec_M<1.5"]
        c2 = g.loc["R", "rec_before probe"] - g.loc["F", "rec_before probe"]
        c3 = g.loc["R", "bytes"] <= g.loc["W", "bytes"] / 10 and g.loc["R", "bytes"] <= g.loc["U", "bytes"] / 100
        L += ["", f"Verdict: M<1.5 R - S= = {c1:+.3f} (>= 0.30: {'pass' if c1 >= 0.30 else 'fail'}); before probe R - F = {c2:+.3f} "
              f"(>= 0.30: {'pass' if c2 >= 0.30 else 'fail'}); bytes R <= W/10 and <= U/100: {'pass' if c3 else 'fail'}", ""]
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X13_report.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
