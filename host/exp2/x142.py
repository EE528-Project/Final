"""X142 (SPEC/experiments.md X142, fixed before computing): continuous warm-up vs the fixed-start schedule on the
overlapping C2 lookups (reference model, fixed point).

    cd host && python3 -P exp2/x142.py selftest | run | report
"""
import sys as _s, pathlib as _p, json, math
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
import numpy as np
from scipy.signal import firwin
import x136  # noqa: E402
from x136 import golden, defs, x26, P  # noqa: E402
import pairing  # noqa: E402

RES = x136.ROOT / "results" if hasattr(x136, "ROOT") else _p.Path(__file__).resolve().parents[2] / "results"
OUT = RES / "X142_rows.jsonl"


def cont(yu, K, Ts, a, L, q):
    """Continuous warm-up: one run started from page (a - L)'s statistics, answering pages a..a+q-1."""
    s0 = a - L
    sub = yu[s0 * P:(a + q) * P]
    st = x136._stream_states(sub, int(round(math.log2(x136.TB))), int(round(math.log2(Ts))),
                             x136.F - defs.PAGE_SAMPLES_LOG2, defs.PAGE_SAMPLES_LOG2)
    return x136.ref_stream(sub, st, K, Ts, L, q)


def selftest():
    rec = "Recording_1"
    x, boxes, fs = x136.recording(rec)
    h = x26.q15(firwin(16, [640.0, 8000.0], pass_zero=False, fs=fs), safe=True)
    lk = x136.lookups(rec, x, boxes, fs)[:4]
    ok = 0
    for l in lk:
        xi, yu = x136.unit_signal(x, l["unit"], fs, h)
        for Ts in (512, 8192):
            L = x136.lstar(Ts); s, q = l["start"], l["q"]
            if s - L - 1 < 0:
                continue
            A = s - L - 1
            ch = np.zeros(2 * x136.NPG * P, np.int64); m = min(len(ch), len(xi) - A * P); ch[:m] = xi[A * P:A * P + m]
            defs.FLASH_PAGES = 2 * x136.NPG
            sl = s - A
            W = {k: k - (sl - L) for k in range(sl, sl + q)}
            r = x136.ref_lookback(ch, h, golden.k_to_K(3.0), Ts, W, sl, q)
            defs.FLASH_PAGES = x136.NPG
            c = cont(yu, golden.k_to_K(3.0), Ts, s, L, q)
            ok += int(r == c)
            print(l["start"], Ts, "equal" if r == c else f"DIFF {len(r)} {len(c)}")
    print("selftest equal", ok)


def run():
    OUT.unlink(missing_ok=True)
    for eps in (0.05, 0.005):
        x136.EPS = eps
        for rec in x136.RECS:
            x, boxes, fs = x136.recording(rec)
            h = x26.q15(firwin(16, [640.0, 8000.0], pass_zero=False, fs=fs), safe=True)
            lk = x136.lookups(rec, x, boxes, fs)
            for u in sorted(set(l["unit"] for l in lk)):
                xi, yu = x136.unit_signal(x, u, fs, h)
                for Ts in x136.TSS:
                    L, stv = x136.lstar(Ts), x136.stride(x136.lstar(Ts))
                    states = x136._stream_states(yu, int(round(math.log2(x136.TB))), int(round(math.log2(Ts))),
                                                 x136.F - defs.PAGE_SAMPLES_LOG2, defs.PAGE_SAMPLES_LOG2)
                    for l in [l for l in lk if l["unit"] == u]:
                        s, q = l["start"], l["q"]
                        if s - L < 0 or (s + q + 1) * P > len(yu):
                            continue
                        for kk in x136.KS:
                            K = golden.k_to_K(kk)
                            c1, c2 = cont(yu, K, Ts, s, L, q), cont(yu, K, Ts, s + 1, L, q)
                            sh = [jj for jj in range(q - 1)]
                            a1 = {jj: sorted((p - P, k) for j, p, k in c1 if j == jj + 1) for jj in sh}
                            a2 = {jj: sorted((p, k) for j, p, k in c2 if j == jj) for jj in sh}
                            act = [jj for jj in sh if a1[jj] or a2[jj]]
                            ndiff = sum(a1[jj] != a2[jj] for jj in act)
                            stream = x136.ref_stream(yu, states, K, Ts, s, q)
                            pc, ps = [p for _, p, _ in c1], [p for _, p, _ in stream]
                            m = int(pairing.pairs(pc, ps, int(0.1 * fs)))
                            row = dict(eps=eps, rec=rec, unit=u, start=s, q=q, Ts=Ts, k=kk, L=L, st=stv,
                                       d1=int(ndiff > 0), n_act=len(act), n_diff=ndiff, n_c=len(pc), n_s=len(ps), m=m,
                                       reads_c=q + L + 1, reads_s=q + (s - x136.cpage(s, L, stv)) + 1)
                            with open(OUT, "a") as fh:
                                fh.write(json.dumps(row) + "\n")
                print(eps, rec, u, flush=True)


def report():
    import pandas as pd
    df = pd.DataFrame([json.loads(l) for l in open(OUT)])
    L = ["# X142: continuous warm-up vs the fixed-start schedule on overlapping C2 lookups (registered)", "",
         "Two requests per lookup (start s and s+1). D1 = share of lookups whose shared pages differ between the requests; "
         "D2 = share of active shared pages that differ. The schedule's shared pages agreed on the board in every lookup "
         "(X136, X136b, X136c). J = one-to-one (0.1 s) vs streaming.", "",
         "| eps | k | Ts | L | s | lookups | D1 | D2 | J continuous | median reads cont. / sched. | max extra reads sched. |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    res = {}
    for (eps, kk, Ts), g in df.groupby(["eps", "k", "Ts"]):
        d1 = g.d1.mean(); d2 = g.n_diff.sum() / max(g.n_act.sum(), 1)
        J = g.m.sum() / max(g.n_c.sum() + g.n_s.sum() - g.m.sum(), 1)
        res[(eps, kk, Ts)] = d1
        L.append(f"| {eps:g} | {kk} | {Ts} | {g.L.iloc[0]} | {g.st.iloc[0]} | {len(g)} | {d1:.3f} | {d2:.3f} | {J:.4f} | "
                 f"{g.reads_c.median():.0f} / {g.reads_s.median():.0f} | {(g.reads_s - g.reads_c).max()} |")
    p1n = sum(res.get((0.05, 3.0, T), 0) >= 0.05 for T in (512, 2048, 8192))
    p2 = res.get((0.005, 3.0, 8192), 0)
    L += ["", "## Decisions (fixed before computing)", "",
          f"- P1 (eps 0.05, k 3: D1 >= 0.05 for >= 2 of 3 Ts): {p1n} / 3 -> **{'supported' if p1n >= 2 else 'not supported'}**",
          f"- P2 (eps 0.005, k 3, Ts 8192: D1 > 0): {p2:.3f} -> **{'supported' if p2 > 0 else 'not supported'}**"]
    txt = "\n".join(L) + "\n"
    (RES / "X142_continuous_c2.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    {"selftest": selftest, "run": run, "report": report}[_s.argv[1]]()
