"""X128 (SPEC/experiments.md X128, fixed before computing): catalog lookups vs a fixed trigger that spends the whole
SBD share (daily top-9 by peak |z|), on the 12 OBS stations.

    cd host && python3 -P exp2/x128.py all     # -> results/X128_fair_lookup.md
"""
import sys as _s, pathlib as _p, os, json, subprocess
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
ROOT = _p.Path(__file__).resolve().parents[2]
RES = ROOT / "results"
DEPS = [("obs7d_x116b", "X116b"), ("obs_aacse", "X120"), ("obs_gorda", "X123")]
FS = 50
DAY = 86400 * FS
SBD = 9
QW = 60 * FS
OUT = RES / "X128_rows.jsonl"


def dep(dirname, tag):
    os.environ["OBS_DIR"] = str(ROOT / "host" / "realdata" / dirname)
    import numpy as np
    import pandas as pd
    from scipy.signal import firwin
    import sm16
    import core
    import dets as D
    import x26
    from sm13 import grid_sm13, MERGE, A0, P
    from x6 import golden
    from x122 import choose
    cur = pd.read_csv(RES / f"{tag}_curves.csv.gz")
    units = sorted(cur.group.unique())
    th = choose(cur, units, "GLs")
    grid = grid_sm13()
    G = {(d, D.sname(d, kw)): (fn, kw) for d, fn, kw in grid}
    d2 = [(D.sname(d, kw), kw) for d, fn, kw in grid if d == "D2p"]
    for u in units:
        xi, ev, _ = sm16.load(u)
        h = x26.q15(firwin(16, sm16.BAND, pass_zero=False, fs=sm16.FS), safe=True)
        y = golden.filter_y(xi, h, 0, len(xi) // P).astype(float)
        n = (len(y) // P) * P
        y = y[:n]
        tru = [r for r in ev if r["snr"] >= sm16.SNR_MIN and r["a"] >= A0 and r["b"] <= n]

        def hits(pos):
            pos = np.sort(pos)
            return [bool(((pos >= r["a"]) & (pos < r["b"])).any()) for r in tru]
        # B1: daily top-9 of streaming D2p candidates (k = 3) by peak |z| within the merge span
        b1 = {}
        for nm, kw in d2:
            z, s, _ = D.d2_running(y, **kw)
            e = core.events_paged(z, s, 3.0, 3.0, 0, MERGE)
            e = e[e >= A0]
            az = np.abs(z)
            pk = np.array([az[p:p + MERGE].max() for p in e]) if len(e) else np.zeros(0)
            keep = []
            for d in np.unique(e // DAY):
                i = np.flatnonzero(e // DAY == d)
                keep += list(i[np.argsort(-pk[i])[:SBD]])
            b1[nm] = hits(e[np.array(keep, int)] if keep else e[:0])
            del z, s, az
        # lookups: <= 9 catalog events a day by magnitude, answer = first trigger in tp +- 60 s
        st, k = th[u]
        fix, kw = G[("GLs", st)]
        z, s, _ = fix(y, **kw)
        eg = np.sort(core.events_paged(z, s, k, k, 0, MERGE))
        z, s, _ = D.d2_running(y, **kw)
        es = np.sort(core.events_paged(z, s, k, k, 0, MERGE))
        del z, s
        cat = [r for r in ev if r["tp"] - QW >= A0 and r["tp"] + QW <= n]
        q = []
        for d in sorted({r["tp"] // DAY for r in cat}):
            day = sorted([r for r in cat if r["tp"] // DAY == d], key=lambda r: (-r["mag"], r["km"]))
            q += day[:SBD]
        qid = {r["id"] for r in q}

        def look(e):
            out = []
            for r in tru:
                if r["id"] not in qid:
                    out.append(False)
                    continue
                w = e[(e >= r["tp"] - QW) & (e <= r["tp"] + QW)]
                out.append(bool(len(w)) and bool(r["a"] <= w[0] < r["b"]))
            return out
        row = dict(tag=tag, unit=u, n_truth=len(tru), n_queries=len(q), days=n / DAY, b1=b1,
                   look_gls=look(eg), look_str=look(es), theta=[st, k])
        print(json.dumps(dict(unit=u, n_truth=len(tru), gls=sum(row["look_gls"]),
                              b1max=max(sum(v) for v in b1.values()) if b1 else 0)), flush=True)
        with open(OUT, "a") as fh:
            fh.write(json.dumps(row) + "\n")


def report():
    import numpy as np
    import pandas as pd
    df = pd.DataFrame([json.loads(l) for l in open(OUT)]).drop_duplicates("unit", keep="last")
    rows = []
    for tag, g in df.groupby("tag", sort=False):
        for r in g.itertuples():
            others = g[g.unit != r.unit]
            sc = {nm: np.nanmean([np.mean(o.b1[nm]) if o.n_truth else np.nan for o in others.itertuples()]) for nm in r.b1}
            best = max(sorted(sc), key=lambda m: (sc[m] if np.isfinite(sc[m]) else -1))
            rows.append(dict(tag=tag, unit=r.unit, n=r.n_truth, b1=sum(r.b1[best]), b1s=best, gls=sum(r.look_gls),
                             st=sum(r.look_str), q=r.n_queries / r.days))
    t = pd.DataFrame(rows)
    L = ["# X128: catalog lookups vs a fixed trigger that spends the whole SBD share (2026-12-03, registered)", "",
         "B1: streaming D2p, candidates at k = 3, each day the 9 with the largest peak |z| (structure held out within the "
         "deployment). Lookups: <= 9 cataloged events a day by magnitude, answer = first trigger in tp +- 60 s (GLs, X124 theta). "
         "Unqueried truth counts as missed.", "",
         "| dep | station | truth | B1 (structure) | lookups GLs | lookups streaming | queries/day |", "|---|---|---|---|---|---|---|"]
    for r in t.itertuples():
        L.append(f"| {r.tag} | {r.unit} | {r.n} | {r.b1} ({r.b1s}) | {r.gls} | {r.st} | {r.q:.1f} |")
    N = t.n.sum()
    rb, rg, rs = t.b1.sum() / N, t.gls.sum() / N, t.st.sum() / N
    p1 = rg - rb >= 0.10
    sm = t[t.n > 0].assign(rb=lambda d: d.b1 / d.n, rg=lambda d: d.gls / d.n).groupby("tag")[["rb", "rg"]].mean()
    p2 = bool((sm.rg >= sm.rb).all())
    L += ["", f"Pooled (event-weighted, {N} truth): B1 {rb:.3f}, lookups GLs {rg:.3f}, lookups streaming {rs:.3f}", "",
          "Station means per deployment: " + "; ".join(f"{i}: B1 {v.rb:.3f}, lookups {v.rg:.3f}" for i, v in sm.iterrows()), "",
          "## Decisions (fixed before computing)", "",
          f"- P1 (lookups - B1 >= +0.10 pooled): {rg - rb:+.3f} -> **{'supported' if p1 else 'not supported'}**",
          f"- P2 (lookups >= B1 in every deployment, station means): **{'supported' if p2 else 'not supported'}**"]
    txt = "\n".join(L) + "\n"
    (RES / "X128_fair_lookup.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    cmd = _s.argv[1]
    if cmd == "dep":
        dep(_s.argv[2], _s.argv[3])
    elif cmd == "report":
        report()
    else:
        OUT.unlink(missing_ok=True)
        for d, t in DEPS:   # one worker (the X129 download/run uses the other)
            subprocess.run([_s.executable, "-P", __file__, "dep", d, t], check=True)
        report()
