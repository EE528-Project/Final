"""X132 (SPEC/experiments.md X132, fixed before computing): catalog lookups with a query-type-tuned theta (GLs structure
and k held out on lookup recall) vs the full-share fixed trigger B1, on Blanco (X129 W1, W2; confirmation) and the X128
stations (development, report only).

    cd host && python3 -P exp2/x132.py all     # -> results/X132_lookup_tuned.md
(derived from x128.py)
"""
import sys as _s, pathlib as _p, os, json, subprocess
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
ROOT = _p.Path(__file__).resolve().parents[2]
RES = ROOT / "results"
DEPS = [("obs_aacse2_w1", "X129bw1"), ("obs_aacse2_w2", "X129bw2"), ("obs_blanco_w1", "X129w1"), ("obs_blanco_w2", "X129w2"), ("obs7d_x116b", "X116b"), ("obs_aacse", "X120"), ("obs_gorda", "X123")]
CONF = ("X129bw1", "X129bw2")
KL = [2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0, 5.5, 6.0]
FS = 50
DAY = 86400 * FS
SBD = 9
QW = 60 * FS
OUT = RES / "X132_rows.jsonl"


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
    units = sorted(sm16.SEL["stations"])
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
        lk = {}
        for d_, fn, kw in grid:
            if d_ != "GLs":
                continue
            z, s, _ = fn(y, **kw)
            for kk in KL:
                lk[f"{D.sname(d_, kw)}|{kk}"] = look(np.sort(core.events_paged(z, s, kk, kk, 0, MERGE)))
            del z, s
        row = dict(tag=tag, unit=u, n_truth=len(tru), n_queries=len(q), days=n / DAY, b1=b1, lk=lk)
        print(json.dumps(dict(tag=tag, unit=u, n_truth=len(tru), lkmax=max(sum(v) for v in lk.values()),
                              b1max=max(sum(v) for v in b1.values()) if b1 else 0)), flush=True)
        with open(OUT, "a") as fh:
            fh.write(json.dumps(row) + "\n")


def report():
    import numpy as np
    import pandas as pd
    df = pd.DataFrame([json.loads(l) for l in open(OUT)]).drop_duplicates(["tag", "unit"], keep="last")

    def held(g, r, key):
        others = g[g.unit != r.unit]
        names = sorted(getattr(r, key))
        sc = {nm: np.nanmean([np.mean(getattr(o, key)[nm]) if o.n_truth else np.nan for o in others.itertuples()]) for nm in names}
        return max(names, key=lambda m: (sc[m] if np.isfinite(sc[m]) else -1, m))
    rows = []
    for tag, g in df.groupby("tag", sort=False):
        for r in g.itertuples():
            bb, ll = held(g, r, "b1"), held(g, r, "lk")
            rows.append(dict(tag=tag, unit=r.unit, n=r.n_truth, b1=sum(r.b1[bb]), b1s=bb, lk=sum(r.lk[ll]), lks=ll, q=r.n_queries / r.days))
    t = pd.DataFrame(rows)
    L = ["# X132: lookups with a query-type-tuned theta vs the full-share fixed trigger (2026-12-04, registered)", "",
         "B1 as X128. Lookups: GLs structure x k held out on lookup recall (other stations of the same window/deployment). "
         "Unqueried truth counts as missed.", "",
         "| set | station | truth | B1 (structure) | lookups (theta) | queries/day |", "|---|---|---|---|---|---|"]
    for r in t.itertuples():
        L.append(f"| {r.tag} | {r.unit} | {r.n} | {r.b1} ({r.b1s}) | {r.lk} ({r.lks}) | {r.q:.1f} |")
    c = t[t.tag.isin(CONF)]
    dv = t[~t.tag.isin(CONF)]
    out = []
    for nm, d in (("AACSE new stations (confirmation)", c), ("development (12 stations, report)", dv)):
        if len(d) == 0:
            continue
        N = d.n.sum()
        out.append(f"- {nm}: truth {N}; B1 {d.b1.sum() / max(N, 1):.3f}, lookups {d.lk.sum() / max(N, 1):.3f}")
    L += ["", "Pooled (event-weighted):", ""] + out
    if len(c):
        N = c.n.sum()
        p1 = (c.lk.sum() - c.b1.sum()) / max(N, 1) >= 0.10
        sm = c[c.n > 0].assign(rb=lambda d: d.b1 / d.n, rl=lambda d: d.lk / d.n).groupby("tag")[["rb", "rl"]].mean()
        p2 = bool((sm.rl >= sm.rb).all()) and len(sm) == 2
        L += ["", "Station means: " + "; ".join(f"{i}: B1 {v.rb:.3f}, lookups {v.rl:.3f}" for i, v in sm.iterrows()), "",
              "## Decisions (fixed before computing)", "",
              f"- P1 (confirmation lookups - B1 >= +0.10): {(c.lk.sum() - c.b1.sum()) / max(N, 1):+.3f} -> **{'supported' if p1 else 'not supported'}**",
              f"- P2 (lookups >= B1 in both windows, station means): **{'supported' if p2 else 'not supported'}**"]
    txt = "\n".join(L) + "\n"
    (RES / "X132_lookup_tuned.md").write_text(txt)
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
