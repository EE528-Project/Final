"""X125 (SPEC/experiments.md X125, fixed before computing): link-capped retrieval of right-whale hourly presence.

    cd host && python3 -P exp2/x125.py cand      # candidate peaks per unit -> results/X125_cand.csv.gz (2 processes)
    cd host && python3 -P exp2/x125.py           # tau, N on DCLDE; policies F, R1, D, S0, S -> results/X125_narw_retrieval.md

Implementation details the rule leaves open (chosen before any candidate was computed):
- spectrogram power in dB (10 log10(|X|^2 + 1)); the trailing 60 s median per bin is subtracted, negatives set to 0
- kernel duration 31 frames (31 x 32 ms = 0.99 s); the score time is the kernel centre
- consecutive files are joined with the previous file's last 60 s when they are contiguous (the record is continuous)
- an hour counts as confirmed when a true item from it is delivered within 24 h of the hour's end (same for all policies)
"""
import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _jobs import JOBS  # noqa: E402  (2 processes max)

import csv
import json
from multiprocessing import Pool

import numpy as np
import pandas as pd
import scipy.ndimage
import scipy.signal

import x67  # noqa: E402  (file lists, file start times, audio reader)

ROOT = _p.Path(__file__).resolve().parents[2]
RES = ROOT / "results"
FS, NFFT, HOP = 2000, 256, 64
FR = HOP / FS                                  # frame period [s]
F_LO, F_HI = 50, 300
MED = int(round(60 / FR))                      # 60 s trailing median [frames]
KLEN = 31
PEAK = int(round(2 / FR)) | 1                  # 2 s neighbourhood
DEV = ["d0328", "d0329", "d0330", "d0331", "d0401", "d0402", "d0403"]
CONF = list(x67.DEPS)
CAND = RES / "X125_cand.csv.gz"
ROWS = RES / "X125_rows.jsonl"
HOUR = 3600
SESSION = 2 * HOUR
LAT = 24 * HOUR


def kernel(freqs):
    K = np.zeros((KLEN, len(freqs)))
    for j in range(KLEN):
        fc = 80 + 80 * j / (KLEN - 1)
        d = np.abs(freqs - fc)
        pos, neg = d <= 15, (d > 15) & (d <= 45)
        K[j, pos] = 1.0
        if neg.any():
            K[j, neg] = -K[j, pos].sum() / neg.sum()     # each frame sums to 0 (outer band -1/2 when widths match)
    return K


