"""X11: ECG patch learns a new beat morphology from one strip and re-searches its whole stored log
(SPEC/experiments.md X11; rules committed in 27d669c before results).

    cd host && python exp2/x11.py        # -> results/X11_rows.csv.gz, X11_report.md
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _jobs import JOBS  # noqa: E402  (2 processes max)

import math
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RD = ROOT / "host" / "realdata"
sys.path.insert(0, str(ROOT / "host"))
sys.path.insert(0, str(RD))
sys.path.insert(0, str(HERE))
import core  # noqa: E402
import pt  # noqa: E402
import run_ecg as E  # noqa: E402
import trials as T  # noqa: E402
import x1b  # noqa: E402
import x2_energy as XE  # noqa: E402
import x2_report as XR  # noqa: E402
import x8  # noqa: E402

P = 2048
V_CODES = {5, 10}
NONV_CODES = {1, 2, 3, 4, 6, 7, 8, 9, 11, 34}
LS = [16, 32, 64]
RHO0 = 0.7
CODE_B = 4
EB = 14.4e-9


def load(ds, r):
    if ds == "MITDB":
        fs = 360
        raw = E.read_212_ch0(r, 650000).astype(float)
        ann = E.read_atr(r)
        x = (raw * 16).astype(np.int64)
    else:
        fs = 128
        hea = (RD / "svdb" / f"{r}.hea").read_text().splitlines()[1].split()
        x = x1b.to_int16(x1b.read212(RD / "svdb" / f"{r}.dat", 10 ** 7) - int(hea[4]))
        ann = x1b.read_atr(RD / "svdb" / f"{r}.atr")
    n = (len(x) // P) * P
    x = x[:n]
    beats = [(t, 1 if a in V_CODES else 0) for t, a in ann if (a in V_CODES or a in NONV_CODES) and 40 <= t < n - 40]
    return fs, x, np.array([b[0] for b in beats], np.int64), np.array([b[1] for b in beats], np.int64)


def align(x, c, fs):
    """R estimate: argmax |x - median| within +-50 ms of c (same rule for bank (host) and codes (node))."""
    r = int(round(0.05 * fs))
    a, b = max(0, int(c) - r), min(len(x), int(c) + r + 1)
    w = x[a:b].astype(float)
    return a + int(np.argmax(np.abs(w - np.median(w))))


def seg(x, c, L):
    a, b = int(c) - L // 2, int(c) + L // 2
    if a < 0 or b > len(x):
        return None
    w = x[a:b].astype(float)
    return w - w.mean()


def template(x, centers, L):
    ws = [w for w in (seg(x, c, L) for c in centers) if w is not None]
    if not ws:
        return None
    m = np.mean(ws, axis=0)
    m = m - m.mean()
    nrm = np.linalg.norm(m)
    return m / nrm if nrm > 0 else None


def classify(x, rpos, bank, L):
    """bank: dict class -> unit template. Returns class (0 non-V, 1 V) or -1 (unmatched) per beat."""
    out = np.full(len(rpos), -1, np.int64)
    keys = [k for k in bank if bank[k] is not None]
    if not keys:
        return out
    M = np.stack([bank[k] for k in keys])
    for i, c in enumerate(rpos):
        w = seg(x, c, L)
        if w is None:
            continue
        nw = np.linalg.norm(w)
        if nw == 0:
            continue
        cc = M @ (w / nw)
        j = int(np.argmax(cc))
        out[i] = keys[j] if cc[j] >= RHO0 else -1
    return out


def pair(det, truth, tol):
    """Greedy pairing (bench10 rule): returns index of detection for each truth beat or -1."""
    used = np.zeros(len(det), bool)
    idx = np.full(len(truth), -1, np.int64)
    lo = 0
    for i, w in enumerate(truth):
        while lo < len(det) and det[lo] < w - tol:
            lo += 1
        best, bd, j = -1, tol + 1, lo
        while j < len(det) and det[j] <= w + tol:
            if not used[j] and abs(det[j] - w) < bd:
                best, bd = j, abs(det[j] - w)
            j += 1
        if best >= 0:
            used[best] = True
            idx[i] = best
    return idx


def prep(args):
    """Detection over the whole log and per-record banks (own) for every L."""
    ds, r = args
    fs, x, tb, tc = load(ds, r)
    n = len(x)
    strip = int(round(90 * fs))
    tol, dmerge = int(round(0.15 * fs)), int(round(0.2 * fs))
    cal = (tb < strip)
    # probe: first 90-s strip after the second with >= 3 V beats
    tp = None
    for k in range(1, n // strip):
        a, b = k * strip, (k + 1) * strip
        if np.sum((tb >= a) & (tb < b) & (tc == 1)) >= 3:
            tp = (a, b)
            break
    # detection template and knob from the calibration strip (X8 rules)
    h, _ = x8.learn_template(x, tb[cal], 0, strip, T.H_ZM)
    yc = x8.filt(x, h, 0, strip)
    st, fn, kw, kb = x8.choose(yc, tb[cal] + 7, "P", dmerge, tol, strip)
    y = x8.filt(x, h, 0, n)
    pos = x8.run_cfg(y, fn, kw, kb, dmerge)
    rpos = np.array([align(x, p, fs) for p in pos], np.int64)
    banks = {}
    for L in LS:
        al = lambda ts: [align(x, t, fs) for t in ts]
        bN = template(x, al(tb[cal & (tc == 0)]), L)
        if tp is not None:
            inp = (tb >= tp[0]) & (tb < tp[1])
            bV = template(x, al(tb[(inp | cal) & (tc == 1)]), L)
        else:
            bV = None
        banks[L] = {0: bN, 1: bV}
    return dict(ds=ds, r=r, fs=fs, n=n, tb=tb, tc=tc, rpos=rpos, tp=tp, banks=banks, tol=tol, strip=strip,
                knob=kb, x=x)


def evaluate(rec, pop_banks):
    x, tb, tc, rpos, n, fs = rec["x"], rec["tb"], rec["tc"], rec["rpos"], rec["n"], rec["fs"]
    idx = pair(rpos, tb, rec["tol"])
    rows = []
    raw_b = 2 * n
    strips_b = 2 * rec["strip"] * (2 if rec["tp"] else 1)
    pages = n // P
    t_p = rec["tp"][1] if rec["tp"] else n
    nv = int(tc.sum())
    for L in LS:
        bank = rec["banks"][L]
        bank_dl = 2 * L * 2
        full = classify(x, rpos, bank, L)
        nonly = classify(x, rpos, {0: bank[0]}, L)
        popc = classify(x, rpos, pop_banks.get(L, {0: None, 1: None}), L)
        before = rpos < t_p
        meth = {
            "F": np.where(before, nonly, full),
            "T": np.where(before, nonly, full),
            "R": full,
            "Rp": popc,
        }
        for m, cls in meth.items():
            pred = np.full(len(tb), -2, np.int64)          # -2 = beat not detected
            ok = idx >= 0
            pred[ok] = cls[idx[ok]]
            if m == "T":                                   # unmatched beats: window sent, host labels them right
                um = ok & (pred == -1)
                pred[um] = tc[um]
                n_um = int(np.sum(cls == -1))
            else:
                n_um = 0
            tpv = int(np.sum((pred == 1) & (tc == 1)))
            fpv = int(np.sum(cls == 1)) - tpv if m != "T" else int(np.sum((pred == 1) & (tc == 0)))
            pre = tb < t_p
            tpv_pre = int(np.sum((pred == 1) & (tc == 1) & pre))
            nv_pre = int(np.sum((tc == 1) & pre))
            nonv_ok = int(np.sum((tc == 0) & ok & (pred == 0)))
            m_codes = len(rpos) + (int(np.sum(before)) if m in ("R", "Rp") else 0)
            byts = CODE_B * m_codes + strips_b + bank_dl + n_um * (8 + 256)
            reads = pages * (2 if m in ("R", "Rp") else 1)
            e = 8 * byts * EB * 1e6 + reads * x8.read_uJ(1, "P")
            rows.append(dict(ds=rec["ds"], record=rec["r"], L=L, method=m, has_probe=rec["tp"] is not None, n_v=nv,
                             n_beats=len(tb), detected=int(ok.sum()), tp_v=tpv, fp_v=max(fpv, 0), tp_v_pre=tpv_pre,
                             n_v_pre=nv_pre, nonv_ok=nonv_ok, n_nonv=int(np.sum(tc == 0)), bytes=byts, raw_bytes=raw_b,
                             energy_uJ=e, knob=rec["knob"]))
    # U: raw upload (accuracy upper bound)
    bits = sum(XE.rice_bits(np.diff(x[j:j + P], 2)) + 32 for j in range(0, n, P))
    for name, b in (("U", raw_b), ("U-lossless", bits / 8)):
        rows.append(dict(ds=rec["ds"], record=rec["r"], L=0, method=name, has_probe=rec["tp"] is not None, n_v=nv,
                         n_beats=len(tb), detected=len(tb), tp_v=nv, fp_v=0, tp_v_pre=int(np.sum((tc == 1) & (tb < t_p))),
                         n_v_pre=int(np.sum((tc == 1) & (tb < t_p))), nonv_ok=int(np.sum(tc == 0)), n_nonv=int(np.sum(tc == 0)),
                         bytes=b, raw_bytes=raw_b, energy_uJ=8 * b * EB * 1e6 + pages * x8.read_uJ(1, "x"), knob=np.nan))
    return rows


def main():
    jobs = [("MITDB", r) for r in pt.records()] + [("SVDB", h.stem) for h in sorted((RD / "svdb").glob("*.hea"))]
    with Pool(JOBS) as pool:
        recs = pool.map(prep, jobs, chunksize=1)
    rows = []
    for ds in ("MITDB", "SVDB"):
        rs = [q for q in recs if q["ds"] == ds]
        for q in rs:
            pop = {}
            for L in LS:
                pb = {}
                for c in (0, 1):
                    ts = [o["banks"][L][c] for o in rs if o["r"] != q["r"] and o["banks"][L][c] is not None]
                    if ts:
                        m = np.mean(ts, axis=0)
                        m = m - m.mean()
                        pb[c] = m / np.linalg.norm(m)
                    else:
                        pb[c] = None
                pop[L] = pb
            rows += evaluate(q, pop)
    df = pd.DataFrame(rows)
    df.to_csv(ROOT / "results" / "X11_rows.csv.gz", index=False)
    report(df)


def report(df):
    L_ = ["# X11 ECG patch: one-strip morphology learning and re-search of the stored log (rules 27d669c)", ""]
    for ds in ("MITDB", "SVDB"):
        d = df[(df.ds == ds) & (df.n_v >= 10) & df.has_probe]
        nrec = d.record.nunique()
        L_ += [f"## {ds}: V analysis on {nrec} records (>= 10 V beats, probe found); pre-probe V beats {int(d[d.method == 'R'].groupby('record').n_v_pre.first().sum())} of {int(d[d.method == 'R'].groupby('record').n_v.first().sum())}", "",
               "| L | method | V Se | V +P | pre-probe V Se | PVC burden err (%p, median) | non-V acc | bytes % raw | energy % of U |", "|---|---|---|---|---|---|---|---|---|"]
        for L in LS + [0]:
            for m in (["F", "T", "R", "Rp"] if L else ["U", "U-lossless"]):
                x = d[(d.L == L) & (d.method == m)]
                if not len(x):
                    continue
                se = x.tp_v.sum() / max(1, x.n_v.sum())
                pp = x.tp_v.sum() / max(1, x.tp_v.sum() + x.fp_v.sum())
                pre = x.tp_v_pre.sum() / max(1, x.n_v_pre.sum())
                burden = (100 * (x.tp_v + x.fp_v - x.n_v).abs() / x.n_beats).median()
                nva = x.nonv_ok.sum() / max(1, x.n_nonv.sum())
                bp = 100 * x.bytes.sum() / x.raw_bytes.sum()
                u = df[(df.ds == ds) & (df.method == "U") & df.record.isin(x.record)].energy_uJ.sum()
                L_.append(f"| {L or '-'} | {m} | {se:.3f} | {pp:.3f} | {pre:.3f} | {burden:.2f} | {nva:.3f} | {bp:.2f} | {100 * x.energy_uJ.sum() / u:.1f} |")
        L_.append("")
        # own vs population bank, per-record CI (L = 16)
        for L in LS:
            a = d[(d.L == L) & (d.method == "R")].set_index("record")
            b = d[(d.L == L) & (d.method == "Rp")].set_index("record")
            sa = (a.tp_v / a.n_v.clip(lower=1))
            sb = (b.tp_v / b.n_v.clip(lower=1))
            pa = a.tp_v / (a.tp_v + a.fp_v).clip(lower=1)
            pb = b.tp_v / (b.tp_v + b.fp_v).clip(lower=1)
            L_.append(f"- L={L}: own bank V Se {sa.mean():.3f} {tuple(round(v, 3) for v in XR.boot_ci(sa))} vs population {sb.mean():.3f} {tuple(round(v, 3) for v in XR.boot_ci(sb))}; "
                      f"+P {pa.mean():.3f} {tuple(round(v, 3) for v in XR.boot_ci(pa))} vs {pb.mean():.3f} {tuple(round(v, 3) for v in XR.boot_ci(pb))}")
        L_.append("")
    txt = "\n".join(L_) + "\n"
    (ROOT / "results" / "X11_report.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
