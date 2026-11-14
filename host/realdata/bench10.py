"""10 real data sets, one protocol. Fixed BEFORE running (pre-registered).

    cd host && python realdata/bench10.py

Principle under test: make the statistic invariant to nuisance location / scale at the right
time scale, choose that time scale by a measurable criterion (no truth), then calibrate the tail.

Detectors (all: y from the repo golden filter, events = runs of y - loc > tau, peak = argmax)
  FIXED  tau = k * std(y) over the whole trial (one-time global calibration)
  V0     current: tau_j = k * C * mean_page |y|
  V6     loc = guarded neighbour median of 128-block means; tau_j = k * C * mean_page |y - loc|
  V9     per page, pick loc among {0, page median, guarded 512 / 256 / 128-block} that minimizes
         mean_page |y - loc| (bias-variance choice, no truth), then tau_j = k * C * mean_page |y - loc|
References
  ORACLE_G  best single FIXED tau for the trial chosen WITH the truth (bound for fixed-threshold
            detectors only; adaptive detectors can exceed it when the noise changes over time)
  ORACLE_L  injection sets only: knows the true noise mean / std per 128-block (location- and
            scale-adaptation bound)
Operating point: one k per detector per data set (k in 3, 3.5, 4, 4.5, 5), best mean F1.
FP prediction at k = 3.5 and 4: (a) white Gaussian, same filter / length / detector;
                                (b) rate in the first half -> second half (same trial)
Data -> int16: never clip; injection sets keep headroom (max |x| <= 16384 before pulses)
Injection: STAT half-sine pulse, 0.78 / page, spacing >= 64, peak = 5 x median page std of
           filtered noise (current filter); truth peak = t + 15, tol 8
Sets (1-4 real events, 5-10 real noise + injection)
  1 ECG MIT-BIH 43 records          2 NSTDB ECG + electrode noise, SNR 24..-6 dB
  3 Kepler PDCSAP transits          4 Kepler SAP (raw) transits
  5 NSTDB noise bw / em / ma        6 CHB-MIT scalp EEG
  7 IRIS seismic (6 stations, BHZ)  8 ESC-50 environmental audio (10 noise classes x 2)
  9 CWRU healthy-bearing vibration  10 LIGO strain (GWOSC, 3 events x H1 / L1)
"""

import gzip
import json
import math
import sys
from pathlib import Path

import numpy as np
import scipy.io
import scipy.io.wavfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "host"))
sys.path.insert(0, str(HERE))
from isp import defs, golden  # noqa: E402
import ablation as AB  # noqa: E402
import kepler_run as KR  # noqa: E402
import l1_injection as L1  # noqa: E402
import local_cfar as LC  # noqa: E402
import mseed  # noqa: E402
import run_ecg as E  # noqa: E402
import stress  # noqa: E402
import validate as VA  # noqa: E402

P = defs.PAGE_SAMPLES
C = math.sqrt(math.pi / 2)
KS = [3.0, 3.5, 4.0, 4.5, 5.0]
DETS = ["FIXED", "V0", "V6", "V9"]
H = stress.H["sine"]
S = L1.S


# ---------------------------------------------------------------- detectors

def runs(above, score):
    d = np.diff(np.concatenate(([0], above.astype(np.int8), [0])))
    st, en = np.flatnonzero(d == 1), np.flatnonzero(d == -1)
    return [int(s + np.argmax(score[s:e])) for s, e in zip(st, en)]


def loc_blocks(yf, L):
    B = P // L
    mu = LC.nbr_median(yf.reshape(-1, B, L).mean(2))
    return np.repeat(mu.reshape(-1), L)


