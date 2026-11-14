"""Held-out validation of V6 vs V0 on real data never used in the design.

    cd host && python realdata/validate.py

Fixed before looking (pre-registered): V6 with L = 128 (guarded neighbour-median location,
page scale); k in {3, 3.5, 4, 4.5, 5}; report best-k F1 and fixed k = 4; current filter
coefficients (and the zero-sum filter for ECG, as in the design study).
  (a) MIT-BIH, 31 records not used before (excluded by rule: paced 107, non-MLII ch0 104 114)
  (b) NSTDB 118 / 119 with real electrode-motion noise at SNR 24 .. -6 dB (noise from 5 min on,
      2 min on / 2 min off): four 64-page windows per record, ECG beats as truth
  (c) CHB-MIT scalp EEG (chb01_01, chb02_01) as background + injected STAT pulses (layer-1 style)
ECG truth: beat annotations, +-150 ms. Injection truth: exact positions, +-8 samples.
"""

import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "host"))
sys.path.insert(0, str(HERE))
from isp import defs, golden  # noqa: E402
import ablation as AB  # noqa: E402
import l1_injection as L1  # noqa: E402
import run_ecg as E  # noqa: E402
import stress  # noqa: E402

P = defs.PAGE_SAMPLES
N = 64 * P
KS = AB.KS
VARS = ["V0", "V6"]
HELD = ["109", "111", "112", "115", "116", "117", "118", "121", "122", "123", "124", "201", "202",
        "205", "207", "209", "210", "212", "213", "214", "215", "219", "220", "221", "222", "223",
        "230", "231", "232", "233", "234"]


def read212(path, n_total):
    b = np.fromfile(path, dtype=np.uint8, count=3 * n_total).astype(np.int32).reshape(-1, 3)
    s0 = b[:, 0] | ((b[:, 1] & 0x0F) << 8)
    return np.where(s0 >= 2048, s0 - 4096, s0)


def ecg_windows(folder, rec, windows):
    hea = (HERE / folder / f"{rec}.hea").read_text().splitlines()
    f = hea[1].split()
    # WFDB: baseline is in parentheses after the gain ("200(1024)"); otherwise it equals adczero
    base = int(f[2].split("(")[1].rstrip(")")) if "(" in f[2] else int(f[4])
    adc = read212(HERE / folder / f"{rec}.dat", 650000)
    ann = [(t, a) for t, a in _atr(HERE / folder / f"{rec}.atr") if a in E.BEATS]
    out = []
    for w in windows:
        s0 = w * N
        # largest power-of-2 scale with no clipping for this ADC range and baseline
        res_bits = int(f[3])
        lo, hi = -(1 << (res_bits if folder == "nstdb" else res_bits)) // 2 - base, (1 << res_bits) // 2 - 1 - base
        if folder == "mitdb":
            lo, hi = -base, (1 << res_bits) - 1 - base           # MIT-BIH: 11-bit unsigned 0..2047
        scale = 1 << int(math.floor(math.log2(32767 / max(abs(lo), abs(hi)))))
        x = (adc[s0:s0 + N] - base) * scale
        assert np.all(np.abs(x) <= 32767), "conversion must not clip"
        x = x.astype(np.int64)
        beats = np.array([t - s0 for t, _ in ann if s0 + E.LAG <= t + E.LAG < s0 + N - E.TOL])
        if len(x) == N:
            out.append((x, beats))
    return out


def _atr(path):
    d = path.read_bytes()
    out, t, i = [], 0, 0
    while i + 1 < len(d):
        w = d[i] | (d[i + 1] << 8)
        a, inc = w >> 10, w & 0x3FF
        i += 2
        if a == 0 and inc == 0:
            break
        if a == 59:
            v = ((d[i] | (d[i + 1] << 8)) << 16) | (d[i + 2] | (d[i + 3] << 8))
            t += v - (1 << 32) if v >= (1 << 31) else v
            i += 4
        elif a == 63:
            i += inc + (inc & 1)
        elif a in (60, 61, 62):
            pass
        else:
            t += inc
            out.append((t, a))
    return out


def f1_ecg(y, beats, v, k):
    pos = AB.detect(y, v, k)
    tp = E.match(pos, beats)
    pd, pr = tp / len(beats), (tp / len(pos) if pos else 1)
    return (2 * pd * pr / (pd + pr) if pd + pr else 0.0), len(pos) - tp


