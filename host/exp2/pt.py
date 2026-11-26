"""Pan-Tompkins QRS detector (Pan & Tompkins, IEEE TBME 1985) at 360 Hz, and the X5 reproduction.

    cd host && python exp2/pt.py            # MIT-BIH reproduction -> results/X5_pt_repro.csv / .md

360 Hz adaptation (fixed before running): Butterworth band-pass 5-15 Hz (2nd order, zero phase is NOT
used: causal, as in the original), five-point derivative, squaring, 150 ms moving-window integration;
fiducial marks = MWI peaks at least 200 ms apart; dual thresholds on MWI (SPKI / NPKI) and band-passed
signal (SPKF / NPKF), searchback at 166 % of RR average with the lower threshold, T-wave check
(slope < half of previous QRS slope within 360 ms) as in the paper. The first 0.5 s (filter start-up
transient) is skipped and the 2 s learning phase starts after it. Beat location = max |band-pass|
within +-75 ms of the MWI peak, minus group delay.
Scoring: bxb convention, all 44 non-paced records with MLII on channel 0 and the paced 102, 104, 107,
217 excluded, beats from 5 min to the end, match window +-150 ms.
"""

import csv
import sys
from pathlib import Path

import numpy as np
from scipy.signal import butter, lfilter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "host" / "realdata"))
sys.path.insert(0, str(HERE))
import core  # noqa: E402
import run_ecg as E  # noqa: E402

FS = 360
PACED = {"102", "104", "107", "217"}


def preprocess(x, fs=FS):
    b, a = butter(2, [5 / (fs / 2), 15 / (fs / 2)], btype="band")
    bp = lfilter(b, a, x)
    d = np.zeros_like(bp)
    d[2:-2] = (-bp[:-4] - 2 * bp[1:-3] + 2 * bp[3:-1] + bp[4:]) / 8.0
    sq = d * d
    w = int(0.150 * fs)
    mwi = np.convolve(sq, np.ones(w) / w)[:len(sq)]
    return bp, d, mwi


def detect(x, fs=FS, valid=None):
    """Return QRS sample indices. valid: optional boolean mask of samples that carry data (A2' windows);
    peaks outside valid samples are ignored, the state is kept across gaps."""
    bp, d, mwi = preprocess(np.asarray(x, float), fs)
    ref = int(0.200 * fs)
    # candidate peaks of the MWI, >= 200 ms apart (local maxima)
    pk = np.flatnonzero((mwi[1:-1] > mwi[:-2]) & (mwi[1:-1] >= mwi[2:])) + 1
    if valid is not None:
        pk = pk[valid[pk]]
    cand = []
    for p in pk:
        if cand and p - cand[-1] < ref:
            if mwi[p] > mwi[cand[-1]]:
                cand[-1] = p
        else:
            cand.append(p)
    cand = np.array(cand, int)
    skip = int(0.5 * fs)                                   # band-pass / MWI start-up transient
    cand = cand[cand >= skip]
    # learning phase: 2 s after the transient
    init = cand[cand < skip + 2 * fs]
    spki = 0.25 * mwi[init].max() if len(init) else 0.25 * mwi.max()
    npki = 0.5 * mwi[init].mean() if len(init) else 0.0
    abp = np.abs(bp)
    spkf = 0.25 * abp[skip:skip + 2 * fs].max()
    npkf = 0.5 * abp[skip:skip + 2 * fs].mean()
    half = int(0.075 * fs)
    gd = int(0.075 * fs) + int(0.075 * fs)                 # band-pass + MWI delay (approx.)

    def bp_peak(p):
        lo = max(0, p - gd - half)
        hi = min(len(bp), p - gd + half + 1)
        if hi <= lo:
            return max(0, p - gd)
        return lo + int(np.argmax(abp[lo:hi]))

    qrs, slopes, rr = [], [], []
    last_i = -1
    i = 0
    while i < len(cand):
        p = cand[i]
        thi = npki + 0.25 * (spki - npki)
        thf = npkf + 0.25 * (spkf - npkf)
        q = bp_peak(p)
        is_qrs = mwi[p] > thi and abp[q] > thf
        if is_qrs and qrs and q - qrs[-1] < int(0.360 * fs):
            s = np.abs(d[max(0, p - int(0.075 * fs)):p + 1]).max()
            if slopes and s < 0.5 * slopes[-1]:
                is_qrs = False                               # T wave
        if is_qrs:
            if qrs:
                rr.append(q - qrs[-1])
            qrs.append(q)
            slopes.append(np.abs(d[max(0, p - int(0.075 * fs)):p + 1]).max())
            spki = 0.125 * mwi[p] + 0.875 * spki
            spkf = 0.125 * abp[q] + 0.875 * spkf
            last_i = i
        else:
            npki = 0.125 * mwi[p] + 0.875 * npki
            npkf = 0.125 * abp[q] + 0.875 * npkf
        # searchback
        if len(rr) >= 2 and qrs:
            rr_avg = np.mean(rr[-8:])
            nxt = cand[i + 1] if i + 1 < len(cand) else None
            if nxt is not None and bp_peak(nxt) - qrs[-1] > 1.66 * rr_avg:
                lo_t = 0.5 * (npki + 0.25 * (spki - npki))
                lo_f = 0.5 * (npkf + 0.25 * (spkf - npkf))
                seg = cand[last_i + 1:i + 1] if last_i >= 0 else cand[:i + 1]
                seg = [c for c in seg if bp_peak(c) - qrs[-1] > int(0.360 * fs)]
                if seg:
                    c = max(seg, key=lambda c: mwi[c])
                    qc = bp_peak(c)
                    if mwi[c] > lo_t and abp[qc] > lo_f and qc not in qrs:
                        qrs.append(qc)
                        qrs.sort()
                        spki = 0.25 * mwi[c] + 0.75 * spki
                        spkf = 0.25 * abp[qc] + 0.75 * spkf
                        rr.append(qrs[-1] - qrs[-2] if len(qrs) > 1 else int(rr_avg))
        i += 1
    return np.array(sorted(set(qrs)), int)


