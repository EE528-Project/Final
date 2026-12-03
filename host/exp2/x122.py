"""X122 (SPEC/experiments.md X122, fixed before computing): end-to-end trace simulation on the OBS deployments.

    cd host && python3 -P exp2/x122.py dep obs7d_x116b X116b   # one deployment (subprocess; sm16 reads OBS_DIR)
    cd host && python3 -P exp2/x122.py all                     # both deployments, then report -> results/X122_e2e.md
"""
import sys as _s, pathlib as _p, os, json, subprocess
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
ROOT = _p.Path(__file__).resolve().parents[2]
RES = ROOT / "results"
DEPS = [("obs7d_x116b", "X116b"), ("obs_aacse", "X120")]
RANK = os.environ.get("X122_POLICY") == "rank"      # X122b: requests by peak within the day, rest dropped
OUTTAG = "X122b" if RANK else "X122"
ALL_DEPS = DEPS + [("obs_gorda", "X123")]
SHARE = 4_000_000          # Iridium dial-up, 20 % of the budget, bytes per daily contact
QUERY_B = 50
ENTRY_B = 8
FS = 50
WIN_S = 60
WIN_B = 2 * WIN_S * FS * 2  # +-60 s, 16 bit = 12,000 B
DAY = 86400 * FS


def choose(curves, units, det):
    """theta for each unit: on the other units, largest k with mean recall >= 0.95, then the structure with the smallest
    mean bytes at that k (if no k reaches 0.95: the k with the largest mean recall, smallest bytes)."""
    import pandas as pd
    df = curves[(curves.det == det) & (curves.n_truth > 0)].copy()
    df["recall"] = df.tp / df.n_truth.clip(lower=1)
    out = {}
    for u in units:
        o = df[df.group.isin([w for w in units if w != u])]
        g = o.groupby(["struct", "knob"]).agg(r=("recall", "mean"), b=("bytes", "mean")).reset_index()
        ok = g[g.r >= 0.95]
        if len(ok):
            kbest = ok.knob.max()
            row = ok[ok.knob == kbest].sort_values(["b", "struct"]).iloc[0]
        else:
            row = g.sort_values(["r", "b"], ascending=[False, True]).iloc[0]
        out[u] = (row.struct, float(row.knob))
    return out


