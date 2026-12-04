"""X137 (SPEC/experiments.md X137, fixed before computing): re-score every event-agreement J with one-to-one pairs.

Imports the original scripts, replaces only their pairing function by pairing.pairs (greedy two-pointer, the maximum
1-D matching) and writes rows to results/x137/ (the original results are not touched).

    cd host && python3 -P exp2/x137.py x127 | x129c | x131 <cls> | x133 <mech|conf> | report
"""
import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
import json

import numpy as np

import pairing  # noqa: E402

ROOT = _p.Path(__file__).resolve().parents[2]
RES = ROOT / "results"
OUTD = RES / "x137"
OUTD.mkdir(exist_ok=True)


def one2one(a, b, tol=None):
    return pairing.pairs(a, b, tol)


def run_x127():
    import subprocess
    import x127
    (OUTD / "X127_rows.jsonl").unlink(missing_ok=True)
    for d, t in x127.DEPS:                       # one process per deployment (sm16 reads OBS_DIR at import)
        subprocess.run([_s.executable, "-P", __file__, "x127dep", d, t], check=True)


def run_x127dep(d, t):
    import x127
    tol = x127.TOL
    x127.match = lambda a, b, tol=tol: one2one(a, b, tol)
    x127.OUT = OUTD / "X127_rows.jsonl"
    x127.dep(d, t)


def run_x129c():
    import x127
    tol = x127.TOL
    x127.match = lambda a, b, tol=tol: one2one(a, b, tol)
    src = (_p.Path(__file__).parent / "x129c.py").read_text()
    assert src.count("(RES / OUTMD).write_text(txt)") == 1
    src = src.replace("(RES / OUTMD).write_text(txt)", "(OUTD137 / OUTMD).write_text(txt)")
    for eps in ("0.05", "0.005"):
        _s.argv = ["x129c.py", eps]
        exec(compile(src, "x129c.py", "exec"), {"__name__": "x129c_137", "__file__": str(_p.Path(__file__).parent / "x129c.py"),
                                                "OUTD137": OUTD})


def run_x131(cls):
    import x131
    x131.match = lambda a, b, tol: one2one(a, b, tol)
    x131.RES = OUTD
    (OUTD / f"X131_rows_{cls}.jsonl").unlink(missing_ok=True)
    _s.argv = ["x131.py", cls]
    from datetime import datetime, timezone
    R = x131.R
    if cls == "land":
        x131.seismic_class("land", R / "x131_land", "{sta}_HHZ_*.mseed", datetime(2021, 8, 20, tzinfo=timezone.utc), 21, [2.0, 25.0], True)
    elif cls == "struct":
        x131.seismic_class("struct", R / "x131_struct", "{sta}_HNZ_*.mseed", datetime(2024, 8, 5, tzinfo=timezone.utc), 21, [2.0, 25.0], False)
    elif cls == "infra":
        x131.infra()
    elif cls == "acoustic":
        x131.acoustic()


def run_x133(which):
    import x131
    import x133
    x131.match = lambda a, b, tol: one2one(a, b, tol)
    x133.OUTD = OUTD / "x133"
    x133.OUTD.mkdir(exist_ok=True)
    for f in x133.OUTD.glob(f"X131_rows_{which}_*.jsonl"):
        f.unlink()
    x133.run(which, 0.005)


def jtab(path):
    import pandas as pd
    df = pd.DataFrame([json.loads(l) for l in open(path)])
    g = df.groupby(["cls", "Tb", "Ts", "k"]).sum(numeric_only=True).reset_index()
    g["J"] = g.m_fix / (g.n_str + g.n_fix - g.m_fix).clip(lower=1)
    return df, g


