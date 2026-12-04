"""X138 (SPEC/experiments.md X138, fixed before computing): X131 acoustic with residual eps = 0.005, one-to-one pairs.

    cd host && python3 -P exp2/x138.py run | report
"""
import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
import math

import pairing  # noqa: E402

ROOT = _p.Path(__file__).resolve().parents[2]
RES = ROOT / "results"
OUTD = RES / "x138"
EPS = 0.005


def run():
    import x131
    from sm13 import P
    OUTD.mkdir(exist_ok=True)
    x131.lstar = lambda T: max(1, math.ceil(T / P * math.log(1.0 / EPS)))
    x131.match = lambda a, b, tol: pairing.pairs(a, b, tol)
    x131.RES = OUTD
    (OUTD / "X131_rows_acoustic.jsonl").unlink(missing_ok=True)
    _s.argv = ["x131.py", "acoustic"]
    x131.acoustic()


def report():
    import x137
    _, g = x137.jtab(OUTD / "X131_rows_acoustic.jsonl")
    _, g0 = x137.jtab(RES / "x137" / "X131_rows_acoustic.jsonl")
    r1, r2 = g.J.median() >= 0.99, (g.J >= 0.95).mean() >= 0.90
    L = ["# X138: X131 acoustic with residual eps = 0.005, one-to-one J (registered)", "",
         "Same data, grid, preprocessing and tolerance (0.1 s) as X131; one-to-one pairs. eps 0.05 column = X137 re-scoring.", "",
         "| Tb | Ts | k | J eps 0.05 | J eps 0.005 |", "|---|---|---|---|---|"]
    m = g0.merge(g, on=["cls", "Tb", "Ts", "k"], suffixes=("_a", "_b"))
    for _, r in m.iterrows():
        L.append(f"| {r.Tb} | {r.Ts} | {r.k} | {r.J_a:.4f} | {r.J_b:.4f} |")
    L += ["", f"median J: eps 0.05 {g0.J.median():.4f}, eps 0.005 {g.J.median():.4f}; min {g0.J.min():.4f} -> {g.J.min():.4f}", "",
          "## Decisions (fixed before computing)", "",
          f"- R1 (median J >= 0.99): {g.J.median():.4f} -> **{'supported' if r1 else 'not supported'}**",
          f"- R2 (share J >= 0.95 >= 0.90): {(g.J >= 0.95).mean():.2f} -> **{'supported' if r2 else 'not supported'}**"]
    txt = "\n".join(L) + "\n"
    (RES / "X138_acoustic_eps.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    run() if _s.argv[1] == "run" else report()
