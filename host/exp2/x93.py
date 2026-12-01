"""X93 (SPEC/experiments.md X93, fixed before running): recursive STA/LTA - page-local loss and lookback recovery on the
X55 segments, and the synthetic self-masking check of the generalized Proposition 3 (ARGUMENT 16).

    cd host && python3 -P exp2/x93.py            # synthetic check + trials + report -> results/X93_stalta_generalization.md
    cd host && python3 -P exp2/x93.py --analyse  # report from the saved curves
"""
import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _jobs import JOBS  # noqa: E402  (2 processes max)

import csv
import gzip
from multiprocessing import Pool

import numpy as np
import pandas as pd

import core  # noqa: E402
import dets as D  # noqa: E402
import x52  # noqa: E402
import x55  # noqa: E402
from x52 import P, UNITS, TOL, ROOT, golden, tint  # noqa: E402

EPS = 1e-9
KG = np.round(np.geomspace(1.25, 8.0, 20), 4)
STRUCTS = [(tb, ta, ts) for tb in (32, 128) for ta in (8, 32) for ts in (512, 2048, 8192)]
DETS = ["S2", "S2w", "SG2"]
NAMES = {"S2": "stateful recursive STA/LTA", "S2w": "page-local (L = 0)", "SG2": "lookback L = 2"}
PAGED = ("S2w", "SG2")
W = 16
CURVES = ROOT / "results" / "X93_curves.csv.gz"
KAPPA = 0.604


def stalta_stream(y, Tb, Ta, Ts, **_):
    """S2: stateful, started from the first block and run on (as D2)."""
    b = D.ema(y, Tb, y[:D.BLK].mean())
    dev = np.abs(y - b)
    a = D.ema(dev, Ta, dev[:D.BLK].mean())
    s = D.ema(dev, Ts, dev[:D.BLK].mean())
    return a / (s + EPS), a


def stalta_start(y, Tb, Ta, Ts, **_):
    """Started from the first page's statistics (b = mean, a = s = mean |y - m|) and run on (02 3.7 with KEEP)."""
    m = y[:P].mean()
    s0 = np.abs(y[:P] - m).mean()
    b = D.ema(y, Tb, m)
    dev = np.abs(y - b)
    a = D.ema(dev, Ta, s0)
    s = D.ema(dev, Ts, s0)
    return a / (s + EPS), a


