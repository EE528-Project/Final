"""X149 (SPEC/experiments.md X149, fixed before computing): pick-time reproduction and stitching of split answers on the
20 stations' pressure channels (float host model, X127 conventions).

    cd host && python3 -P exp2/x149.py dep <tag>     # one deployment
    cd host && python3 -P exp2/x149.py run | report
"""
import sys as _s, pathlib as _p, os, json, subprocess
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
ROOT = _p.Path(__file__).resolve().parents[2]
RES = ROOT / "results"
OUTD = RES / "x149"
DEPS = {"X116b": "obsP_obs7d_x116b", "X120": "obsP_obs_aacse", "X123": "obsP_obs_gorda", "X129bw1": "obsP_obs_aacse2_w1"}
FS = 50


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

        z, s, _ = D.d2_running(y, **kw); e_str = evs(z, s, 0)
        tru = [r for r in ev if r["snr"] >= sm16.SNR_MIN and r["a"] >= A0 and r["b"] <= n]

        def first(e, a, b):
            w = e[(e >= a) & (e < b)]
            return int(w[0]) if len(w) else None
        for r in tru:
            a, b = r["a"], r["b"]; s0, s1 = a // P, (b + P - 1) // P
            if s0 - 1 - L < 0:
                continue
            p_str = first(e_str, a, b)
            p_g1, p_g2 = first(gl(s0, s1), a, b), first(gl(s0 - 1, s1), a, b)
            p_c1, p_c2 = first(cw(s0, s1), a, b), first(cw(s0 - 1, s1), a, b)
            row = dict(part="A", tag=tag, unit=u, theta=[st, k], L=L, p_str=p_str, p_g1=p_g1, p_g2=p_g2, p_c1=p_c1, p_c2=p_c2)
            with open(out, "a") as fh:
                fh.write(json.dumps(row) + "\n")
        for d0 in range(A0 // P, npg, day):
            d1 = min(npg, d0 + day)
            if d1 - d0 < 2 or d0 - L < 0:
                continue
            rr = int(rng.integers(d0 + 1, d1))
            for name, fn in (("CW", cw), ("GLs", gl)):
                one = fn(d0, d1); re_ = fn(rr, d1)
                merged = np.concatenate([one[one < rr * P], re_])
                diff = len(np.setxor1d(one, merged))
                row = dict(part="B", tag=tag, unit=u, method=name, d0=d0, r=rr, n_one=len(one), n_merged=len(merged), n_diff=int(diff))
                with open(out, "a") as fh:
                    fh.write(json.dumps(row) + "\n")
        print(tag, u, flush=True)


def run():
    for tag in DEPS:
        if (OUTD / f"{tag}.jsonl").exists() and tag == "X116b":
            continue
        subprocess.run([_s.executable, "-P", __file__, "dep", tag], check=True)


def report():
    import numpy as np
    import pandas as pd
    df = pd.concat([pd.DataFrame([json.loads(l) for l in open(f)]) for f in sorted(OUTD.glob("*.jsonl"))])
    A = df[df.part == "A"]; B = df[df.part == "B"]
    both = A[A.p_str.notna() & A.p_g1.notna()]
    a1 = (both.p_str == both.p_g1).mean()
    c = A[A.p_c1.notna() | A.p_c2.notna()]
    cdiff = c[(c.p_c1 != c.p_c2)]
    a2 = len(cdiff) / max(1, len(c))
    dt = (cdiff.p_c1 - cdiff.p_c2).abs().dropna() / FS * 1000
    g = A[A.p_g1.notna() | A.p_g2.notna()]
    a3 = int((g.p_g1 != g.p_g2).sum())
    L = ["# X149: pick-time reproduction and stitching on pressure channels (registered)", "",
         f"A: visible earthquakes with a lookup: {len(A)}; with streaming and fixed-start picks: {len(both)}.", "",
         "| quantity | value |", "|---|---|",
         f"| A1 fixed-start pick = streaming pick (same sample) | {a1:.3f} |",
         f"| A2 continuous warm-up: overlapping requests give different picks | {a2:.4f} ({len(cdiff)} of {len(c)}) |",
         f"| A2 abs pick difference when different (ms): median / max | {dt.median() if len(dt) else float('nan'):.0f} / {dt.max() if len(dt) else float('nan'):.0f} |",
         f"| A3 fixed start: overlapping requests differ (gate) | {a3} |"]
    for (m), gB in B.groupby("method"):
        L.append(f"| B {m}: station-days whose stitched list differs | {(gB.n_diff > 0).mean():.3f} ({int((gB.n_diff > 0).sum())} of {len(gB)}); events differing median / max {gB[gB.n_diff > 0].n_diff.median() if (gB.n_diff > 0).any() else 0:.0f} / {gB.n_diff.max()} |")
    b1 = (B[B.method == "CW"].n_diff > 0).mean(); b2 = int((B[B.method == "GLs"].n_diff > 0).sum())
    L += ["", "## Decisions (fixed before computing)", "",
          f"- gates: A3 = {a3}, B2 = {b2} -> {'met' if a3 == 0 and b2 == 0 else 'NOT MET (implementation error)'}",
          f"- A1 (>= 0.95): {a1:.3f} -> **{'supported' if a1 >= 0.95 else 'not supported'}**",
          f"- A2 (<= 0.02): {a2:.4f} -> **{'supported' if a2 <= 0.02 else 'not supported'}**",
          f"- B1 (CW stitched differs on >= 5 % of station-days): {b1:.3f} -> **{'supported' if b1 >= 0.05 else 'not supported'}**"]
    txt = "\n".join(L) + "\n"; (RES / "X149_consistency.md").write_text(txt); print(txt)


if __name__ == "__main__":
    c = _s.argv[1]
    dep(_s.argv[2]) if c == "dep" else run() if c == "run" else report()
