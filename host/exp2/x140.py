"""X140 (SPEC/experiments.md X140, fixed before computing): X129b W1 at truth SNR 3 with warm-up residual eps = 0.005.

    cd host && python3 -P exp2/x140.py run | report
"""
import sys as _s, pathlib as _p, os, csv, gzip, math
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
ROOT = _p.Path(__file__).resolve().parents[2]
RES = ROOT / "results"
OUTD = RES / "x139"
OUT = OUTD / "X129bw1_snr3_eps0.005_curves.csv.gz"


def run():
    os.environ["OBS_DIR"] = str(ROOT / "host" / "realdata" / "obs_aacse2_w1")
    import sm13
    sm13.lstar = lambda T: max(1, math.ceil(T / sm13.P * math.log(200.0)))
    import sm16
    from multiprocessing import Pool
    sm16.SNR_MIN = 3.0
    with Pool(2) as pool:
        res = pool.map(sm16.run, list(sm16.SEL["stations"]), chunksize=1)
    rows = [r for rs, _, _ in res for r in rs]
    with gzip.open(OUT, "wt", newline="") as fh:
        w = csv.writer(fh); w.writerow(sm16.sm15.COLS); w.writerows(rows)


def report():
    import numpy as np
    import pandas as pd
    src = (_p.Path(__file__).parent / "x135.py").read_text().split("\nL = [")[0]
    ns = {"__file__": str(_p.Path(__file__).parent / "x135.py")}
    exec(compile(src, "x135.py", "exec"), ns)
    held = ns["held"]
    L = ["# X140: X129b W1, truth SNR 3, warm-up eps = 0.005 (registered; same data as X139)", "",
         "| station | truth | GLs / D2p eps 0.05 (X139) | GLs / D2p eps 0.005 |", "|---|---|---|---|"]
    out = {}
    for tag, f in (("a", OUTD / "X129bw1_snr3_curves.csv.gz"), ("b", OUT)):
        df = pd.read_csv(f); df = df[df.n_truth > 0].copy(); df["recall"] = df.tp / df.n_truth.clip(lower=1)
        nt = df.groupby("group").n_truth.first()
        d, g = held(df, "D2p", 0.95), held(df, "GLs", 0.95)
        out[tag] = {u: (nt[u], d[u], g.get(u, np.nan)) for u in d}
    a, reach = [], []
    for u in sorted(out["b"]):
        n, d, g = out["b"][u]; _, d0, g0 = out["a"][u]
        if np.isfinite(d):
            reach.append(np.isfinite(g))
        r = g / d; r0 = g0 / d0
        if np.isfinite(r):
            a.append(r)
        L.append(f"| {u} | {n} | {r0:.3f} | {r:.3f} |")
    a = np.array(a); w5 = np.mean(np.abs(a - 1) <= 0.05)
    L += ["", "## Decisions (fixed before computing)", "",
          f"- T1 (within 5 % on >= 0.90 of stations): {int(np.sum(np.abs(a - 1) <= 0.05))} / {len(a)} ({w5:.2f}) -> **{'supported' if w5 >= 0.90 else 'not supported'}**",
          f"- T2 (GLs reaches wherever D2p does): {sum(reach)} / {len(reach)} -> **{'supported' if all(reach) else 'not supported'}**"]
    txt = "\n".join(L) + "\n"
    (RES / "X140_snr3_eps.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    run() if _s.argv[1] == "run" else report()
