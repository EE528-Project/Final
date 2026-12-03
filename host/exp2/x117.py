"""X117 (SPEC/experiments.md X117, fixed before computing): catalog-targeted re-query vs a pre-deployment daily list
at the SBD share, on the X116b ocean-bottom seismometer data.

    cd host && python3 -P exp2/x117.py        # -> results/X117_targeted_requery.md, X117_events.csv.gz
"""
import sys as _s, pathlib as _p, os
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
ROOT = _p.Path(__file__).resolve().parents[2]
THETA0 = len(_s.argv) > 1 and _s.argv[1] == "theta0"      # first step: SM16 data, stream D2p, extended k
BMODE = "--b" in _s.argv                                  # X117b: SM16 data, U1-U3
os.environ["OBS_DIR"] = str(ROOT / "host" / "realdata" / ("obs7d" if (THETA0 or BMODE) else "obs7d_x116b"))
TAG = "X117b" if BMODE else "X117"
from multiprocessing import Pool  # noqa: E402
import gc  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.signal import firwin  # noqa: E402

import core  # noqa: E402
import dets as D  # noqa: E402
import sm16  # noqa: E402
import x26  # noqa: E402
from sm13 import grid_sm13, P, MERGE, A0, lstar  # noqa: E402
from x6 import golden  # noqa: E402

RES = ROOT / "results"
FS = sm16.FS
QW = 60 * FS                     # query window half-width (samples)
SBD = 9.0                        # entries per day
DETS = ("D2p", "R2w", "GLs")
D.KGRID = np.round(np.concatenate((np.arange(1.0, 6.0001, 0.25), np.arange(6.5, 30.0001, 0.5))), 2)   # as X115
T0CSV = RES / "X117_theta0_sm16_curves.csv.gz"


def run_t0(sta):
    """SM16 run() restricted to stream D2p with the extended k grid (same truth, exclusion and counting)."""
    g0 = sm16.grid_sm13
    sm16.grid_sm13 = lambda: [t for t in g0() if t[0] == "D2p"]
    rows, ev, fill = sm16.run(sta)
    return rows


def theta0():
    """Pre-deployment daily list: stream D2p (struct, k) chosen on SM16 at <= 9 candidates/day."""
    df = pd.read_csv(T0CSV)
    df = df[df.det == "D2p"].copy()
    df["perday"] = df.M / (df.n / FS / 86400)
    df["rec"] = df.tp / df.n_truth.clip(lower=1)
    g = df.groupby(["struct", "knob"])
    allok = g.perday.max() <= SBD
    meanok = g.perday.mean() <= SBD
    rec = df[df.n_truth > 0].groupby(["struct", "knob"]).rec.mean()
    cand = rec[allok.reindex(rec.index).fillna(False)]
    rule = "all SM16 stations <= 9/day"
    if not len(cand):
        cand, rule = rec[meanok.reindex(rec.index).fillna(False)], "mean <= 9/day (no config met all stations)"
    best = cand.idxmax()
    return best[0], float(best[1]), float(cand.max()), rule, g.perday.max()[best]


