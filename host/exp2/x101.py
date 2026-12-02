"""X101 (SPEC/experiments.md X101, fixed before running): hybrid oracle starts on the X98 sample.
OWN / PREV / HC (own start only on call pages) / HF (own start only on call-free pages), reference D2p.

    cd host && python3 -P exp2/x101.py            # -> results/X101_curves.csv.gz, results/X101_hybrid.md
    cd host && python3 -P exp2/x101.py --analyse
    cd host && python3 -P exp2/x101.py --nbm      # X101b -> results/X101b_curves.csv.gz, results/X101b_hybrid_nbm.md
"""
import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _jobs import JOBS  # noqa: E402  (2 processes max)

import csv
import gzip
from collections import defaultdict
from multiprocessing import Pool

import numpy as np
import pandas as pd

import core  # noqa: E402
import dets as D  # noqa: E402
import x52  # noqa: E402
import x62  # noqa: E402
import x98  # noqa: E402
from x52 import P, UNITS, TOL, DMERGE, SIG, ROOT, golden, tint  # noqa: E402
from x98c import interp  # noqa: E402

A0 = 16 * P
R = 10.0
S = [(a, b) for a in (32, 128, 512) for b in (512, 2048, 8192)]
DETS = ["D2p", "OWN", "PREV", "HC", "HF"]
NBM = "--nbm" in _s.argv   # X101b: NBM trials of X100 (folds as groups)
TAG = "X101b" if NBM else "X101"
CURVES = ROOT / "results" / f"{TAG}_curves.csv.gz"
FREE = ROOT / "results" / f"{TAG}_free.csv"
OUT = ROOT / "results" / ("X101b_hybrid_nbm.md" if NBM else "X101_hybrid.md")


