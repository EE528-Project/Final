"""X34: accuracy versus warm-up frontier (SPEC/experiments.md X34, 2026-11-30).

Stateful running mean restricted to time constants Ts <= 512 (exact warm-up L <= 4, X32), Ts <= 2,048 (L <= 16) or all
(L > 32); the X2 per-signal and shared selections are rerun on the X28 curves and compared with the page-restarted running
mean (no warm-up, one history read).

    cd host && python exp2/x34.py      # -> results/X34_frontier.md
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))

import numpy as np
import pandas as pd
from scipy import stats

import x2_report as XR  # noqa: E402
from x13 import ROOT  # noqa: E402

LIMITS = [("Ts <= 512", (512,), "2 (99 %), 4 (100 %)"), ("Ts <= 2,048", (512, 2048), "8 (99 %), 16 (100 %)"),
          ("all", (512, 2048, 8192), "32 (99 %), > 32 (100 %)")]


def main():
    df, _ = XR.load("x28")
    df = df[df.curve_only == 0]                     # as the X2 report: selection on the evaluation trials only
    base = df[df.det == "R2w"].copy()
    rows, L = [], ["# X34: accuracy versus warm-up frontier (X28 run; 2026-11-30)", "",
                   "Stateful running mean restricted by its scale time constant Ts; same LOGO / leave-one-signal-out selection as X2. "
                   "Bytes = % of raw at recall >= 0.95 (geometric mean over the seven signals); ratio = page-restarted / stateful, "
                   "per-signal geometric mean with a 95 % t interval over signals; recall = held-out recall at rho <= 2.", "",
                   "| stateful restricted to | exact warm-up L | stateful bytes | page-restarted bytes | ratio (t interval) | "
                   "shared-knob ratio | recall stateful | recall page-restarted |", "|---|---|---|---|---|---|---|---|"]
    for lab, ts, lw in LIMITS:
        d2 = df[(df.det == "D2") & df.struct.str.contains("|".join(f"Ts={t}\\)" for t in ts), regex=True)].copy()
        d2["det"] = "D2x"
        sub = pd.concat([d2, base], ignore_index=True)
        XR.DETS = ["D2x", "R2w"]
        G = XR.group_level(sub)
        lg = XR.per_signal(G, 0.95)
        S = XR.sig_level(G)
        sh = XR.shared(S, 0.95)
        def sig_bytes(frame, det, mode):
            q = frame[(frame.det == det) & (frame["mode"] == mode) & frame.feasible.astype(bool)]
            return q.groupby("signal").pct.mean().reindex(XR.SIGS)
        a, b = sig_bytes(lg, "D2x", "R"), sig_bytes(lg, "R2w", "R")
        lr = np.log(b / a)
        hw = stats.t.ppf(0.975, len(lr) - 1) * lr.std(ddof=1) / np.sqrt(len(lr))
        sa = sh[(sh.det == "D2x") & (sh["mode"] == "R") & sh.feasible.astype(bool)].set_index("signal").pct.reindex(XR.SIGS)
        sb = sh[(sh.det == "R2w") & (sh["mode"] == "R") & sh.feasible.astype(bool)].set_index("signal").pct.reindex(XR.SIGS)
        ra = lg[(lg.det == "D2x") & (lg["mode"] == "rho2") & lg.feasible.astype(bool)].groupby("signal").recall.mean().mean()
        rb = lg[(lg.det == "R2w") & (lg["mode"] == "rho2") & lg.feasible.astype(bool)].groupby("signal").recall.mean().mean()
        gm = lambda v: float(np.exp(np.log(v).mean()))
        L.append(f"| {lab} | {lw} | {gm(a):.2f} | {gm(b):.2f} | {np.exp(lr.mean()):.3f} ({np.exp(lr.mean() - hw):.2f}-{np.exp(lr.mean() + hw):.2f}) | "
                 f"{gm(sb / sa):.3f} | {ra:.3f} | {rb:.3f} |")
    lg0 = pd.read_csv(ROOT / "results" / "X2_logo_paged_R95.csv", dtype={"group": str})
    L += ["", "## Selection counts of the stateful running mean by time constant (X2 per-signal LOGO, 74 folds)", "",
          "| mode | Ts = 512 | Ts = 2,048 | Ts = 8,192 |", "|---|---|---|---|"]
    for mode, lab in (("rho2", "byte budget rho <= 2"), ("R", "recall >= 0.95")):
        d = lg0[(lg0["mode"] == mode) & lg0.feasible.astype(bool) & (lg0.det == "D2")]
        ts = d.struct.str.extract(r"Ts=(\d+)")[0].astype(int)
        L.append(f"| {lab} | {int((ts == 512).sum())} | {int((ts == 2048).sum())} | {int((ts == 8192).sum())} |")
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X34_frontier.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
