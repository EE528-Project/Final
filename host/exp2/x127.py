"""X127 (SPEC/experiments.md X127, fixed before computing): event-level agreement at the same theta between the
streaming trigger (whole record, one run), the fixed-start warm-up (GLs) and a day restart (page statistics at 00:00).

    cd host && python3 -P exp2/x127.py all     # 12 OBS stations -> results/X127_event_agreement.md
"""
import sys as _s, pathlib as _p, os, json, subprocess
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _jobs import JOBS  # noqa: E402
ROOT = _p.Path(__file__).resolve().parents[2]
RES = ROOT / "results"
DEPS = [("obs7d_x116b", "X116b"), ("obs_aacse", "X120"), ("obs_gorda", "X123")]
FS = 50
DAY = 86400 * FS
TOL = 50
OUT = RES / "X127_rows.jsonl"


def match(a, b, tol=TOL):
    """number of events of a with a partner in b within tol samples (both sorted)."""
    import numpy as np
    if len(a) == 0 or len(b) == 0:
        return 0
    i = np.clip(np.searchsorted(b, a), 1, len(b) - 1)
    d = np.minimum(np.abs(b[i - 1] - a), np.abs(b[i] - a))
    if len(b) == 1:
        d = np.abs(b[0] - a)
    return int((d <= tol).sum())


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
    G = {(d, D.sname(d, kw)): (fn, kw) for d, fn, kw in grid_sm13()}
    for u in units:
        xi, ev, _ = sm16.load(u)
        h = x26.q15(firwin(16, sm16.BAND, pass_zero=False, fs=sm16.FS), safe=True)
        y = golden.filter_y(xi, h, 0, len(xi) // P).astype(float)
        n = (len(y) // P) * P
        y = y[:n]
        st, k = th[u]
        fix, kw = G[("GLs", st)]

        def ev_of(z, s):
            e = core.events_paged(z, s, k, k, 0, MERGE)
            return np.sort(e[e >= A0])

        z, s, _ = D.d2_running(y, **kw); e_str = ev_of(z, s)
        z, s, _ = fix(y, **kw); e_fix = ev_of(z, s)
        zs, ss = [], []
        for d0 in range(0, n, DAY):
            lo, hi = d0 // P * P, min(n, (d0 + DAY) // P * P)
            if hi <= lo:
                continue
            z, s, _ = D.d2_running_pagestart(y[lo:hi], **kw); zs.append(z); ss.append(s)
        e_day = ev_of(np.concatenate(zs), np.concatenate(ss))
        tru = [r for r in ev if r["snr"] >= sm16.SNR_MIN and r["a"] >= A0 and r["b"] <= n]

        def det(e):
            return sum(bool(((e >= r["a"]) & (e < r["b"])).any()) for r in tru)
        row = dict(tag=tag, unit=u, theta=[st, k], n_str=len(e_str), n_fix=len(e_fix), n_day=len(e_day),
                   m_fix=match(e_fix, e_str), m_str_fix=match(e_str, e_fix),
                   m_day=match(e_day, e_str), m_str_day=match(e_str, e_day),
                   n_truth=len(tru), d_str=det(e_str), d_fix=det(e_fix), d_day=det(e_day))
        print(json.dumps(row), flush=True)
        with open(OUT, "a") as fh:
            fh.write(json.dumps(row) + "\n")


def report():
    import pandas as pd
    df = pd.DataFrame([json.loads(l) for l in open(OUT)]).drop_duplicates("unit", keep="last")

    def J(m, ms, na, nb):
        # pairs = min of matched counts each way; union = na + nb - pairs
        pr = min(m, ms)
        return pr / max(na + nb - pr, 1)
    df["J_fix"] = [J(r.m_fix, r.m_str_fix, r.n_fix, r.n_str) for r in df.itertuples()]
    df["J_day"] = [J(r.m_day, r.m_str_day, r.n_day, r.n_str) for r in df.itertuples()]
    df["dr_fix"] = (df.d_fix - df.d_str) / df.n_truth.clip(lower=1)
    df["dr_day"] = (df.d_day - df.d_str) / df.n_truth.clip(lower=1)
    L = ["# X127: event agreement at the same theta (2026-12-03, registered)", "",
         "Reference: streaming trigger (whole record, one run). Pair = event within 1 s. J = pairs / union. "
         "Truth: earthquakes with SNR >= 5 (same definition as X116b/X120/X123). First A0 pages excluded.", "",
         "| dep | station | theta | events stream / fixed / day | r, p (fixed) | J fixed | J day | truth | det stream / fixed / day |",
         "|---|---|---|---|---|---|---|---|---|"]
    for r in df.itertuples():
        L.append(f"| {r.tag} | {r.unit} | {r.theta[0]} k={r.theta[1]} | {r.n_str} / {r.n_fix} / {r.n_day} | "
                 f"{r.m_str_fix / max(r.n_str, 1):.4f}, {r.m_fix / max(r.n_fix, 1):.4f} | {r.J_fix:.4f} | {r.J_day:.4f} | "
                 f"{r.n_truth} | {r.d_str} / {r.d_fix} / {r.d_day} |")
    pr = sum(min(a, b) for a, b in zip(df.m_fix, df.m_str_fix))
    Jp = pr / max(df.n_fix.sum() + df.n_str.sum() - pr, 1)
    prd = sum(min(a, b) for a, b in zip(df.m_day, df.m_str_day))
    Jd = prd / max(df.n_day.sum() + df.n_str.sum() - prd, 1)
    p1 = Jp >= 0.99 and (df.J_fix >= 0.95).all()
    p2 = (df.dr_fix.abs() <= 0.02).all()
    L += ["", "## Decisions (fixed before computing)", "",
          f"- P1 (fixed-start J pooled >= 0.99 and every station >= 0.95): pooled {Jp:.4f}, min {df.J_fix.min():.4f} "
          f"({df.loc[df.J_fix.idxmin(), 'unit']}) -> **{'supported' if p1 else 'not supported'}**",
          f"- P2 (|truth detection difference| <= 0.02 on every station): max {df.dr_fix.abs().max():.4f} -> "
          f"**{'supported' if p2 else 'not supported'}**",
          f"- P3 (report, day restart): J pooled {Jd:.4f}, min {df.J_day.min():.4f}; truth difference range "
          f"{df.dr_day.min():+.4f} to {df.dr_day.max():+.4f}",
          f"- Truth detected pooled: stream {df.d_str.sum()}, fixed {df.d_fix.sum()}, day {df.d_day.sum()} of {df.n_truth.sum()}"]
    txt = "\n".join(L) + "\n"
    (RES / "X127_event_agreement.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    cmd = _s.argv[1]
    if cmd == "dep":
        dep(_s.argv[2], _s.argv[3])
    elif cmd == "report":
        report()
    else:
        OUT.unlink(missing_ok=True)
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(JOBS) as ex:
            list(ex.map(lambda dt: subprocess.run([_s.executable, "-P", __file__, "dep", *dt], check=True), DEPS))
        report()
