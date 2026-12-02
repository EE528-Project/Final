"""X82 (SPEC/experiments.md X82, confirmatory, conditional): is the page-local loss on battery-recorder units outside
BirdVox caused by the events inside the page statistics? Call-located (M) vs matched random (Mr) masking of the page
statistics on the X75 units with a page-local loss; conditional miss against the page-scoped stateful detector.

    cd host && python3 -P exp2/x82.py   # -> results/X82_mechanism_x75.md
    cd host && python3 -P exp2/x82.py --regbox   # registered SoundTrap box [onset, onset + 10 s] (12/2 deviation fix)
                                                 # -> results/X82_mechanism_x75_regbox.md, X82_calls_regbox.csv
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _jobs import JOBS  # noqa: E402  (2 processes max)

import math
from multiprocessing import Pool

import numpy as np
import pandas as pd
import scipy.signal

import core  # noqa: E402
import dets as D  # noqa: E402
import x52  # noqa: E402
import x75  # noqa: E402
import x79  # noqa: E402
from x52 import P, ROOT, golden  # noqa: E402

C = math.sqrt(math.pi / 2)
UNITS = ["CINMS-B_18", "DCPP-A_01", "MB01_02"]
STARTS = ["PL", "M", "Mr", "L2"]
SSB_LEN = 10.0     # assumed B-call box length (s) for onset-only labels
REGBOX = "--regbox" in _s.argv   # True: box [onset, onset + 10 s] as registered; False: original run's [onset - 5 s, onset + 5 s]
SUF = "_regbox" if REGBOX else ""


def run_from(yp, Tb, Ts, b0, s0):
    b = D.ema(yp, Tb, b0)
    s = D.ema(np.abs(yp - b), Ts, s0) * C + D.EPS
    return (yp - b) / s, yp - b


def boxes(u, s0, seglen_ms, fw):
    lab, dur = x75.labels(u)
    if x75.UNITS[u][0] == "ssb":
        st = lab if REGBOX else lab - np.timedelta64(5000, "ms")
        d = np.full(len(lab), SSB_LEN)
    else:
        st = lab - (np.nan_to_num(dur) * 500).astype("timedelta64[ms]")
        d = np.nan_to_num(dur)
    sel = (lab >= s0) & (lab < s0 + seglen_ms)
    out = []
    for t, c, dd in zip(st[sel], lab[sel], d[sel]):
        a = int(round((t - s0) / np.timedelta64(1, "ms") * fw / 1000))
        n = int(round(dd * fw))
        m = int(round(0.1 * n))
        cc = int(round((c - s0) / np.timedelta64(1, "ms") * fw / 1000))
        out.append((a - m, a + n + m, cc))
    return out


def random_mask(nsamp, iv, rng):
    orig = np.zeros(nsamp, bool)
    for lo, hi in iv:
        orig[max(0, lo):min(nsamp, hi)] = True
    out = np.zeros(nsamp, bool)
    for lo, hi in iv:
        lo, hi = max(0, lo), min(nsamp, hi)
        if hi <= lo:
            continue
        pg = lo // P
        Lm = min(hi - lo, P)
        starts = np.arange(pg * P, pg * P + P - Lm + 1)
        cs = np.concatenate(([0], np.cumsum(orig[pg * P:pg * P + P])))
        ov = cs[starts - pg * P + Lm] - cs[starts - pg * P]
        cand = starts[ov == ov.min()]
        a = int(rng.choice(cand))
        out[a:a + Lm] = True
    return out


def work(task):
    u, items, cfg = task
    fw, band = x75.KIND[x75.UNITS[u][0]]
    h = list(x52.stress.quantize(scipy.signal.firwin(16, band, pass_zero=False, fs=fw)))
    Tb, Ts, k = cfg
    seglen = np.timedelta64(int(round(x75.L * 1000 / fw)), "ms")
    rows = []
    for idx, f, kk, s0 in items:
        s0 = np.datetime64(s0, "ms")
        bx = boxes(u, s0, seglen, fw)
        truth = np.array([c for _, _, c in bx if x75.A0 <= c < x75.L], np.int64)
        if len(truth) == 0:
            continue
        x = x75.read_seg(u, _p.Path(f), kk)
        y = golden.filter_y(x, h, 0, len(x) // P).astype(float)
        n = len(y)
        bs = D.ema(y, Tb, y[:D.BLK].mean())
        zS = (y - bs) / (D.ema(np.abs(y - bs), Ts, np.abs(y - bs)[:D.BLK].mean()) * C + D.EPS)
        iv = [(a, b) for a, b, _ in bx]
        mask = np.zeros(n, bool)
        for a, b in iv:
            mask[max(0, a):min(n, b)] = True
        mr = random_mask(n, iv, np.random.default_rng(8200 + idx))

        def det(z, r):
            zz, rr = z.copy(), r.copy()
            zz[:x75.A0] = 0
            ev = core.events_paged(zz, rr, k, k, 0, x75.DMERGE)
            ev = ev[ev >= x75.A0]
            if ev.size == 0:
                return np.zeros(len(truth), bool)
            return np.array([np.abs(ev - t).min() <= x75.TOL for t in truth])

        found = {"D2p": det(zS, y - bs)}
        for st in STARTS:
            z = np.zeros(n)
            r = np.zeros(n)
            for j in range(x75.NPG):
                a, e = j * P, (j + 1) * P
                yp = y[a:e]
                if st == "L2":
                    if j < 2:
                        continue
                    zl, rl, _ = D.d2_running_pagestart(y[(j - 2) * P:e], Tb=Tb, Ts=Ts)
                    z[a:e], r[a:e] = zl[2 * P:], rl[2 * P:]
                    continue
                if st == "PL":
                    use = np.ones(P, bool)
                else:
                    use = ~(mask if st == "M" else mr)[a:e]
                v = yp[use]
                if len(v) < 256 and j > 0:
                    pm = ~(mask if st == "M" else mr)[a - P:a]
                    v = np.concatenate([y[a - P:a][pm], v])
                if len(v) < 256:
                    v = yp
                m = v.mean()
                z[a:e], r[a:e] = run_from(yp, Tb, Ts, m, np.abs(v - m).mean())
            found[st] = det(z, r)
        for ci in range(len(truth)):
            rows.append([u, idx] + [int(found[s_][ci]) for s_ in ["D2p"] + STARTS])
    return rows


def main():
    df = pd.concat([pd.read_csv(f) for f in sorted((ROOT / "results").glob("X75_sums_*.csv.gz"))])
    T = []
    cfgs = {}
    for u in UNITS:
        x75.UNITS = {**x75.UNITS}
        cfgs[u] = x79.chosen(df, u, "D2p")
        segs = x75.segments(u)
        items = [(i, str(f), k, str(s0)) for i, (f, k, s0) in enumerate(segs)]
        T += [(u, items[i:i + 24], cfgs[u]) for i in range(0, len(items), 24)]
    with Pool(JOBS) as pool:
        rows = [r for o in pool.imap_unordered(work, T) for r in o]
    R = pd.DataFrame(rows, columns=["unit", "seg", "D2p"] + STARTS)
    R.to_csv(ROOT / "results" / f"X82_calls{SUF}.csv", index=False)
    F = R[R.D2p == 1]
    miss = {u: {s_: 1 - F[F.unit == u][s_].mean() for s_ in STARTS} for u in UNITS}
    allneg = all(miss[u]["M"] < miss[u]["Mr"] for u in UNITS)
    segs = F[["unit", "seg"]].drop_duplicates().values.tolist()
    g = {tuple(k): v for k, v in F.groupby(["unit", "seg"])}
    rng = np.random.default_rng(82)
    diffs = []
    for _ in range(10000):
        pick = [g[tuple(segs[i])] for i in rng.integers(0, len(segs), len(segs))]
        b = pd.concat(pick)
        diffs.append((1 - b.Mr).mean() - (1 - b.M).mean())
    d = (1 - F.Mr).mean() - (1 - F.M).mean()
    lo, hi = np.percentile(diffs, [2.5, 97.5])
    k1 = ("supported: the loss on these battery-recorder units is caused by the events in the page statistics"
          if allneg and lo > 0 else "opposite" if hi < 0 else "inconclusive")
    k2 = (1 - F.Mr).mean() - (1 - F.PL).mean()
    L = ["# X82: mechanism outside BirdVox, call-located vs random masking on the X75 loss units (2026-12-01, confirmatory, conditional)", "",
         f"Units: {', '.join(UNITS)}; D2p-found calls: {len(F)} (of {len(R)} labelled). Configurations (Tb, Ts, k): " +
         "; ".join(f"{u} {cfgs[u]}" for u in UNITS), "",
         "| unit | calls | PL | M (call mask) | Mr (random mask) | L2 |", "|---|---|---|---|---|---|"]
    for u in UNITS:
        L.append(f"| {u} | {int((F.unit == u).sum())} | " + " | ".join(f"{miss[u][s_]:.3f}" for s_ in STARTS) + " |")
    L += ["", f"**K1′:** miss(Mr) − miss(M) pooled = {d:+.3f} (segment bootstrap 95 % {lo:+.3f} to {hi:+.3f}); M < Mr in all units: {allneg} -> **{k1}**",
          f"K2′ (report): miss(Mr) − miss(PL) = {k2:+.3f} -> {'random masking has no effect (margin 0.05)' if abs(k2) <= 0.05 else 'not within 0.05'}"]
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / f"X82_mechanism_x75{SUF}.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
