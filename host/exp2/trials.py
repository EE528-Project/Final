"""X1: trial list and groups (SPEC/experiments.md v2.1, 1.1).

    cd host && python exp2/trials.py          # -> results/X1_trials.csv

Trials are the bench10 trials (same files, windows, injection seeds and order), with
MIT-BIH 118 / 119 removed, NSTDB-ECG SNR <= 0 dB tagged as curve-only, and a group id
(independent unit) per trial. ECG sets use the zero-sum half-sine filter.
"""

import csv
import math
import sys
from pathlib import Path

import numpy as np
import scipy.io
import scipy.io.wavfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "host"))
sys.path.insert(0, str(ROOT / "host" / "realdata"))
from isp import defs, golden  # noqa: E402
import bench10 as B  # noqa: E402
import l1_injection as L1  # noqa: E402
import mseed  # noqa: E402
import run_ecg as E  # noqa: E402
import stress  # noqa: E402
import validate as VA  # noqa: E402

P = defs.PAGE_SAMPLES
H_SINE = stress.H["sine"]
H_ZM = stress.H["zm"]
SIGS = ["ECG", "NSTDB-ECG", "Noise+inj", "EEG+inj", "Seismic+inj", "Audio+inj", "Vib+inj"]
DMERGE = {"ECG": 72, "NSTDB-ECG": 72}            # 200 ms at 360 Hz; others 16
EXCLUDE_ECG = {"118", "119"}
RD = ROOT / "host" / "realdata"


def _trial(sig, tid, group, x, h, truth, tol, xn=None, curve_only=False, tag=""):
    return dict(sig=sig, tid=tid, group=str(group), x=np.asarray(x, np.int64), h=list(h),
                truth=np.asarray(sorted(truth), np.int64), tol=int(tol), xn=xn,
                dmerge=DMERGE.get(sig, 16), curve_only=curve_only, tag=tag)


