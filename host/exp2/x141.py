"""X141 (SPEC/experiments.md X141, fixed before computing): write-time low-threshold log (B2, theta fixed on the
development stations) vs catalog lookups (X132 rows).

    cd host && python3 -P exp2/x141.py all | report
"""
import sys as _s, pathlib as _p, os, json, subprocess
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
import x132  # noqa: E402
ROOT = x132.ROOT
RES = x132.RES
OUT = RES / "X141_rows.jsonl"
DEV = ("X116b", "X120", "X123")


def dep(dirname, tag):
    os.environ["OBS_DIR"] = str(ROOT / "host" / "realdata" / dirname)
    import numpy as np
    from scipy.signal import firwin
    import sm16
    import core
    import dets as D
    import x26
    from sm13 import grid_sm13, MERGE, A0, P
    from x6 import golden
    QW, DAY, SBD = x132.QW, x132.DAY, x132.SBD
    for u in sorted(sm16.SEL["stations"]):
        xi, ev, _ = sm16.load(u)
        h = x26.q15(firwin(16, sm16.BAND, pass_zero=False, fs=sm16.FS), safe=True)
        y = golden.filter_y(xi, h, 0, len(xi) // P).astype(float)
        n = (len(y) // P) * P
        y = y[:n]
        tru = [r for r in ev if r["snr"] >= sm16.SNR_MIN and r["a"] >= A0 and r["b"] <= n]
        cat = [r for r in ev if r["tp"] - QW >= A0 and r["tp"] + QW <= n]
        q = []
        for d in sorted({r["tp"] // DAY for r in cat}):
            q += sorted([r for r in cat if r["tp"] // DAY == d], key=lambda r: (-r["mag"], r["km"]))[:SBD]
        qid = {r["id"] for r in q}

        def look(e):
            out = []
            for r in tru:
                if r["id"] not in qid:
                    out.append(False); continue
                w = e[(e >= r["tp"] - QW) & (e <= r["tp"] + QW)]
                out.append(bool(len(w)) and bool(r["a"] <= w[0] < r["b"]))
            return out
        lg, per_day = {}, {}
        for d_, fn, kw in grid_sm13():
            if d_ != "D2p":
                continue
            z, s, _ = fn(y, **kw)
            for kk in x132.KL:
                e = np.sort(core.events_paged(z, s, kk, kk, 0, MERGE))
                e = e[e >= A0]
                nm = f"{D.sname(d_, kw)}|{kk}"
                lg[nm] = look(e); per_day[nm] = len(e) / (n / DAY)
            del z, s
        row = dict(tag=tag, unit=u, n_truth=len(tru), lg=lg, per_day=per_day)
        print(json.dumps(dict(tag=tag, unit=u, n_truth=len(tru), lgmax=max(sum(v) for v in lg.values()))), flush=True)
        with open(OUT, "a") as fh:
            fh.write(json.dumps(row) + "\n")


def report():
    import numpy as np
    import pandas as pd
    lg = pd.DataFrame([json.loads(l) for l in open(OUT)]).drop_duplicates(["tag", "unit"], keep="last")
    lk = pd.DataFrame([json.loads(l) for l in open(x132.OUT)]).drop_duplicates(["tag", "unit"], keep="last")
    dev = lg[lg.tag.isin(DEV)]
    names = sorted(dev.iloc[0].lg)
    pooled = {nm: sum(sum(r.lg[nm]) for r in dev.itertuples()) / max(dev.n_truth.sum(), 1) for nm in names}
    th = max(names, key=lambda m: (pooled[m], m))

    def held(g, r, key):
        others = g[g.unit != r.unit]
        nms = sorted(getattr(r, key))
        sc = {m: np.nanmean([np.mean(getattr(o, key)[m]) if o.n_truth else np.nan for o in others.itertuples()]) for m in nms}
        return max(nms, key=lambda m: (sc[m] if np.isfinite(sc[m]) else -1, m))
    rows = []
    for tag in x132.CONF:
        g, gk = lg[lg.tag == tag], lk[lk.tag == tag]
        for r in g.itertuples():
            rk = gk[gk.unit == r.unit].iloc[0]
            ll = held(gk, rk, "lk")
            hb = held(g, r, "lg")
            rows.append(dict(tag=tag, unit=r.unit, n=r.n_truth, lk=sum(rk.lk[ll]), b2=sum(r.lg[th]), b2h=sum(r.lg[hb]),
                             ent=r.per_day[th]))
    t = pd.DataFrame(rows); N = t.n.sum()
    d = (t.lk.sum() - t.b2.sum()) / max(N, 1)
    L = ["# X141: write-time low-threshold log (B2) vs catalog lookups, X132 confirmation stations (registered)", "",
         f"B2 theta fixed before deployment on the 12 development stations: {th} (pooled lookup recall {pooled[th]:.3f}). "
         "Lookups as X132 (GLs, theta held out on the other stations of the same window).", "",
         "| set | station | truth | lookups | B2 (pre-deployment theta) | B2 held-out (report) | B2 log entries/day |", "|---|---|---|---|---|---|---|"]
    for r in t.itertuples():
        L.append(f"| {r.tag} | {r.unit} | {r.n} | {r.lk} | {r.b2} | {r.b2h} | {r.ent:.0f} |")
    L += ["", f"Pooled: truth {N}; lookups {t.lk.sum() / N:.3f}, B2 {t.b2.sum() / N:.3f}, B2 held-out {t.b2h.sum() / N:.3f}; "
          f"B2 log median {t.ent.median():.0f} entries/day ({8 * t.ent.median() / 1024:.1f} KB/day at 8 B)", "",
          "## Decisions (fixed before computing)", "",
          f"- Q1 (lookups - B2 >= +0.05): {d:+.3f} -> **{'supported' if d >= 0.05 else 'not supported'}**"]
    txt = "\n".join(L) + "\n"
    (RES / "X141_writetime_log.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    c = _s.argv[1]
    if c == "dep":
        dep(_s.argv[2], _s.argv[3])
    elif c == "report":
        report()
    else:
        OUT.unlink(missing_ok=True)
        for d, t in x132.DEPS:
            if t in DEV or t in x132.CONF:
                subprocess.run([_s.executable, "-P", __file__, "dep", d, t], check=True)
        report()