def edf_channels(path, chans):
    raw = path.read_bytes()
    ns = int(raw[252:256].decode())
    hdr = 256 + ns * 256
    nrec = int(raw[236:244].decode())
    spr = [int(raw[256 + ns * 216 + 8 * i: 256 + ns * 216 + 8 * (i + 1)].decode()) for i in range(ns)]
    assert len(set(spr)) == 1
    d = np.frombuffer(raw[hdr:hdr + nrec * ns * spr[0] * 2], dtype="<i2").reshape(nrec, ns, spr[0])
    return [d[:, c, :].reshape(-1).astype(np.int64) for c in chans]


def summarize(title, table):
    print(f"\n== {title} ==")
    for name, by_v in table.items():
        cells = []
        for v in VARS:
            k = max(KS, key=lambda q: np.mean([a for a, _ in by_v[v][q]]))
            f = np.array(by_v[v][k])
            f4 = np.array(by_v[v][4.0])
            cells.append(f"{v} best {f[:, 0].mean():.3f} (k{k:g}, FP {f[:, 1].mean():.1f} [{f[:, 1].min():.0f}-{f[:, 1].max():.0f}])"
                         f"  k4 {f4[:, 0].mean():.3f}")
        print(f"{name:16s} " + " | ".join(cells))


def main():
    h_sine, h_zm = stress.H["sine"], stress.H["zm"]
    # (a) held-out MIT-BIH, first window
    tab = {}
    per_rec = {v: [] for v in VARS}
    for rec in HELD:
        (x, beats), = ecg_windows("mitdb", rec, [0])
        for fname, h in (("sine", h_sine), ("zm", h_zm)):
            y = golden.filter_y(x, h)
            for v in VARS:
                for k in KS:
                    tab.setdefault(f"MITBIH31 {fname}", {}).setdefault(v, {}).setdefault(k, []).append(f1_ecg(y, beats, v, k))
    summarize("(a) MIT-BIH held-out 31 records, first 64 pages", tab)
    # per-record wins at k = 4, current filter
    w = [(tab["MITBIH31 sine"]["V6"][4.0][i][0] - tab["MITBIH31 sine"]["V0"][4.0][i][0]) for i in range(len(HELD))]
    print(f"   current filter, k = 4: V6 better on {sum(d > 0.01 for d in w)} / {len(w)} records, worse on {sum(d < -0.01 for d in w)}")

    # (b) NSTDB noisy ECG, windows 1..3 (contain the noise), current filter and zero-sum filter
    tab = {}
    for snr in ("24", "18", "12", "06", "00", "_6"):
        for rec in ("118", "119"):
            for x, beats in ecg_windows("nstdb", f"{rec}e{snr}", [1, 2, 3]):
                for fname, h in (("sine", h_sine), ("zm", h_zm)):
                    y = golden.filter_y(x, h)
                    for v in VARS:
                        for k in KS:
                            tab.setdefault(f"SNR {snr.replace('_', '-')} {fname}", {}).setdefault(v, {}).setdefault(k, []).append(f1_ecg(y, beats, v, k))
    summarize("(b) NSTDB 118/119 + real electrode-motion noise (windows 1-3)", tab)

    # (c) EEG background + injected pulses
    tab = {}
    rng = np.random.default_rng(20261114)
    for f in ("chb01_01.edf", "chb02_01.edf"):
        for ch in edf_channels(HERE / "chbmit" / f, [0, 4, 8, 12, 16, 20]):
            sc = 2 ** int(math.floor(math.log2(8000 / max(1.0, np.percentile(np.abs(ch), 99.9)))))
            for wi in range(len(ch) // N):
                xn = np.clip(ch[wi * N:(wi + 1) * N] * sc, -32768, 32767)
                ts = L1.positions(rng)
                yn = golden.filter_y(xn, h_sine)
                a = 5 * float(np.median(yn.reshape(64, P).std(1))) / (sum(h_sine[i] * L1.S[15 - i] for i in range(16)) / 32768)
                x = xn.copy()
                for t in ts:
                    x[t:t + 16] += np.rint(a * L1.S).astype(np.int64)
                y = golden.filter_y(np.clip(x, -32768, 32767), h_sine)
                for v in VARS:
                    for k in KS:
                        pos = AB.detect(y, v, k)
                        tab.setdefault(f"EEG {f[:5]}", {}).setdefault(v, {}).setdefault(k, []).append(L1_score(pos, ts))
    summarize("(c) CHB-MIT EEG background + injected pulses (6 channels x 7 windows per file)", tab)


def L1_score(pos, ts):
    tp = L1.match(pos, ts)
    pd, pr = tp / len(ts), (tp / len(pos) if pos else 1)
    return (2 * pd * pr / (pd + pr) if pd + pr else 0.0), len(pos) - tp


if __name__ == "__main__":
    AB.GAMMA = 1.475
    main()
