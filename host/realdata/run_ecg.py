"""S1 quick check: run the bit-exact golden model (ADAPTIVE) on real ECG (MIT-BIH, MLII).

    cd host && python realdata/run_ecg.py            # writes host/realdata/ecg_*.csv

No repo file is changed. Data: host/realdata/mitdb/<rec>.{hea,dat,atr} from PhysioNet.
Each record: first 64 pages (131072 samples, 364 s at 360 Hz), channel 0 (MLII).
Truth: beat annotations. TP if an event lies within 150 ms (54 samples) of R + 7
(ANSI/AAMI EC57 tolerance; R + 7 = filter peak for a 16-tap template centred on R).
"""

import csv
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "host"))
from isp import defs, golden, model  # noqa: E402

RECS = ["100", "101", "103", "105", "106", "108", "113", "119", "200", "203", "208", "228"]
N = defs.FLASH_PAGES * defs.PAGE_SAMPLES          # 131072
FS = 360
TOL = 54                                          # 150 ms
LAG = 7                                           # R -> filter peak
SCALE = 16                                        # 11-bit ADC (+-1024) -> int16 (+-16384)
KS = [2.0, 2.5, 3.0, 3.5, 4.0, 5.0, 6.0, 8.0]
BEATS = {1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 16, 25, 30, 34, 35, 38}   # wfdb isqrs


# ---------------------------------------------------------------- MIT-BIH readers

def read_hea(rec):
    lines = (HERE / "mitdb" / f"{rec}.hea").read_text().splitlines()
    sig = lines[1].split()
    return dict(baseline=int(sig[4]), lead=sig[8])


def read_212_ch0(rec, n):
    """Format 212: 3 bytes -> 2 samples (ch0, ch1), 12-bit two's complement."""
    b = np.fromfile(HERE / "mitdb" / f"{rec}.dat", dtype=np.uint8, count=3 * n).astype(np.int32)
    b = b.reshape(-1, 3)
    s0 = b[:, 0] | ((b[:, 1] & 0x0F) << 8)
    return np.where(s0 >= 2048, s0 - 4096, s0)


def read_atr(rec):
    """MIT annotation format -> list of (sample, code)."""
    d = (HERE / "mitdb" / f"{rec}.atr").read_bytes()
    out, t, i = [], 0, 0
    while i + 1 < len(d):
        w = d[i] | (d[i + 1] << 8)
        a, inc = w >> 10, w & 0x3FF
        i += 2
        if a == 0 and inc == 0:
            break
        if a == 59:                                   # SKIP: 32-bit interval follows
            hi = d[i] | (d[i + 1] << 8)
            lo = d[i + 2] | (d[i + 3] << 8)
            v = (hi << 16) | lo
            t += v - (1 << 32) if v >= (1 << 31) else v
            i += 4
        elif a == 63:                                 # AUX: inc bytes, padded to even
            i += inc + (inc & 1)
        elif a in (60, 61, 62):                       # NUM, SUB, CHN
            pass
        else:
            t += inc
            out.append((t, a))
    return out


def load(rec):
    h = read_hea(rec)
    adc = read_212_ch0(rec, N)
    x = np.clip((adc - h["baseline"]) * SCALE, -32768, 32767).astype(np.int64)
    beats = [t for t, a in read_atr(rec) if a in BEATS and LAG <= t + LAG < N - TOL]
    return x, np.array(beats)


# ---------------------------------------------------------------- filters

def quantize(h_real):
    """Same rule as gen.quantize_coef (02-algorithm 9): L1 = 1, Q1.15, sum|h| <= 32767."""
    h_real = np.asarray(h_real, float) / np.abs(h_real).sum()
    h = [int(math.floor(abs(v) * 32767 + 0.5)) * (1 if v >= 0 else -1) for v in h_real]
    while sum(abs(v) for v in h) > 32767:
        i = max(range(len(h)), key=lambda k: (abs(h[k]), -k))
        h[i] -= 1 if h[i] > 0 else -1
    return h


