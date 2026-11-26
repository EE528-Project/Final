"""X1b held-out validation (SPEC/experiments.md v2.1, 1.1b; rules committed in c92aa18 before download).

    cd host && python exp2/x1b.py       # -> results/X1b_curves.csv.gz, X1b_report.md, fig_X1b.png

Nothing is selected on X1b. Operating points come from the 7 design signals only (results/X2_curves*.csv.gz):
  (i)  every design signal recall >= 0.95, min geo-mean bytes
  (ii) every design signal rho <= 2, max mean recall
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _jobs import JOBS  # noqa: E402  (2 processes max)


import csv
import gzip
import math
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd
import scipy.io

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RD = ROOT / "host" / "realdata"
sys.path.insert(0, str(ROOT / "host"))
sys.path.insert(0, str(RD))
sys.path.insert(0, str(HERE))
from isp import golden  # noqa: E402
import core  # noqa: E402
import dets as D  # noqa: E402
import run_ecg as E  # noqa: E402
import run_x2 as RX  # noqa: E402
import trials as T  # noqa: E402
import x2_report as XR  # noqa: E402

P = 2048
FAMS = ["C_Easy1", "C_Easy2", "C_Difficult1", "C_Difficult2"]


def to_int16(v):
    v = np.asarray(v, float)
    s = 32767.0 / max(1e-30, np.abs(v).max())
    s = 2.0 ** math.floor(math.log2(s))
    return np.rint(v * s).astype(np.int64)


def read212(path, n, ch=0):
    b = np.fromfile(path, dtype=np.uint8).astype(np.int32)
    b = b[:len(b) // 3 * 3].reshape(-1, 3)
    s0 = b[:, 0] | ((b[:, 1] & 0x0F) << 8)
    s1 = b[:, 2] | ((b[:, 1] & 0xF0) << 4)
    s = s0 if ch == 0 else s1
    return np.where(s >= 2048, s - 4096, s)[:n]


def read_atr(path):
    d = path.read_bytes()
    out, t, i = [], 0, 0
    while i + 1 < len(d):
        w = d[i] | (d[i + 1] << 8)
        a, inc = w >> 10, w & 0x3FF
        i += 2
        if a == 0 and inc == 0:
            break
        if a == 59:
            hi = d[i] | (d[i + 1] << 8)
            lo = d[i + 2] | (d[i + 3] << 8)
            v = (hi << 16) | lo
            t += v - (1 << 32) if v >= (1 << 31) else v
            i += 4
        elif a == 63:
            i += inc + (inc & 1)
        elif a in (60, 61, 62):
            pass
        else:
            t += inc
            out.append((t, a))
    return out


def svdb_trials():
    out = []
    for hea in sorted((RD / "svdb").glob("*.hea")):
        r = hea.stem
        f = hea.read_text().splitlines()[1].split()
        base = int(f[4])
        n = 64 * P
        x = read212(RD / "svdb" / f"{r}.dat", n) - base
        x = to_int16(x)
        beats = np.array([t for t, a in read_atr(RD / "svdb" / f"{r}.atr") if a in E.BEATS], int)
        beats = beats[(beats + 7 >= 0) & (beats + 7 < n - 19)]
        tr = T._trial("SVDB-ECG", f"SVDB:{r}", r, x, T.H_ZM, beats + 7, 19)
        tr["dmerge"] = 26
        out.append(tr)
    return out


def spike_trials():
    out = []
    for f in sorted((RD / "spikesim" / "Simulator").glob("C_*_noise*.mat")):
        fam = "_".join(f.stem.split("_")[:2])
        if fam not in FAMS or f.stem.endswith("_short"):
            continue
        m = scipy.io.loadmat(f)
        v = m["data"].ravel()
        n = (len(v) // P) * P
        st = np.asarray(m["spike_times"][0][0]).ravel().astype(int)
        st = st[(st >= 0) & (st < n - 36)]
        for pol, sgn in (("pos", 1), ("neg", -1)):
            x = to_int16(sgn * v[:n])
            tr = T._trial(f"Spike-{pol}", f"{f.stem}:{pol}", fam, x, T.H_SINE, st, 36)
            tr["dmerge"] = 16
            out.append(tr)
    return out


def grid_all():
    g = D.grid() + [x for x in D.grid_pilot() if x[0] in ("P1", "P1m")]
    return g


def run_trial(tr):
    y = golden.filter_y(tr["x"], tr["h"], 0, len(tr["x"]) // P).astype(float)
    n = len(y)
    ideal = core.ideal_bytes(tr["truth"], n)
    rows = []
    for det, fn, kw in grid_all():
        z, s, kind = fn(y, **kw)
        knobs = D.KGRID if kind == "k" else D.RGRID
        ext = kw.get("sta", 0)
        for kb in knobs:
            off = kb if kind == "k" else 1 + (kb - 1) / 2
            pos = core.events(z, s, kb, off, ext, tr["dmerge"])
            rows.append([tr["sig"], tr["tid"], tr["group"], det, D.sname(det, kw), float(kb), len(tr["truth"]), len(pos),
                         core.match(pos, tr["truth"], tr["tol"]), core.match(pos, tr["truth"], 2 * tr["tol"]),
                         core.nbytes(pos, n), ideal, n])
    return rows


def design_ops():
    a = pd.read_csv(ROOT / "results" / "X2_curves.csv.gz", dtype={"group": str})
    b = pd.read_csv(ROOT / "results" / "X2_curves_pilot.csv.gz", dtype={"group": str})
    df = pd.concat([a, b[b.det.isin(["P1", "P1m"])]])
    df = df[df.curve_only == 0]
    df["recall"] = df.tp / df.n_truth.clip(lower=1)
    df["prec"] = np.where(df.M > 0, df.tp / df.M.clip(lower=1), 1.0)
    df["pct"] = 100 * df.bytes / (2 * df.n)
    df["rho"] = df.bytes / df.ideal
    df["recall64"] = df.tp64 / df.n_truth.clip(lower=1)
    S = XR.sig_level(XR.group_level(df))
    ops = {}
    for det, d in S.groupby("det"):
        agg = d.groupby(["struct", "knob"]).agg(minrec=("recall", "min"), maxrho=("rho", "max"), mrec=("recall", "mean"),
                                                 gpct=("pct", lambda v: np.exp(np.log(v.clip(lower=1e-6)).mean()))).reset_index()
        ok = agg[agg.minrec >= 0.95]
        ops[(det, "i")] = tuple(ok.sort_values("gpct").iloc[0][["struct", "knob"]]) if len(ok) else None
        ok = agg[agg.maxrho <= 2.0]
        ops[(det, "ii")] = tuple(ok.sort_values(["mrec", "gpct"], ascending=[False, True]).iloc[0][["struct", "knob"]]) if len(ok) else None
    return ops


def main():
    trs = svdb_trials() + spike_trials()
    with Pool(JOBS) as pool:                      # spike files are 703 pages; CFAR reference matrices are large
        out = pool.map(run_trial, trs, chunksize=1)
    cols = ["signal", "trial", "group", "det", "struct", "knob", "n_truth", "M", "tp", "tp2", "bytes", "ideal", "n"]
    with gzip.open(ROOT / "results" / "X1b_curves.csv.gz", "wt", newline="") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for r in out:
            w.writerows(r)
    df = pd.DataFrame([r for o in out for r in o], columns=cols)
    df["recall"] = df.tp / df.n_truth.clip(lower=1)
    df["recall2"] = df.tp2 / df.n_truth.clip(lower=1)
    df["prec"] = np.where(df.M > 0, df.tp / df.M.clip(lower=1), 1.0)
    df["pct"] = 100 * df.bytes / (2 * df.n)
    df["rho"] = df.bytes / df.ideal
    G = df.groupby(["signal", "group", "det", "struct", "knob"])[["recall", "recall2", "prec", "pct", "rho"]].mean().reset_index()
    ops = design_ops()
    sigs = ["SVDB-ECG", "Spike-pos", "Spike-neg"]
    L = ["# X1b held-out validation (operating points from the 7 design signals; nothing chosen on X1b)", "",
         "Values: group mean (SVDB: 78 records; spikes: 4 difficulty families x noise levels). Group bootstrap 95 % CI in brackets.", ""]
    names = dict(XR.NAMES, P1m="PACT-1P pooled", P1="PACT-1P median")
    for mode, title in (("ii", "operating point (ii): design rho <= 2, max mean recall"),
                        ("i", "operating point (i): design recall >= 0.95 on every signal, min bytes")):
        L += [f"## {title}", "", "| detector | structure, knob | " + " | ".join(f"{s} recall (CI) / prec / bytes % / rho" for s in sigs) + " |",
              "|---|---|" + "---|" * len(sigs)]
        for det in ["D1", "D2", "D3", "D4", "D5", "D6", "P", "P1m", "P1"]:
            op = ops.get((det, mode))
            if op is None:
                L.append(f"| {names.get(det, det)} | infeasible on design | " + " | ".join("-" for _ in sigs) + " |")
                continue
            cells = []
            for s in sigs:
                g = G[(G.signal == s) & (G.det == det) & (G.struct == op[0]) & (G.knob == op[1])]
                lo, hi = XR.boot_ci(g.recall)
                cells.append(f"{g.recall.mean():.3f} ({lo:.3f}-{hi:.3f}) / {g.prec.mean():.3f} / {g.pct.mean():.1f} / {g.rho.mean():.2f}")
            L.append(f"| {names.get(det, det)} | {op[0]}, {op[1]} | " + " | ".join(cells) + " |")
        L.append("")
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X1b_report.md").write_text(txt)
    print(txt)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axs = plt.subplots(1, 3, figsize=(7.2, 2.4), dpi=200)
    for ax, s in zip(axs, sigs):
        for i, det in enumerate(["D1", "D2", "D3", "D4", "D5", "D6", "P", "P1m"]):
            d = G[(G.signal == s) & (G.det == det)].groupby(["struct", "knob"])[["recall", "rho"]].mean().reset_index().sort_values("rho")
            best, env = -1, []
            for _, r in d.iterrows():
                if r.recall > best:
                    best = r.recall
                    env.append((r.rho, r.recall))
            env = np.array(env)
            st = dict(P=("k", "-", 1.6), P1m=("tab:red", "-", 1.6)).get(det, (plt.cm.tab10.colors[i], "-", 0.8))
            ax.plot(env[:, 0], env[:, 1], color=st[0], ls=st[1], lw=st[2], label=names.get(det, det))
        ax.set_xscale("log")
        ax.set_xlim(0.5, 30)
        ax.set_ylim(0.4, 1.0)
        ax.set_title(s, fontsize=7)
        ax.tick_params(labelsize=6)
        ax.grid(alpha=0.3, lw=0.4)
    axs[0].legend(fontsize=4.5, loc="lower right")
    fig.tight_layout()
    fig.savefig(ROOT / "results" / "fig_X1b.png")


if __name__ == "__main__":
    main()