def starts(y, callpg):
    own = [(y[k * P:(k + 1) * P].mean(), np.abs(y[k * P:(k + 1) * P] - y[k * P:(k + 1) * P].mean()).mean())
           for k in range(len(y) // P)]
    prev = [own[0]] + own[:-1]
    return {"OWN": own, "PREV": prev,
            "HC": [own[k] if callpg[k] else prev[k] for k in range(len(own))],
            "HF": [prev[k] if callpg[k] else own[k] for k in range(len(own))]}


def run_trial(tr):
    y = golden.filter_y(tr["x"], tr["h"], 0, len(tr["x"]) // P).astype(float)
    n = len(y)
    npg = n // P
    callpg = np.zeros(npg, bool)
    callpg[np.unique(tr["truth"] // P)] = True
    truth = tr["truth"][tr["truth"] >= A0] - A0
    n_s = n - A0
    ideal = core.ideal_bytes(truth, n_s)
    st = starts(y, callpg)
    acc, free = {}, {}
    for tb, ts in S:
        sn = f"(Tb={tb},Ts={ts})"
        runs = {"D2p": D.d2_running(y, Tb=tb, Ts=ts)}
        for d in ("OWN", "PREV", "HC", "HF"):
            runs[d] = D._start_run(y, st[d])(tb, ts)
        for d, (z, s, _) in runs.items():
            for kb in D.KGRID:
                pos = core.events_paged(z, s, kb, kb, 0, DMERGE)
                pos = pos[pos >= A0] - A0
                acc[(d, d + sn, float(kb))] = np.array([len(truth), len(pos), core.match(pos, truth, TOL),
                                                       core.match(pos, truth, 64), core.nbytes(pos, n_s), ideal, n_s, 1],
                                                      np.int64)
                free[(d, d + sn, float(kb))] = int((~callpg[(pos + A0) // P]).sum()) if len(pos) else 0
    return acc, free


def run():
    agg = defaultdict(lambda: np.zeros(8, np.int64))
    fr = defaultdict(int)
    with Pool(JOBS) as pool:
        if NBM:
            import x100
            trs = x100.trials(ROOT / "host/realdata/nbm/x100")
            batches = [(g, [t for t in trs if t["group"] == g]) for g in x100.GROUPS]
        else:
            batches = ((u, None) for u in UNITS)
        for u, trs in batches:
            trs = trs if trs is not None else x98.unit_trials(u)
            for acc, free in pool.imap_unordered(run_trial, trs, chunksize=2):
                for k, v in acc.items():
                    agg[(u,) + k] += v
                for k, v in free.items():
                    fr[(u,) + k] += v
            print(f"group {u}: {len(trs)} trials", flush=True)
            del trs
    with gzip.open(CURVES, "wt", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(x62.COLS)
        for (u, det, sname, kb), v in sorted(agg.items()):
            w.writerow([SIG, u, det, sname, kb, *v.tolist()])
    pd.DataFrame([dict(group=u, det=d, struct=s, knob=k, free=v) for (u, d, s, k), v in fr.items()]).to_csv(FREE, index=False)


def main():
    if "--analyse" not in _s.argv:
        run()
    df = pd.read_csv(CURVES, dtype={"group": str})
    G = x52.group_pooled(df)
    groups = sorted(df.group.unique())
    r = {d: interp(G, d, groups, R) for d in DETS}
    L = [f"# {TAG}: hybrid oracle starts on the " + ("NBM trials of X100 (six random file folds)" if NBM else "X98 sample") +
         " (2026-12-02, registered; sample already seen for other detectors)", "",
         "Metric (a) at 10 x true-event bytes; six groups. Call page = a page holding an annotated onset.", "",
         "| detector | recall per unit | mean | diff to reference D2p (95 % t) |", "|---|---|---|---|"]
    for d in DETS:
        line = f"| {d} | " + ", ".join(f"{x:.3f}" for x in r[d]) + f" | {np.nanmean(r[d]):.3f} |"
        if d != "D2p":
            m, lo, hi, _ = tint(r[d] - r["D2p"]); line += f" {m:+.3f} ({lo:+.3f} to {hi:+.3f}) |"
        else:
            line += " - |"
        L.append(line)
    def diff(a, b):
        x = r[a] - r[b]; m, lo, hi, _ = tint(x); return x, m, lo, hi
    _, mo, loo, hio = diff("OWN", "PREV")
    xc, mc, loc, hic = diff("HC", "PREV")
    xf, mf, lof, hif = diff("HF", "PREV")
    L += ["", f"- OWN - PREV: {mo:+.3f} ({loo:+.3f} to {hio:+.3f})",
          f"- loss_C = HC - PREV: {mc:+.3f} ({loc:+.3f} to {hic:+.3f}), groups lower {int((xc < 0).sum())}/6",
          f"- loss_F = HF - PREV: {mf:+.3f} ({lof:+.3f} to {hif:+.3f}), groups lower {int((xf < 0).sum())}/6",
          f"- (loss_C + loss_F) / (OWN - PREV): {(mc + mf) / mo:.2f}" if abs(mo) > 1e-9 else "- ratio undefined"]
    m1 = hic < 0 and lof > -0.03 and hif < 0.03
    m2 = hif < -0.03
    v = "self-masking makes the loss (M1)" if m1 and not m2 else ("contrast removal also makes the loss (M2)" if m2 else "inconclusive")
    L += ["", f"**Verdict (rule X101):** {v}"]
    F = pd.read_csv(FREE, dtype={"group": str})
    pooled = df.groupby(["det", "struct", "knob"])[["bytes", "ideal", "M"]].sum().reset_index()
    pooled["rho"] = pooled.bytes / pooled.ideal
    fp = F.groupby(["det", "struct", "knob"]).free.sum().reset_index()
    pooled = pooled.merge(fp, on=["det", "struct", "knob"])
    L += ["", "Share of alarms on call-free pages at the knob with pooled bytes nearest 10 x (median over structures):", ""]
    for d in DETS:
        q = pooled[pooled.det == d]
        sh = [g.iloc[(g.rho - R).abs().argmin()] for _, g in q.groupby("struct")]
        L.append(f"- {d}: {np.median([s.free / max(s.M, 1) for s in sh]):.3f}")
    txt = "\n".join(L) + "\n"
    OUT.write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
