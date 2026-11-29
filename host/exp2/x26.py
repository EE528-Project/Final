"""X26: natural seismic events (Ridgecrest 2019, analyst P picks), same comparison as X2 (SPEC/experiments.md X26).

Trials: station x 6-h segment (8 per station, 211 pages each at 20 Hz); group = station (CLC, JRC2, TEH).
Front-ends: 16-tap FIR band-pass 1-9, 2-9, 3-9 Hz (firwin, Q1.15), each reported; event position = arg-max minus the
filter group delay (7 samples), match +-20 samples, merge 20. Detectors: X2 grids of running mean, STA/LTA, centred MAD,
CA/OS-CFAR, PACT, page-restarted running mean (R2w), one-candidate PACT (C1); page-local detectors use page-scoped
events. Selection: leave one station out within each band (byte budget rho <= B), held-out values.

    cd host && python exp2/x26.py      # -> results/X26_curves.csv.gz, X26_report.md, X26_pareto.csv
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _jobs import JOBS  # noqa: E402  (2 processes max)

import gzip
import csv
from multiprocessing import Pool

import numpy as np
import pandas as pd
from scipy.signal import firwin

import core  # noqa: E402
import dets as D  # noqa: E402
import x13  # noqa: E402
import x2_report as XR  # noqa: E402
from x13 import ROOT  # noqa: E402
from isp import golden  # noqa: E402

P = 2048
FS = x13.FS
SEG = 6 * 3600 * FS // P * P            # 6-h segment, whole pages
LAG = 7
TOL, MERGE = 20, 20
BANDS = [(1, 9), (2, 9), (3, 9)]
STATIONS3 = ["CLC", "JRC2", "TEH"]                       # X26 rule
_x26b = x13.RD / "stations_x26b.csv"                     # X26b: three more stations (rule fixed before results)
STATIONS = STATIONS3 + ([r["sta"] for r in csv.DictReader(open(_x26b))] if _x26b.exists() else [])
PAGED = {"P", "C1", "R2w", "A1", "R3", "R3w", "R2h", "PH"}
import os
X26C = os.environ.get("X26C") == "1"                     # X26c: page-local STA/LTA only (merged with X26 for the report)
X28 = os.environ.get("X28") == "1"                       # X28: the accelerator's RUNNING mode (R2h), 1-9 Hz only
X29 = os.environ.get("X29") == "1"                       # X29a: gain for ~64 counts of page noise, all detectors + HW
X29B = os.environ.get("X29B") == "1"                     # X29b: hardware PACT on the original scaling
X33 = os.environ.get("X33") == "1"                       # X33a: tolerance +-64 samples, empty segments excluded
X33B = os.environ.get("X33B") == "1"                     # X33b: X26 / X26c curves (+-20) with empty segments excluded
if X28 or X29 or X29B or X33 or X33B:
    BANDS = [(1, 9)]
if X33:
    TOL = 64
GAIN = {}                                                # X29a: station -> extra gain (log2), clip rate
BUDGETS = [1.0, 1.5, 2.0, 3.0, 4.0]
NAMES = {"R3": "page-reset STA/LTA", "R3w": "page-restarted STA/LTA", "D2": "running mean", "D3": "STA/LTA", "D4": "centred MAD", "D5": "CA-CFAR", "D6": "OS-CFAR", "P": "PACT",
         "R2w": "page-restarted running mean", "C1": "PACT, one candidate", "R2h": "page-restarted running mean (HW fixed point)",
         "PH": "PACT (HW integer)"}


def q15(h, safe=False):
    """Q1.15 taps scaled to sum |h| = 32767. safe=True (X29): rounding can push sum |h| above 32767 (the SETCOEF limit,
    I1; X26 used 32,768-32,770), so the largest taps are reduced by one LSB until the sum is within the limit."""
    h = np.asarray(h, float)
    q = [int(round(v)) for v in h / np.abs(h).sum() * 32767]
    while safe and sum(abs(v) for v in q) > 32767:
        i = int(np.argmax(np.abs(q)))
        q[i] -= int(np.sign(q[i]))
    return q


def grid():
    if X26C:
        return D.grid_x26c()
    if X28:
        return [x for x in D.grid_x28() if x[0] == "R2h"]
    if X29B:
        return [("PH", D.pact_hw, {})]
    if X33:
        g = [x for x in D.grid() if x[0] in ("D2", "D3", "D4", "D5", "D6", "P")]
        g += [x for x in D.grid_x23() if x[0] in ("C1", "R2w")]
        return g + D.grid_x26c()
    if X29:
        g = [x for x in D.grid() if x[0] in ("D2", "D3", "D4", "D5", "D6", "P")]
        g += [x for x in D.grid_x23() if x[0] in ("C1", "R2w")]
        g += D.grid_x26c() + [("PH", D.pact_hw, {})] + [x for x in D.grid_x28() if x[0] == "R2h"]
        return g
    g = [x for x in D.grid() if x[0] in ("D2", "D3", "D4", "D5", "D6", "P")]
    g += [x for x in D.grid_x23() if x[0] in ("C1", "R2w")]
    return g


def gain_for(sta):
    """X29a: power-of-two gain that brings the 1-9 Hz page noise (median mean absolute deviation) to about 64 counts."""
    x, _, _ = x13.load(sta)
    h = q15(firwin(16, [1, 9], pass_zero=False, fs=FS))
    y = golden.filter_y(x, h, 0, len(x) // P).astype(np.int64).reshape(-1, P)
    n0 = float(np.median(np.abs(y - (y.sum(1) >> 11)[:, None]).mean(1)))
    return int(round(np.log2(64.0 / max(n0, 1e-3)))), n0


def run(args):
    sta, band = args
    g = 0
    if X29:
        g, n0 = gain_for(sta)
    x, truth, _ = x13.load(sta, g)
    if X29:
        GAIN[sta] = (g, n0, float(np.mean(np.abs(x) >= 32767)))
    h = q15(firwin(16, list(band), pass_zero=False, fs=FS), safe=X29)
    rows = []
    for si, a in enumerate(range(0, len(x) - SEG + 1, SEG)):
        xs = x[a:a + SEG]
        tr = truth[(truth >= a) & (truth < a + SEG)] - a
        y = golden.filter_y(xs, h, 0, SEG // P).astype(float)
        n = len(y)
        ideal = core.ideal_bytes(tr, n)
        for det, fn, kw in grid():
            z, s, kind = fn(y, **kw)
            knobs = D.KGRID if kind == "k" else D.RGRID
            ext = kw.get("sta", 0)
            ev = core.events_paged if det in PAGED else core.events
            for kb in knobs:
                off = kb if kind == "k" else 1 + (kb - 1) / 2
                pos = ev(z, s, kb, off, ext, MERGE)
                pos_c = np.clip(pos - LAG, 0, n - 1)
                rows.append([f"Ridgecrest {band[0]}-{band[1]} Hz", f"{sta}:{si}", sta, 0, det, D.sname(det, kw), float(kb),
                             len(tr), len(pos), core.match(pos_c, tr, TOL), core.nbytes(pos, n), ideal, n])
    return rows


def held_out(df, budgets):
    G = XR.group_level(df)
    out = []
    for sig in G.signal.unique():
        gs = G[G.signal == sig]
        for det in gs.det.unique():
            gd = gs[gs.det == det]
            for g in gd.group.unique():
                sel = gd[gd.group != g].groupby(["det", "struct", "knob"])[["recall", "pct", "rho"]].mean().reset_index()
                held = gd[gd.group == g].set_index(["det", "struct", "knob"])
                for B in budgets:
                    ok = sel[sel.rho <= B]
                    if ok.empty:
                        continue
                    ch = ok.sort_values(["recall", "pct"], ascending=[False, True]).iloc[0]
                    hh = held.loc[(ch.det, ch.struct, ch.knob)]
                    out.append(dict(signal=sig, det=det, group=g, budget=B, struct=ch.struct, knob=ch.knob,
                                    recall=hh.recall, prec=hh.prec, pct=hh.pct, rho=hh.rho))
    return pd.DataFrame(out)


def table(ho, stations, B=2.0):
    dets = [d for d in ["P", "PH", "R2w", "R2h", "C1", "D2", "D3", "R3", "R3w", "D4", "D5", "D6"] if d in set(ho.det)]
    L = [f"| detector | " + " | ".join(sorted(ho.signal.unique())) + " |", "|---" * (1 + ho.signal.nunique()) + "|"]
    for det in dets:
        cells = []
        for sig in sorted(ho.signal.unique()):
            q = ho[(ho.det == det) & (ho.signal == sig) & (ho.budget == B)].set_index("group")
            if len(q) < len(stations):
                cells.append("-")
                continue
            cells.append(f"{q.recall.mean():.3f} ({' / '.join(f'{q.recall[s]:.2f}' for s in stations)}), {q.pct.mean():.1f} %")
        L.append(f"| {NAMES[det]} | " + " | ".join(cells) + " |")
    return L


def main():
    cols = ["signal", "trial", "group", "curve_only", "det", "struct", "knob", "n_truth", "M", "tp", "bytes", "ideal", "n"]
    sfx = "c" if X26C else ("x28" if X28 else ("x29" if X29 else ("x29b" if X29B else ("x33" if X33 else ("x33b" if X33B else "")))))
    if X33B:                                                 # X26 / X26c curves (+-20), 1-9 Hz
        df = pd.concat([pd.read_csv(ROOT / "results" / f"X26{s_}_curves.csv.gz") for s_ in ("", "c")], ignore_index=True)
        df = df[df.signal == "Ridgecrest 1-9 Hz"]
    elif os.environ.get("REPORT_ONLY") == "1":               # rebuild the report from the saved curves
        df = pd.read_csv(ROOT / "results" / f"X26{sfx}_curves.csv.gz")
    else:
        jobs = [(s, b) for b in BANDS for s in STATIONS]
        with Pool(JOBS) as pool:
            out = pool.map(run, jobs, chunksize=1)
        with gzip.open(ROOT / "results" / f"X26{sfx}_curves.csv.gz", "wt", newline="") as f:
            w = csv.writer(f)
            w.writerow(cols)
            for r in out:
                w.writerows(r)
        df = pd.DataFrame([r for o in out for r in o], columns=cols)
    if X26C or X28 or X29B:                              # compare with the stateful STA/LTA, running mean and PACT of X26
        base = pd.read_csv(ROOT / "results" / "X26_curves.csv.gz")
        base = base[base.det.isin(["D3", "D2", "R2w", "P"])]
        if X28 or X29B:
            base = base[base.signal == "Ridgecrest 1-9 Hz"]
        df = pd.concat([df, base], ignore_index=True)
    if X33 or X33B:                                          # segments without picks (no data) do not count
        df = df[df.n_truth > 0]
    df["recall"] = df.tp / df.n_truth.clip(lower=1)
    df["prec"] = np.where(df.M > 0, df.tp / df.M.clip(lower=1), 1.0)
    df["pct"] = 100 * df.bytes / (2 * df.n)
    df["rho"] = df.bytes / df.ideal
    df["recall64"] = df.recall
    ho = held_out(df, BUDGETS)
    ho.to_csv(ROOT / "results" / f"X26{sfx}_heldout.csv", index=False)
    ho3 = held_out(df[df.group.isin(STATIONS3)], [2.0])
    dets = [d for d in ["P", "PH", "R2w", "R2h", "C1", "D2", "D3", "R3", "R3w", "D4", "D5", "D6"] if d in set(ho.det)]
    L = [f"# X26: natural seismic events (Ridgecrest 2019, analyst P picks; {len(STATIONS)} stations x 48 h at 20 Hz)", "",
         f"Trials: station x 6-h segment; picks: {int(df.drop_duplicates(['trial']).n_truth.sum() / len(BANDS))} per band in total. "
         "Held-out = leave one station out within a band. Values: mean over the 3 stations (per-station in brackets).", ""]
    L += [f"## Byte budget rho <= 2, {len(STATIONS)} stations ({' / '.join(STATIONS)}): held-out recall (per station), held-out bytes % of raw", ""]
    L += table(ho, STATIONS) + [""]
    L += [f"## Byte budget rho <= 2, the 3 stations of the X26 rule only (selection among them): held-out recall", ""]
    L += table(ho3, STATIONS3) + [""]
    L += ["## Held-out recall vs held-out bytes across budgets (mean of stations; recall @ bytes %)", "",
          "| detector | band | " + " | ".join(f"B={b:g}" for b in BUDGETS) + " |", "|---|---|" + "---|" * len(BUDGETS)]
    for sig in sorted(ho.signal.unique()):
        for det in dets:
            cells = []
            for B in BUDGETS:
                q = ho[(ho.det == det) & (ho.signal == sig) & (ho.budget == B)]
                cells.append(f"{q.recall.mean():.3f} @ {q.pct.mean():.1f}" if len(q) == len(STATIONS) else "-")
            L.append(f"| {NAMES[det]} | {sig} | " + " | ".join(cells) + " |")
    if X29:
        L += ["", "## X29a gain per station (log2 extra gain, page noise before in counts, clipped samples)", "",
              "| station | gain (log2) | noise before | clipped |", "|---|---|---|---|"]
        for sta in STATIONS:
            g, n0 = gain_for(sta)
            x, _, _ = x13.load(sta, g)
            L.append(f"| {sta} | {g} | {n0:.2f} | {100 * np.mean(np.abs(x) >= 32767):.3f} % |")
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / f"X26{sfx}_report.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