def report():
    import pandas as pd
    L = ["# X137: event agreement J re-scored with one-to-one pairs (registered)", "",
         "Old = the reported value (min of the two one-directional counts, an upper bound of the one-to-one count); new = "
         "greedy one-to-one pairs. Same data, settings, tolerances and criteria.", "",
         "| test | quantity | old | new | old - new | criterion | verdict old -> new |", "|---|---|---|---|---|---|---|"]
    q1, q2, q3 = [], [], []

    def row(test, qty, old, new, crit, ok_old, ok_new, seismic):
        L.append(f"| {test} | {qty} | {old:.4f} | {new:.4f} | {old - new:+.4f} | {crit} | "
                 f"{'met' if ok_old else 'not met'} -> {'met' if ok_new else 'not met'} |")
        if seismic:
            q1.append(old - new <= 0.003)
        (q2 if ok_old else q3).append(ok_new == ok_old)

    # X127 pooled J
    p = OUTD / "X127_rows.jsonl"
    if p.exists():
        n = pd.DataFrame([json.loads(l) for l in open(p)])
        o = pd.DataFrame([json.loads(l) for l in open(RES / "X127_rows.jsonl")])
        def pooled(d):
            pr = np.minimum(d.m_fix, d.m_str_fix).sum()
            return pr / (d.n_fix.sum() + d.n_str.sum() - pr)
        def mn(d):
            pr = np.minimum(d.m_fix, d.m_str_fix)
            return float((pr / (d.n_fix + d.n_str - pr).clip(lower=1)).min())
        jo, jn = pooled(o), pooled(n)
        row("X127 P1", "pooled J (min station)", jo, jn, ">= 0.99 and every station >= 0.95", jo >= 0.99 and mn(o) >= 0.95,
            jn >= 0.99 and mn(n) >= 0.95, True)
        L.append(f"| X127 | min station J | {mn(o):.4f} | {mn(n):.4f} | | | |")
    for eps, md in (("0.05", "X129c_aacse2_w1_f3f4.md"), ("0.005", "X134_obs_eps.md")):
        pn = OUTD / md
        if pn.exists():
            import re
            g = lambda t: float(re.search(r"F4 \(event agreement pooled >= 0.99\): ([0-9.]+)", t).group(1))  # noqa: E731
            jo, jn = g((RES / md).read_text()), g(pn.read_text())
            row(f"{'X129c' if eps == '0.05' else 'X134'} F4", "pooled J", jo, jn, ">= 0.99", jo >= 0.99, jn >= 0.99, True)
    for cls in ("acoustic", "infra", "struct", "land"):
        pn = OUTD / f"X131_rows_{cls}.jsonl"
        if pn.exists():
            _, gn = jtab(pn)
            _, go = jtab(RES / f"X131_rows_{cls}.jsonl")
            seis = cls != "acoustic"
            row(f"X131 {cls} P1", "J median over configs", go.J.median(), gn.J.median(), ">= 0.99",
                go.J.median() >= 0.99, gn.J.median() >= 0.99, seis)
            row(f"X131 {cls} P2", "share of configs J >= 0.95", (go.J >= 0.95).mean(), (gn.J >= 0.95).mean(), ">= 0.90",
                (go.J >= 0.95).mean() >= 0.90, (gn.J >= 0.95).mean() >= 0.90, False)
            L.append(f"| X131 {cls} | J min | {go.J.min():.4f} | {gn.J.min():.4f} | | | |")
    for which in ("mech", "conf"):
        pn = list((OUTD / "x133").glob(f"X131_rows_{which}_*.jsonl"))
        po = list((RES / "x133").glob(f"X131_rows_{which}_e0.005.jsonl"))
        if pn and po:
            _, gn = jtab(pn[0]); _, go = jtab(po[0])
            if which == "conf":
                row("X133 C1", "J median", go.J.median(), gn.J.median(), ">= 0.99", go.J.median() >= 0.99, gn.J.median() >= 0.99, True)
            row(f"X133 {'M2' if which == 'mech' else 'C2'}", "share J >= 0.95", (go.J >= 0.95).mean(), (gn.J >= 0.95).mean(), ">= 0.90",
                (go.J >= 0.95).mean() >= 0.90, (gn.J >= 0.95).mean() >= 0.90, False)
            L.append(f"| X133 {which} | J median | {go.J.median():.4f} | {gn.J.median():.4f} | | | |")
    L += ["", "## Decisions (fixed before computing)", "",
          f"- Q1 (seismic-type J drops by <= 0.003): {sum(q1)} / {len(q1)} -> **{'supported' if q1 and all(q1) else 'not supported'}**",
          f"- Q2 (verdicts met before stay met): {sum(q2)} / {len(q2)} -> **{'supported' if q2 and all(q2) else 'not supported'}**",
          f"- Q3 (verdicts not met stay not met): {sum(q3)} / {len(q3)} -> **{'supported' if all(q3) else 'not supported'}**",
          "", "X136 (board, acoustic, 0.1 s): see X136b_c2_board.md (one-to-one J)."]
    txt = "\n".join(L) + "\n"
    (RES / "X137_one_to_one.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    c = _s.argv[1]
    if c == "x127":
        run_x127()
    elif c == "x127dep":
        run_x127dep(_s.argv[2], _s.argv[3])
    elif c == "x129c":
        run_x129c()
    elif c == "x131":
        run_x131(_s.argv[2])
    elif c == "x133":
        run_x133(_s.argv[2])
    else:
        report()
