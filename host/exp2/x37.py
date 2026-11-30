"""X37: where the page-local cost comes from (event scope, baseline restart, scale restart) and the lookback family
that matches the datapath keep bit (G_L, integer GH_L) (SPEC/experiments.md X37, rules fixed before results).

    cd host && python exp2/x37.py      # -> results/X37_decomposition.md (needs X2_logo_x37_R95.csv, X2_logo_x35_R95.csv)
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))

import numpy as np
import pandas as pd
from scipy import stats

from x13 import ROOT  # noqa: E402

SIGS = ["ECG", "NSTDB-ECG", "Noise+inj", "EEG+inj", "Seismic+inj", "Audio+inj", "Vib+inj"]


def per_signal(lg, det, mode="R", col="pct"):
    q = lg[(lg["mode"] == mode) & lg.feasible.astype(bool) & (lg.det == det)]
    return q.groupby("signal")[col].mean().reindex(SIGS)


def tint(lr):
    lr = np.asarray(lr, float)
    hw = stats.t.ppf(0.975, len(lr) - 1) * lr.std(ddof=1) / np.sqrt(len(lr))
    return lr.mean(), lr.mean() - hw, lr.mean() + hw


def gm(a):
    return float(np.exp(np.log(a).mean()))


def main():
    lg = pd.read_csv(ROOT / "results" / "X2_logo_x37_R95.csv", dtype={"group": str})
    b = {d: per_signal(lg, d) for d in ("D2", "D2p", "HB", "HS", "R2w", "G1", "G2", "G4", "GH1", "GH2", "P")}
    r = {d: per_signal(lg, d, "rho2", "recall") for d in b}
    L = ["# X37: page-local cost decomposition and the datapath lookback family (X37 run, 2026-11-30)", "",
         "Bytes = % of raw at held-out recall >= 0.95 (per-signal knob, LOGO), per signal and geometric mean over the seven "
         "signals. Effects are geometric-mean ratios over signals with 95 % t intervals (> 1: costs bytes).", "",
         "## 1. Bytes per signal", "",
         "| detector | " + " | ".join(SIGS) + " | geo. mean | recall at rho <= 2 |", "|---|" + "---|" * (len(SIGS) + 2)]
    names = {"D2": "stateful", "D2p": "stateful, page-scoped events", "HB": "stateful baseline, restarted scale",
             "HS": "restarted baseline, stateful scale", "R2w": "page-restarted (L = 0)",
             "G1": "lookback L = 1 (page-stat start)", "G2": "lookback L = 2", "G4": "lookback L = 4",
             "GH1": "L = 1, HW fixed point", "GH2": "L = 2, HW fixed point", "P": "PACT"}
    for d in b:
        L.append(f"| {names[d]} | " + " | ".join(f"{v:.2f}" for v in b[d]) + f" | {gm(b[d]):.2f} | {r[d].mean():.3f} |")

    ev = np.log(b["D2p"] / b["D2"])
    base = 0.5 * (np.log(b["R2w"] / b["HB"]) + np.log(b["HS"] / b["D2p"]))
    scale = 0.5 * (np.log(b["R2w"] / b["HS"]) + np.log(b["HB"] / b["D2p"]))
    tot = np.log(b["R2w"] / b["D2"])
    L += ["", "## 2. Decomposition of page-restarted / stateful (bytes ratio)", "",
          "Baseline and scale effects average the two orders (restart one, then the other). The interaction is in the "
          "total, so baseline x scale = restart total / event effect exactly.", "",
          "| effect | geo. mean ratio (t interval) | " + " | ".join(SIGS) + " |", "|---|---|" + "---|" * len(SIGS)]
    b_only = np.log(b["HS"] / b["D2p"])                    # one at a time: restart the baseline only
    s_only = np.log(b["HB"] / b["D2p"])                    # restart the scale only (around the tracked baseline)
    inter = np.log(b["R2w"] / b["D2p"]) - b_only - s_only   # what restarting both adds beyond the two alone
    for nm, v in (("event scope (page-scoped / carried)", ev), ("baseline restart (order-averaged)", base),
                  ("scale restart (order-averaged)", scale), ("baseline only", b_only), ("scale only", s_only),
                  ("interaction (both / product of the two alone)", inter), ("total (page-local / stateful)", tot)):
        m, lo, hi = tint(v)
        L.append(f"| {nm} | {np.exp(m):.3f} ({np.exp(lo):.2f}-{np.exp(hi):.2f}) | " + " | ".join(f"{np.exp(x):.3f}" for x in v) + " |")

    f35 = pd.read_csv(ROOT / "results" / "X2_logo_x35_R95.csv", dtype={"group": str})
    F = {d: per_signal(f35, d) for d in ("F1", "F2", "F4")}
    Fr = {d: per_signal(f35, d, "rho2", "recall") for d in F}
    L += ["", "## 3. Lookback family: bytes versus L", "",
          "Page-statistics start: page j - L starts from its page statistics (the datapath keep bit); first-block start: from its first "
          "128-sample block. Ratio = page-restarted / detector (> 1: the detector needs fewer bytes); stateful / detector "
          "(> 1: the detector needs fewer bytes than the stateful running mean).", "",
          "| L | detector | bytes | page-restarted / detector | stateful / detector | recall at rho <= 2 | reads per one-page query |",
          "|---|---|---|---|---|---|---|"]
    rows = [("0", "page-restarted", b["R2w"], r["R2w"], "1"), ("1", "lookback, page-statistics start", b["G1"], r["G1"], "2"),
            ("1", "lookback, first-block start", F["F1"], Fr["F1"], "2"), ("2", "lookback, page-statistics start", b["G2"], r["G2"], "3"),
            ("2", "lookback, first-block start", F["F2"], Fr["F2"], "3"), ("4", "lookback, page-statistics start", b["G4"], r["G4"], "5"),
            ("4", "lookback, first-block start", F["F4"], Fr["F4"], "5"), ("converged", "stateful", b["D2"], r["D2"], "5-34")]
    for l_, nm, a, rr, rd in rows:
        m1, lo1, hi1 = tint(np.log(b["R2w"] / a))
        m2, lo2, hi2 = tint(np.log(b["D2"] / a))
        L.append(f"| {l_} | {nm} | {gm(a):.2f} | {np.exp(m1):.3f} ({np.exp(lo1):.2f}-{np.exp(hi1):.2f}) | "
                 f"{np.exp(m2):.3f} ({np.exp(lo2):.2f}-{np.exp(hi2):.2f}) | {rr.mean():.3f} | {rd} |")

    L += ["", "## 4. HW fixed point versus float (same knobs)", "",
          "| L | bytes float | bytes HW | max abs. difference per signal (bytes %) | recall float | recall HW |", "|---|---|---|---|---|---|"]
    for l_, f_, h_ in (("1", "G1", "GH1"), ("2", "G2", "GH2")):
        L.append(f"| {l_} | {gm(b[f_]):.2f} | {gm(b[h_]):.2f} | {np.abs(b[f_] - b[h_]).max():.3f} | {r[f_].mean():.3f} | {r[h_].mean():.3f} |")
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X37_decomposition.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
