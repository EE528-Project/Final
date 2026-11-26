"""X12: ECG patch re-selects, from the whole stored log, beats unlike the patient's normal beats after one
strip; the host classifies the candidate windows (SPEC/experiments.md X12; rules committed in 552f7d7).

    cd host && python exp2/x12.py        # -> results/X12_rows.csv.gz, X12_report.md
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _jobs import JOBS  # noqa: E402  (2 processes max)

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
import pt  # noqa: E402
import trials as T  # noqa: E402
import x2_energy as XE  # noqa: E402
import x8  # noqa: E402
import x11  # noqa: E402

P = 2048
LS = [32, 16, 64]
THETA0 = 0.80
PREM = 0.85
TIME_B = 3
EB = 14.4e-9


def unit_windows(x, centers, L):
    ws = []
    for c in centers:
        w = x11.seg(x, c, L)
        if w is None:
            continue
        nw = np.linalg.norm(w)
        if nw > 0:
            ws.append(w / nw)
    return np.array(ws)


def kmeans_bank(W):
    if len(W) == 0:
        return None
    k = max(1, min(4, len(W) // 5))
    C = W[np.linspace(0, len(W) - 1, k).astype(int)].copy()
    for _ in range(20):
        lab = np.argmax(W @ C.T, axis=1)
        for j in range(k):
            m = W[lab == j]
            if len(m):
                v = m.mean(0)
                v -= v.mean()
                n = np.linalg.norm(v)
                if n > 0:
                    C[j] = v / n
    return C


def maxcorr(x, rpos, bank, L):
    out = np.full(len(rpos), -1.0)
    for i, c in enumerate(rpos):
        w = x11.seg(x, c, L)
        if w is None:
            continue
        nw = np.linalg.norm(w)
        if nw > 0 and bank is not None:
            out[i] = float(np.max(bank @ (w / nw)))
    return out


def premature(rpos):
    rr = np.diff(rpos, prepend=rpos[0] - (rpos[1] - rpos[0] if len(rpos) > 1 else 1))
    out = np.zeros(len(rpos), bool)
    for i in range(len(rpos)):
        prev = rr[max(0, i - 8):i]
        if len(prev) >= 3:
            out[i] = rr[i] / prev.mean() < PREM
    return out


def run(args):
    ds, r = args
    q = x11.prep((ds, r))
    x, tb, tc, rpos, n, fs = q["x"], q["tb"], q["tc"], q["rpos"], q["n"], q["fs"]
    strip, tp = q["strip"], q["tp"]
    idx = x11.pair(rpos, tb, q["tol"])
    ok = idx >= 0
    cal = tb < strip
    t_p = tp[1] if tp else n
    inprobe = (tb >= tp[0]) & (tb < tp[1]) if tp else np.zeros(len(tb), bool)
    prem = premature(rpos)
    W2 = int(round(0.36 * fs))
    win_b = 8 + 2 * W2
    raw_b = 2 * n
    strips_b = 2 * strip * (2 if tp else 1)
    pages = n // P
    rows = []
    for L in LS:
        b0 = kmeans_bank(unit_windows(x, [x11.align(x, t, fs) for t in tb[cal & (tc == 0)]], L))
        c0 = maxcorr(x, rpos, b0, L)
        cand0 = (c0 < THETA0) | prem
        if tp:
            known = cal | inprobe
            b1 = kmeans_bank(unit_windows(x, [x11.align(x, t, fs) for t in tb[known & (tc == 0)]], L))
            vstrip = [x11.align(x, t, fs) for t in tb[known & (tc == 1)]]
            cv = maxcorr(x, np.array(vstrip, np.int64), b1, L) if vstrip else np.array([])
            theta = min(0.98, float(cv.max()) + 0.02) if len(cv) else THETA0
            c1 = maxcorr(x, rpos, b1, L)
            cand1 = (c1 < theta) | prem
            dl = len(b1) * L * 2 + 2
        else:
            theta, cand1, dl = THETA0, cand0, 0
        before = rpos < t_p
        sel = {
            "O": cand0,
            "F": np.where(before, cand0, cand1),
            "R": np.where(before, cand0 | cand1, cand1),
        }
        for m, cs in sel.items():
            got = np.zeros(len(tb), bool)
            got[ok] = cs[idx[ok]]
            v = tc == 1
            pre = tb < t_p
            ncand = int(cs.sum())
            # bytes: beat times once, candidate windows (R: re-search adds only new ones), strips, bank
            byts_ns = TIME_B * len(rpos) + win_b * ncand + (dl if m != "O" else 0)
            byts = byts_ns + (strips_b if m != "O" else 2 * strip)
            reads = pages * (2 if m == "R" else 1)
            e = 8 * byts * EB * 1e6 + reads * x8.read_uJ(1, "P")
            rows.append(dict(ds=ds, record=r, L=L, method=m, has_probe=tp is not None, theta=theta, n_v=int(v.sum()),
                             n_beats=len(tb), v_rec=int(np.sum(got & v)), n_v_pre=int(np.sum(v & pre)),
                             v_rec_pre=int(np.sum(got & v & pre)), cand=ncand,
                             cand_v=int(np.sum(cs[idx[ok]] & (tc[ok] == 1))), bytes_nostrip=byts_ns, bytes=byts,
                             raw_bytes=raw_b, energy_uJ=e))
    bits = sum(XE.rice_bits(np.diff(x[j:j + P], 2)) + 32 for j in range(0, n, P))
    for name, b in (("U", raw_b), ("Lz", bits / 8)):
        rows.append(dict(ds=ds, record=r, L=0, method=name, has_probe=tp is not None, theta=np.nan, n_v=int(tc.sum()),
                         n_beats=len(tb), v_rec=int(tc.sum()), n_v_pre=int(np.sum((tc == 1) & (tb < t_p))),
                         v_rec_pre=int(np.sum((tc == 1) & (tb < t_p))), cand=0, cand_v=0, bytes_nostrip=b, bytes=b,
                         raw_bytes=raw_b, energy_uJ=8 * b * EB * 1e6 + pages * x8.read_uJ(1, "x")))
    return rows


def main():
    jobs = [("MITDB", r) for r in pt.records()] + [("SVDB", h.stem) for h in sorted((RD / "svdb").glob("*.hea"))]
    with Pool(JOBS) as pool:
        out = pool.map(run, jobs, chunksize=1)
    df = pd.DataFrame([r for o in out for r in o])
    df.to_csv(ROOT / "results" / "X12_rows.csv.gz", index=False)
    report(df)


def report(df):
    L_ = ["# X12 retrospective re-selection on an ECG patch (rules 552f7d7)", ""]
    verdict = []
    for ds in ("MITDB", "SVDB"):
        d = df[(df.ds == ds) & (df.n_v >= 10) & df.has_probe]
        L_ += [f"## {ds}: {d.record.nunique()} records, V beats {int(d[d.method == 'U'].n_v.sum())}, before probe {int(d[d.method == 'U'].n_v_pre.sum())}", "",
               "| L | method | V recall | V recall before probe | candidate precision | candidates / beats | bytes % raw (no strips) | bytes % raw (with strips) | energy % of U |",
               "|---|---|---|---|---|---|---|---|---|"]
        u = d[d.method == "U"]
        for L in LS + [0]:
            for m in (["O", "F", "R"] if L else ["U", "Lz"]):
                x = d[(d.L == L) & (d.method == m)]
                if not len(x):
                    continue
                rec = x.v_rec.sum() / x.n_v.sum()
                pre = x.v_rec_pre.sum() / max(1, x.n_v_pre.sum())
                prc = x.cand_v.sum() / max(1, x.cand.sum())
                cb = x.cand.sum() / max(1, x.n_beats.sum())
                L_.append(f"| {L or '-'} | {m} | {rec:.3f} | {pre:.3f} | {prc:.3f} | {cb:.3f} | {100 * x.bytes_nostrip.sum() / x.raw_bytes.sum():.2f} | "
                          f"{100 * x.bytes.sum() / x.raw_bytes.sum():.2f} | {100 * x.energy_uJ.sum() / u.energy_uJ.sum():.1f} |")
        L_.append("")
        R = d[(d.L == 32) & (d.method == "R")]
        F = d[(d.L == 32) & (d.method == "F")]
        r_all = R.v_rec.sum() / R.n_v.sum()
        r_pre = R.v_rec_pre.sum() / max(1, R.n_v_pre.sum())
        f_pre = F.v_rec_pre.sum() / max(1, F.n_v_pre.sum())
        bp = 100 * R.bytes_nostrip.sum() / R.raw_bytes.sum()
        verdict.append(f"- {ds} (L = 32): R V recall {r_all:.3f} (>= 0.95: {'pass' if r_all >= 0.95 else 'fail'}), "
                       f"before probe {r_pre:.3f} vs F {f_pre:.3f} (>= 0.90 and +0.10: {'pass' if r_pre >= 0.90 and r_pre - f_pre >= 0.10 else 'fail'}), "
                       f"bytes {bp:.2f} % raw without strips (<= 5 %: {'pass' if bp <= 5 else 'fail'})")
    L_ += ["## Verdict (criteria 552f7d7)", ""] + verdict
    txt = "\n".join(L_) + "\n"
    (ROOT / "results" / "X12_report.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