def scores(x):
    f, _, Z = scipy.signal.stft(x.astype(float), fs=FS, window="hann", nperseg=NFFT, noverlap=NFFT - HOP,
                                boundary=None, padded=False)
    b = (f >= F_LO) & (f <= F_HI)
    S = 10 * np.log10(np.abs(Z[b]) ** 2 + 1).T          # frames x bins
    med = pd.DataFrame(S).rolling(MED, min_periods=1).median().to_numpy()
    S = np.maximum(S - med, 0)
    K = kernel(f[b])
    n = S.shape[0] - KLEN + 1
    sc = np.zeros(max(n, 0))
    for j in range(KLEN):
        sc += S[j:j + n] @ K[j]
    t = (np.arange(n) + KLEN // 2) * FR + NFFT / 2 / FS  # seconds from the start of x
    return t, sc


def unit_cand(u):
    out, prev, prev_end = [], None, None
    for p in x67.files(u):
        x = x67.read(p)
        t0 = x67.file_start(u, p.name)
        pre = 0
        if prev is not None and prev_end == t0:
            x = np.concatenate([prev, x]); pre = len(prev)
        t, sc = scores(x)
        mx = scipy.ndimage.maximum_filter1d(sc, PEAK, mode="nearest")
        k = np.flatnonzero((sc == mx) & (sc > 0) & (t * FS >= pre))
        base = (t0 - np.datetime64("1970-01-01T00:00:00", "ms")) / np.timedelta64(1, "ms") / 1000.0
        for i in k:
            out.append((u, base + t[i] - pre / FS, float(sc[i])))
        n = len(x) - pre
        prev = x[-60 * FS:]
        prev_end = t0 + np.timedelta64(int(round(n / FS * 1000)), "ms")
    print(u, len(out), flush=True)
    return out


def cand():
    with Pool(JOBS) as pool:
        res = pool.map(unit_cand, DEV + CONF, chunksize=1)
    with pd.io.common.get_handle(CAND, "w", compression="gzip") as h:
        w = csv.writer(h.handle)
        w.writerow(["unit", "t", "score"])
        for r in res:
            w.writerows(r)


def lab(u):
    f = next(x67.DC.glob("*detection_log*.csv")) if u.startswith("d") else next((x67.NE / x67.DEPS[u]).glob("*upcall-detection-log.csv"))
    ep = lambda s: (x67.utc(s) - np.datetime64("1970-01-01T00:00:00", "ms")) / np.timedelta64(1, "ms") / 1000.0
    det, pos = [], []
    with open(f, newline="", encoding="utf-8", errors="replace") as fh:
        for r in csv.DictReader(fh):
            if r["Species"] != "RIWH":
                continue
            (det if r["Detection_Confidence"] == "Detected" else pos).append((ep(r["Start_DateTime_ISO8601"]), ep(r["End_DateTime_ISO8601"])))
    return np.array(det).reshape(-1, 2), np.array(pos).reshape(-1, 2)


def span(u):
    fl = x67.files(u)
    ep = lambda t: (t - np.datetime64("1970-01-01T00:00:00", "ms")) / np.timedelta64(1, "ms") / 1000.0
    return ep(x67.file_start(u, fl[0].name)), ep(x67.file_start(u, fl[-1].name)) + 900


def prep(u, cd):
    det, pos = lab(u)
    t0, t1 = span(u)
    c = cd[cd.unit == u].sort_values("t")
    t, sc = c.t.to_numpy(), c.score.to_numpy()
    tr = np.zeros(len(t), bool)
    for a, b in det:
        tr |= (t >= a - 1) & (t <= b + 1)
    h0 = int(np.floor(t0 / HOUR)); h1 = int(np.ceil(t1 / HOUR))
    hrs = np.arange(h0, h1)
    pres = np.isin(hrs, np.floor(det[:, 0] / HOUR).astype(int)) if len(det) else np.zeros(len(hrs), bool)
    onlyp = ~pres & np.isin(hrs, np.floor(pos[:, 0] / HOUR).astype(int)) if len(pos) else np.zeros(len(hrs), bool)
    return dict(t=t, sc=sc, tr=tr, h=np.floor(t / HOUR).astype(int), hrs=hrs, pres=pres, onlyp=onlyp, t1=t1)


def simulate(U, tau, N, pol, Tr=SESSION):
    """Returns the set of hours confirmed within 24 h, and the delivery delays [s] of the confirmations."""
    m = U["sc"] >= tau
    t, sc, tr, h = U["t"][m], U["sc"][m], U["tr"][m], U["h"][m]
    sent = np.zeros(len(t), bool)
    conf, conf_known, delay = {}, set(), []
    s = (np.floor(U["hrs"][0] * HOUR / SESSION) + 1) * SESSION
    last = U["t1"] + LAT + SESSION
    while s <= last:
        avail = ~sent & (t < s)
        if pol == "F":
            idx = np.flatnonzero(avail & (t >= s - SESSION))[:N]
        elif pol == "R1":
            w = np.flatnonzero(avail & (t >= s - SESSION))
            idx = w[np.argsort(-sc[w], kind="stable")][:N]
        elif pol == "D":
            idx = np.flatnonzero(avail & (t >= s - LAT))[:N]
        else:
            w = np.flatnonzero(avail & (t >= s - LAT))
            if pol == "S":
                w = w[~np.isin(h[w], list(conf_known))]
            if len(w):
                o = np.lexsort((-sc[w], h[w]))           # by hour, then score desc
                ws, hs = w[o], h[w][o]
                first = np.r_[True, hs[1:] != hs[:-1]]
                grp = np.cumsum(first) - 1
                start = np.flatnonzero(first)
                depth = np.arange(len(ws)) - start[grp]
                o2 = np.lexsort((-sc[ws], depth))
                idx = ws[o2][:N]
            else:
                idx = w
        sent[idx] = True
        for i in idx:
            if tr[i] and h[i] not in conf and s - (h[i] + 1) * HOUR <= LAT:
                conf[h[i]] = s
                delay.append(s - (h[i] + 1) * HOUR)
        # review: every session (Tr = 2 h) or once a day at 00 UTC (Tr = 24 h)
        if Tr == SESSION or (s % (24 * HOUR) == 0):
            conf_known = set(k for k, v in conf.items() if v <= s)
        s += SESSION
    return set(conf), delay


def scored(U, tau):
    keep = ~U["onlyp"]
    det_h = set(np.unique(U["h"][(U["sc"] >= tau) & U["tr"]]).tolist())
    P = [hh for hh, p, k in zip(U["hrs"], U["pres"], keep) if p and k]
    C = [hh for hh in P if hh in det_h]
    return P, C


def main():
    cd = pd.read_csv(CAND)
    UD = {u: prep(u, cd) for u in DEV}
    # one continuous development unit (the DCLDE week)
    dev = {k: np.concatenate([UD[u][k] for u in DEV]) for k in ("t", "sc", "tr", "h")}
    hrs = np.unique(np.concatenate([UD[u]["hrs"] for u in DEV]))
    pres = np.isin(hrs, np.concatenate([UD[u]["hrs"][UD[u]["pres"]] for u in DEV]))
    onlyp = np.isin(hrs, np.concatenate([UD[u]["hrs"][UD[u]["onlyp"]] for u in DEV])) & ~pres
    o = np.argsort(dev["t"], kind="stable")
    dev = {k: v[o] for k, v in dev.items()}
    dev.update(hrs=hrs, pres=pres, onlyp=onlyp, t1=max(UD[u]["t1"] for u in DEV))
    # tau: largest with uncapped hourly recall >= 0.95 on DCLDE
    P = [hh for hh, p, k in zip(hrs, pres, ~onlyp) if p and k]
    best = {}
    for hh, s_, r in zip(dev["h"], dev["sc"], dev["tr"]):
        if r:
            best[hh] = max(best.get(hh, -np.inf), s_)
    bs = np.sort([best.get(hh, -np.inf) for hh in P])
    tau = float(bs[int(np.floor(0.05 * len(P)))])    # >= 95 % of presence hours keep a true candidate
    # N: smallest with F delivering >= 20 % of candidates
    m = dev["sc"] >= tau
    tt = dev["t"][m]
    s0 = (np.floor(hrs[0] * HOUR / SESSION) + 1) * SESSION
    cnt = np.bincount(((tt - (s0 - SESSION)) // SESSION).astype(int))
    N = next(n for n in range(1, 100000) if np.minimum(cnt, n).sum() >= 0.2 * m.sum())
    units = {"DCLDE week (dev)": dev, **{u: prep(u, cd) for u in CONF}}
    pols = [("F", SESSION), ("R1", SESSION), ("D", SESSION), ("S0", SESSION), ("S", SESSION), ("S", 24 * HOUR)]
    ROWS.unlink(missing_ok=True)
    for nn, tag in ((N, "N"), (max(1, N // 2), "N/2"), (2 * N, "2N")):
        for u, U in units.items():
            P, C = scored(U, tau)
            for pol, Tr in pols:
                got, dl = simulate(U, tau, nn, pol, Tr)
                row = dict(unit=u, Nlab=tag, N=nn, pol=pol + ("" if Tr == SESSION else "(Tr=24h)"), presence=len(P),
                           detectable=len(C), conf_det=len(got & set(C)), conf_all=len(got & set(P)),
                           delay_med_h=float(np.median(dl) / HOUR) if dl else None,
                           cands=int((U["sc"] >= tau).sum()))
                with open(ROWS, "a") as fh:
                    fh.write(json.dumps(row) + "\n")
    report(tau, N)


def report(tau, N):
    df = pd.DataFrame([json.loads(l) for l in open(ROWS)])
    L = ["# X125: link-capped retrieval of right-whale hourly presence (2026-12-03, decisive for problem A)", "",
         f"Candidate detector fixed in the rule; tau = {tau:.2f} (DCLDE: uncapped hourly recall >= 0.95), "
         f"N = {N} items per 2-h session (DCLDE: F delivers >= 20 % of candidates). Recall = confirmed within 24 h / hours.", ""]
    for tag in ("N", "N/2", "2N"):
        d = df[df.Nlab == tag]
        L += [f"## {tag} = {int(d.N.iloc[0])} items per session", "",
              "| unit | candidates | presence h | detectable h | " + " | ".join(d.pol.unique()) + " |",
              "|---|---|---|---|" + "---|" * d.pol.nunique()]
        for u, g in d.groupby("unit", sort=False):
            r0 = g.iloc[0]
            cells = [f"{r.conf_det / max(r.detectable, 1):.3f}" for r in g.itertuples()]
            L.append(f"| {u} | {r0.cands} | {r0.presence} | {r0.detectable} | " + " | ".join(cells) + " |")
        c = d[d.unit != "DCLDE week (dev)"].groupby("pol", sort=False)[["conf_det", "detectable", "conf_all", "presence"]].sum()
        L.append("| **confirmation pooled (cap-attributable)** | | | | " +
                 " | ".join(f"**{r.conf_det / max(r.detectable, 1):.3f}**" for r in c.itertuples()) + " |")
        L.append("| confirmation pooled (label recall) | | | | " +
                 " | ".join(f"{r.conf_all / max(r.presence, 1):.3f}" for r in c.itertuples()) + " |")
        dm = d[d.unit != "DCLDE week (dev)"].groupby("pol", sort=False).delay_med_h.median()
        L.append("| median delivery delay [h] (median of units) | | | | " + " | ".join(f"{v:.1f}" for v in dm) + " |")
        L.append("")
        if tag == "N":
            rec = (c.conf_det / c.detectable).to_dict()
            missF, missS = 1 - rec["F"], 1 - rec["S"]
            g = missF >= 0.05
            L += ["## Decisions (fixed before computing; confirmation data, N)", "",
                  f"- G (field failure reproduced: F miss >= 0.05): {missF:.3f} -> **{'supported' if g else 'not supported'}**"]
            if g:
                L += [f"- P1 (S miss <= 0.5 x F miss): {missS:.3f} vs {0.5 * missF:.3f} -> **{'supported' if missS <= 0.5 * missF else 'not supported'}**",
                      f"- P2 (S >= R1): {rec['S']:.3f} vs {rec['R1']:.3f} -> **{'supported' if rec['S'] >= rec['R1'] else 'not supported'}** (difference {rec['S'] - rec['R1']:+.3f})",
                      f"- P3 (S with Tr = 24 h >= F): {rec['S(Tr=24h)']:.3f} vs {rec['F']:.3f} -> **{'supported' if rec['S(Tr=24h)'] >= rec['F'] else 'not supported'}**"]
            else:
                L += ["- P1-P3 not judged (rule)."]
            L += [f"- Report: D {rec['D']:.3f}, S0 {rec['S0']:.3f}", ""]
    txt = "\n".join(L) + "\n"
    (RES / "X125_narw_retrieval.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    if len(_s.argv) > 1 and _s.argv[1] == "cand":
        cand()
    else:
        main()
