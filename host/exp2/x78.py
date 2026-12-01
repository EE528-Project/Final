"""X78 (SPEC/experiments.md X78, exploratory, fixed before computing): the contraction bound (paper eq. contract) as a
prediction of per-page decision disagreements between page-local / lookback starts and the stateful detector on BirdVox.

    cd host && python3 -P exp2/x78.py   # -> results/X78_bound_vs_birdvox.md
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _jobs import JOBS  # noqa: E402  (2 processes max)

import math
from multiprocessing import Pool

import numpy as np
import scipy.stats

import dets as D  # noqa: E402
import x62  # noqa: E402
from x52 import P, ROOT, UNITS, golden  # noqa: E402

C = math.sqrt(math.pi / 2)
K = 3.0
SETS = [(a, b) for a in (32, 128, 512) for b in (512, 2048, 8192)]
NSEG = 50
PAGES = range(16, 64)


def bound_es(n, es0, eb0, Tb, Ts):
    if Tb < Ts:
        return (1 - 1 / Ts) ** n * (es0 + Tb / (Ts - Tb) * eb0)
    T = max(Tb, Ts)
    return (1 - 1 / Ts) ** n * es0 + (n / Ts) * (1 - 1 / T) ** n * eb0


def trial(tr):
    y = golden.filter_y(tr["x"], tr["h"], 0, len(tr["x"]) // P).astype(float)
    near = np.zeros(len(y), bool)
    for t in tr["truth"]:
        near[max(0, t - 64):t + 65] = True
    out = []
    for Tb, Ts in SETS:
        bs = D.ema(y, Tb, y[:D.BLK].mean())
        dev = np.abs(y - bs)
        ss = D.ema(dev, Ts, dev[:D.BLK].mean())
        dec_s = (y - bs) > K * (C * ss + D.EPS)
        marg = np.abs(y - bs - K * (C * ss + D.EPS))
        for L in (0, 1, 2):
            e0s = []
            for j in PAGES:
                a0 = (j - L) * P
                seg0 = y[a0:a0 + P]
                m0 = seg0.mean()
                e0s.append((abs(m0 - bs[a0 - 1]), abs(np.abs(seg0 - m0).mean() - ss[a0 - 1])))
            ebc, esc = np.median([e[0] for e in e0s]), np.median([e[1] for e in e0s])
            for j in PAGES:
                a0 = (j - L) * P
                seg = y[a0:(j + 1) * P]
                m = seg[:P].mean()
                s0 = np.abs(seg[:P] - m).mean()
                b = D.ema(seg, Tb, m)
                s = D.ema(np.abs(seg - b), Ts, s0)
                eb0, es0 = abs(m - bs[a0 - 1]), abs(s0 - ss[a0 - 1])
                n = np.arange(L * P + 1, (L + 1) * P + 1)
                delta = (1 - 1 / Tb) ** n * eb0 + K * C * bound_es(n, es0, eb0, Tb, Ts)
                pj = slice(j * P, (j + 1) * P)
                dec = (seg[L * P:] - b[L * P:]) > K * (C * s[L * P:] + D.EPS)
                dis = dec != dec_s[pj]
                pred = marg[pj] <= delta
                dconst = (1 - 1 / Tb) ** n * ebc + K * C * bound_es(n, esc, ebc, Tb, Ts)
                null_c = (marg[pj] <= dconst).mean()                       # same bound, constant start error
                null_d = (marg[pj] <= 0.05 * K * C * ss[pj]).mean()        # margin density only
                nr = near[pj]
                out.append((Tb, Ts, L, dis.mean(), pred.mean(), bool((dis & ~pred).any()),
                            dis[nr].mean() if nr.any() else np.nan, pred[nr].mean() if nr.any() else np.nan, null_c, null_d))
    return out


def main():
    trs = []
    for u in UNITS:
        trs += x62.unit_trials(u)[:NSEG]
    with Pool(JOBS) as pool:
        rows = [r for o in pool.imap_unordered(trial, trs, chunksize=4) for r in o]
    A = np.array(rows, dtype=float)
    Lr = ["# X78: contraction bound vs decision disagreements on BirdVox (2026-12-01, exploratory)", "",
          f"{len(trs)} segments (50 per unit), pages 16-63, k = 3. Observed: fraction of a page's samples whose decision differs from the "
          "stateful detector. Predicted bound: fraction whose stateful margin lies within the eq. contract bound built from the measured "
          "start error of page j-L.", "",
          f"Pages where an observed disagreement lies outside the bound: {int(A[:, 5].sum())} of {len(A)} (must be 0).", "",
          "| Tb | Ts | L | observed (all) | bound (all) | Spearman page-level | Spearman, constant start error | Spearman, margin density only | observed (near calls) | bound (near calls) |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for Tb, Ts in SETS:
        for L in (0, 1, 2):
            q = A[(A[:, 0] == Tb) & (A[:, 1] == Ts) & (A[:, 2] == L)]
            sp = lambda c: scipy.stats.spearmanr(q[:, c], q[:, 3])[0] if q[:, 3].std() > 0 and q[:, c].std() > 0 else np.nan
            rho, rc, rd = sp(4), sp(8), sp(9)
            Lr.append(f"| {Tb} | {Ts} | {L} | {q[:, 3].mean():.4f} | {q[:, 4].mean():.4f} | {rho:+.2f} | {rc:+.2f} | {rd:+.2f} | "
                      f"{np.nanmean(q[:, 6]):.4f} | {np.nanmean(q[:, 7]):.4f} |")
    Lr += ["", "Mean over the nine settings (observed / bound): " + "; ".join(
        f"L = {L}: {A[A[:, 2] == L][:, 3].mean():.4f} / {A[A[:, 2] == L][:, 4].mean():.4f}" for L in (0, 1, 2))]
    txt = "\n".join(Lr) + "\n"
    (ROOT / "results" / "X78_bound_vs_birdvox.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
