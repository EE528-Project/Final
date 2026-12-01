"""T1: numerical check of the start-state propositions (tmp/me/paper/1201-theory.md, paper Section "Analysis").
Not an experiment: synthetic signals that check derived bounds with the evaluation's own detector code.

  (a) self-masking threshold: as the event amplitude grows, a page-local (or backward-pass) start misses an event
      whose share of the page exceeds rho* = 1 / (k C kappa); a causal start (lookback L >= 1, stateful) never does
  (b) finite-SNR table: fraction of event samples above threshold vs share and amplitude
  (c) contraction: lookback-L state error at page j versus the bound (1 - 1/T)^(L P) times the start error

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
KAPPA = 2 / math.pi          # mean |g| / max |g| for a sinusoid
DET = {"stateful": D.d2_running, "page-local": D.per_page(D.d2_running_pageinit),
       "backward start": D.per_page(D.d2_running_revstart),
       "lookback L=1": D.lookback(D.d2_running_pagestart, 1), "lookback L=2": D.lookback(D.d2_running_pagestart, 2)}


def burst(rng, A, rho, te=100, pages=3):
    y = rng.normal(0, 1, pages * P)
    n = min(int(rho * P), P - te)
    a = (pages - 1) * P + te
    y[a:a + n] += A * np.sin(2 * np.pi * np.arange(n) / 8)
    return y, a, a + n


def part_a():
    rng = np.random.default_rng(2)
    L = ["## (a) Self-masking threshold (amplitude 1e4 x noise, Tb = 128, Ts = 8192, event 100 samples after the page start)", "",
         "| k | predicted rho* = 1/(k C kappa) | first missed share, page-local | first missed share, backward start | lookback L=1, L=2 and stateful miss any? |",
         "|---|---|---|---|---|"]
    grid = np.round(np.arange(0.10, 0.951, 0.05), 2)
    for k in (2.0, 3.0, 4.0):
        miss = {d: None for d in DET}
        for rho in grid:
            y, a, b = burst(rng, 1e4, rho)
            for d, f in DET.items():
                z = f(y, Tb=128, Ts=8192)[0]
                if miss[d] is None and not (np.abs(z[a:b]) >= k).any():
                    miss[d] = rho
        causal = any(miss[d] is not None for d in ("stateful", "lookback L=1", "lookback L=2"))
        L.append(f"| {k:.0f} | {1 / (k * C * KAPPA):.3f} | {miss['page-local']} | {miss['backward start']} | {'yes' if causal else 'no'} |")
    return L


def part_b():
    rng = np.random.default_rng(1)
    L = ["", "## (b) Fraction of event samples above threshold (k = 3, Tb = 128, Ts = 2048)", "",
         "| share rho | amplitude / noise | " + " | ".join(DET) + " |", "|---|---|" + "---|" * len(DET)]
    for rho in (0.05, 0.1, 0.2, 0.3, 0.45, 0.7):
        for A in (4, 8, 32, 128):
            y, a, b = burst(rng, A, rho)
            row = [f"{(np.abs(f(y, Tb=128, Ts=2048)[0][a:b]) >= 3).mean():.2f}" for f in DET.values()]
            L.append(f"| {rho} | {A} | " + " | ".join(row) + " |")
    return L


def part_c():
    """Scale-state error of lookback L at the start of page j relative to the stateful detector, against the bound."""
    rng = np.random.default_rng(3)
    L = ["", "## (c) Contraction: |scale error| at the start of page j, lookback L vs bound (1 - 1/Ts)^(L P) x error at page j - L",
         "", "| Ts | L | measured ratio (median of 200 draws) | bound |", "|---|---|---|---|"]
    for Ts in (512, 2048, 8192):
        for Lb in (1, 2):
            r = []
            for _ in range(200):
                y = rng.normal(0, 1, 8 * P) * np.repeat(rng.uniform(0.5, 2.0, 8), P)   # background level changes per page
                j = 7
                zs, rs, _k = D.d2_running(y, Tb=128, Ts=Ts)
                lo = (j - Lb) * P
                zl, rl, _k = D.d2_running_pagestart(y[lo:(j + 1) * P], Tb=128, Ts=Ts)
                ss, sl = rs / zs, rl / zl              # the detectors return (z, y - b): scale = (y - b) / z
                e0 = abs(sl[0] - ss[lo])
                e1 = abs(sl[Lb * P] - ss[j * P])
                if e0 > 1e-6:
                    r.append(e1 / e0)
            L.append(f"| {Ts} | {Lb} | {np.median(r):.3f} | {(1 - 1 / Ts) ** (Lb * P):.3f} |")
    return L


def main():
    txt = "\n".join(["# T1: numerical check of the start-state propositions (synthetic, 2026-12-01)", ""] + part_a() + part_b() + part_c()) + "\n"
    (ROOT / "results" / "T1_selfmask.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