def paged(fn, L):
    """Page j answered by fn run on pages j-L .. j (L = 0: page-local, 02 3.7)."""
    def g(y, **kw):
        n = (len(y) // P) * P
        zs, ls = [], []
        for st in range(0, n, P):
            lo = max(0, st - L * P)
            z, l = fn(y[lo:st + P], **kw)
            zs.append(z[st - lo:])
            ls.append(l[st - lo:])
        return np.concatenate(zs), np.concatenate(ls)
    return g


FN = {"S2": stalta_stream, "S2w": paged(stalta_start, 0), "SG2": paged(stalta_start, 2)}


def run_trial(tr):
    y = golden.filter_y(tr["x"], tr["h"], 0, len(tr["x"]) // P).astype(float)
    a0 = W * P
    truth = tr["truth"][tr["truth"] >= a0] - a0
    n_s = len(y) - a0
    ideal = core.ideal_bytes(truth, n_s)
    rows = []
    for det in DETS:
        for tb, ta, ts in STRUCTS:
            z, loc = FN[det](y, Tb=tb, Ta=ta, Ts=ts)
            ev = core.events_paged if det in PAGED else core.events
            for k in KG:
                pos = ev(z, loc, k, k, 0, tr["dmerge"])
                pos = pos[pos >= a0] - a0
                rows.append([W, tr["sig"], tr["tid"], tr["group"], det, f"{det}(Tb={tb},Ta={ta},Ts={ts})", float(k),
                             len(truth), len(pos), core.match(pos, truth, TOL), core.match(pos, truth, 64),
                             core.nbytes(pos, n_s), ideal, n_s])
    return rows


def run():
    trs = [t for u in UNITS for t in x55.unit_trials(u)]
    with Pool(JOBS) as pool:
        out = pool.map(run_trial, trs, chunksize=1)
    with gzip.open(CURVES, "wt", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(x52.COLS)
        for r in out:
            w.writerows(r)


def synthetic():
    """Generalized Proposition 3: first missed share of a tone burst (1e4 x noise, 8 samples per cycle) for page-local
    STA/LTA against rho*(n_on) = 1 / (k kappa (1 - 1/Ts)^n_on)."""
    rng = np.random.default_rng(9300)
    out = []
    for k in (2, 3, 4):
        for ts in (2048, 8192):
            for n_on in (100, 600):
                pred = 1.0 / (k * KAPPA * (1 - 1 / ts) ** n_on)
                first = None
                for rho in np.round(np.arange(0.005, 1.0001, 0.005), 3):
                    ln = int(round(rho * P))
                    if n_on + ln > P:
                        break
                    w = rng.standard_normal(P)
                    t = np.arange(ln)
                    y = w.copy()
                    y[n_on:n_on + ln] += 1e4 * np.sin(2 * np.pi * t / 8 + np.pi / 8)
                    z, _ = stalta_start(y, Tb=128, Ta=32, Ts=ts)
                    if not (z[n_on:n_on + ln] > k).any():
                        first = rho
                        break
                fits = (1 - n_on / P)
                if pred > fits:
                    ok = first is None
                else:
                    ok = first is not None and abs(first - pred) <= 0.02
                out.append(dict(k=k, Ts=ts, n_on=n_on, pred=pred, first=first, ok=ok))
    return out


def analyse():
    df = pd.read_csv(CURVES, dtype={"group": str})
    G = x52.group_pooled(df[df.W == W])
    rec = {d: x55.held_out(G, d, x55.budget) for d in DETS}
    return {d: np.array([np.nan if rec[d][g] is None else rec[d][g].recall for g in UNITS]) for d in DETS}, rec


def main():
    syn = synthetic()
    if "--analyse" not in _s.argv:
        run()
    rb, rec = analyse()
    L = ["# X93: recursive STA/LTA - page-local loss, lookback recovery, synthetic self-masking (2026-12-02)", "",
         "X55's 360 segments (BirdVox, six units; same dataset: a generalization across detectors, not across data), same "
         "front-end, +-1,200-sample matching, 1,200-sample merging, scoring from page 16, held-out knob at a budget of 10 x the "
         f"true-event bytes. Structures Tb in (32, 128), Ta in (8, 32), Ts in (512, 2048, 8192); k in {KG.min()}..{KG.max()} "
         "(20, geometric).", "", "| detector | held-out recall per unit | mean | difference to stateful (95 % t) |",
         "|---|---|---|---|"]
    feas = np.nanmean(rb["S2"]) >= 0.3
    dec = {}
    for d in DETS:
        v = rb[d]
        line = f"| {NAMES[d]} | " + ", ".join(f"{x:.2f}" for x in v) + f" | {np.nanmean(v):.3f} |"
        if d != "S2":
            m, lo, hi, n = tint(v - rb["S2"])
            line += f" {m:+.3f} ({lo:+.3f} to {hi:+.3f}) |"
            dec[d] = (m, lo, hi)
        else:
            line += " - |"
        L.append(line)
    L += ["", "Selected structures (held-out, per unit): " + "; ".join(
        f"{d}: " + ", ".join(sorted({rec[d][g].struct for g in UNITS if rec[d][g] is not None})) for d in DETS), ""]
    L.append("## Judgement (fixed in SPEC/experiments.md X93)")
    L.append("")
    L.append(f"- feasibility (stateful mean recall >= 0.3): **{'feasible' if feas else 'not testable'}** "
             f"({np.nanmean(rb['S2']):.3f})")
    if feas:
        m, lo, hi = dec["S2w"]
        g1 = "cost confirmed" if hi < 0 else ("no cost (within 0.03)" if lo > -0.03 else "inconclusive")
        m2, lo2, hi2 = dec["SG2"]
        g2 = "equivalent (margin 0.05)" if (lo2 > -0.05 and hi2 < 0.05) else "equivalence not shown"
        L.append(f"- G-1 page-local cost: {m:+.3f} ({lo:+.3f} to {hi:+.3f}) -> **{g1}**")
        L.append(f"- G-2 lookback L = 2: {m2:+.3f} ({lo2:+.3f} to {hi2:+.3f}) -> **{g2}**")
    nok = sum(r["ok"] for r in syn)
    L += ["", "## Synthetic check (generalized Proposition 3; page-local, Tb = 128, Ta = 32, kappa = 0.604)", "",
          "| k | Ts | onset | predicted rho* | first missed share | agrees |", "|---|---|---|---|---|---|"]
    for r in syn:
        L.append(f"| {r['k']} | {r['Ts']} | {r['n_on']} | {r['pred']:.3f} | "
                 f"{'never' if r['first'] is None else r['first']} | {'yes' if r['ok'] else 'no'} |")
    L += ["", f"Agreement in {nok} of {len(syn)} combinations (prediction: at least 10)."]
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X93_stalta_generalization.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
