"""X81 (SPEC/experiments.md X81, confirmatory; SM15 smoke): does a detection decision need an exogenous, low-variance
start rather than a converged one? T-A (error-size-matched exogenous surrogate), T-B (lookahead start), T-E (location of
lookback's residual misses). Conditional miss endpoint against the page-scoped stateful detector at theta_ref.

    cd host && python3 -P exp2/x81.py smoke    # SM15: unit 01, X62 segments (seen data) -> results/smoke/SM15_x81.md
    cd host && python3 -P exp2/x81.py ref      # phase 1: theta_ref + stateful-only inclusion -> results/X81_units.txt
    cd host && python3 -P exp2/x81.py run      # phase 2: all starts on the new segments -> results/X81_calls.csv.gz
    cd host && python3 -P exp2/x81.py report   # -> results/X81_exogeneity.md
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _jobs import JOBS  # noqa: E402  (2 processes max)

import gzip
import math
import re
from multiprocessing import Pool

import numpy as np
import pandas as pd
import scipy.stats

import core  # noqa: E402
import dets as D  # noqa: E402
import x52  # noqa: E402
import x62  # noqa: E402
from x52 import P, FS, UNITS, NTR, NPG, TOL, DMERGE, BV, ROOT, golden  # noqa: E402

C = math.sqrt(math.pi / 2)
NEW = 300
PG0, PG1 = 16, 63                      # scored pages 16..62
RES = ROOT / "results"
STARTS = ["PL", "SUR", "PREV", "L1", "L2", "NEXT"]


def new_trials(u):
    """300 segments per unit disjoint from X52, X55 and X62 (seed 8100 + unit)."""
    f = BV / f"BirdVox-full-night_flac-audio_unit{u}.flac"
    ann = pd.read_csv(BV / f"BirdVox-full-night_csv-annotations_unit{u}.csv", skipinitialspace=True)
    t_ann = ann.iloc[:, 0].to_numpy(float)
    n = NPG * P
    nseg = int(x52.duration(f) * FS) // n
    used52 = set(np.random.default_rng(5200 + int(u)).choice(nseg, NTR, replace=False).tolist())
    cand55 = np.array(sorted(set(range(nseg)) - used52))
    used55 = set(np.random.default_rng(5500 + int(u)).choice(cand55, NTR, replace=False).tolist())
    cand62 = np.array(sorted(set(range(nseg)) - used52 - used55))
    used62 = set(np.random.default_rng(6200 + int(u)).choice(cand62, x62.NEW, replace=False).tolist())
    cand = np.array(sorted(set(range(nseg)) - used52 - used55 - used62))
    idx = np.sort(np.random.default_rng(8100 + int(u)).choice(cand, NEW, replace=False))
    assert not (set(idx.tolist()) & (used52 | used55 | used62))
    return [(u, int(i), t_ann) for i in idx]


def seen_trials(u):
    """X62 segments (seen data) for the smoke."""
    f = BV / f"BirdVox-full-night_flac-audio_unit{u}.flac"
    ann = pd.read_csv(BV / f"BirdVox-full-night_csv-annotations_unit{u}.csv", skipinitialspace=True)
    t_ann = ann.iloc[:, 0].to_numpy(float)
    n = NPG * P
    nseg = int(x52.duration(f) * FS) // n
    used52 = set(np.random.default_rng(5200 + int(u)).choice(nseg, NTR, replace=False).tolist())
    cand55 = np.array(sorted(set(range(nseg)) - used52))
    used55 = set(np.random.default_rng(5500 + int(u)).choice(cand55, NTR, replace=False).tolist())
    cand62 = np.array(sorted(set(range(nseg)) - used52 - used55))
    idx = np.sort(np.random.default_rng(6200 + int(u)).choice(cand62, x62.NEW, replace=False))
    return [(u, int(i), t_ann) for i in idx]


def theta_ref():
    """Per unit: best D2p configuration at <= 10x on the other five units pooled (X62 segments, R1 curves)."""
    df = pd.read_csv(RES / "R1_x62_d2p_curves.csv.gz")
    df = df[df.det == "D2p"]
    out = {}
    for u in UNITS:
        g = df[df.group.astype(str).str.zfill(2) != u].groupby(["struct", "knob"])[["n_truth", "tp", "bytes", "ideal"]].sum().reset_index()
        g["recall"] = g.tp / g.n_truth.clip(lower=1)
        g["rho"] = g.bytes / g.ideal.clip(lower=1)
        q = g[g.rho <= 10].sort_values(["recall", "bytes"], ascending=[False, True]).iloc[0]
        tb, ts = map(int, re.findall(r"Tb=(\d+),Ts=(\d+)", q.struct)[0])
        out[u] = (tb, ts, float(q.knob))
    return out


def run_from(yp, Tb, Ts, b0, s0):
    b = D.ema(yp, Tb, b0)
    s = D.ema(np.abs(yp - b), Ts, s0) * C + D.EPS
    return (yp - b) / s, yp - b


def load(u, i):
    f = BV / f"BirdVox-full-night_flac-audio_unit{u}.flac"
    x = x52.segment(f, i)
    return x[:NPG * P] if len(x) >= NPG * P else None


def trial(task):
    (u, i, t_ann), (Tb, Ts, k), starts, seed = task
    x = load(u, i)
    if x is None:
        return []
    n = NPG * P
    t0 = i * n / FS
    tr = np.rint((t_ann[(t_ann >= t0) & (t_ann < t0 + n / FS)] - t0) * FS).astype(np.int64)
    truth = np.sort(tr[(tr >= PG0 * P) & (tr < PG1 * P)])
    if len(truth) == 0:
        return []
    y = golden.filter_y(x, list(x52.front_end()), 0, len(x) // P).astype(float)
    bs = D.ema(y, Tb, y[:D.BLK].mean())
    ss = D.ema(np.abs(y - bs), Ts, np.abs(y - bs)[:D.BLK].mean())
    zS = (y - bs) / (ss * C + D.EPS)
    lo, hi = PG0 * P, PG1 * P

    def detected(z, r):
        zz = np.zeros(n)
        rr = np.zeros(n)
        zz[lo:hi], rr[lo:hi] = z[lo:hi], r[lo:hi]
        ev = core.events_paged(zz, rr, k, k, 0, DMERGE)
        ev = ev[(ev >= lo) & (ev < hi)]
        if ev.size == 0:
            return np.zeros(len(truth), bool)
        j = np.searchsorted(ev, truth)
        d1 = np.abs(ev[np.clip(j, 0, ev.size - 1)] - truth)
        d0 = np.abs(ev[np.clip(j - 1, 0, ev.size - 1)] - truth)
        return np.minimum(d0, d1) <= TOL

    found = {"D2p": detected(zS, y - bs)}
    pages = range(PG0, PG1)
    stats = {}
    for j in range(PG0 - 2, PG1 + 1):
        yp = y[j * P:(j + 1) * P]
        m = yp.mean()
        stats[j] = (m, np.abs(yp - m).mean())
    perm = np.random.default_rng(seed).permutation(list(pages))
    for st in starts:
        z = np.zeros(n)
        r = np.zeros(n)
        for jj, j in enumerate(pages):
            a, e = j * P, (j + 1) * P
            yp = y[a:e]
            if st == "PL":
                b0, s0 = stats[j]
            elif st == "SUR":
                jp = perm[jj]
                mj, s0j = stats[jp]
                b0 = bs[a - 1] + (mj - bs[jp * P - 1]) * ss[a - 1] / ss[jp * P - 1]
                s0 = ss[a - 1] * s0j / ss[jp * P - 1]
            elif st == "PREV":
                b0, s0 = stats[j - 1]
            elif st == "NEXT":
                b0, s0 = stats[j + 1]
            elif st.startswith("PREVW"):                     # X86: previous page's last W samples
                W = int(st[5:])
                seg = y[a - W:a]
                b0 = seg.mean()
                s0 = np.abs(seg - b0).mean()
            elif st.startswith("FIRSTW"):                    # X86: page j's first W samples
                W = int(st[6:])
                seg = yp[:W]
                b0 = seg.mean()
                s0 = np.abs(seg - b0).mean()
            if st in ("L1", "L2"):
                Lb = 1 if st == "L1" else 2
                zl, rl, _ = D.d2_running_pagestart(y[(j - Lb) * P:e], Tb=Tb, Ts=Ts)
                z[a:e], r[a:e] = zl[Lb * P:], rl[Lb * P:]
            else:
                z[a:e], r[a:e] = run_from(yp, Tb, Ts, b0, s0)
        found[st] = detected(z, r)
    rows = []
    for ci, c in enumerate(truth):
        pg = c // P
        prev_call = bool(((truth >= (pg - 1) * P) & (truth < pg * P)).any() or
                         ((tr >= (pg - 1) * P) & (tr < pg * P)).any())
        rows.append([u, i, int(c), int(pg), int(prev_call)] + [int(found[s_][ci]) for s_ in ["D2p"] + list(starts)])
    return rows


def run_tasks(trs, refs, starts, path):
    T = [(t, refs[t[0]], starts, 81000 + t[1]) for t in trs]
    with Pool(JOBS) as pool:
        rows = [r for o in pool.imap_unordered(trial, T, chunksize=4) for r in o]
    cols = ["unit", "seg", "pos", "page", "prev_call", "D2p"] + list(starts)
    df = pd.DataFrame(rows, columns=cols)
    with gzip.open(path, "wt", newline="") as fh:
        df.to_csv(fh, index=False)
    return df


def smoke():
    refs = theta_ref()
    df = run_tasks(seen_trials("01"), refs, STARTS, RES / "smoke" / "SM15_calls.csv.gz")
    F = df[df.D2p == 1]
    ok = len(F) >= 30 and all(s in df for s in STARTS)
    L = ["# SM15 smoke: X81 pipeline on unit 01, X62 segments (seen data; report only)", "",
         f"theta_ref (unit 01): {refs['01']}; labelled calls in pages 16-62: {len(df)}; found by D2p: {len(F)}", "",
         "Conditional miss among D2p-found calls: " + "; ".join(f"{s}: {1 - F[s].mean():.3f}" for s in STARTS), "",
         f"**Go/no-go: {'GO' if ok else 'NO-GO'}** (pipeline runs, >= 30 D2p-found calls, all starts computed)."]
    txt = "\n".join(L) + "\n"
    (RES / "smoke" / "SM15_x81.md").write_text(txt)
    print(txt)


def ref():
    refs = theta_ref()
    L = []
    keep = []
    for u in UNITS:
        df = run_tasks(new_trials(u), refs, [], RES / f"X81_ref_unit{u}.csv.gz")
        nf = int(df.D2p.sum()) if len(df) else 0
        L.append(f"{u}\ttheta_ref={refs[u]}\tlabelled={len(df)}\tD2p_found={nf}\t{'include' if nf >= 30 else 'exclude'}")
        if nf >= 30:
            keep.append(u)
    (RES / "X81_units.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


def run():
    refs = theta_ref()
    keep = [l.split("\t")[0] for l in (RES / "X81_units.txt").read_text().splitlines() if l.endswith("include")]
    trs = [t for u in keep for t in new_trials(u)]
    run_tasks(trs, refs, STARTS, RES / "X81_calls.csv.gz")


def boot(units, fn, B=10000, seed=1):
    rng = np.random.default_rng(seed)
    vals = []
    for _ in range(B):
        pick = rng.choice(units, len(units), replace=True)
        vals.append(fn(list(pick)))
    return np.array(vals)


def report():
    df = pd.read_csv(RES / "X81_calls.csv.gz", dtype={"unit": str})
    df["unit"] = df.unit.str.zfill(2)
    F = df[df.D2p == 1]
    units = sorted(F.unit.unique())
    miss = {s: F.groupby("unit")[s].apply(lambda v: 1 - v.mean()) for s in STARTS}

    def R(us):
        g = pd.concat([F[F.unit == u] for u in us])
        mpl = (1 - g.PL).sum()
        return (1 - g.SUR).sum() / mpl if mpl > 0 else np.nan

    def Q(us):
        g = pd.concat([F[F.unit == u] for u in us])
        a, b = g[g.prev_call == 1], g[g.prev_call == 0]
        ra = (1 - a.L1).mean() if len(a) else np.nan
        rb = (1 - b.L1).mean() if len(b) else np.nan
        return ra / rb if rb and rb > 0 else np.nan

    rA = R(units)
    bA = boot(units, R)
    loA, hiA = np.nanpercentile(bA, [2.5, 97.5])
    pA = float(np.nanmean(bA >= 0.5))
    d = np.array([miss["NEXT"][u] - (miss["PL"][u] + miss["PREV"][u]) / 2 for u in units])
    tB = scipy.stats.ttest_1samp(d, 0.0, alternative="less")
    mB, loB, hiB, _ = x52.tint(d)
    pB = float(tB.pvalue)
    qE = Q(units)
    bE = boot(units, Q)
    loE, hiE = np.nanpercentile(bE, [2.5, 97.5])
    pE = float(np.nanmean(bE <= 2))
    n_prev = int((F.prev_call == 1).sum())
    ps = {"H-A": pA, "H-B": pB, "H-E": pE}
    order = sorted(ps, key=ps.get)
    holm, run_max = {}, 0.0
    for r_, h in enumerate(order):
        run_max = max(run_max, min(1.0, ps[h] * (3 - r_)))
        holm[h] = run_max
    vA = ("supported: exogeneity sets the loss" if holm["H-A"] <= 0.05 and hiA < 0.5 else
          "F1: error size sets the loss (slogan withdrawn)" if loA >= 0.5 else "inconclusive")
    vB = ("supported: exogeneity suffices (time direction irrelevant)" if holm["H-B"] <= 0.05 and hiB < 0 else
          "F3: time direction matters" if loB > 0 else "inconclusive")
    vE = ("not judged (fewer than 20 calls with a call in page j-1)" if n_prev < 20 else
          "supported: residual misses come from events in page j-L" if holm["H-E"] <= 0.05 and loE >= 2 else
          "F4" if hiE < 1.2 else "inconclusive")
    L = ["# X81: exogeneity vs convergence of the start state (2026-12-01, confirmatory)", "",
         f"Units: {', '.join(units)}; D2p-found calls: {len(F)} (of {len(df)} labelled, pages 16-62).", "",
         "Conditional miss among the calls the page-scoped stateful detector finds at theta_ref (unit mean):", "",
         "| start | " + " | ".join(units) + " | mean |", "|---|" + "---|" * (len(units) + 1)]
    for s_ in STARTS:
        L.append(f"| {s_} | " + " | ".join(f"{miss[s_][u]:.3f}" for u in units) + f" | {np.mean([miss[s_][u] for u in units]):.3f} |")
    L += ["", f"**H-A (T-A):** R = M_surrogate / M_page-local = {rA:.3f} (bootstrap 95 % {loA:.3f} to {hiA:.3f}); p = {pA:.4f}, Holm {holm['H-A']:.4f} -> **{vA}**",
          f"**H-B (T-B):** d = M_next - (M_PL + M_prev)/2 = {mB:+.3f} ({loB:+.3f} to {hiB:+.3f}); p = {pB:.4f}, Holm {holm['H-B']:.4f} -> **{vB}**",
          f"**H-E (T-E):** Q = miss(L1 | call in page j-1) / miss(L1 | none) = {qE:.2f} (bootstrap 95 % {loE:.2f} to {hiE:.2f}; {n_prev} calls with a call in page j-1); p = {pE:.4f}, Holm {holm['H-E']:.4f} -> **{vE}**"]
    txt = "\n".join(L) + "\n"
    (RES / "X81_exogeneity.md").write_text(txt)
    print(txt)


def x86():
    refs = theta_ref()
    keep = [l.split("\t")[0] for l in (RES / "X81_units.txt").read_text().splitlines() if l.endswith("include")]
    starts = ["PREVW128", "PREVW512", "PREV", "FIRSTW128", "FIRSTW512", "PL"]
    trs = [t for u in keep for t in new_trials(u)]
    df = run_tasks(trs, refs, starts, RES / "X86_calls.csv.gz")
    F = df[df.D2p == 1]
    units = sorted(F.unit.astype(str).str.zfill(2).unique())
    F = F.assign(unit=F.unit.astype(str).str.zfill(2))
    miss = {s_: {u: 1 - F[F.unit == u][s_].mean() for u in units} for s_ in starts}
    L = ["# X86: variance vs contamination of the start (T-C), X81 segments (2026-12-01, exploratory)", "",
         f"D2p-found calls: {len(F)}; conditional miss (unit mean):", "",
         "| start | W | " + " | ".join(units) + " | mean |", "|---|---|" + "---|" * (len(units) + 1)]
    for s_, w in zip(starts, ["128", "512", "2048", "128", "512", "2048"]):
        name = "previous page, last W" if s_.startswith("PREV") else "page j, first W"
        L.append(f"| {name} | {w} | " + " | ".join(f"{miss[s_][u]:.3f}" for u in units) + f" | {np.mean(list(miss[s_].values())):.3f} |")
    d = np.array([miss["FIRSTW512"][u] - miss["PREVW512"][u] for u in units])
    m, lo, hi, _ = x52.tint(d)
    f2 = "F2 (variance explanation wrong)" if np.mean(list(miss["PREVW512"].values())) >= np.mean(list(miss["FIRSTW512"].values())) else "not F2"
    L += ["", f"FIRSTW512 - PREVW512 = {m:+.3f} ({lo:+.3f} to {hi:+.3f}), {int((d > 0).sum())} of {len(d)} units positive; {f2}"]
    txt = "\n".join(L) + "\n"
    (RES / "X86_variance_contamination.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    {"smoke": smoke, "ref": ref, "run": run, "report": report, "x86": x86}[_s.argv[1] if len(_s.argv) > 1 else "report"]()