def load_full(rec):
    x = E.read_212_ch0(rec, 650000).astype(float)
    ann = np.array([t for t, a in E.read_atr(rec) if a in E.BEATS], int)
    return x, ann


def records():
    recs = sorted(p.stem for p in (ROOT / "host" / "realdata" / "mitdb").glob("*.hea"))
    out = []
    for r in recs:
        if r in PACED:
            continue
        sig = (ROOT / "host" / "realdata" / "mitdb" / f"{r}.hea").read_text().splitlines()[1].split()[-1]
        if sig == "MLII":
            out.append(r)
    return out


def score(det, ann, start, tol=54):
    det = det[det >= start - tol]
    ann = ann[ann >= start]
    used = core.match_used(np.asarray(det, np.int64), np.asarray(ann, np.int64), tol)
    tp = int(used.sum())
    fp = int(np.sum(~used & (det >= start)))
    return tp, len(ann) - tp, fp


def main():
    rows = []
    tot = np.zeros(3, int)
    for r in records():
        x, ann = load_full(r)
        q = detect(x)
        tp, fn, fp = score(q, ann, 5 * 60 * FS)
        tot += (tp, fn, fp)
        rows.append((r, len(ann), tp, fn, fp, tp / (tp + fn), tp / (tp + fp) if tp + fp else 1.0))
    with open(ROOT / "results" / "X5_pt_repro.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["record", "beats_all", "tp", "fn", "fp", "se", "ppv"])
        w.writerows(rows)
    se, ppv = tot[0] / (tot[0] + tot[1]), tot[0] / (tot[0] + tot[2])
    txt = (f"# X5 Pan-Tompkins reproduction (Python, 360 Hz)\n\n{len(rows)} records (MLII on ch 0, paced excluded), "
           f"from 5 min, +-150 ms. Gross Se = {100 * se:.2f} %, +P = {100 * ppv:.2f} % "
           f"(TP {tot[0]}, FN {tot[1]}, FP {tot[2]}). Paper (MIT-BIH, 200 Hz): Se 99.75 %, +P 99.54 %.\n\n"
           f"Worst records (Se): " + ", ".join(f"{r[0]} {100 * r[5]:.1f}/{100 * r[6]:.1f}" for r in sorted(rows, key=lambda r: r[5])[:5]) + "\n")
    (ROOT / "results" / "X5_pt_repro.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
