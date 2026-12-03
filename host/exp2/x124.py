"""X124 (SPEC/experiments.md X124, fixed before computing): does query dependence change answers at operating points?

    cd host && python3 -P exp2/x124.py all     # 12 OBS stations (X116b, X120, X123) -> results/X124_s5_pain.md
"""
import sys as _s, pathlib as _p, os, json, subprocess
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
ROOT = _p.Path(__file__).resolve().parents[2]
RES = ROOT / "results"
DEPS = [("obs7d_x116b", "X116b"), ("obs_aacse", "X120"), ("obs_gorda", "X123")]
FS = 50
DAY = 86400 * FS
PRE_S, LEN_S = 120, 600
OUT = RES / "X124_rows.jsonl"


def dep(dirname, tag):
    os.environ["OBS_DIR"] = str(ROOT / "host" / "realdata" / dirname)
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
    cur = pd.read_csv(RES / f"{tag}_curves.csv.gz")
    units = sorted(cur.group.unique())
    th = choose(cur, units, "GLs")
    G = {(d, D.sname(d, kw)): (fn, kw) for d, fn, kw in grid_sm13()}
    for u in units:
        xi, ev, _ = sm16.load(u)
        h = x26.q15(firwin(16, sm16.BAND, pass_zero=False, fs=sm16.FS), safe=True)
        y = golden.filter_y(xi, h, 0, len(xi) // P).astype(float)
        n = (len(y) // P) * P
        st, k = th[u]
        fix, kw = G[("GLs", st)]
        Ls = lstar(kw["Ts"])

        def cont(lo, hi):
            z, s, _ = D.d2_running_pagestart(y[lo:hi], **kw)
            return core.events_paged(z, s, k, k, 0, MERGE) + lo

        def fixed(lo, hi):
            z, s, _ = fix(y[lo:hi], **kw)
            return core.events_paged(z, s, k, k, 0, MERGE) + lo

        dc, df_ = [], []
        for d in range(n // DAY + 1):
            q0, e = (d * DAY) // P * P, min(n, ((d + 1) * DAY) // P * P)
            if e <= q0:
                continue
            lo = max(0, q0 - Ls * P)
            a = cont(lo, e); dc.append(a[a >= q0])
            b = fixed(lo, e); df_.append(b[b >= q0])
        Dc, Df = np.concatenate(dc), np.concatenate(df_)
        nl = diff_c = diff_f = ev_diff = ev_union = 0
        truth_flip = 0
        truth_n = 0
        for r in ev:
            sp = (r["tp"] - PRE_S * FS) // P
            ep = -(-(r["tp"] - PRE_S * FS + LEN_S * FS) // P)
            if sp - Ls < 0 or ep * P > n or sp * P < A0:
                continue
            lo, a0, a1 = (sp - Ls) * P, sp * P, ep * P
            ec = cont(lo, a1); ec = ec[ec >= a0]
            ef = fixed(lo, a1); ef = ef[ef >= a0]
            dcs = Dc[(Dc >= a0) & (Dc < a1)]
            dfs = Df[(Df >= a0) & (Df < a1)]
            nl += 1
            sc, sd = set(ec.tolist()), set(dcs.tolist())
            diff_c += sc != sd
            diff_f += not np.array_equal(ef, dfs)
            ev_diff += len(sc ^ sd)
            ev_union += len(sc | sd)
            if r["snr"] >= sm16.SNR_MIN and a0 <= r["a"] and r["b"] <= a1:
                truth_n += 1
                hd = bool(((dcs >= r["a"]) & (dcs < r["b"])).any())
                he = bool(((ec >= r["a"]) & (ec < r["b"])).any())
                truth_flip += hd != he
        row = dict(tag=tag, unit=u, theta=[st, k], Ls=Ls, lookups=nl, diff_cont=diff_c, diff_fixed=diff_f,
                   ev_diff=ev_diff, ev_union=ev_union, truth_in_lookups=truth_n, truth_flip=truth_flip,
                   daily_events_per_day=len(Dc) / (n / DAY))
        print(json.dumps(row), flush=True)
        with open(OUT, "a") as fh:
            fh.write(json.dumps(row) + "\n")


def report():
    import pandas as pd
    df = pd.DataFrame([json.loads(l) for l in open(OUT)]).drop_duplicates("unit", keep="last")
    L = ["# X124: does query dependence change answers at operating points? (2026-12-03, decisive)", "",
         f"Lookups: one per cataloged earthquake (ComCat M >= 1 within 200 km), from the page holding P - {PRE_S} s, "
         f"{LEN_S} s long; compared with the daily queries on the same pages. Continuous warm-up = field practice "
         "(page statistics L* pages before the query start, run on); fixed-start = GLs.", "",
         "| deployment | station | theta | events/day | lookups | differing lookups (continuous) | differing events / union | "
         "truth flips (of truth in lookups) | differing lookups (fixed-start) |", "|---|---|---|---|---|---|---|---|---|"]
    for r in df.itertuples():
        L.append(f"| {r.tag} | {r.unit} | {r.theta[0]} k={r.theta[1]} | {r.daily_events_per_day:.0f} | {r.lookups} | "
                 f"{r.diff_cont} ({100 * r.diff_cont / max(r.lookups, 1):.2f} %) | {r.ev_diff} / {r.ev_union} | "
                 f"{r.truth_flip} ({r.truth_in_lookups}) | {r.diff_fixed} |")
    tot = df.lookups.sum()
    frac = df.diff_cont.sum() / max(tot, 1)
    p1 = frac >= 0.01
    p2 = int(df.truth_flip.sum()) >= 1
    L += ["", "## Decisions (fixed before computing)", "",
          f"- P1 (continuous warm-up: differing lookups, pooled >= 1 %): {df.diff_cont.sum()} / {tot} = {100 * frac:.2f} % -> "
          f"**{'supported' if p1 else 'not supported'}**",
          f"- P2 (report: truth earthquakes whose detection flips >= 1): {int(df.truth_flip.sum())} -> "
          f"**{'supported' if p2 else 'not supported'}**",
          f"- Implementation check (fixed-start differing lookups = 0): {int(df.diff_fixed.sum())}",
          f"- **Direction (fixed in the rule): {'keep S5 at the centre (v6)' if p1 else 'S5 leaves the centre; shorten to the warm-up / page-local / optimality paper'}**"]
    txt = "\n".join(L) + "\n"
    (RES / "X124_s5_pain.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    cmd = _s.argv[1]
    if cmd == "dep":
        dep(_s.argv[2], _s.argv[3])
    elif cmd == "report":
        report()
    else:
        OUT.unlink(missing_ok=True)
        for d, t in DEPS:
            subprocess.run([_s.executable, "-P", __file__, "dep", d, t], check=True)
        report()
