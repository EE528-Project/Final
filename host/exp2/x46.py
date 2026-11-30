"""X46: zero-read page-local start from a backward pass (X46a), the lookback family at injection SNR 3 and 8 (X46b),
and the shared-knob (leave-one-signal-out) results of the lookback family (SPEC/experiments.md X46).

    cd host && python exp2/x46.py      # -> results/X46_backward_snr.md
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))

import numpy as np
import pandas as pd

import x41  # noqa: E402
from x13 import ROOT  # noqa: E402
from x37 import SIGS, tint, gm  # noqa: E402

NAMES = {"D2": "stateful (converged)", "R2w": "page-local (L = 0)", "G1": "lookback L = 1", "G2": "lookback L = 2",
         "G4": "lookback L = 4", "RB": "page-local, backward-pass start (no extra read)"}
INJ = ["Noise+inj", "EEG+inj", "Seismic+inj", "Audio+inj", "Vib+inj"]


def matched(variant, dets, sigs):
    pts = x41.curves(variant, dets)
    B = {d: pd.Series([x41.at95(pts[(pts.det == d) & (pts.signal == s)])[0] for s in sigs], index=sigs) for d in dets}
    rows = []
    for d in dets:
        ok = B[d].notna() & B["D2"].notna()
        m, lo, hi = tint(np.log(B[d][ok] / B["D2"][ok]))
        rows.append(f"| {NAMES[d]} | " + " | ".join("-" if np.isnan(v) else f"{v:.2f}" for v in B[d]) +
                    f" | {gm(B[d][ok]):.2f} | {np.exp(m):.3f} ({np.exp(lo):.2f}-{np.exp(hi):.2f}) |")
    head = ["| detector | " + " | ".join(sigs) + " | geo. mean | detector / stateful |", "|---|" + "---|" * (len(sigs) + 2)]
    return head + rows


def shared():
    sh = pd.read_csv(ROOT / "results" / "X2_loso_x37_R95.csv")
    rows = ["| detector | held-out recall, bytes <= 2x (mean of signals) | signals meeting recall 0.95 | bytes at recall 0.95 where met (geo. mean) |",
            "|---|---|---|---|"]
    for d in ("D2", "R2w", "G1", "G2", "G4"):
        r = sh[(sh.det == d) & (sh["mode"] == "rho2") & sh.feasible.astype(bool)].set_index("signal").recall.reindex(SIGS)
        q = sh[(sh.det == d) & (sh["mode"] == "R") & sh.feasible.astype(bool)].set_index("signal").pct.reindex(SIGS)
        rows.append(f"| {NAMES[d]} | {r.mean():.3f} | {int(q.notna().sum())} / {len(SIGS)} | "
                    + (f"{gm(q.dropna()):.2f}" if q.notna().any() else "-") + " |")
    return rows


def main():
    L = ["# X46: zero-read backward-pass start, SNR sensitivity, shared knob (2026-11-30)", "",
         "Bytes (% of raw) at matched held-out recall 0.95 (X41 method); ratio to the stateful running mean with a 95 % t "
         "interval over signals.", "", "## X46a: backward-pass start (main seed, seven signals)", ""]
    L += matched("x46", ["D2", "R2w", "G1", "G2", "RB"], SIGS) + [""]
    for v, snr in (("x46snr3", 3), ("x46snr8", 8)):
        L += [f"## X46b: injection SNR {snr} (five injected signals)", ""]
        L += matched(v, ["D2", "R2w", "G1", "G2"], INJ) + [""]
    L += ["## Shared knob (leave one signal out), X37 run", ""] + shared() + [""]
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X46_backward_snr.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