def template_from(recs):
    """Mean R-centred 16-sample window (R-8 .. R+7), each beat scaled to unit peak."""
    acc = np.zeros(16)
    for r in recs:
        x, beats = load(r)
        for t in beats:
            if t - 8 >= 0 and t + 8 <= N:
                w = x[t - 8:t + 8].astype(float)
                w -= w.mean()
                pk = np.abs(w).max()
                if pk > 0:
                    acc += w / pk
    return acc


def filters_for(rec):
    s = np.array([math.sin(math.pi * (i + 0.5) / 16) for i in range(16)])
    f = {"hw_sine": golden_h_stat(),                         # unchanged hardware coefficients
         "sine_zm": quantize((s - s.mean())[::-1])}           # zero-mean: no DC / wander gain
    tmpl = template_from([r for r in RECS if r != rec])       # leave-one-out
    f["ecg_tmpl"] = quantize((tmpl - tmpl.mean())[::-1])
    return f


def golden_h_stat():
    from isp import gen
    return gen.quantize_coef()


# ---------------------------------------------------------------- evaluation

def match(pos, beats):
    want = beats + LAG
    free = sorted(pos)
    tp = 0
    for w in want:
        best = None
        for p in free:
            if abs(p - w) <= TOL and (best is None or abs(p - w) < abs(best - w)):
                best = p
            if p > w + TOL:
                break
        if best is not None:
            free.remove(best)
            tp += 1
    return tp


def background(y, beats):
    """Samples farther than 150 ms from every beat peak: what CFAR sees as 'noise'."""
    m = np.ones(len(y), bool)
    for w in beats + LAG:
        m[max(0, w - TOL):w + TOL + 1] = False
    return m


def run():
    rows = []
    for rec in RECS:
        x, beats = load(rec)
        for fname, h in filters_for(rec).items():
            y = golden.filter_y(x, h)
            bg = background(y, beats)
            sigma = float(y[bg].std())
            mean_bg = float(y[bg].mean())
            peaks = [y[max(0, w - TOL):w + TOL + 1].max() for w in beats + LAG]
            a_over_sigma = float(np.median(peaks)) / sigma
            for k in KS:
                res = golden.detect(x, h, defs.MODE_ADAPTIVE, K=golden.k_to_K(k))
                pos = [p for _, p, _ in res.events]
                tp = match(pos, beats)
                n_ev, m_out = len(beats), len(pos)
                pd = tp / n_ev
                prec = tp / m_out if m_out else 1.0
                f1 = 2 * pd * prec / (pd + prec) if pd + prec else 0.0
                # CFAR fidelity: tau_j / sigma_bg,j per page
                P = defs.PAGE_SAMPLES
                ratios = []
                for pg in res.pages:
                    j = pg["page"]
                    seg, msk = y[j * P:(j + 1) * P], bg[j * P:(j + 1) * P]
                    if msk.sum() > 100:
                        ratios.append(pg["tau"] / seg[msk].std())
                pr = model.predict_adaptive(k, N=N, n_ev=n_ev, a_over_sigma=a_over_sigma)
                rows.append(dict(rec=rec, filter=fname, k=k, n_ev=n_ev, m_out=m_out, tp=tp,
                                 fp=m_out - tp, p_d=pd, precision=prec, f1=f1,
                                 drop=res.drop, a_over_sigma=a_over_sigma,
                                 bg_mean_over_sigma=mean_bg / sigma,
                                 tau_over_sigma_med=float(np.median(ratios)),
                                 pred_f1=pr["f1"], pred_n_fa=pr["n_fa"], pred_p_d=pr["p_d"],
                                 alpha_payload=m_out * defs.EVENT_BYTES / (N * 2)))
        print(f"{rec}: {len(beats)} beats done", flush=True)
    out = HERE / "ecg_results.csv"
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    return rows


if __name__ == "__main__":
    run()
