"""X119 (SPEC/experiments.md X119, fixed before computing rho_E): the event share rho_E predicts page-local loss.

    cd host && systemd-run --user --scope -p MemoryMax=20G python3 -P exp2/x119.py all   # -> results/X119_rho_e.md
    (sub-steps: harp | obs <realdata dir> | report)
"""
import sys as _s, pathlib as _p, os, json, subprocess
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
ROOT = _p.Path(__file__).resolve().parents[2]
if len(_s.argv) > 2 and _s.argv[1] == "obs":
    os.environ["OBS_DIR"] = str(ROOT / "host" / "realdata" / _s.argv[2])
from multiprocessing import Pool  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

RES = ROOT / "results"
EXCESS = os.environ.get("X119_MODE") == "excess"            # X119c: excess-deviation rho_E
TAG = "X119c" if EXCESS else "X119"
OUT = RES / f"{TAG}_rho.jsonl"
PG = 2048


def rho_e(y, wins):
    """Median over pages touched by a truth window of sum(|y-b| in windows) / sum(|y-b|), b = page mean."""
    n = (len(y) // PG) * PG
    y = np.asarray(y[:n], float).reshape(-1, PG)
    dev = np.abs(y - y.mean(1, keepdims=True)).ravel()
    m = np.zeros(n, bool)
    for a, b in wins:
        a, b = max(0, int(a)), min(n, int(b))
        if b > a:
            m[a:b] = True
    dp, mp = dev.reshape(-1, PG), m.reshape(-1, PG)
    pages = np.flatnonzero(mp.any(1))
    if not len(pages):
        return np.nan, 0
    if not EXCESS:
        r = (dp[pages] * mp[pages]).sum(1) / np.maximum(dp[pages].sum(1), 1e-30)
        return float(np.median(r)), int(len(pages))
    clean = np.flatnonzero(~mp.any(1))
    r = []
    for j in pages:
        out = ~mp[j]
        if out.sum() >= 256:
            sb = dp[j][out].mean()
        else:
            prev = clean[clean < j]
            if not len(prev):
                continue
            sb = dp[prev[-1]].mean()
        r.append(max(0.0, float((dp[j][mp[j]] - sb).sum() / max(dp[j].sum(), 1e-30))))
    return (float(np.median(r)) if r else np.nan), len(r)


def harp_one(uf):
    import scipy.signal
    import sm15
    import x113
    import x75
    from x6 import golden
    from sm13 import A0
    u, path = uf
    name = _p.Path(path).name
    xi50, ev = sm15.load(uf)
    out = []
    h = sm15.x26.q15(scipy.signal.firwin(16, sm15.BAND, pass_zero=False, fs=sm15.FS), safe=True)
    y = golden.filter_y(xi50, h, 0, len(xi50) // PG).astype(float)
    wins = [(e["a"], e["b"]) for e in ev if e["snr"] >= sm15.SNR_MIN and e["a"] >= A0]
    r, npg = rho_e(y, wins)
    out.append(dict(unit=name, kind="harp-eq", rho=r, pages=npg, n=len(wins)))
    y, fs = x113.theta_signal(path, "w", xi50)
    lab, _ = x75.labels(u)
    sec = (lab - x75.file_start(name)) / np.timedelta64(1, "ms") / 1000.0
    mids = [s_ * fs for s_ in sec if 0 <= s_ * fs < len(y)]
    wins = [(m_ - x113.HALF_W * fs, m_ + x113.HALF_W * fs) for m_ in mids if m_ - x113.HALF_W * fs >= A0]
    r, npg = rho_e(y, wins)
    out.append(dict(unit=name.replace(".s16", ""), kind="harp-whale", rho=r, pages=npg, n=len(wins)))
    return out


def obs_one(sta):
    import scipy.signal
    import sm16
    import x26
    from x6 import golden
    from sm13 import A0
    xi, ev, _ = sm16.load(sta)
    h = x26.q15(scipy.signal.firwin(16, sm16.BAND, pass_zero=False, fs=sm16.FS), safe=True)
    y = golden.filter_y(xi, h, 0, len(xi) // PG).astype(float)
    del xi
    wins = [(e["a"], e["b"]) for e in ev if e["snr"] >= sm16.SNR_MIN and e["a"] >= A0]
    r, npg = rho_e(y, wins)
    return dict(unit=sta, kind="obs", rho=r, pages=npg, n=len(wins))


def losses():
    """Stream minus page-local held-out recall at 10x true-event bytes, from the fixed sources."""
    from r1 import envelope_at
    from sm13 import held_out, R10
    import x112
    rec10 = lambda g: envelope_at(g.rho.to_numpy(), g.recall.to_numpy(), R10)  # noqa: E731
    L = {}
    E = x112.eq_side()
    for i, f in enumerate(E["keep"]):
        L[f] = float(E["B"]["D2p"][i] - E["B"]["R2w"][i])
    for line in (RES / "X112b_whale_filewise.md").read_text().splitlines():
        c = [x.strip() for x in line.split("|")]
        if len(c) > 6 and c[1][:4] in ("CINM", "DCPP") and c[2].isdigit() and int(c[2]) >= 10:
            L[c[1]] = float(c[3]) - float(c[4])
    for f in (RES / "smoke" / "SM16_curves.csv.gz", RES / "X116b_curves.csv.gz"):
        df = pd.read_csv(f)
        df = df[df.n_truth > 0].copy()
        df["recall"] = df.tp / df.n_truth.clip(lower=1)
        df["rho"] = df.bytes / df.ideal.clip(lower=1)
        units = sorted(df.group.unique())
        b = {d: held_out(df, d, rec10) for d in ("D2p", "R2w")}
        for i, u in enumerate(units):
            L[u] = float(b["D2p"][i] - b["R2w"][i])
    return L


def report():
    from scipy.stats import spearmanr
    rows = [json.loads(x) for x in OUT.read_text().splitlines()]
    L = losses()
    df = pd.DataFrame(rows)
    aac = df[df.unit.isin(["LA32", "LA33", "LA34", "LT13"])].drop_duplicates("unit").set_index("unit").rho
    casc = df[df.unit.isin(["FS09D", "FS13D", "G02D", "G10D", "FS01B", "FS05B", "FS20B", "G10B"])].drop_duplicates("unit").rho
    df = df[~df.unit.isin(aac.index)]
    df["loss"] = df.unit.map(L)
    df = df.dropna(subset=["loss", "rho"]).drop_duplicates("unit").sort_values("rho").reset_index(drop=True)
    n = len(df)
    feas = n >= 12
    rs, p = spearmanr(df.rho, df.loss)
    t = n // 3
    lo, hi = float(df.loss.iloc[:t].mean()), float(df.loss.iloc[-t:].mean())
    r1 = rs >= 0.5 and p <= 0.05
    r2 = lo <= 0.03 and hi >= 0.05
    f = lambda x: ("supported" if x else "not supported") if feas else "not judged (not feasible)"  # noqa: E731
    T = [f"# {TAG}: event share rho_E vs page-local loss (2026-12-03, {'re-test on the same units' if EXCESS else 'confirmatory'})", "",
         ("rho_E (excess) = median over truth pages of sum_{truth samples} (|y - b| - s_B) / sum_{page} |y - b|, s_B = mean |y - b| "
          "outside the truth windows of the page (or of the nearest earlier clean page)." if EXCESS else
          "rho_E = median over truth pages of sum_{truth samples} |y - b| / sum_{page} |y - b| (b = page mean).") + " Loss = stream minus "
         "page-local held-out recall at 10x the true-event bytes (fixed sources: X112 eq, X112b whale, SM16, X116b).", "",
         "| unit | kind | truth windows | truth pages | rho_E | loss |", "|---|---|---|---|---|---|"]
    for r in df.itertuples():
        T.append(f"| {r.unit} | {r.kind} | {r.n} | {r.pages} | {r.rho:.4f} | {r.loss:+.3f} |")
    T += ["", "## Decisions (fixed before computing rho_E)", "",
          f"- feasible: units {n}",
          f"- R1 (Spearman >= 0.5, p <= 0.05): rho = {rs:.3f}, p = {p:.4f} -> **{f(r1)}**",
          f"- R2 (lowest third loss <= 0.03, highest third >= 0.05; {t} units each): {lo:+.3f}, {hi:+.3f} -> **{f(r2)}**",
          f"- **Overall: {f(r1 and r2)}**"]
    if len(aac) == 4:
        q1 = float(aac.median()) > float(casc.median())
        q2 = aac["LA32"] > aac["LA33"] and aac["LT13"] > aac["LA33"]
        T += ["", "## X119b (fixed after X120, before computing these rho_E)", "",
              "rho_E: " + ", ".join(f"{u} {v:.4f}" for u, v in aac.items()) + f"; Cascadia median {casc.median():.4f}",
              f"- Q1 (AACSE median {aac.median():.4f} > Cascadia median {casc.median():.4f}): **{'supported' if q1 else 'not supported'}**",
              f"- Q2 (LA32 and LT13 > LA33): **{'supported' if q2 else 'not supported'}**",
              f"- **Overall: {'supported' if (q1 and q2) else 'not supported'}**"]
    txt = "\n".join(T) + "\n"
    (RES / ("X119c_rho_excess.md" if EXCESS else "X119_rho_e.md")).write_text(txt)
    print(txt)


if __name__ == "__main__":
    cmd = _s.argv[1]
    if cmd == "harp":
        import x112
        with Pool(2) as pool:
            res = pool.map(harp_one, x112.eq_files(), chunksize=1)
        with open(OUT, "a") as fh:
            for rs in res:
                for r in rs:
                    fh.write(json.dumps(r) + "\n")
    elif cmd == "obs":
        import sm16
        with Pool(2) as pool:
            res = pool.map(obs_one, list(sm16.SEL["stations"]), chunksize=1)
        with open(OUT, "a") as fh:
            for r in res:
                fh.write(json.dumps(r) + "\n")
    elif cmd == "report":
        report()
    elif cmd == "all":
        OUT.unlink(missing_ok=True)
        me = [_s.executable, "-P", __file__]
        subprocess.run(me + ["harp"], check=True)
        subprocess.run(me + ["obs", "obs7d"], check=True)
        subprocess.run(me + ["obs", "obs7d_x116b"], check=True)
        subprocess.run(me + ["obs", "obs_aacse"], check=True)
        report()
