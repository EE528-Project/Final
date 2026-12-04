"""X144 (SPEC/experiments.md X144, fixed before computing): X131-type event agreement on three OBS windows not used for
the eps = 0.005 rule (AACSE W2, Blanco W1, W2), eps 0.005 (judged) and 0.05 (reported), one-to-one pairs within 1 s.

    cd host && python3 -P exp2/x144.py dep <dir> <tag> <eps> | all | report
"""
import sys as _s, pathlib as _p, os, math, subprocess
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
ROOT = _p.Path(__file__).resolve().parents[2]
RES = ROOT / "results"
OUTD = RES / "x144"
WINS = [("obs_aacse2_w2", "aacse_w2"), ("obs_blanco_w1", "blanco_w1"), ("obs_blanco_w2", "blanco_w2")]
EPSS = ("0.005", "0.05")


def dep(dirname, tag, eps):
    os.environ["OBS_DIR"] = str(ROOT / "host" / "realdata" / dirname)
    import numpy as np  # noqa: F401
    from scipy.signal import firwin
    import steim_fast; steim_fast.patch()  # noqa: E702
    import sm16, x26  # noqa: E401
    from sm13 import A0, P  # noqa: F401
    from x6 import golden
    import x131, pairing
    e = float(eps)
    x131.lstar = lambda T: max(1, math.ceil(T / P * math.log(1.0 / e)))
    x131.match = lambda a, b, tol: pairing.pairs(a, b, tol)
    OUTD.mkdir(exist_ok=True)
    x131.RES = OUTD
    cls = f"{tag}_e{eps}"
    (OUTD / f"X131_rows_{cls}.jsonl").unlink(missing_ok=True)
    for u in sorted(sm16.SEL["stations"]):
        xi, ev, _ = sm16.load(u)
        h = x26.q15(firwin(16, sm16.BAND, pass_zero=False, fs=sm16.FS), safe=True)
        y = golden.filter_y(xi, h, 0, len(xi) // P).astype(float)
        y = y[:(len(y) // P) * P]
        tru = [(r["a"], r["b"]) for r in ev if r["snr"] >= sm16.SNR_MIN]
        x131.unit_rows(cls, u, y, float(sm16.FS), tru, int(sm16.FS))


def report():
    import x137
    L = ["# X144: event agreement on three OBS windows not used for the eps rule (registered)", "",
         "X131 grid (9 structures x k 3.0, 4.5, 6.0), streaming vs fixed-start schedule (m = 2, s = L), one-to-one pairs within 1 s, "
         "stations pooled per configuration.", "",
         "| window | eps | configs | J median | J min | share J >= 0.95 | detections stream / fixed |", "|---|---|---|---|---|---|---|"]
    dec = []
    for _, tag in WINS:
        for eps in EPSS:
            f = OUTD / f"X131_rows_{tag}_e{eps}.jsonl"
            df, g = x137.jtab(f)
            L.append(f"| {tag} | {eps} | {len(g)} | {g.J.median():.4f} | {g.J.min():.4f} | {(g.J >= 0.95).mean():.2f} | "
                     f"{df.d_str.sum()} / {df.d_fix.sum()} |")
            if eps == "0.005":
                dec.append((tag, g.J.median(), (g.J >= 0.95).mean()))
    e1 = all(m >= 0.99 for _, m, _ in dec); e2 = all(s >= 0.90 for _, _, s in dec)
    L += ["", "## Decisions (fixed before computing)", "",
          "- E1 (eps 0.005 J median >= 0.99 in each window): " + ", ".join(f"{t} {m:.4f}" for t, m, _ in dec) + f" -> **{'supported' if e1 else 'not supported'}**",
          "- E2 (eps 0.005 share J >= 0.95 >= 0.90 in each window): " + ", ".join(f"{t} {s:.2f}" for t, _, s in dec) + f" -> **{'supported' if e2 else 'not supported'}**"]
    txt = "\n".join(L) + "\n"
    (RES / "X144_disjoint_eps.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    c = _s.argv[1]
    if c == "dep":
        dep(*_s.argv[2:5])
    elif c == "all":
        for d, t in WINS:
            for e in EPSS:
                print("===", t, e, flush=True)
                subprocess.run([_s.executable, "-P", __file__, "dep", d, t, e], check=True)
        report()
    else:
        report()
