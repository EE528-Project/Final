"""X139 (SPEC/experiments.md X139, fixed before computing): SNR threshold of the truth set at 3 and 10 on the 20 OBS stations.

    cd host && python3 -P exp2/x139.py dep <tag> <snr>    # one deployment (subprocess: sm16 reads OBS_DIR at import)
    cd host && python3 -P exp2/x139.py run | report
"""
import sys as _s, pathlib as _p, os, csv, gzip, subprocess
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
ROOT = _p.Path(__file__).resolve().parents[2]
RES = ROOT / "results"
OUTD = RES / "x139"
DEPS = {"X116b": "obs7d_x116b", "X120": "obs_aacse", "X123": "obs_gorda", "X129bw1": "obs_aacse2_w1"}
SNRS = (3.0, 10.0)


def dep(tag, snr):
    os.environ["OBS_DIR"] = str(ROOT / "host" / "realdata" / DEPS[tag])
    import sm16
    from multiprocessing import Pool
    sm16.SNR_MIN = float(snr)
    with Pool(2) as pool:
        res = pool.map(sm16.run, list(sm16.SEL["stations"]), chunksize=1)
    rows = [r for rs, _, _ in res for r in rs]
    OUTD.mkdir(exist_ok=True)
    with gzip.open(OUTD / f"{tag}_snr{snr:g}_curves.csv.gz", "wt", newline="") as fh:
        w = csv.writer(fh); w.writerow(sm16.sm15.COLS); w.writerows(rows)


def run():
    for snr in SNRS:
        for tag in DEPS:
            print("===", tag, snr, flush=True)
            subprocess.run([_s.executable, "-P", __file__, "dep", tag, str(snr)], check=True)


def report():
    import numpy as np
    import pandas as pd
    _s.argv = ["x135"]
    import importlib.util
    spec = importlib.util.spec_from_file_location("x135h", _p.Path(__file__).parent / "x135.py")
    src = (_p.Path(__file__).parent / "x135.py").read_text().split("\nL = [")[0]
    ns = {"__file__": str(_p.Path(__file__).parent / "x135.py")}
    exec(compile(src, "x135.py", "exec"), ns)
    held = ns["held"]
    L = ["# X139: truth SNR threshold 3 and 10 (registered; same data and rules as X135)", "",
         "| SNR | dep | station | truth | D2p bytes | GLs / D2p | R2w / D2p |", "|---|---|---|---|---|---|---|"]
    dec = []
    for snr in SNRS:
        a, reach = [], []
        for tag in DEPS:
            df = pd.read_csv(OUTD / f"{tag}_snr{snr:g}_curves.csv.gz")
            df = df[df.n_truth > 0].copy()
            df["recall"] = df.tp / df.n_truth.clip(lower=1)
            nt = df.groupby("group").n_truth.first()
            d, g, r = held(df, "D2p", 0.95), held(df, "GLs", 0.95), held(df, "R2w", 0.95)
            for u in sorted(d):
                gr = g[u] / d[u] if np.isfinite(d[u]) and np.isfinite(g.get(u, np.nan)) else np.nan
                rr = r[u] / d[u] if np.isfinite(d[u]) and np.isfinite(r.get(u, np.nan)) else np.nan
                if np.isfinite(d[u]):
                    reach.append(np.isfinite(g.get(u, np.nan)))
                if np.isfinite(gr):
                    a.append(gr)
                L.append(f"| {snr:g} | {tag} | {u} | {nt[u]} | {'n.r.' if not np.isfinite(d[u]) else f'{d[u]:.0f}'} | "
                         f"{'n.r.' if not np.isfinite(gr) else f'{gr:.3f}'} | {'n.r.' if not np.isfinite(rr) else f'{rr:.2f}'} |")
        a = np.array(a); w5 = np.mean(np.abs(a - 1) <= 0.05) if len(a) else np.nan
        dec.append(f"- SNR {snr:g}: S1 GLs within 5 % of D2p on {int(np.sum(np.abs(a - 1) <= 0.05))} / {len(a)} ({w5:.2f}), lower on "
                   f"{int(np.sum(a < 0.95))} -> **{'supported' if w5 >= 0.90 else 'not supported'}**; S2 {sum(reach)} / {len(reach)} -> "
                   f"**{'supported' if all(reach) else 'not supported'}**")
    L += ["", "## Decisions (fixed before computing)", ""] + dec
    txt = "\n".join(L) + "\n"
    (RES / "X139_snr_sensitivity.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    c = _s.argv[1]
    dep(_s.argv[2], float(_s.argv[3])) if c == "dep" else run() if c == "run" else report()
