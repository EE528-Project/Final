"""X121 (descriptive, A7 R2-4 / R3-2): per-station values and station-bootstrap intervals for the OBS ratios.

    cd host && python3 -P exp2/x121.py X116b X120 [X123]   # -> results/X121_obs_perstation.md
"""
import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
import numpy as np
import pandas as pd
from sm13 import held_out, at95, R10
from r1 import envelope_at
ROOT = _p.Path(__file__).resolve().parents[2]
RES = ROOT / "results"
rng = np.random.default_rng(20261203)
L = ["# X121: OBS per-station values and station-bootstrap 95 % intervals (descriptive, 2026-12-03)", "",
     "Bytes at held-out recall 0.95 (structure from the other stations of the same deployment); ratio to the streaming "
     "trigger D2p; geometric mean over stations where both reach 0.95; 10,000 bootstrap resamples of stations.", ""]
for tag in _s.argv[1:]:
    df = pd.read_csv(RES / f"{tag}_curves.csv.gz"); df = df[df.n_truth > 0].copy()
    df["recall"] = df.tp / df.n_truth; df["rho"] = df.bytes / df.ideal
    ev = pd.read_csv(RES / f"{tag}_truth.csv"); vis = ev[ev.snr >= 5]
    u = sorted(df.group.unique())
    A = {d: held_out(df, d, at95) for d in ("D2p", "R2w", "GLs")}
    rec10 = lambda g: envelope_at(g.rho.to_numpy(), g.recall.to_numpy(), R10)  # noqa: E731
    B = {d: held_out(df, d, rec10) for d in ("D2p", "R2w", "GLs")}
    n = np.array([df[df.group == x].n.iloc[0] for x in u]); raw = 2 * n
    L += [f"## {tag}", "", "| station | truth | median M | median km | median SNR | D2p % raw | R2w / D2p | GLs / D2p | recall@10x D2p / R2w / GLs |",
          "|---|---|---|---|---|---|---|---|---|"]
    for i, x in enumerate(u):
        v = vis[vis.file == x]
        f = lambda a: "n.r." if np.isnan(a) else f"{a:.2f}"  # noqa: E731
        L.append(f"| {x} | {len(v)} | {v.mag.median():.1f} | {v.km.median():.0f} | {v.snr.median():.0f} | "
                 f"{100 * A['D2p'][i] / raw[i]:.3f} | {f(A['R2w'][i] / A['D2p'][i])} | {f(A['GLs'][i] / A['D2p'][i])} | "
                 f"{B['D2p'][i]:.2f} / {B['R2w'][i]:.2f} / {B['GLs'][i]:.2f} |")
    for d in ("R2w", "GLs"):
        r = A[d] / A["D2p"]
        ok = np.isfinite(r) & (r > 0)
        lr = np.log(r[ok])
        bs = [np.exp(np.mean(rng.choice(lr, len(lr)))) for _ in range(10000)]
        L.append(f"\n{d} / D2p: geometric mean {np.exp(lr.mean()):.2f} over {ok.sum()} of {len(r)} stations, "
                 f"bootstrap 95 % [{np.percentile(bs, 2.5):.2f}, {np.percentile(bs, 97.5):.2f}]"
                 + ("" if ok.all() else f"; not reached on {len(r) - ok.sum()} station(s)"))
    L.append("")
txt = "\n".join(L) + "\n"
(RES / "X121_obs_perstation.md").write_text(txt)
print(txt)