def inject(xn, rng, snr=5.0, plen=16):
    """bench10.inject generalised: peak = snr x median page std of filtered noise; pulse length plen."""
    if snr == 5.0 and plen == 16:
        return B.inject(xn, rng)
    yn = golden.filter_y(xn, H_SINE, 0, len(xn) // P)
    s = np.array([math.sin(math.pi * (i + 0.5) / plen) for i in range(plen)])
    # filter-output peak of the pulse for unit amplitude (full overlap of template and pulse)
    resp = np.convolve(s, np.asarray(H_SINE, float) / 32768)
    a = snr * float(np.median(yn.reshape(-1, P).std(1))) / resp.max()
    n_ev = max(1, round(0.78 * len(xn) / P))
    ts = []
    while len(ts) < n_ev:
        t = int(rng.integers(64, len(xn) - 80 - plen))
        if all(abs(t - u) >= 64 + plen - 16 for u in ts):
            ts.append(t)
    x = xn.copy()
    for t in ts:
        x[t:t + plen] += np.rint(a * s).astype(np.int64)
    pk = int(np.argmax(resp))
    return np.clip(x, -32768, 32767), [t + pk for t in sorted(ts)]


def _inj_set(sig, noises, seed, snr=5.0, plen=16, rep=0):
    """noises: list of (group, xn). Same rng order as bench10.inj_trials when snr=5, plen=16, rep=0."""
    rng = np.random.default_rng(seed + 100000 * rep)
    out = []
    for i, (g, xn) in enumerate(noises):
        xn = B.pages_of(xn)
        if len(xn) < 8 * P:
            continue
        x, truth = inject(xn, rng, snr, plen)
        out.append(_trial(sig, f"{sig}:{i}", g, x, H_SINE, truth, 8, xn=xn,
                          tag=f"snr{snr:g}_L{plen}_r{rep}"))
    return out


def noises_nstdb():
    nz = []
    for nm in ("bw", "em", "ma"):
        for ch in (0, 1):
            v = L1.read_noise(nm, ch) // L1.SCALE
            for w in range(len(v) // (64 * P)):
                nz.append((nm, B.to_int16(v[w * 64 * P:(w + 1) * 64 * P], 0.5)))
    return nz


def noises_eeg():
    nz = []
    for f in ("chb01_01.edf", "chb02_01.edf"):
        for ch in VA.edf_channels(RD / "chbmit" / f, [0, 4, 8, 12, 16, 20]):
            for w in range(len(ch) // (64 * P)):
                nz.append((f.split("_")[0], B.to_int16(ch[w * 64 * P:(w + 1) * 64 * P], 0.5)))
    return nz


def noises_seis():
    return [(f.stem, B.to_int16(B.pages_of(mseed.read(f)), 0.5)) for f in sorted((RD / "seis").glob("*.mseed"))]


def noises_audio():
    nz = []
    for f in (RD / "esc50" / "list.txt").read_text().split():
        sr, v = scipy.io.wavfile.read(RD / "esc50" / f)
        v = v.astype(float)
        if v.ndim > 1:
            v = v[:, 0]
        nz.append((f.split("-")[1], B.to_int16(B.pages_of(v), 0.5)))
    return nz


def noises_vib():
    nz = []
    for n in (97, 98, 99, 100):
        m = scipy.io.loadmat(RD / "cwru" / f"{n}.mat")
        key = [k for k in m if k.endswith("DE_time")][0]
        v = m[key].ravel()
        for w in range(len(v) // (64 * P)):
            nz.append((str(n), B.to_int16(v[w * 64 * P:(w + 1) * 64 * P], 0.5)))
    return nz


INJ = [("Noise+inj", noises_nstdb, 501), ("EEG+inj", noises_eeg, 601), ("Seismic+inj", noises_seis, 701),
       ("Audio+inj", noises_audio, 801), ("Vib+inj", noises_vib, 901)]


def ecg_sets():
    out = []
    recs = sorted((set(E.RECS) | set(VA.HELD)) - EXCLUDE_ECG)
    for r in recs:
        (x, beats), = VA.ecg_windows("mitdb", r, [0])
        out.append(_trial("ECG", f"ECG:{r}", r, x, H_ZM, beats + E.LAG, E.TOL))
    for snr in ("24", "18", "12", "06", "00", "_6"):
        for r in ("118", "119"):
            for w, (x, beats) in zip([1, 2, 3], VA.ecg_windows("nstdb", f"{r}e{snr}", [1, 2, 3])):
                out.append(_trial("NSTDB-ECG", f"NSTDB-ECG:{r}e{snr}:{w}", r, x, H_ZM, beats + E.LAG, E.TOL,
                                  curve_only=snr in ("00", "_6"), tag=f"snr{snr}"))
    return out


def all_trials(snr=5.0, plen=16, rep=0, ecg=True):
    out = ecg_sets() if ecg else []
    for sig, fn, seed in INJ:
        out += _inj_set(sig, fn(), seed, snr, plen, rep)
    return out


def main():
    tr = all_trials()
    path = ROOT / "results" / "X1_trials.csv"
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["signal", "trial", "group", "n_samples", "filter", "n_truth", "tol", "dmerge", "curve_only", "tag"])
        for t in tr:
            w.writerow([t["sig"], t["tid"], t["group"], len(t["x"]), "sine_zm" if t["h"] == list(H_ZM) else "sine",
                        len(t["truth"]), t["tol"], t["dmerge"], int(t["curve_only"]), t["tag"]])
    by = {}
    for t in tr:
        d = by.setdefault(t["sig"], [0, set(), 0])
        d[0] += 1
        d[1].add(t["group"])
        d[2] += int(t["curve_only"])
    for s in SIGS:
        n, g, c = by[s]
        print(f"{s:12s} trials {n:3d} (curve-only {c:2d})  groups {len(g):2d}")
    print(f"total {len(tr)} -> {path}")


if __name__ == "__main__":
    main()
