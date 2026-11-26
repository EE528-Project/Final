"""X14 development (seismic redesign) on the X13 data ONLY (development set; held-out test comes later).

Design v3 = normalized cross-correlation per template + per-page MAD threshold (PACT-style, history-free)
          + diverse template bank + operating point set by a telemetry budget (picks per hour).

    cd host && python exp2/x14_dev.py        # -> results/X14_dev.csv, X14_dev.md
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _jobs import JOBS  # noqa: E402  (2 processes max)

import csv
import math
from multiprocessing import Pool

import numpy as np
import pandas as pd

import core  # noqa: E402
import dets as D  # noqa: E402
import x13  # noqa: E402

P = 2048
FS, TP, MERGE = x13.FS, x13.TP, x13.MERGE
BUDGETS = [30, 60, 120, 240]          # picks per hour (8 B each: 0.24 .. 1.9 kB/h)
KMAD = np.arange(3.0, 20.01, 0.5)


def bank_windows(x, truth, mode):
    pre = truth[truth < TP]
    snr = []
    for p in pre:
        sig = x[p:p + 16].astype(float)
        noi = x[max(0, p - 100):max(1, p - 10)].astype(float)
        snr.append(np.sqrt(np.mean(sig ** 2)) / max(1e-9, np.sqrt(np.mean(noi ** 2))))
    snr = np.array(snr)
    W = []
    for p in pre:
        w = x[p - x13.PRE:p + x13.POST].astype(float)
        w = w - w.mean()
        n = np.linalg.norm(w)
        W.append(w / n if n > 0 else w)
    W = np.array(W)
    order = list(np.argsort(snr)[::-1])
    if mode == "snr":
        return W[order[:x13.K_TPL]]
    # diverse: start from the best SNR, add the candidate with the lowest max |lagged CC| to the chosen ones
    cand = [i for i in order if snr[i] >= 2.0] or order
    chosen = [cand[0]]
    while len(chosen) < x13.K_TPL and len(chosen) < len(cand):
        best, bv = None, 9.0
        for i in cand:
            if i in chosen:
                continue
            m = max(np.max(np.abs(np.correlate(W[i], W[j], "full"))) for j in chosen)
            if m < bv:
                best, bv = i, m
        chosen.append(best)
    return W[chosen]


def cc_series(x, w):
    """Normalized cross-correlation of each 16-sample window ending at n with the unit, zero-mean template w."""
    xf = x.astype(float)
    y = np.convolve(xf, w[::-1])[:len(xf)]
    c1 = np.convolve(xf, np.ones(16))[:len(xf)]
    c2 = np.convolve(xf * xf, np.ones(16))[:len(xf)]
    e = np.maximum(c2 - c1 * c1 / 16, 1e-9)
    return y / np.sqrt(e)


def page_mad_z(c):
    n = (len(c) // P) * P
    r = c[:n].reshape(-1, P)
    med = np.median(r, axis=1, keepdims=True)
    mad = np.median(np.abs(r - med), axis=1, keepdims=True) / 0.6745 + 1e-9
    return ((r - med) / mad).reshape(-1)


def template_sets(x, W, kind):
    """kind: 'cc' (normalized CC + page MAD) or 'amp' (filter output + PACT, X13 detector). Returns {knob: picks}."""
    zs = []
    for w in W:
        if kind == "cc":
            c = cc_series(x, w)
            z = page_mad_z(c)
            zs.append((z, c[:len(z)]))
        else:
            hr = w[::-1] / np.abs(w).sum() * 32767
            h = [int(round(v)) for v in hr]
            y = x13.x8.filt(x, h, 0, len(x))
            z, s, _ = D.pact(y)
            zs.append((z, s))
    knobs = KMAD if kind == "cc" else D.KGRID
    out = {}
    for k in knobs:
        pos = [core.events(z, s, k, k, 0, MERGE) - (x13.POST - 1) for z, s in zs]
        out[float(k)] = x13.merge(np.concatenate(pos))
    return out


def choose(sets, truth, budget):
    """Knob chosen on the probe: max probe recall with probe detections/h <= budget."""
    pre_t = truth[truth < TP]
    best = None
    for k, pos in sets.items():
        pp = pos[pos < TP]
        rate = len(pp) / (TP / FS / 3600)
        if rate > budget:
            continue
        rec = x13.pair(pp, pre_t).mean() if len(pre_t) else 0
        if best is None or rec > best[0] or (rec == best[0] and rate < best[1]):
            best = (rec, rate, k)
    if best is None:                      # nothing meets the budget: strictest knob
        return max(sets, key=lambda k: -len(sets[k]))
    return best[2]


def run(sta):
    x, truth, mags = x13.load(sta)
    pre = truth < TP
    r, _, _ = D.d3_stalta(x.astype(float), sta=20, lta=600)
    S = {float(q): x13.merge(x13.stalta_onsets(r, q)) for q in D.RGRID}
    variants = {"amp-snr": ("amp", "snr"), "cc-snr": ("cc", "snr"), "cc-div": ("cc", "div")}
    T = {name: template_sets(x, bank_windows(x, truth, bank), kind) for name, (kind, bank) in variants.items()}
    rows = []
    hours = len(x) / FS / 3600
    for B in BUDGETS:
        qs = choose(S, truth, B)
        s_pos = S[qs]
        for name, sets in T.items():
            for scheme in ("template", "union"):
                if scheme == "template":
                    k = choose(sets, truth, B)
                    R = sets[k]
                else:                     # half budget each: STA/LTA catches strong, template adds weak
                    qh = choose(S, truth, B / 2)
                    kh = choose(sets, truth, B / 2)
                    R = x13.merge(np.concatenate([S[qh], sets[kh]]))
                    k = (qh, kh)
                F = x13.merge(np.concatenate([s_pos[s_pos < TP], R[R >= TP]]))
                for meth, det in (("S", s_pos), ("F", F), ("R", R)):
                    got = x13.pair(det, truth)
                    gs = x13.pair(s_pos, truth)
                    rows.append(dict(station=sta, budget=B, variant=name, scheme=scheme, method=meth, knob=str(k if meth != "S" else qs),
                                     det_per_h=len(det) / hours, rec=got.mean(), rec_small=got[mags < 1.5].mean(),
                                     rec_pre=got[pre].mean(), rec_missed_by_S=got[~gs].mean() if (~gs).any() else np.nan,
                                     n_truth=len(truth)))
    return rows


def main():
    stas = [r["sta"] for r in csv.DictReader(open(x13.RD / "stations.csv"))]
    with Pool(min(JOBS, len(stas))) as pool:
        out = pool.map(run, stas, chunksize=1)
    df = pd.DataFrame([r for o in out for r in o])
    df.to_csv(x13.ROOT / "results" / "X14_dev.csv", index=False)
    L = ["# X14 development on X13 data (dev set only)", "",
         "Recall at a telemetry budget (picks/h, knob chosen on the 6-h probe). S = STA/LTA at the same budget.", ""]
    for sta in stas:
        d = df[df.station == sta]
        L += [f"## {sta} (truth {int(d.n_truth.iloc[0])})", "",
              "| budget /h | variant | scheme | S rec (small) | R rec (small) | R before probe | F before probe | R on S-missed | R det/h |", "|---|---|---|---|---|---|---|---|---|"]
        for (B, v, sc), g in d.groupby(["budget", "variant", "scheme"], sort=False):
            g = g.set_index("method")
            L.append(f"| {B} | {v} | {sc} | {g.loc['S', 'rec']:.3f} ({g.loc['S', 'rec_small']:.3f}) | {g.loc['R', 'rec']:.3f} ({g.loc['R', 'rec_small']:.3f}) | "
                     f"{g.loc['R', 'rec_pre']:.3f} | {g.loc['F', 'rec_pre']:.3f} | {g.loc['R', 'rec_missed_by_S']:.3f} | {g.loc['R', 'det_per_h']:.0f} |")
        L.append("")
    txt = "\n".join(L) + "\n"
    (x13.ROOT / "results" / "X14_dev.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
