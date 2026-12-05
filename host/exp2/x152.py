"""X152 (SPEC/experiments.md X152, fixed before computing): 3-station coincidence catalogs from lists stitched after a
lost message, pressure channels; same cuts as X149 (seed 149, same loop order).

    cd host && python3 -P exp2/x152.py dep <tag>
    cd host && python3 -P exp2/x152.py report
"""
import sys as _s, pathlib as _p, os, json
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
ROOT = _p.Path(__file__).resolve().parents[2]
RES = ROOT / "results"
OUTD = RES / "x152"
DEPS = {"X116b": "obsP_obs7d_x116b", "X120": "obsP_obs_aacse", "X123": "obsP_obs_gorda", "X129bw1": "obsP_obs_aacse2_w1"}
FS = 50
W, M = 20 * FS, 3
P_ = 2048   # sm13.P (page samples); checked equal at write time


def dep(tag):
    os.environ["OBS_DIR"] = str(ROOT / "host" / "realdata" / DEPS[tag])
    import numpy as np
    import pandas as pd
    from scipy.signal import firwin
    import sm16
    import core
    import dets as D
    import x26
    from sm13 import grid_sm13, MERGE, A0, P, lstar
    from x6 import golden
    from x122 import choose
    cur = pd.read_csv(RES / "x148" / f"{tag}_curves.csv.gz")
    units = sorted(cur.group.unique())
    from x122 import choose_all
    th = {}
    for u in units:                    # x122.choose's held-out rule, unit by unit; fallback when no other unit has truth
        o = cur[(cur.group != u) & (cur.n_truth > 0)]
        if len(o):
            th[u] = choose_all(cur[cur.group != u], "GLs")
        else:
            oth = pd.concat([pd.read_csv(RES / "x148" / f"{t}_curves.csv.gz") for t in DEPS if t != tag])
            th[u] = choose_all(oth, "GLs")
    G = {(d, D.sname(d, kw)): (fn, kw) for d, fn, kw in grid_sm13()}
    rng = np.random.default_rng(149)
    OUTD.mkdir(exist_ok=True)
    out = OUTD / f"{tag}.jsonl"; out.unlink(missing_ok=True)
    day = 86400 * FS // P
    for u in units:
        xi, ev, _ = sm16.load(u)
        h = x26.q15(firwin(16, sm16.BAND, pass_zero=False, fs=sm16.FS), safe=True)
        y = golden.filter_y(xi, h, 0, len(xi) // P).astype(float)
        n = (len(y) // P) * P; y = y[:n]; npg = n // P
        st, k = th[u]
        fix, kw = G[("GLs", st)]
        L = lstar(kw["Ts"])

        def evs(z, s, off):
            return core.events_paged(z, s, k, k, 0, MERGE) + off

        def cw(a, b):            # continuous warm-up answering pages a..b-1 (run from a - L)
            lo = max(0, a - L) * P
            z, s, _ = D.d2_running_pagestart(y[lo:b * P], **kw)
            e = evs(z, s, lo)
            return e[e >= a * P]

        def gl(a, b):            # fixed start on pages a..b-1 (needs L pages before a)
            lo = max(0, a - L) * P
            z, s, _ = fix(y[lo:b * P], **kw)
            e = evs(z, s, lo)
            return e[e >= a * P]

        tru = [r for r in ev if r["snr"] >= sm16.SNR_MIN and r["a"] >= A0 and r["b"] <= n]
        with open(out, "a") as fh:
            fh.write(json.dumps(dict(part="T", tag=tag, unit=u, eq=[[int(r["a"]), int(r["b"])] for r in tru])) + "\n")

        for d0 in range(A0 // P, npg, day):
            d1 = min(npg, d0 + day)
            if d1 - d0 < 2 or d0 - L < 0:
                continue
            rr = int(rng.integers(d0 + 1, d1))
            for name, fn in (("CW", cw), ("GLs", gl)):
                one = fn(d0, d1); re_ = fn(rr, d1)
                merged = np.concatenate([one[one < rr * P], re_])
                diff = len(np.setxor1d(one, merged))
                row = dict(part="B", tag=tag, unit=u, method=name, d0=d0, d1=d1, r=rr, n_diff=int(diff),
                           one=[int(v) for v in one], merged=[int(v) for v in merged])
                with open(out, "a") as fh:
                    fh.write(json.dumps(row) + "\n")
        print(tag, u, flush=True)



def catalog(lists, m=M, w=W):
    """lists: {unit: sorted event starts}; trigger when >= m distinct units start within w samples; dead time w."""
    import numpy as np
    ev = sorted((int(t), u) for u, e in lists.items() for t in e)
    trig, i, last = [], 0, -10**18
    for j in range(len(ev)):
        t = ev[j][0]
        if t < last + w:
            continue
        units = set()
        k = j
        while k < len(ev) and ev[k][0] < t + w:
            units.add(ev[k][1]); k += 1
        if len(units) >= m:
            trig.append(t); last = t
    return np.array(trig, dtype=np.int64)


def unmatched(a, b, tol=FS):
    import numpy as np
    a, b = list(a), list(b); used = set(); n = 0
    for x in a:
        hit = next((i for i, y in enumerate(b) if i not in used and abs(y - x) <= tol), None)
        if hit is None: n += 1
        else: used.add(hit)
    return n + (len(b) - len(used))


def report():
    import pandas as pd, numpy as np
    x149 = pd.concat([pd.DataFrame([json.loads(l) for l in open(f)]) for f in sorted((RES / "x149").glob("*.jsonl"))])
    x149 = x149[x149.part == "B"].set_index(["tag", "unit", "method", "d0"]).n_diff
    rows, g1, p3 = [], 0, {m: 0 for m in (2, 3)}
    for f in sorted(OUTD.glob("*.jsonl")):
        R = [json.loads(l) for l in open(f)]
        B = [r for r in R if r["part"] == "B"]; T = {r["unit"]: r["eq"] for r in R if r["part"] == "T"}
        for r in B:
            if x149.get((r["tag"], r["unit"], r["method"], r["d0"])) != r["n_diff"]:
                g1 += 1
        tag = B[0]["tag"]
        for d0 in sorted({r["d0"] for r in B}):
            day = [r for r in B if r["d0"] == d0]
            if len({r["unit"] for r in day}) < 3:
                continue
            for m in (2, 3):
                one = catalog({r["unit"]: r["one"] for r in day if r["method"] == "CW"}, m)
                out = dict(tag=tag, d0=d0, M=m, n_units=len({r["unit"] for r in day}), n_trig=len(one))
                for meth in ("CW", "GLs"):
                    base = catalog({r["unit"]: r["one"] for r in day if r["method"] == meth}, m)
                    mer = catalog({r["unit"]: r["merged"] for r in day if r["method"] == meth}, m)
                    out[f"diff_{meth}"] = unmatched(base, mer)
                    out[f"st_{meth}"] = sum(r["n_diff"] > 0 for r in day if r["method"] == meth)
                    if meth == "CW":
                        d1 = max(r["d1"] for r in day) * P_
                        for u, eqs in T.items():
                            for a, b in eqs:
                                if not (d0 * P_ <= a < d1): continue
                                h1 = ((base >= a - W) & (base < b)).any(); h2 = ((mer >= a - W) & (mer < b)).any()
                                if h1 != h2: p3[m] += 1
                rows.append(out)
    df = pd.DataFrame(rows)
    L = ["# X152: coincidence catalogs from stitched lists, pressure channels (registered)", "",
         f"gate G1 (n_diff reproduces X149 for every station-day and method): mismatches {g1}", "",
         "| M | deployment-days | median triggers/day | CW stitched catalog differs | GLs differs | CW triggers differing median / max (when differ) |", "|---|---|---|---|---|---|"]
    res = {}
    for m, g in df.groupby("M"):
        d = (g.diff_CW > 0)
        res[m] = d.mean()
        L.append(f"| {m} | {len(g)} | {g.n_trig.median():.0f} | {d.mean():.3f} ({int(d.sum())} of {len(g)}) | {int((g.diff_GLs > 0).sum())} | {g[d].diff_CW.median() if d.any() else 0:.0f} / {g.diff_CW.max()} |")
    for tag, g in df[df.M == 3].groupby("tag"):
        L.append(f"- M=3 {tag}: {int((g.diff_CW > 0).sum())} of {len(g)} days differ; median triggers/day {g.n_trig.median():.0f}")
    L += ["", "## Decisions (fixed before computing)", "",
          f"- gates: G1 = {g1}, P2 (GLs differs, M=3) = {int((df[df.M == 3].diff_GLs > 0).sum())} -> {'met' if g1 == 0 and (df[df.M == 3].diff_GLs == 0).all() else 'NOT met'}",
          f"- P1 (CW stitched catalog differs on >= 5 % of deployment-days, M=3): {res.get(3, float('nan')):.3f} -> **{'supported' if res.get(3, 0) >= 0.05 else 'not supported'}**",
          f"- P3 (visible earthquakes whose catalog detection changes <= 1, M=3): {p3[3]} -> **{'supported' if p3[3] <= 1 else 'not supported'}** (M=2: {p3[2]}, no decision)"]
    (RES / "X152_catalog.md").write_text("\n".join(L) + "\n"); print("\n".join(L))


if __name__ == "__main__":
    {"dep": lambda: dep(_s.argv[2]), "report": report}[_s.argv[1]]()