def run(args):
    sta, s0, k0 = args
    xi, ev, fill = sm16.load(sta)
    h = x26.q15(firwin(16, sm16.BAND, pass_zero=False, fs=FS), safe=True)
    y = golden.filter_y(xi, h, 0, len(xi) // P).astype(float)
    n = len(y)
    evq = [r for r in ev if r["a"] >= A0 and r["tp"] + QW < n]
    del xi
    out = {}
    days = (n - A0) / FS / 86400
    perday0 = None
    for det, fn, kw in grid_sm13():
        if det not in DETS:
            continue
        sn = D.sname(det, kw)
        z, s, _ = fn(y, **kw)
        for k in D.KGRID:
            pos = core.events_paged(z, s, k, k, 0, MERGE)
            pos = pos[pos >= A0]
            for r in evq:
                q0, q1 = r["tp"] - QW, r["tp"] + QW
                i = np.searchsorted(pos, q0)
                ans = pos[i] if i < len(pos) and pos[i] < q1 else -1
                hit = ans >= 0 and r["a"] <= ans < r["b"]
                anyin = bool(((pos >= r["a"]) & (pos < r["b"])).any())
                out.setdefault(r["id"], []).append((det, sn, float(k), ans >= 0, hit, anyin))
            if det == "D2p" and sn == s0 and float(k) == k0:
                perday0 = len(pos) / days
        del z, s
        gc.collect()
    rows = []
    for r in evq:
        base = dict(sta=sta, id=r["id"], mag=r["mag"], snr=r["snr"], truth=bool(r["snr"] >= sm16.SNR_MIN), days=days)
        for det, sn, k, a, hit, anyin in out.get(r["id"], []):
            rows.append(dict(base, det=det, struct=sn, k=k, answered=a, hit=hit, daily=anyin))
    return rows, perday0, fill


def main():
    s0, k0, rec0_sm16, rule0, pd0_sm16 = theta0()
    stas = list(sm16.SEL["stations"])
    with Pool(2) as pool:            # 2 workers again after the lookback copy fix (13:10)
        res = pool.map(run, [(s, s0, k0) for s in stas], chunksize=1)
    df = pd.DataFrame([r for rs, _, _ in res for r in rs])
    df.to_csv(RES / f"{TAG}_events.csv.gz", index=False)
    perday0 = {s: p for s, (_, p, _) in zip(stas, res)}
    days = df.groupby("sta").days.first()
    ev = df[(df.det == "D2p")].drop_duplicates(["sta", "id"])
    mq = None
    for m in np.round(np.arange(1.0, 6.01, 0.1), 1):
        cnt = ev[ev.mag >= m - 1e-9].groupby("sta").size().reindex(stas).fillna(0) / days.reindex(stas)
        if (cnt <= SBD).all():
            mq = float(m); break
    q = df[df.mag >= mq - 1e-9]
    qt = q[q.truth]
    ntr = qt[(qt.det == "D2p")].drop_duplicates(["sta", "id"]).groupby("sta").size().reindex(stas).fillna(0).astype(int)
    feas = ntr.sum() >= 15 and (ntr >= 3).sum() >= 3
    # pre-deployment daily list on the queried truth events
    d0 = qt[(qt.det == "D2p") & (qt.struct == s0) & (qt.k == k0)].groupby("sta").daily.mean().reindex(stas)
    # targeted, held-out structure/k
    hr = qt.groupby(["det", "struct", "k", "sta"]).hit.mean().unstack("sta").reindex(columns=stas)
    T, CH = {}, {}
    for det in DETS:
        h = hr.loc[det]
        vals, ch = [], []
        for u in stas:
            others = [s for s in stas if s != u and ntr[s] > 0]
            sc = h[others].mean(axis=1)
            best = sc.idxmax()
            vals.append(h.loc[best, u] if ntr[u] > 0 else np.nan)
            ch.append(best)
        T[det], CH[det] = np.array(vals, float), ch
    ans = q[q.det == "R2w"].merge(pd.DataFrame([(u, *CH["R2w"][i]) for i, u in enumerate(stas)], columns=["sta", "struct", "k"]))
    epd = ans.groupby("sta").answered.sum().reindex(stas) / days.reindex(stas)
    qpages = int(np.ceil(2 * QW / P)) + 1
    m = lambda a: float(np.nanmean(a))  # noqa: E731
    t1a = m(T["R2w"]) >= 0.90
    t1b = m(T["R2w"]) - m(d0) >= 0.10
    t2 = m(T["R2w"] - T["D2p"]) >= -0.05
    f = lambda x: ("supported" if x else "not supported") if feas else "not judged (not feasible)"  # noqa: E731
    L = ["# X117: catalog-targeted re-query vs a pre-deployment daily list at the SBD share (2026-12-03, confirmatory)", "",
         f"{TAG} data ({sm16.SEL['start']} + {sm16.SEL['days']} days; " + ", ".join(stas) + "). Query: ComCat M >= Mq within 200 km, "
         f"window tp +- 60 s, answer = first trigger in the window (one entry). Mq = {mq} (smallest 0.1 step with <= 9 queried "
         "events/day at every station, from the catalog only).", "",
         f"Pre-deployment daily list theta0: stream D2p {s0}, k = {k0}, chosen on SM16 ({rule0}; SM16 mean recall {rec0_sm16:.3f}, "
         f"max {pd0_sm16:.1f}/day).", "",
         "| station | queried truth events | theta0 daily list recall | theta0 candidates/day on X116b | targeted R2w | targeted GLs | targeted D2p | R2w entries/day |",
         "|---|---|---|---|---|---|---|---|"]
    for i, u in enumerate(stas):
        L.append(f"| {u} | {ntr[u]} | {d0[u]:.2f} | {perday0[u]:.1f} | {T['R2w'][i]:.2f} | {T['GLs'][i]:.2f} | {T['D2p'][i]:.2f} | {epd[u]:.1f} |")
    L.append(f"| mean | {ntr.sum()} | {m(d0):.3f} | {np.mean(list(perday0.values())):.1f} | {m(T['R2w']):.3f} | {m(T['GLs']):.3f} | {m(T['D2p']):.3f} | {epd.mean():.1f} |")
    L += ["", "Held-out choices (R2w): " + "; ".join(f"{u}: {c[0]} k={c[1]}" for u, c in zip(stas, CH["R2w"])),
          "Held-out choices (GLs): " + "; ".join(f"{u}: {c[0]} k={c[1]}" for u, c in zip(stas, CH["GLs"])),
          f"Pages read per query: R2w {qpages} (window pages only); GLs {qpages} + L* (L* = " +
          ", ".join(str(lstar(int(c[0].split('Ts=')[1].rstrip(')')))) for c in CH["GLs"]) + "); D2p: whole log from the start.", "",
          "## Decisions (fixed before computing)", "",
          f"- feasible: queried truth {ntr.sum()}, stations with >= 3: {(ntr >= 3).sum()}",
          f"- T1a (targeted R2w recall >= 0.90): {m(T['R2w']):.3f} -> **{f(t1a)}**",
          f"- T1b (targeted R2w - theta0 daily >= +0.10): {m(T['R2w']) - m(d0):+.3f} -> **{f(t1b)}**",
          f"- T2 (targeted R2w - targeted D2p >= -0.05): {m(T['R2w'] - T['D2p']):+.3f} -> **{f(t2)}**",
          f"- report: GLs - D2p {m(T['GLs'] - T['D2p']):+.3f}",
          f"- **Overall: {f(t1a and t1b and t2)}**"]
    if BMODE:
        ew = {d: float(qt[(qt.det == d)].merge(pd.DataFrame([(u, *CH[d][i]) for i, u in enumerate(stas)],
              columns=["sta", "struct", "k"])).hit.mean()) for d in DETS}
        rr = qt[qt.det == "R2w"].merge(pd.DataFrame([(u, *CH["R2w"][i]) for i, u in enumerate(stas)], columns=["sta", "struct", "k"]))
        miss = rr[~rr.hit]
        u1 = m(T["GLs"] - T["D2p"]) >= -0.02
        u2 = m(T["R2w"] - T["D2p"]) <= -0.03
        u3 = ew["GLs"] >= 0.90
        L = L[:L.index("## Decisions (fixed before computing)")]
        L[0] = "# X117b: pick answers on SM16 OBS data - page-local vs fixed-start warm-up vs stream (2026-12-03, confirmatory)"
        L += ["theta0 here was chosen on these SM16 stations (in-sample): report only.", "",
              "Event-weighted recall: " + ", ".join(f"{d} {ew[d]:.3f}" for d in DETS) +
              f"; page-local misses: {len(miss)} (answered but wrong {int(miss.answered.sum())}, no answer {int((~miss.answered).sum())})", "",
              "## Decisions (fixed before computing)", "",
              f"- feasible: queried truth {ntr.sum()}, stations with >= 3: {(ntr >= 3).sum()}",
              f"- U1 (GLs - D2p >= -0.02): {m(T['GLs'] - T['D2p']):+.3f} -> **{f(u1)}**",
              f"- U2 (R2w - D2p <= -0.03): {m(T['R2w'] - T['D2p']):+.3f} -> **{f(u2)}**",
              f"- U3 (GLs event-weighted >= 0.90): {ew['GLs']:.3f} -> **{f(u3)}**",
              f"- **Overall: {f(u1 and u2 and u3)}**"]
    txt = "\n".join(L) + "\n"
    (RES / f"{TAG}_targeted_requery.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    if THETA0:
        with Pool(2) as pool:
            res = pool.map(run_t0, list(sm16.SEL["stations"]), chunksize=1)
        pd.DataFrame([r for rs in res for r in rs], columns=sm16.sm15.COLS).to_csv(T0CSV, index=False)
        print("theta0:", theta0())
    else:
        main()
