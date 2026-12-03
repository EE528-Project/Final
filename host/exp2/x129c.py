"""X129c: the parts of the X129b rule the curve script did not compute, on X129b W1 (the judged window):
F4 = X127 event agreement at the same held-out theta (GLs vs streaming D2p), and the F3 bootstrap CI.
The curve script kept no event-level hits at ten times the true-event bytes, so the CI is computed event-level at the
held-out operating point (same theta for both starts); stated as such in the result.

    cd host && python3 -P exp2/x129c.py      # -> results/X129c_aacse2_w1_f3f4.md
"""
import sys as _s, pathlib as _p, os, json, math
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
ROOT = _p.Path(__file__).resolve().parents[2]
RES = ROOT / "results"
os.environ["OBS_DIR"] = str(ROOT / "host" / "realdata" / "obs_aacse2_w1")
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.signal import firwin  # noqa: E402
import steim_fast; steim_fast.patch()  # noqa: E402,E702
import sm16, core, x26  # noqa: E402,E401
import dets as D  # noqa: E402
from sm13 import grid_sm13, MERGE, A0, P  # noqa: E402
from x6 import golden  # noqa: E402
from x122 import choose  # noqa: E402
from x127 import match  # noqa: E402

TAG = "X129bw1"
EPS = float(_s.argv[1]) if len(_s.argv) > 1 else 0.05
OUTMD = "X129c_aacse2_w1_f3f4.md" if EPS == 0.05 else "X134_obs_eps.md"
cur = pd.read_csv(RES / f"{TAG}_curves.csv.gz")
units = sorted(cur.group.unique())
th = choose(cur, units, "GLs")
G = {(d, D.sname(d, kw)): (fn, kw) for d, fn, kw in grid_sm13()}
rows, hs, hf = [], [], []
for u in units:
    xi, ev, _ = sm16.load(u)
    h = x26.q15(firwin(16, sm16.BAND, pass_zero=False, fs=sm16.FS), safe=True)
    y = golden.filter_y(xi, h, 0, len(xi) // P).astype(float)
    n = (len(y) // P) * P
    y = y[:n]
    st, k = th[u]
    fix, kw = G[("GLs", st)]
    if EPS != 0.05:                                    # X134: smaller residual, L = ceil(Ts/P ln(1/eps))
        fix = D.lookback(D.d2_running_pagestart, max(1, math.ceil(kw["Ts"] / P * math.log(1 / EPS))))
    ev_of = lambda z, s: np.sort((lambda e: e[e >= A0])(core.events_paged(z, s, k, k, 0, MERGE)))  # noqa: E731
    z, s, _ = D.d2_running(y, **kw); es = ev_of(z, s)
    z, s, _ = fix(y, **kw); ef = ev_of(z, s)
    del z, s
    tru = [r for r in ev if r["snr"] >= sm16.SNR_MIN and r["a"] >= A0 and r["b"] <= n]
    a = [bool(((es >= r["a"]) & (es < r["b"])).any()) for r in tru]
    b = [bool(((ef >= r["a"]) & (ef < r["b"])).any()) for r in tru]
    hs += a; hf += b
    pr = min(match(ef, es), match(es, ef))
    rows.append(dict(unit=u, theta=f"{st} k={k}", n_str=len(es), n_fix=len(ef), pairs=pr, J=pr / max(len(es) + len(ef) - pr, 1),
                     truth=len(tru), d_str=sum(a), d_fix=sum(b)))
    print(json.dumps(rows[-1]), flush=True)
df = pd.DataFrame(rows)
Jp = df.pairs.sum() / max(df.n_str.sum() + df.n_fix.sum() - df.pairs.sum(), 1)
hs, hf = np.array(hs, float), np.array(hf, float)
rng = np.random.default_rng(129)
bs = [(hf[i] - hs[i]).mean() for i in (rng.integers(0, len(hs), len(hs)) for _ in range(2000))]
lo, hi = np.percentile(bs, [2.5, 97.5])
L = [f"# {'X129c' if EPS == 0.05 else 'X134'}: X129b W1 event agreement, eps = {EPS:g} (2026-12-04)", "",
     "Same held-out theta (GLs structure and k chosen on the other stations, x122.choose) for the streaming trigger (D2p, "
     "whole record) and the fixed-start warm-up (GLs). Pair = event within 1 s; J = pairs / union.", "",
     "| station | theta | events stream / fixed | J | truth | detected stream / fixed |", "|---|---|---|---|---|---|"]
L += [f"| {r.unit} | {r.theta} | {r.n_str} / {r.n_fix} | {r.J:.4f} | {r.truth} | {r.d_str} / {r.d_fix} |" for r in df.itertuples()]
L += ["", "## Decisions (X129 rule, fixed before download)", "",
      f"- F4 (event agreement pooled >= 0.99): {Jp:.4f} (min {df.J.min():.4f}) -> **{'supported' if Jp >= 0.99 else 'not supported'}**",
      f"- F3 bootstrap (event-level, 2,000 resamples, at the held-out operating point; the curve script kept no event-level "
      f"hits at 10x): mean {(hf - hs).mean():+.4f}, 95 % CI [{lo:+.4f}, {hi:+.4f}] -> lower bound >= -0.05: "
      f"**{'supported' if lo >= -0.05 else 'not supported'}**"]
txt = "\n".join(L) + "\n"
(RES / OUTMD).write_text(txt)
print(txt)
