"""X112b (SPEC/experiments.md X112b, fixed before computing; exploratory): X112 whale side with file-level held-out.

    cd host && python3 -P exp2/x112b.py      # -> results/X112b_whale_filewise.md, results/X112b_whale_sums.csv.gz
"""
import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))

import numpy as np
import pandas as pd

import x112  # noqa: E402  (registers the X112 units in x75.UNITS)
import x75  # noqa: E402
from r1 import envelope_at  # noqa: E402
from sm13 import held_out, R10  # noqa: E402
from x13 import ROOT  # noqa: E402

RES = ROOT / "results"
SUMS = RES / "X112b_whale_sums.csv.gz"
DETS = ["D2p", "R2w", "G2"]


FILEMAP = {}
_orig_unit_files = x75.unit_files


def _unit_files(u):
    if u in FILEMAP:
        f = FILEMAP[u]
        return [(f, x75.file_start(f.name), f.stat().st_size // 2)]
    return _orig_unit_files(u)


x75.unit_files = _unit_files      # one file per unit (no symlinks on this file system)


def file_units():
    out = []
    for u, (key, d, names, site) in x112.NEW.items():
        for n in names:
            fu = "F_" + n
            FILEMAP[fu] = x75.PCM / u / (n + ".s16")
            x75.UNITS[fu] = ("harp", key, [])
            out.append(fu)
    return out


def main():
    units = file_units()
    labs = {u: x75.label_check(u)["inside"] for u in units}
    units = [u for u in units if labs[u] >= 10]
    if not SUMS.exists():
        x75.run(units, DETS, SUMS)
    df = pd.read_csv(SUMS)
    g = df.groupby(["unit", "det", "struct", "knob"])[["n_truth", "tp", "bytes", "ideal"]].sum().reset_index()
    g = g.rename(columns={"unit": "group"})
    g["recall"] = g.tp / g.n_truth.clip(lower=1)
    g["rho"] = g.bytes / g.ideal.clip(lower=1)
    rec10 = lambda q: envelope_at(q.rho.to_numpy(), q.recall.to_numpy(), R10)  # noqa: E731
    B = {d: held_out(g, d, rec10) for d in DETS}
    files = sorted(g.group.unique())
    T = pd.DataFrame({"file": files, "labels": [labs[f] for f in files], **{d: B[d] for d in DETS}})
    inc = T[T.D2p >= 0.3]
    w1 = float((inc.R2w - inc.D2p).mean()) if len(inc) else np.nan
    w2 = float((inc.G2 - inc.D2p).mean()) if len(inc) else np.nan
    ok = len(inc) >= 3
    f = lambda s: "not judged (fewer than 3 files)" if not ok else ("supported" if s else "not supported")  # noqa: E731
    L = ["# X112b: X112 whale side with file-level held-out (2026-12-03, exploratory)", "",
         "New HARP files with >= 10 Bm labels; configuration chosen on the other files, recall at 10 x the true-event bytes.", "",
         "| file | labels | D2p | R2w | G2 | R2w - D2p | G2 - D2p | included |", "|---|---|---|---|---|---|---|---|"]
    for r in T.itertuples():
        L.append(f"| {r.file[2:]} | {r.labels} | {r.D2p:.3f} | {r.R2w:.3f} | {r.G2:.3f} | {r.R2w - r.D2p:+.3f} | "
                 f"{r.G2 - r.D2p:+.3f} | {'yes' if r.D2p >= 0.3 else 'no (D2p < 0.3)'} |")
    L += ["", "## Decisions (fixed before computing)", "",
          f"- W1 (mean R2w - D2p <= -0.03; {len(inc)} files): {w1:+.3f} -> **{f(w1 <= -0.03)}**; page-local lower in "
          f"{int((inc.R2w < inc.D2p).sum())} of {len(inc)}",
          f"- W2 (mean G2 - D2p >= -0.02): {w2:+.3f} -> **{f(w2 >= -0.02)}**"]
    txt = "\n".join(L) + "\n"
    (RES / "X112b_whale_filewise.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