def detect(y, det, k):
    yf = y.astype(float)
    if det == "FIXED":
        return runs(yf > k * yf.std(), yf)
    if det in ("V0", "V6"):
        return AB.detect(y, det, k)
    # V9
    pages = yf.reshape(-1, P)
    cands = [np.zeros_like(yf),
             np.repeat(np.median(pages, axis=1), P),
             loc_blocks(yf, 512), loc_blocks(yf, 256), loc_blocks(yf, 128)]
    res = np.stack([np.abs(yf - c).reshape(-1, P).mean(1) for c in cands])     # cands x pages
    pick = res.argmin(0)
    loc = np.concatenate([cands[pick[j]][j * P:(j + 1) * P] for j in range(len(pick))])
    tau = np.repeat(k * C * res.min(0), P)
    return runs((yf - loc) > tau, yf - loc)


def oracle_l(y, yn, k, L=128):
    yb = yn.astype(float).reshape(-1, L)
    mu = np.repeat(yb.mean(1), L)
    sd = np.repeat(yb.std(1), L)
    s = y.astype(float) - mu
    return runs(s > k * sd, s)


def oracle_g(y, score_fn):
    yf = y.astype(float)
    best = 0.0
    qs = np.r_[np.linspace(0.90, 0.999, 300), np.linspace(0.999, 0.99999, 200)]   # fine grid
    for q in np.unique(np.quantile(yf, qs)):
        best = max(best, score_fn(runs(yf > q, yf))["f1"])
    return best


# ---------------------------------------------------------------- scoring

def make_scorer(truth, tol, dc=()):
    truth = sorted(truth)
    dc = np.array(sorted(dc)) if len(dc) else np.array([])

    def score(pos):
        free = sorted(pos)
        tp = 0
        for w in truth:
            c = [p for p in free if abs(p - w) <= tol]
            if c:
                free.remove(min(c, key=lambda p: abs(p - w)))
                tp += 1
        fps = [p for p in free if not (len(dc) and np.min(np.abs(dc - p)) <= tol)]
        n = len(truth)
        pd = tp / n if n else 0.0
        pr = tp / (tp + len(fps)) if tp + len(fps) else 1.0
        return dict(f1=(2 * pd * pr / (pd + pr) if pd + pr else 0.0), tp=tp, fp=len(fps), fps=fps, n=n)
    return score


# ---------------------------------------------------------------- data