def choose_all(curves, det):
    """theta from all units of another deployment (same rule, nothing held out)."""
    df = curves[(curves.det == det) & (curves.n_truth > 0)].copy()
    df["recall"] = df.tp / df.n_truth.clip(lower=1)
    g = df.groupby(["struct", "knob"]).agg(r=("recall", "mean"), b=("bytes", "mean")).reset_index()
    ok = g[g.r >= 0.95]
    if len(ok):
        kbest = ok.knob.max()
        row = ok[ok.knob == kbest].sort_values(["b", "struct"]).iloc[0]
    else:
        row = g.sort_values(["r", "b"], ascending=[False, True]).iloc[0]
    return row.struct, float(row.knob)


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
    if tag == "X123":
        cur_o = pd.concat([pd.read_csv(RES / f"{t}_curves.csv.gz") for _, t in DEPS])
    else:
        other = [t for d, t in DEPS if t != tag][0]
        cur_o = pd.read_csv(RES / f"{other}_curves.csv.gz")
    cur = pd.read_csv(RES / f"{tag}_curves.csv.gz")
    units = sorted(cur.group.unique())
    thS = choose(cur, units, "GLs")
    thF = choose_all(cur_o, "D2p")
    G = {(d, D.sname(d, kw)): (fn, kw) for d, fn, kw in grid_sm13()}
    rows = []
    for u in units:
        xi, ev, _ = sm16.load(u)
        h = x26.q15(firwin(16, sm16.BAND, pass_zero=False, fs=sm16.FS), safe=True)
        y = golden.filter_y(xi, h, 0, len(xi) // P).astype(float)
        tru = [r for r in ev if r["snr"] >= sm16.SNR_MIN and r["a"] >= A0]
        tp = np.array(sorted(r["tp"] for r in tru), np.int64)          # absolute sample index (same frame as y)
        res = dict(unit=u, tag=tag, n_truth=len(tp), thS=thS[u], thF=thF)
        for name, (det, (st, k)) in (("S", ("GLs", thS[u])), ("F", ("D2p", thF))):
            fn, kw = G[(det, st)]
            z, s, _ = fn(y, **kw)
            pos = core.events_paged(z, s, k, k, 0, MERGE)
            pos = pos[pos >= A0]
            pk = np.abs(z[pos])
            del z, s
            ndays = len(y) // DAY + 1
            day = pos // DAY
            backlog = []                     # (day, -peak or time, pos)
            arrive = {}                      # pos -> contact index (contact c happens at the start of day c, covering day c-1)
            maxb = 0
            for c in range(1, ndays + 1):
                b = 0
                sel = np.flatnonzero(day == c - 1)
                if name == "S":
                    b += QUERY_B + ENTRY_B * len(sel)
                    backlog += [(c - 1, -pk[i], int(pos[i])) for i in sel]
                else:
                    backlog += [(c - 1, int(pos[i]), int(pos[i])) for i in sel]
                if RANK and name == "S":
                    backlog = sorted(it for it in backlog if it[0] == c - 1)     # today's list only, by peak
                    n_ok = max(0, (SHARE - b) // WIN_B)
                    for it in backlog[:n_ok]:
                        b += WIN_B
                        arrive[it[2]] = c
                    backlog = []
                    maxb = max(maxb, b)
                    continue
                backlog.sort()
                keep = []
                for item in backlog:
                    if b + WIN_B <= SHARE:
                        b += WIN_B
                        arrive[item[2]] = c
                    else:
                        keep.append(item)
                backlog = keep
                maxb = max(maxb, b)
            ap = np.array(sorted(arrive), np.int64)
            ac = np.array([arrive[p] for p in ap], np.int64)
            d1 = d7 = 0
            for t in tp:
                ed = t // DAY
                hit = np.flatnonzero(np.abs(ap - t) <= WIN_S * FS)
                if len(hit):
                    first = ac[hit].min()
                    d1 += first <= ed + 1
                    d7 += first <= ed + 7
            n = max(len(tp), 1)
            res.update({f"{name}_cand_per_day": len(pos) / (len(y) / DAY), f"{name}_d1": d1 / n, f"{name}_d7": d7 / n,
                        f"{name}_maxbytes": maxb, f"{name}_backlog_end": len(backlog)})
        # S5: day d asked from day d (A) and from day d-1 (B)
        st, k = thS[u]
        fn, kw = G[("GLs", st)]
        Ts = kw["Ts"]
        Ls = lstar(Ts)
        diff_fixed = diff_cont = pages = 0
        ppd = DAY // P
        for d in range(2, len(y) // DAY):
            a0, b0 = d * DAY // P * P, (d - 1) * DAY // P * P
            e0 = min(len(y), (d + 1) * DAY // P * P)
            outs = {}
            for tagq, q0 in (("A", a0), ("B", b0)):
                lo = q0 - Ls * P
                zf, sf, _ = fn(y[lo:e0], **kw)
                pf = core.events_paged(zf, sf, k, k, 0, MERGE) + lo
                zc, sc, _ = D.d2_running_pagestart(y[lo:e0], **kw)
                pc = core.events_paged(zc, sc, k, k, 0, MERGE) + lo
                outs[tagq] = (pf[pf >= a0], pc[pc >= a0])
            for j in range(a0 // P, e0 // P):
                pages += 1
                lo_, hi_ = j * P, (j + 1) * P
                fa = outs["A"][0][(outs["A"][0] >= lo_) & (outs["A"][0] < hi_)]
                fb = outs["B"][0][(outs["B"][0] >= lo_) & (outs["B"][0] < hi_)]
                ca = outs["A"][1][(outs["A"][1] >= lo_) & (outs["A"][1] < hi_)]
                cb = outs["B"][1][(outs["B"][1] >= lo_) & (outs["B"][1] < hi_)]
                diff_fixed += not np.array_equal(fa, fb)
                diff_cont += not np.array_equal(ca, cb)
        res.update(s5_pages=pages, s5_diff_fixed=diff_fixed, s5_diff_cont=diff_cont, ppd=ppd)
        rows.append(res)
        print(json.dumps(res, default=str), flush=True)
    with open(RES / f"{OUTTAG}_rows.jsonl", "a") as fh:
        for r in rows:
            fh.write(json.dumps(r, default=str) + "\n")


def report():
    import numpy as np
    import pandas as pd
    df = pd.DataFrame([json.loads(l) for l in open(RES / f"{OUTTAG}_rows.jsonl")])
    df = df.drop_duplicates("unit", keep="last").sort_values(["tag", "unit"])
    L = [f"# {OUTTAG}: end-to-end trace simulation, daily dial-up contact (2026-12-03, confirmatory)"
         + (" - S' requests windows by peak within the day, the rest dropped" if RANK else ""), "",
         f"Share {SHARE} B per daily contact; query {QUERY_B} B; list entries {ENTRY_B} B; raw window +-{WIN_S} s at {FS} Hz, 16 bit "
         f"({WIN_B} B). S: stored record, GLs theta from the other stations of the deployment, list then windows by peak. "
         "F: streaming D2p fixed before deployment (theta from the other deployment), windows in time order.", "",
         "| deployment | station | truth | S cand/day | S within 1 d | S within 7 d | F cand/day | F within 1 d | F within 7 d | "
         "max bytes S / F | backlog end S / F | S5 pages differing: fixed / continuous (of pages) |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in df.itertuples():
        L.append(f"| {r.tag} | {r.unit} | {r.n_truth} | {r.S_cand_per_day:.0f} | {r.S_d1:.2f} | {r.S_d7:.2f} | {r.F_cand_per_day:.0f} | "
                 f"{r.F_d1:.2f} | {r.F_d7:.2f} | {r.S_maxbytes} / {r.F_maxbytes} | {r.S_backlog_end} / {r.F_backlog_end} | "
                 f"{r.s5_diff_fixed} / {r.s5_diff_cont} ({r.s5_pages}) |")
    L += ["", "theta: " + "; ".join(f"{r.unit} S {r.thS} F {r.thF}" for r in df.itertuples()), ""]
    if RANK:
        z = df[df.tag == "X123"]
        h1 = len(z) == 4 and float(np.median(z.S_d1)) >= 0.90
        h2 = len(z) == 4 and int((z.S_d7 >= z.F_d7).sum()) >= 3
        g3 = bool((df.S_maxbytes <= SHARE).all() and (df.F_maxbytes <= SHARE).all())
        f = lambda x: "supported" if x else "not supported"  # noqa: E731
        o = df[df.tag != "X123"]
        L += ["## Decisions (fixed before the Z5 analysis)", "",
              f"- H1 (S' within 1 day, median over the Z5 stations >= 0.90): {np.median(z.S_d1) if len(z) else float('nan'):.2f} -> **{f(h1)}**",
              f"- H2 (S' within 7 days >= F on >= 3 of 4 Z5 stations): {int((z.S_d7 >= z.F_d7).sum())} -> **{f(h2)}**",
              f"- G3 (no day over the share): **{f(g3)}**; G4 (fixed-start differing pages): {int(z.s5_diff_fixed.sum())}; "
              f"continuous warm-up differing pages (report): {int(z.s5_diff_cont.sum())}",
              f"- Report only (seen data, X116b + X120 with S'): within 1 day median {np.median(o.S_d1) if len(o) else float('nan'):.2f}; "
              f"S' >= F within 7 days on {int((o.S_d7 >= o.F_d7).sum())} of {len(o)}",
              f"- **Overall: {f(h1 and h2)}**"]
        txt = "\n".join(L) + "\n"
        (RES / f"{OUTTAG}_e2e_rank.md").write_text(txt)
        print(txt)
        return
    g1 = float(np.median(df.S_d1)) >= 0.90
    g2 = int((df.S_d7 >= df.F_d7).sum()) >= 6
    g3 = bool((df.S_maxbytes <= SHARE).all() and (df.F_maxbytes <= SHARE).all())
    g4 = int(df.s5_diff_fixed.sum()) == 0
    g5 = int((df.s5_diff_cont > 0).sum()) >= 1
    f = lambda x: "supported" if x else "not supported"  # noqa: E731
    L += ["## Decisions (fixed before computing)", "",
          f"- G1 (S within 1 day, median over {len(df)} stations >= 0.90): {np.median(df.S_d1):.2f} -> **{f(g1)}**",
          f"- G2 (S within 7 days >= F on >= 6 of 8): {int((df.S_d7 >= df.F_d7).sum())} -> **{f(g2)}**",
          f"- G3 (no day over the share; implementation check): **{f(g3)}**",
          f"- G4 (fixed-start: no differing page): {int(df.s5_diff_fixed.sum())} -> **{f(g4)}**",
          f"- G5 (continuous warm-up differs on >= 1 station): {int((df.s5_diff_cont > 0).sum())} stations, "
          f"{int(df.s5_diff_cont.sum())} pages -> **{f(g5)}**",
          f"- **Overall: {f(g1 and g2 and g4 and g5)}**"]
    txt = "\n".join(L) + "\n"
    (RES / "X122_e2e.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    cmd = _s.argv[1]
    if cmd == "dep":
        dep(_s.argv[2], _s.argv[3])
    elif cmd == "report":
        report()
    else:
        (RES / f"{OUTTAG}_rows.jsonl").unlink(missing_ok=True)
        for d, t in (ALL_DEPS if RANK else DEPS):
            subprocess.run([_s.executable, "-P", __file__, "dep", d, t], check=True)
        report()
