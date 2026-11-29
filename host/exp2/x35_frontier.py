"""X35 frontier: accuracy (bytes at recall 0.95) versus reads of a one-page query, for the stateful running mean (exact,
warm-up by its time constant, X32), the fixed-warm-up running mean (L = 1 / 2 / 4, deterministic but not exact) and the
page-restarted running mean (page-local, one page plus the history read). Reads use the selected structures.

    cd host && python exp2/x35_frontier.py      # -> results/X35_frontier.md
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))

import numpy as np
import pandas as pd
from scipy import stats

from x13 import ROOT  # noqa: E402

SIGS = ["ECG", "NSTDB-ECG", "Noise+inj", "EEG+inj", "Seismic+inj", "Audio+inj", "Vib+inj"]
L_EXACT = {512: 4, 2048: 16, 8192: 33}          # warm-up pages for 100 % agreement (X32; > 32 counted as 33)


def main():
    lg = pd.read_csv(ROOT / "results" / "X2_logo_x35_R95.csv", dtype={"group": str})
    q = lg[(lg["mode"] == "R") & lg.feasible.astype(bool)]
    rho2 = lg[(lg["mode"] == "rho2") & lg.feasible.astype(bool)]
    base = q[q.det == "R2w"].groupby("signal").pct.mean().reindex(SIGS)
    names = {"D2": "stateful (exact)", "F4": "fixed 4-page warm-up", "F2": "fixed 2-page warm-up",
             "F1": "fixed 1-page warm-up", "R2w": "page-restarted (page-local)"}
    L = ["# X35: accuracy versus reads of a one-page query (X35 run, 2026-11-30)", "",
         "Bytes = % of raw at held-out recall >= 0.95 (per-signal knob, geometric mean over the seven signals). Ratio = "
         "page-restarted / detector per signal, geometric mean with a 95 % t interval over signals (> 1: the detector needs "
         "fewer bytes). Reads = pages read for an exact or deterministic one-page answer (stateful: 1 + its exact warm-up "
         "for the selected time constants, mean over folds; page-restarted: 1 page + a 30 B history read).", "",
         "| detector | answer | reads per one-page query | bytes | page-restarted / detector | recall at rho <= 2 |",
         "|---|---|---|---|---|---|"]
    for det in ("D2", "F4", "F2", "F1", "R2w"):
        a = q[q.det == det].groupby("signal").pct.mean().reindex(SIGS)
        lr = np.log(base / a)
        hw = stats.t.ppf(0.975, len(lr) - 1) * lr.std(ddof=1) / np.sqrt(len(lr))
        if det == "D2":
            ts = q[q.det == "D2"].struct.str.extract(r"Ts=(\d+)")[0].astype(int)
            reads = f"{1 + np.mean([L_EXACT[t] for t in ts]):.1f} (3-34)"
            kind = "exact"
        elif det.startswith("F"):
            reads = f"{1 + int(det[1:])}"
            kind = "deterministic, not exact"
        else:
            reads = "1 + history"
            kind = "exact"
        rec = rho2[rho2.det == det].groupby("signal").recall.mean().reindex(SIGS).mean()
        gm = float(np.exp(np.log(a).mean()))
        L.append(f"| {names[det]} | {kind} | {reads} | {gm:.2f} | {np.exp(lr.mean()):.3f} ({np.exp(lr.mean() - hw):.2f}-{np.exp(lr.mean() + hw):.2f}) | {rec:.3f} |")
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X35_frontier.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
