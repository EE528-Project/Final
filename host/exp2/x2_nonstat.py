"""X2 step FA on NONSTAT-R (steps at random offsets inside a page) and NONSTAT (page-aligned, best case).

    cd host && python exp2/x2_nonstat.py

Rule (SPEC v2.1, 1.4): false events within 2,048 samples after each noise doubling (x1 -> x2 and
x0.5 -> x1), mean over steps and seeds. Operating point per detector: structure + knob with recall
>= 0.95 and minimum bytes on seeds 1-50 (NONSTAT-R), reported on seeds 51-100.
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _jobs import JOBS  # noqa: E402  (2 processes max)


import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "host"))
sys.path.insert(0, str(HERE))
from isp import defs, gen, golden  # noqa: E402
import core  # noqa: E402
import dets as D  # noqa: E402

P = defs.PAGE_SAMPLES
SEG = gen.SEG_PAGES * P
N = gen.N_SAMPLES


def make(seed, aligned):
    rng = np.random.default_rng(seed)
    cfg = gen.SETS["NONSTAT"]
    h = gen.quantize_coef()
    a = gen.input_amplitude(h, 5 * gen.sigma_y_of(h))
    ts = gen.positions("NONSTAT", rng)
    bnd = [0] + [g * SEG + (0 if aligned else int(rng.integers(0, P))) for g in (1, 2, 3)] + [N]
    scale = np.empty(N)
    for g in range(4):
        scale[bnd[g]:bnd[g + 1]] = cfg["scales"][g]
    sig = rng.normal(0.0, 1.0, N) * gen.SIGMA_IN * scale
    s = gen.pulse_shape()
    for t in ts:
        sig[t:t + 16] += a * s
    x = np.clip(np.rint(sig), -32768, 32767).astype(np.int64)
    steps = [bnd[1], bnd[3]]                       # x1 -> x2 and x0.5 -> x1
    return x, h, np.array([t + 15 for t in ts], np.int64), steps


def run(args):
    seed, aligned = args
    x, h, truth, steps = make(seed, aligned)
    y = golden.filter_y(x, h, 0, N // P).astype(float)
    rows = []
    for det, fn, kw in D.grid():
        z, s, kind = fn(y, **kw)
        knobs = D.KGRID if kind == "k" else D.RGRID
        ext = kw.get("sta", 0)
        for kb in knobs:
            off = kb if kind == "k" else 1 + (kb - 1) / 2
            pos = core.events(z, s, kb, off, ext, 16)
            used = core.match_used(pos, truth, 8)
            fp = pos[~used]
            sfa = np.mean([np.sum((fp >= st) & (fp < st + P)) for st in steps])
            rows.append((seed, int(aligned), det, D.sname(det, kw), float(kb), len(truth), int(used.sum()),
                         len(pos), core.nbytes(pos, len(y)), sfa, len(fp)))
    return rows


def main():
    jobs = [(s, a) for a in (False, True) for s in range(1, 101)]
    with Pool(JOBS) as pool:
        out = pool.map(run, jobs, chunksize=2)
    df = pd.DataFrame([r for o in out for r in o], columns=["seed", "aligned", "det", "struct", "knob", "n_truth", "tp",
                                                            "M", "bytes", "step_fa", "fp"])
    df["recall"] = df.tp / df.n_truth
    df["pct"] = 100 * df.bytes / (2 * N)
    df.to_csv(ROOT / "results" / "X2_nonstat.csv.gz", index=False)
    lines = ["| detector | NONSTAT-R step FA | recall | bytes % | NONSTAT (aligned) step FA | recall | structure, knob |", "|---|---|---|---|---|---|---|"]
    for det in ["D1", "D2", "D3", "D4", "D5", "D6", "P", "A1", "A2"]:
        d = df[(df.det == det) & (df.aligned == 0)]
        sel = d[d.seed <= 50].groupby(["struct", "knob"])[["recall", "pct"]].mean().reset_index()
        ok = sel[sel.recall >= 0.95].sort_values("pct")
        if ok.empty:
            lines.append(f"| {det} | R miss | | | | | |")
            continue
        st, kb = ok.iloc[0].struct, ok.iloc[0].knob
        rep = d[(d.seed > 50) & (d.struct == st) & (d.knob == kb)]
        al = df[(df.det == det) & (df.aligned == 1) & (df.seed > 50) & (df.struct == st) & (df.knob == kb)]
        lines.append(f"| {det} | {rep.step_fa.mean():.2f} | {rep.recall.mean():.3f} | {rep.pct.mean():.2f} | "
                     f"{al.step_fa.mean():.2f} | {al.recall.mean():.3f} | {st}, {kb} |")
    txt = "# X2 step FA (NONSTAT-R main, NONSTAT aligned best case), seeds 51-100\n\n" + "\n".join(lines) + "\n"
    (ROOT / "results" / "X2_nonstat.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