def pages_of(v, maxp=64):
    n = min(len(v) // P, maxp) * P
    return v[:n]


def to_int16(v, headroom=1.0):
    v = np.asarray(v, float)
    s = (32767.0 * headroom) / max(1e-30, np.abs(v).max())
    s = 2.0 ** math.floor(math.log2(s))
    return np.rint(v * s).astype(np.int64)


def inject(xn, rng):
    yn = golden.filter_y(xn, H, 0, len(xn) // P)
    a = 5 * float(np.median(yn.reshape(-1, P).std(1))) / (sum(H[i] * S[15 - i] for i in range(16)) / 32768)
    n_ev = max(1, round(0.78 * len(xn) / P))
    ts = []
    while len(ts) < n_ev:
        t = int(rng.integers(64, len(xn) - 80))
        if all(abs(t - u) >= 64 for u in ts):
            ts.append(t)
    x = xn.copy()
    for t in ts:
        x[t:t + 16] += np.rint(a * S).astype(np.int64)
    return np.clip(x, -32768, 32767), [t + 15 for t in sorted(ts)]


def inj_trials(name, noises, seed):
    rng = np.random.default_rng(seed)
    out = []
    for xn in noises:
        xn = pages_of(xn)
        if len(xn) < 8 * P:
            continue
        x, truth = inject(xn, rng)
        out.append(dict(ds=name, x=x, xn=xn, h=H, scorer=make_scorer(truth, 8)))
    return out


def ds_ecg():
    recs = sorted(set(E.RECS) | set(VA.HELD))
    out = []
    for r in recs:
        (x, beats), = VA.ecg_windows("mitdb", r, [0])
        out.append(dict(ds="1 ECG MIT-BIH", x=x, xn=None, h=H, scorer=make_scorer(list(beats + E.LAG), E.TOL)))
    return out


def ds_nstdb_ecg():
    out = []
    for snr in ("24", "18", "12", "06", "00", "_6"):
        for r in ("118", "119"):
            for x, beats in VA.ecg_windows("nstdb", f"{r}e{snr}", [1, 2, 3]):
                out.append(dict(ds="2 NSTDB ECG+noise", x=x, xn=None, h=H, scorer=make_scorer(list(beats + E.LAG), E.TOL)))
    return out


def ds_kepler(col, name):
    tg = json.load(open(HERE / "kepler" / "targets.json"))
    out = []
    for kid, kois in tg.items():
        x, t, valid = KR.series(kid, col)
        x = x[:64 * P]
        t, valid = t[:len(x)], valid[:len(x)]
        for k in kois:
            if not KR.qualifies(k):
                continue
            D = int(min(16, max(2, round(k["dur_h"] / 24 / KR.CAD_D))))
            truth, dc = [], []
            for kk in kois:
                for tc in KR.transits(kk, t):
                    c = KR.idx_of(tc, t)
                    lo, hi = int(c - D / 2), int(c + D / 2) + 1
                    if lo < 0 or hi > len(x):
                        continue
                    (truth if (kk is k and valid[lo:hi].mean() >= 0.8) else dc).append(c + D / 2 - 1)
            out.append(dict(ds=name, x=x, xn=None, h=KR.box_filter(D),
                            scorer=make_scorer(truth, math.ceil(D / 2) + 1, dc)))
    return out


def ds_nstdb_noise():
    nz = []
    for nm in ("bw", "em", "ma"):
        for ch in (0, 1):
            v = L1.read_noise(nm, ch) // L1.SCALE
            for w in range(len(v) // (64 * P)):
                nz.append(to_int16(v[w * 64 * P:(w + 1) * 64 * P], 0.5))
    return inj_trials("5 NSTDB noise", nz, 501)


def ds_eeg():
    nz = []
    for f in ("chb01_01.edf", "chb02_01.edf"):
        for ch in VA.edf_channels(HERE / "chbmit" / f, [0, 4, 8, 12, 16, 20]):
            for w in range(len(ch) // (64 * P)):
                nz.append(to_int16(ch[w * 64 * P:(w + 1) * 64 * P], 0.5))
    return inj_trials("6 EEG", nz, 601)


def ds_seis():
    nz = [to_int16(pages_of(mseed.read(f)), 0.5) for f in sorted((HERE / "seis").glob("*.mseed"))]
    return inj_trials("7 Seismic", nz, 701)


def ds_audio():
    nz = []
    for f in (HERE / "esc50" / "list.txt").read_text().split():
        sr, v = scipy.io.wavfile.read(HERE / "esc50" / f)
        v = v.astype(float)
        if v.ndim > 1:
            v = v[:, 0]
        nz.append(to_int16(pages_of(v), 0.5))
    return inj_trials("8 Audio", nz, 801)


def ds_vib():
    nz = []
    for n in (97, 98, 99, 100):
        m = scipy.io.loadmat(HERE / "cwru" / f"{n}.mat")
        key = [k for k in m if k.endswith("DE_time")][0]
        v = m[key].ravel()
        for w in range(len(v) // (64 * P)):
            nz.append(to_int16(v[w * 64 * P:(w + 1) * 64 * P], 0.5))
    return inj_trials("9 Vibration", nz, 901)


def ds_gw():
    nz = []
    for f in sorted((HERE / "gw").glob("*.txt.gz")):
        v = np.array([float(l) for l in gzip.open(f, "rt") if not l.startswith("#")])
        nz.append(to_int16(pages_of(v), 0.5))
    return inj_trials("10 GW strain", nz, 1001)


# ---------------------------------------------------------------- evaluation

def gauss_fp(h, n, det, k, cache={}):
    key = (tuple(h), n, det, k)
    if key not in cache:
        c = []
        for s in (1, 2):
            xn = np.rint(np.random.default_rng(s).normal(0, 1000, n)).astype(np.int64)
            c.append(len(detect(golden.filter_y(xn, h, 0, n // P), det, k)))
        cache[key] = float(np.mean(c))
    return cache[key]


def evaluate(trials):
    out = {}
    for tr in trials:
        y = golden.filter_y(tr["x"], tr["h"], 0, len(tr["x"]) // P)
        half = (len(y) // P // 2) * P
        rec = out.setdefault(tr["ds"], dict(f1={}, fp={}, og=[], ol={}, pred={}))
        rec["og"].append(oracle_g(y, tr["scorer"]))
        if tr["xn"] is not None:
            yn = golden.filter_y(tr["xn"], tr["h"], 0, len(tr["xn"]) // P)
            for k in KS:
                rec["ol"].setdefault(k, []).append(tr["scorer"](oracle_l(y, yn, k))["f1"])
        for det in DETS:
            for k in KS:
                s = tr["scorer"](detect(y, det, k))
                rec["f1"].setdefault((det, k), []).append(s["f1"])
                rec["fp"].setdefault((det, k), []).append(s["fp"])
                if k in (3.5, 4.0):
                    a = sum(p < half for p in s["fps"])
                    b = s["fp"] - a
                    p = rec["pred"].setdefault((det, k), [0, 0.0, 0.0, 0.0])
                    p[0] += s["fp"]
                    p[1] += gauss_fp(tr["h"], len(y), det, k)
                    p[2] += b
                    p[3] += a * (len(y) - half) / half
    return out


def report(out):
    print(f"\n{'data set':20s} {'n':>3s} | {'ORACLE_G':>8s} {'ORACLE_L':>8s} | " +
          " | ".join(f"{d:>14s}" for d in DETS))
    summary = []
    for ds in sorted(out, key=lambda s: int(s.split()[0])):
        r = out[ds]
        n = len(r["og"])
        og = np.mean(r["og"])
        ol = max(np.mean(v) for v in r["ol"].values()) if r["ol"] else float("nan")
        cells, best = [], {}
        for det in DETS:
            k = max(KS, key=lambda q: np.mean(r["f1"][(det, q)]))
            best[det] = np.mean(r["f1"][(det, k)])
            cells.append(f"{best[det]:.2f} k{k:g} FP{np.mean(r['fp'][(det, k)]):5.1f}")
        print(f"{ds:20s} {n:3d} | {og:8.2f} {ol:8.2f} | " + " | ".join(f"{c:>14s}" for c in cells))
        summary.append((ds, og, ol, best))
    print("\nFP prediction, measured / predicted (pooled):  white-Gaussian  |  1st-half calibration")
    for ds in sorted(out, key=lambda s: int(s.split()[0])):
        cells = []
        for det in ("V0", "V6", "V9"):
            for k in (3.5, 4.0):
                m, g, b, c = out[ds]["pred"][(det, k)]
                cells.append(f"{det}k{k:g} {m / g if g else float('nan'):5.2f}|{b / c if c else float('nan'):4.2f}")
        print(f"{ds:20s} " + "  ".join(cells))
    return summary


def main():
    AB.GAMMA = 1.475
    loaders = [ds_ecg, ds_nstdb_ecg, lambda: ds_kepler("PDCSAP_FLUX", "3 Kepler PDCSAP"),
               lambda: ds_kepler("SAP_FLUX", "4 Kepler SAP"), ds_nstdb_noise, ds_eeg,
               ds_seis, ds_audio, ds_vib, ds_gw]
    out = {}
    for ld in loaders:
        tr = ld()
        out.update(evaluate(tr))
        print(f"{tr[0]['ds']}: {len(tr)} trials", flush=True)
    summary = report(out)
    json.dump([(d, og, ol, b) for d, og, ol, b in summary], open(HERE / "bench10_summary.json", "w"), default=float)


if __name__ == "__main__":
    main()
