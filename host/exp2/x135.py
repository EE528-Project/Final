"""X135 (SPEC/experiments.md X135): per-station bytes at held-out R* in {0.8, 0.9, 0.95} on the 20 OBS stations.

    cd host && python3 -P exp2/x135.py      # -> results/X135_sensitivity.md
"""
import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
import numpy as np
import pandas as pd
ROOT = _p.Path(__file__).resolve().parents[2]
RES = ROOT / "results"
TAGS = ["X116b", "X120", "X123", "X129bw1"]
RS = (0.8, 0.9, 0.95)


def atR(g, R):
    g = g.sort_values("bytes")
    r = np.maximum.accumulate(g.recall.to_numpy())
    b = g.bytes.to_numpy().astype(float)
    ok = b > 0
    r, b = r[ok], b[ok]
    if len(r) == 0 or r.max() < R:
        return np.nan
    i = np.searchsorted(r, R)
    if i == 0:
        return b[0]
    return float(np.exp(np.interp(R, r[i - 1:i + 1], np.log(b[i - 1:i + 1]))))


def held(df, det, R):
    gd = df[df.det == det]
    units = sorted(df.group.unique())
    tab = {(s_, u): atR(g, R) for (s_, u), g in gd.groupby(["struct", "group"])}
    structs = sorted({s_ for s_, _ in tab})
    out = {}
    for u in units:
        sc = {}
        for s_ in structs:
            v = [tab[(s_, w)] for w in units if w != u]
            if not np.all(np.isnan(v)):
                sc[s_] = np.nanmean(v)
        out[u] = tab.get((min(sc, key=lambda k: (sc[k], k)), u), np.nan) if sc else np.nan
    return out


L = ["# X135: per-station bytes at held-out R* (2026-12-04, registered; existing curves)", "",
     "Structure chosen on the other stations of the same deployment at the same R*. Ratios to the streaming trigger (D2p).", "",
     "| dep | station | truth | R* | D2p bytes | GLs / D2p | R2w / D2p |", "|---|---|---|---|---|---|---|"]
summ = {R: [] for R in RS}
reach = {R: [] for R in RS}
for t in TAGS:
    df = pd.read_csv(RES / f"{t}_curves.csv.gz")
    df["recall"] = df.tp / df.n_truth.clip(lower=1)
    nt = df.groupby("group").n_truth.first()
    for R in RS:
        d, g, r = held(df, "D2p", R), held(df, "GLs", R), held(df, "R2w", R)
        for u in sorted(d):
            gr = g[u] / d[u] if np.isfinite(d[u]) and np.isfinite(g[u]) else np.nan
            rr = r[u] / d[u] if np.isfinite(d[u]) and np.isfinite(r[u]) else np.nan
            if np.isfinite(d[u]):
                reach[R].append(np.isfinite(g[u]))
            if np.isfinite(gr):
                summ[R].append(gr)
            L.append(f"| {t} | {u} | {nt[u]} | {R} | {'n.r.' if not np.isfinite(d[u]) else f'{d[u]:.0f}'} | "
                     f"{'n.r.' if not np.isfinite(gr) else f'{gr:.3f}'} | {'n.r.' if not np.isfinite(rr) else f'{rr:.2f}'} |")
L += ["", "## Decisions (fixed before computing)", ""]
for R in RS:
    a = np.array(summ[R])
    w5 = np.mean(np.abs(a - 1) <= 0.05) if len(a) else np.nan
    lower = np.sum(a < 0.95)
    tag = "" if R == 0.95 else f" -> P1 **{'supported' if w5 >= 0.90 else 'not supported'}**; P2 **{'supported' if all(reach[R]) else 'not supported'}**"
    L.append(f"- R* = {R}: GLs within 5 % of D2p on {np.sum(np.abs(a - 1) <= 0.05)} / {len(a)} stations ({w5:.2f}), lower on {lower}; "
             f"GLs reaches wherever D2p does: {sum(reach[R])} / {len(reach[R])}{tag}")
txt = "\n".join(L) + "\n"
(RES / "X135_sensitivity.md").write_text(txt)
print("\n".join(L[-4:]))
