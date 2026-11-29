"""X14 ablation (dev only, X13 data): is the template gain at the far station template-specific, or just filtering?

The X13 STA/LTA runs on the raw 20 Hz broadband trace (microseism passes); the 16-tap zero-mean template is
itself a band-pass. This script separates the two at the X14 operating point (picks/h budget, knob on the probe).

Methods (all knobs chosen on the 6-h probe, max probe recall with probe detections/h <= budget):
    S        STA/LTA on the raw trace (as X13/X14)
    Sbp-B    STA/LTA after a causal 4th-order Butterworth band-pass B (node-realizable)
    G-B      PACT on a generic 16-tap FIR band-pass B (firwin, Q1.15, sum|h| = 32767), no upload
    T        PACT on the 8-template bank (X14 amp-snr, the current design)
    Trev     same bank, each template time-reversed (same magnitude spectrum, different shape)
    Bands B: 1-9, 2-9, 3-9 Hz (all reported; no band selected after the fact)

Decision written before the run (TEH, budget 30 picks/h, recall over all truth):
    - If max over B of G-B recall >= T recall - 0.05, OR Trev recall >= T recall - 0.05:
      the gain is filtering, not template knowledge -> template re-search story is not supported.
    - If max over B of Sbp-B recall >= T recall - 0.05: a band-passed STA/LTA closes the gap -> same conclusion.
    - Otherwise: template specificity supported; proceed to step B (completeness-gap truth, equal-byte baseline).
CLC and JRC2 are reported for context only.

    cd host && python exp2/x14_ablate.py      # -> results/X14_ablate.csv, X14_ablate.md
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _jobs import JOBS  # noqa: E402  (2 processes max)

import csv
from multiprocessing import Pool

import numpy as np
import pandas as pd
from scipy.signal import butter, firwin, sosfilt

import core  # noqa: E402
import dets as D  # noqa: E402
import x13  # noqa: E402
import x14_dev as X  # noqa: E402

FS, TP = x13.FS, x13.TP
BUDGETS = [30, 60, 120, 240]
BANDS = [(1.0, 9.0), (2.0, 9.0), (3.0, 9.0)]


def q15(h):
    h = np.asarray(h, float)
    return [int(round(v)) for v in h / np.abs(h).sum() * 32767]


def pact_sets(x, filters):
    """PACT on each filter output, union of picks per k (as X14 'amp')."""
    zs = []
    for h in filters:
        y = x13.x8.filt(x, h, 0, len(x))
        z, s, _ = D.pact(y)
        zs.append((z, s))
    out = {}
    for k in D.KGRID:
        pos = [core.events(z, s, k, k, 0, x13.MERGE) - (x13.POST - 1) for z, s in zs]
        out[float(k)] = x13.merge(np.concatenate(pos))
    return out


def stalta_sets(y):
    r, _, _ = D.d3_stalta(y, sta=20, lta=600)
    return {float(q): x13.merge(x13.stalta_onsets(r, q)) for q in D.RGRID}


def run(sta):
    x, truth, mags = x13.load(sta)
    pre = truth < TP
    xf = x.astype(float)
    W = X.bank_windows(x, truth, "snr")
    tpl = [q15(w[::-1]) for w in W]                 # matched filter = reversed template (as X14)
    methods = {"S": stalta_sets(xf), "T": pact_sets(x, tpl), "Trev": pact_sets(x, [h[::-1] for h in tpl])}
    for lo, hi in BANDS:
        tag = f"{lo:.0f}-{hi:.0f}"
        sos = butter(4, [lo, hi], btype="band", fs=FS, output="sos")
        methods[f"Sbp-{tag}"] = stalta_sets(sosfilt(sos, xf))
        methods[f"G-{tag}"] = pact_sets(x, [q15(firwin(16, [lo, hi], pass_zero=False, fs=FS))])
    hours = len(x) / FS / 3600
    rows = []
    for B in BUDGETS:
        for name, sets in methods.items():
            k = X.choose(sets, truth, B)
            got = x13.pair(sets[k], truth)
            rows.append(dict(station=sta, budget=B, method=name, knob=k, det_per_h=len(sets[k]) / hours,
                             rec=got.mean(), rec_small=got[mags < 1.5].mean(), rec_pre=got[pre].mean(),
                             n_truth=len(truth)))
    return rows


def main():
    stas = [r["sta"] for r in csv.DictReader(open(x13.RD / "stations.csv"))]
    with Pool(min(JOBS, len(stas))) as pool:
        out = pool.map(run, stas, chunksize=1)
    df = pd.DataFrame([r for o in out for r in o])
    df.to_csv(x13.ROOT / "results" / "X14_ablate.csv", index=False)
    L = ["# X14 ablation (dev only): template knowledge vs filtering", "",
         "Recall all (M<1.5) [before probe] {det/h} at a picks/h budget; knob chosen on the 6-h probe.", ""]
    names = list(dict.fromkeys(df.method))
    for sta in stas:
        d = df[df.station == sta]
        L += [f"## {sta} (truth {int(d.n_truth.iloc[0])})", "", "| method | " + " | ".join(f"{b}/h" for b in BUDGETS) + " |",
              "|---|" + "---|" * len(BUDGETS)]
        for m in names:
            cells = []
            for b in BUDGETS:
                g = d[(d.method == m) & (d.budget == b)].iloc[0]
                cells.append(f"{g.rec:.3f} ({g.rec_small:.3f}) [{g.rec_pre:.3f}] {{{g.det_per_h:.0f}}}")
            L.append(f"| {m} | " + " | ".join(cells) + " |")
        L.append("")
    t = df[(df.station == "TEH") & (df.budget == 30)].set_index("method").rec
    if len(t):
        g = max(t[f"G-{lo:.0f}-{hi:.0f}"] for lo, hi in BANDS)
        s = max(t[f"Sbp-{lo:.0f}-{hi:.0f}"] for lo, hi in BANDS)
        fail = g >= t["T"] - 0.05 or t["Trev"] >= t["T"] - 0.05 or s >= t["T"] - 0.05
        L += [f"Decision (TEH, 30/h): T {t['T']:.3f}, best G {g:.3f}, Trev {t['Trev']:.3f}, best Sbp {s:.3f} -> "
              + ("filtering explains the gain (template story not supported)" if fail else "template specificity supported"), ""]
    txt = "\n".join(L) + "\n"
    (x13.ROOT / "results" / "X14_ablate.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
