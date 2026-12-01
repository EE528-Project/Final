"""X91 (SPEC/experiments.md X91, fixed before running): chance baseline for the X55 operating point.

    cd host && python3 -P exp2/x91_chance.py   # -> results/X91_chance_baseline.md
"""
import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))

import itertools

import numpy as np
import pandas as pd
from scipy import stats

import core  # noqa: E402
import x52  # noqa: E402
import x55  # noqa: E402
from x52 import P, FS, UNITS, NPG, TOL, BV, ROOT  # noqa: E402

W = 16
B = 1000
DETS = ["D2", "R2w", "G2", "D2p", "G1", "RB", "RBh"]


def truths():
    """trial id -> truth positions (samples from the segment start), as x55.unit_trials computes them."""
    out = {}
    n = NPG * P
    for u in UNITS:
        ann = pd.read_csv(BV / f"BirdVox-full-night_csv-annotations_unit{u}.csv", skipinitialspace=True)
        t_ann = ann.iloc[:, 0].to_numpy(float)
        f = BV / f"BirdVox-full-night_flac-audio_unit{u}.flac"
        nseg = int(x52.duration(f) * FS) // n
        used = set(np.random.default_rng(5200 + int(u)).choice(nseg, x52.NTR, replace=False).tolist())
        cand = np.array(sorted(set(range(nseg)) - used))
        idx = np.sort(np.random.default_rng(5500 + int(u)).choice(cand, x52.NTR, replace=False))
        for i in idx:
            t0 = i * n / FS
            tr = np.rint((t_ann[(t_ann >= t0) & (t_ann < t0 + n / FS)] - t0) * FS).astype(np.int64)
            out[f"unit{u}:{int(i)}"] = np.sort(tr[(tr >= 0) & (tr < n)])
    return out


def tint(v):
    v = np.asarray(v, float)
    hw = stats.t.ppf(0.975, len(v) - 1) * v.std(ddof=1) / np.sqrt(len(v))
    return v.mean(), v.mean() - hw, v.mean() + hw


def signflip(v):
    v = np.asarray(v, float)
    obs = abs(v.mean())
    c = [abs(np.mean(v * np.array(s))) >= obs - 1e-12 for s in itertools.product((1, -1), repeat=len(v))]
    return float(np.mean(c))


def main():
    df = pd.read_csv(x55.CURVES, dtype={"group": str})
    df = df[df.W == W]
    T = truths()
    a0 = W * P
    # validity: recomputed truth counts equal the curve's n_truth
    nt = df.drop_duplicates("trial").set_index("trial").n_truth
    bad = [t for t, k in nt.items() if int((T[t] >= a0).sum()) != int(k)]
    if bad:
        raise SystemExit(f"truth counts differ on {len(bad)} trials, e.g. {bad[:3]}: analysis stopped (X91 rule)")
    G = x52.group_pooled(df)
    rng = np.random.default_rng(9100)
    res = {}
    for d in DETS:
        sel = x55.held_out(G, d, x55.budget)
        for g in UNITS:
            row = sel[g]
            if row is None:
                res[(d, g)] = None
                continue
            tr = df[(df.det == d) & (df.group == g) & (df.struct == row.struct) & (df.knob == row.knob)]
            obs_tp, obs_m, nt_sum = tr.tp.sum(), tr.M.sum(), tr.n_truth.sum()
            tps = np.zeros(B)
            for t in tr.itertuples():
                truth = T[t.trial][T[t.trial] >= a0] - a0
                if len(truth) == 0 or t.M == 0:
                    continue
                for b in range(B):
                    pos = np.sort(rng.integers(0, t.n, size=int(t.M)))
                    tps[b] += core.match(pos, truth, TOL)
            res[(d, g)] = dict(rec=obs_tp / max(nt_sum, 1), prec=obs_tp / max(obs_m, 1),
                               crec=tps.mean() / max(nt_sum, 1), cprec=tps.mean() / max(obs_m, 1),
                               c95=np.quantile(tps, 0.95) / max(nt_sum, 1), m=int(obs_m), nt=int(nt_sum))
    L = ["# X91: chance baseline for the X55 operating point (2026-12-01)", "",
         f"X55 curves, scoring from page {W}, held-out knob at a budget of 10 x the true-event bytes (X55 selection). Chance: the "
         f"selected knob's per-trial event counts placed uniformly at random in the scored window, same matching (+-{TOL} samples), "
         f"{B} repetitions. Truth recomputed from the annotations; counts equal the curves' n_truth on every trial.", "",
         "| detector | unit | events | calls | recall | chance recall (95 % quantile) | precision | chance precision |",
         "|---|---|---|---|---|---|---|---|"]
    for d in DETS:
        for g in UNITS:
            r = res[(d, g)]
            if r:
                L.append(f"| {d} | {g} | {r['m']} | {r['nt']} | {r['rec']:.3f} | {r['crec']:.3f} ({r['c95']:.3f}) | "
                         f"{r['prec']:.3f} | {r['cprec']:.3f} |")
    L += ["", "## Judgement (fixed in SPEC/experiments.md X91; 6 units, 95 % t, exact sign-flip p)", ""]

    def diff(fn):
        v = [fn(g) for g in UNITS]
        return np.array(v, float)
    out = {}
    for name, d in (("A1 stateful (D2)", "D2"), ("A2 page-local (R2w)", "R2w"), ("G2 (report only)", "G2")):
        v = diff(lambda g: res[(d, g)]["rec"] - res[(d, g)]["crec"])
        m, lo, hi = tint(v)
        out[d] = lo > 0
        L.append(f"- {name}: observed - chance recall {m:+.3f} [{lo:+.3f}, {hi:+.3f}], sign-flip p = {signflip(v):.3f} -> "
                 f"**{'above chance' if lo > 0 else 'not shown above chance'}**")
    v = diff(lambda g: (res[('D2', g)]["rec"] - res[('R2w', g)]["rec"]) - (res[('D2', g)]["crec"] - res[('R2w', g)]["crec"]))
    m, lo, hi = tint(v)
    a3 = ("loss not explained by event counts" if lo > 0 else "loss is an artefact of event counts" if hi < 0 else "inconclusive")
    L.append(f"- A3 (stateful - page-local) observed minus the same difference at chance: {m:+.3f} [{lo:+.3f}, {hi:+.3f}], "
             f"sign-flip p = {signflip(v):.3f} -> **{a3}**")
    raw = diff(lambda g: res[('D2', g)]["rec"] - res[('R2w', g)]["rec"])
    ch = diff(lambda g: res[('D2', g)]["crec"] - res[('R2w', g)]["crec"])
    L.append(f"- for reference: observed loss {raw.mean():+.3f}, chance difference {ch.mean():+.3f} (unit means)")
    pr = {d: np.mean([res[(d, g)]["prec"] / max(res[(d, g)]["cprec"], 1e-9) for g in UNITS]) for d in ("D2", "R2w", "G2")}
    L.append("- precision / chance precision (mean over units): " + ", ".join(f"{d} {v:.1f}x" for d, v in pr.items()))
    L += ["", "Limits: random positions ignore the detectors' event merging (1,200 samples) and clustering; six units."]
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X91_chance_baseline.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
