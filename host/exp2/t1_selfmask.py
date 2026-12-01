"""T1: numerical checks of the start-state propositions (paper Section "Analysis"; notes tmp/me/paper/1201-theory.md).
Synthetic signals with the evaluation's own detector code and its one-sided rule (z > k opens an event). Revised after
the J7 methods review so that the checks can fail: sampled kappa, 0.01 grid, onset and T_s sweep, unipolar events,
an event in page j-1 (masker) and an event spanning pages j-1 and j.

    cd host && python3 -P exp2/t1_selfmask.py   # -> results/T1_selfmask.md
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))

import math

import numpy as np

import dets as D  # noqa: E402
from x52 import ROOT  # noqa: E402

P = 2048
C = math.sqrt(math.pi / 2)
TONE = np.sin(2 * np.pi * np.arange(P * 2) / 8)
KAPPA = float(np.abs(TONE[:8]).mean())          # 0.604 for 8 samples per cycle
DET = {"SF": D.d2_running, "PL": D.per_page(D.d2_running_pageinit), "BW": D.per_page(D.d2_running_revstart),
       "L1": D.lookback(D.d2_running_pagestart, 1), "L2": D.lookback(D.d2_running_pagestart, 2)}


def frac(f, y, a, b, k, Tb, Ts):
    z = f(y, Tb=Tb, Ts=Ts)[0]
    return float((z[a:b] > k).mean())


def first_miss(f, k, Tb, Ts, onset, shape, grid, seed=2):
    rng = np.random.default_rng(seed)
    for rho in grid:
        n = int(round(rho * P))
        if onset + n > P:
            return None
        y = rng.normal(0, 1, 3 * P)
        a = 2 * P + onset
        y[a:a + n] += 1e4 * shape[:n]
        if frac(f, y, a, a + n, k, Tb, Ts) == 0.0:
            return float(rho)
    return None


def part_a():
    grid = np.round(np.arange(0.05, 0.996, 0.01), 2)
    L = ["## (a) Self-masking share: first share (0.01 grid) at which no sample of a burst 10^4 x noise exceeds the threshold",
         f"Tone with 8 samples per cycle (kappa = {KAPPA:.3f}); predicted sufficient share rho*(n) = 1 / (k C kappa (1 - 1/Ts)^n) "
         "at the event's first sample n_on (lower value) and last sample n_e (upper value, sufficient for every sample); Tb = 128.", "",
         "| k | Ts | onset | predicted rho* at n_on (sufficient at n_e) | PL | BW | L1 | L2 | SF |", "|---|---|---|---|---|---|---|---|---|"]
    for k in (2.0, 3.0, 4.0):
        for Ts, onset in ((8192, 100), (2048, 100), (2048, 600), (512, 100), (512, 600)):
            lo = 1 / (k * C * KAPPA * (1 - 1 / Ts) ** onset)
            row = [first_miss(f, k, 128, Ts, onset, TONE, grid) for f in DET.values()]
            hi = next((r for r in grid if k * C * r * KAPPA * (1 - 1 / Ts) ** (onset + r * P) > 1), None)
            L.append(f"| {k:.0f} | {Ts} | {onset} | {lo:.3f} ({hi if hi is not None else 'none <= 1'}) | " +
                     " | ".join("-" if r is None else f"{r:.2f}" for r in row[1:3]) + " | " +
                     " | ".join("-" if r is None else f"{r:.2f}" for r in row[3:]) + " | " + ("-" if row[0] is None else f"{row[0]:.2f}") + " |")
    L += ["", "Other shapes (k = 3, Ts = 8192, onset 100): first page-local miss vs rho*(n_on) with the shape's own kappa (mean |g| over the event)"]
    t = np.arange(2 * P)
    shapes = {"slow tone (32 samples per cycle)": np.sin(2 * np.pi * t / 32),
              "chirp (4 to 32 samples per cycle)": np.sin(2 * np.pi * np.cumsum(1 / np.linspace(4, 32, 2 * P)))}
    for nm, g in shapes.items():
        kap = float(np.abs(g[:int(0.45 * P)]).mean())
        fm = first_miss(DET["PL"], 3.0, 128, 8192, 100, g, grid)
        L.append(f"- {nm}: kappa {kap:.3f}, rho*(n_on) {1 / (3 * C * kap * (1 - 1 / 8192) ** 100):.3f}, first miss {fm}")
    for nm in ("Hann-windowed tone (window over the event)",):
        res = None
        rng = np.random.default_rng(2)
        for rho in grid:
            n = int(round(rho * P))
            g = np.sin(2 * np.pi * np.arange(n) / 8) * np.hanning(n)
            y = rng.normal(0, 1, 3 * P)
            a = 2 * P + 100
            y[a:a + n] += 1e4 * g
            if frac(DET["PL"], y, a, a + n, 3.0, 128, 8192) == 0.0:
                res = (float(rho), float(np.abs(g).mean()))
                break
        if res:
            L.append(f"- {nm}: first miss {res[0]} (kappa there {res[1]:.3f}, rho*(n_on) {1 / (3 * C * res[1] * (1 - 1 / 8192) ** 100):.3f})")
        else:
            L.append(f"- {nm}: no miss")
    uni = np.abs(TONE)                            # unipolar envelope (nonzero mean): page mean moves with the event
    L += ["", "Unipolar event (|tone|, same kappa), Ts = 8192, onset 100: first miss " +
          "; ".join(f"k = {k:.0f}: PL {first_miss(DET['PL'], k, 128, 8192, 100, uni, grid)}, "
                    f"SF {first_miss(DET['SF'], k, 128, 8192, 100, uni, grid)}" for k in (2.0, 3.0, 4.0)) + "."]
    return L


def part_b():
    """Cases where a causal start fails or where page-local is better (k = 3, Tb = 128, Ts = 8192, 20 draws)."""
    rng = np.random.default_rng(5)
    L = ["", "## (b) Where lookback and the stateful detector are not safe (k = 3, Tb = 128, Ts = 8192; mean over 20 draws)",
         "Fraction of the test burst's samples above threshold.", "",
         "| case | " + " | ".join(DET) + " |", "|---|" + "---|" * len(DET)]
    cases = {
        "test burst only (share 0.05, 128 x) in page j": dict(mask=None),
        "+ masker in page j-1 (share 0.45, 300 x)": dict(mask=(1, 0.45, 300)),
        "+ masker in page j-2 (share 0.45, 300 x)": dict(mask=(2, 0.45, 300)),
        "weaker test burst (16 x) + masker in page j-1 (30 x)": dict(mask=(1, 0.45, 30), A=16),
    }
    for name, c in cases.items():
        acc = {d: [] for d in DET}
        for _ in range(20):
            y = rng.normal(0, 1, 4 * P)
            if c["mask"]:
                pg, sh, amp = c["mask"]
                m0 = (3 - pg) * P + 100
                y[m0:m0 + int(sh * P)] += amp * TONE[:int(sh * P)]
            a = 3 * P + 300
            n = int(0.05 * P)
            y[a:a + n] += c.get("A", 128) * TONE[:n]
            for d, f in DET.items():
                acc[d].append(frac(f, y, a, a + n, 3.0, 128, 8192))
        L.append(f"| {name} | " + " | ".join(f"{np.mean(v):.2f}" for v in acc.values()) + " |")
    # event spanning pages j-1 and j
    acc = {d: [] for d in DET}
    for _ in range(20):
        y = rng.normal(0, 1, 4 * P)
        a = 2 * P + 200
        y[a:a + 3000] += 1e4 * TONE[:3000] if 3000 <= len(TONE) else 0
        for d, f in DET.items():
            acc[d].append(frac(f, y, 3 * P, a + 3000, 3.0, 128, 8192))
    L.append("| event 10^4 x spanning pages j-1 and j (page-j part) | " + " | ".join(f"{np.mean(v):.2f}" for v in acc.values()) + " |")
    return L


def part_c():
    """Contraction of the scale error with Tb close to Ts (the cross term matters), against the bound
    (1 - 1/Ts)^n (|e_s(0)| + Tb / (Ts - Tb) |e_b(0)|) for Tb < Ts."""
    rng = np.random.default_rng(3)
    L = ["", "## (c) Contraction of the scale error after L pages vs the bound (median and maximum of measured / bound over 200 draws)", "",
         "| Tb | Ts | L | median ratio | max ratio (must be <= 1) |", "|---|---|---|---|---|"]
    for Tb, Ts in ((128, 2048), (1024, 2048), (4096, 8192)):
        for Lb in (1, 2):
            r = []
            for _ in range(200):
                y = rng.normal(0, 1, 8 * P) * np.repeat(rng.uniform(0.5, 2.0, 8), P) + np.repeat(rng.normal(0, 3, 8), P)
                j = 7
                zs, rs, _k = D.d2_running(y, Tb=Tb, Ts=Ts)
                lo = (j - Lb) * P
                zl, rl, _k = D.d2_running_pagestart(y[lo:(j + 1) * P], Tb=Tb, Ts=Ts)
                ss, sl = rs / zs / C, rl / zl / C            # mean |y - b| scale (detectors return z and y - b)
                bs, bl = y - rs, y[lo:(j + 1) * P] - rl
                es0, eb0 = abs(sl[0] - ss[lo]), abs(bl[0] - bs[lo])
                n = Lb * P
                bound = (1 - 1 / Ts) ** n * (es0 + Tb / (Ts - Tb) * eb0)
                if bound > 1e-9:
                    r.append(abs(sl[n] - ss[j * P]) / bound)
            L.append(f"| {Tb} | {Ts} | {Lb} | {np.median(r):.3f} | {np.max(r):.3f} |")
    return L


def main():
    txt = "\n".join(["# T1: numerical checks of the start-state propositions (synthetic, 2026-12-01, revised after J7)", ""]
                    + part_a() + part_b() + part_c()) + "\n"
    (ROOT / "results" / "T1_selfmask.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
