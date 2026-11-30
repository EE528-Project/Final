"""X2 operating points and figure (SPEC/experiments.md v2.1, 1.2).

    cd host && python exp2/x2_report.py [--variant main] [--R 0.95]

Reads results/X2_curves[_v].csv.gz, writes results/X2_summary[_v].csv, results/X2_report[_v].md,
results/fig_X2[_v].png.
  per-signal knob : leave-one-group-out inside each signal (structure + knob chosen on the others)
  shared knob     : leave-one-signal-out (each of the 6 others must reach R; min geo-mean bytes)
  byte budget     : max recall with mean rho <= 2 (and 1.5) on the selection part
Aggregation: trial -> group mean -> signal mean. Curve-only trials (NSTDB-ECG SNR <= 0) never select.
"""

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import wilcoxon

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RES = ROOT / "results"
DETS = ["D1", "D2", "D3", "D4", "D5", "D6", "P", "A1", "A2"]
BASE = ["D1", "D2", "D3", "D4", "D5", "D6"]
NAMES = {"D1": "fixed (query-start cal.)", "D2": "running mean/dev", "D3": "STA/LTA", "D4": "MAD (centred)",
         "D5": "CA-CFAR", "D6": "OS-CFAR", "P": "PACT", "A1": "abl: page MAD", "A2": "abl: sliding PACT",
         "D7": "line-length (EEG)", "D8": "short-time energy (audio)", "D9": "kurtosis (vibration)",
         "R2": "page-reset running mean", "R3": "page-reset STA/LTA", "R4": "page-reset MAD", "R5": "page-reset CA-CFAR",
         "R6": "page-reset OS-CFAR", "C1": "PACT, one candidate", "R2w": "page-restarted running mean",
         "R2h": "page-restarted running mean, HW fixed point", "PH": "PACT, HW integer",
         "F1": "running mean, fixed 1-page warm-up", "F2": "running mean, fixed 2-page warm-up", "F4": "running mean, fixed 4-page warm-up",
         "D2p": "running mean/dev, page-scoped events", "HB": "stateful baseline, page-restarted scale",
         "HS": "page-restarted baseline, stateful scale", "G1": "running mean, 1-page lookback (page-stat start)",
         "G2": "running mean, 2-page lookback (page-stat start)", "G4": "running mean, 4-page lookback (page-stat start)",
         "GH1": "1-page lookback, HW fixed point", "GH2": "2-page lookback, HW fixed point",
         "K2": "running mean, restart every 2 pages", "K3": "running mean, restart every 3 pages",
         "K5": "running mean, restart every 5 pages", "D2s": "running mean/dev, page-statistics start",
         "S0": "page-local, own write-time sketch start", "S1": "page-local, previous page's write-time sketch start",
         "RB": "page-local, backward-pass start (no extra read)"}
ORDER = ["D1", "D2", "D3", "D4", "D5", "D6", "D7", "D8", "D9", "R2", "R3", "R4", "R5", "R6", "D2s", "D2p", "HB", "HS", "R2w", "R2h", "F1", "F2", "F4", "G1", "G2", "G4", "GH1", "GH2", "K2", "K3", "K5", "S0", "S1", "RB", "C1", "P", "PH", "A1", "A2"]
SIGS = ["ECG", "NSTDB-ECG", "Noise+inj", "EEG+inj", "Seismic+inj", "Audio+inj", "Vib+inj"]
CFG = ["det", "struct", "knob"]


def load(v):
    sfx = "" if v == "main" else f"_{v}"
    df = pd.read_csv(RES / f"X2_curves{sfx}.csv.gz", dtype={"group": str})
    df["recall"] = df.tp / df.n_truth.clip(lower=1)
    df["prec"] = np.where(df.M > 0, df.tp / df.M.clip(lower=1), 1.0)
    df["pct"] = 100 * df.bytes / (2 * df.n)
    df["rho"] = df.bytes / df.ideal
    df["recall64"] = df.tp64 / df.n_truth.clip(lower=1)
    return df, sfx


def group_level(df):
    """trial -> group mean, per configuration."""
    return df.groupby(["signal", "group"] + CFG, sort=False)[["recall", "prec", "pct", "rho", "recall64"]].mean().reset_index()


def sig_level(g):
    return g.groupby(["signal"] + CFG, sort=False)[["recall", "prec", "pct", "rho", "recall64"]].mean().reset_index()


def pick_min_bytes(sel, R):
    ok = sel[sel.recall >= R]
    if ok.empty:
        return None
    return ok.sort_values(["pct", "recall"], ascending=[True, False]).iloc[0]


def pick_budget(sel, rmax):
    ok = sel[sel.rho <= rmax]
    if ok.empty:
        return None
    return ok.sort_values(["recall", "pct"], ascending=[False, True]).iloc[0]


def per_signal(G, R):
    """LOGO within each signal. Returns rows (det, signal, group, mode, ...) of held-out results."""
    out = []
    for sig in SIGS:
        gs = G[G.signal == sig]
        groups = gs.group.unique()
        for det in DETS:
            gd = gs[gs.det == det]
            for g in groups:
                sel = gd[gd.group != g].groupby(CFG)[["recall", "pct", "rho"]].mean().reset_index()
                held = gd[gd.group == g].set_index(CFG)
                for mode, ch in (("R", pick_min_bytes(sel, R)), ("rho2", pick_budget(sel, 2.0)),
                                 ("rho1.5", pick_budget(sel, 1.5))):
                    if ch is None:
                        out.append(dict(det=det, signal=sig, group=g, mode=mode, feasible=False))
                        continue
                    h = held.loc[tuple(ch[c] for c in CFG)]
                    out.append(dict(det=det, signal=sig, group=g, mode=mode, feasible=True, struct=ch.struct,
                                    knob=ch.knob, recall=h.recall, prec=h.prec, pct=h.pct, rho=h.rho))
    return pd.DataFrame(out)


def shared(S, R):
    """Leave-one-signal-out with the per-signal constraint."""
    out = []
    for sig in SIGS:
        for det in DETS:
            sd = S[S.det == det]
            oth = sd[sd.signal != sig]
            agg = oth.groupby(["struct", "knob"]).agg(minrec=("recall", "min"), gpct=("pct", lambda v: np.exp(np.log(v.clip(lower=1e-6)).mean())),
                                                       maxrho=("rho", "max"), mrec=("recall", "mean")).reset_index()
            held = sd[sd.signal == sig].set_index(["struct", "knob"])
            for mode in ("R", "rho2"):
                ok = agg[agg.minrec >= R] if mode == "R" else agg[agg.maxrho <= 2.0]
                if ok.empty:
                    out.append(dict(det=det, signal=sig, mode=mode, feasible=False))
                    continue
                ch = ok.sort_values(["gpct"]).iloc[0] if mode == "R" else ok.sort_values(["mrec", "gpct"], ascending=[False, True]).iloc[0]
                h = held.loc[(ch.struct, ch.knob)]
                out.append(dict(det=det, signal=sig, mode=mode, feasible=True, struct=ch.struct, knob=ch.knob,
                                recall=h.recall, prec=h.prec, pct=h.pct, rho=h.rho))
    return pd.DataFrame(out)


def boot_ci(v, n=2000, seed=0):
    v = np.asarray(v, float)
    if len(v) < 2:
        return (np.nan, np.nan)
    rng = np.random.default_rng(seed)
    m = rng.choice(v, (n, len(v))).mean(1)
    return tuple(np.percentile(m, [2.5, 97.5]))


def envelope(S, det):
    """Signal-mean recall vs geo-mean rho, best structure at each point (favours the baseline)."""
    d = S[S.det == det]
    pts = d.groupby(["struct", "knob"]).agg(rec=("recall", "mean"), rho=("rho", lambda v: np.exp(np.log(v.clip(lower=1e-6)).mean()))).reset_index()
    pts = pts.sort_values("rho")
    best, env = -1, []
    for _, r in pts.iterrows():
        if r.rec > best:
            best = r.rec
            env.append((r.rho, r.rec))
    return np.array(env)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--variant", default="main")
    ap.add_argument("--R", type=float, default=0.95)
    a = ap.parse_args()
    df, sfx = load(a.variant)
    sigs = [s for s in SIGS if s in set(df.signal)]
    present = set(df.det)                                                # X16 / X18 add detectors
    globals()["DETS"] = [d for d in ORDER if d in present]
    globals()["BASE"] = [d for d in globals()["DETS"] if d not in ("P", "A1", "A2")]
    df = df[df.signal.isin(sigs)]
    sel_df = df[df.curve_only == 0]
    G = group_level(sel_df)
    S = sig_level(G)
    globals()["SIGS"] = sigs

    ps = per_signal(G, a.R)
    sh = shared(S, a.R)
    ps.to_csv(RES / f"X2_logo{sfx}_R{int(a.R * 100)}.csv", index=False)
    sh.to_csv(RES / f"X2_loso{sfx}_R{int(a.R * 100)}.csv", index=False)

    L = [f"# X2 report ({a.variant}, R = {a.R})", "",
         "Aggregation: trial -> group -> signal. Held-out values only (LOGO inside each signal, LOSO for the shared knob).",
         "bytes = 8 M + 2 x union of 128-sample windows, % of raw. rho = bytes / bytes of the true events.", ""]
    summ = []

    # ---- per-signal knob table
    L += ["## Per-signal knob (LOGO): bytes % of raw at recall >= R (held-out recall), or 'R miss (folds)'", ""]
    L += ["| detector | " + " | ".join(sigs) + " |", "|---" * (len(sigs) + 1) + "|"]
    for det in DETS:
        cells = []
        for sig in sigs:
            r = ps[(ps.det == det) & (ps.signal == sig) & (ps["mode"] == "R")]
            nf = int((~r.feasible).sum())
            f = r[r.feasible]
            if len(f):
                cells.append(f"{f.pct.mean():.2f} ({f.recall.mean():.3f})" + (f" [{nf}/{len(r)} miss]" if nf else ""))
            else:
                cells.append(f"R miss ({nf}/{len(r)})")
            summ.append(dict(table="per-signal", mode="R", det=det, signal=sig, folds=len(r), miss=nf,
                             pct=f.pct.mean() if len(f) else np.nan, recall=f.recall.mean() if len(f) else np.nan,
                             prec=f.prec.mean() if len(f) else np.nan,
                             ci_lo=boot_ci(f.pct)[0] if len(f) > 6 else np.nan, ci_hi=boot_ci(f.pct)[1] if len(f) > 6 else np.nan))
        L.append(f"| {NAMES[det]} | " + " | ".join(cells) + " |")
    L += ["", "## Per-signal knob (LOGO): held-out recall at mean rho <= 2 (rho)", ""]
    L += ["| detector | " + " | ".join(sigs) + " | mean |", "|---" * (len(sigs) + 2) + "|"]
    for det in DETS:
        cells, vals = [], []
        for sig in sigs:
            r = ps[(ps.det == det) & (ps.signal == sig) & (ps["mode"] == "rho2") & ps.feasible]
            if len(r):
                cells.append(f"{r.recall.mean():.3f} ({r.rho.mean():.2f})")
                vals.append(r.recall.mean())
            else:
                cells.append("-")
            summ.append(dict(table="per-signal", mode="rho2", det=det, signal=sig, folds=len(r), miss=np.nan,
                             pct=r.pct.mean() if len(r) else np.nan, recall=r.recall.mean() if len(r) else np.nan,
                             prec=r.prec.mean() if len(r) else np.nan, rho=r.rho.mean() if len(r) else np.nan))
        L.append(f"| {NAMES[det]} | " + " | ".join(cells) + f" | {np.mean(vals) if len(vals) == len(sigs) else np.nan:.3f} |")

    # ---- shared knob table
    L += ["", "## Shared knob (leave-one-signal-out): held-out bytes % (recall); 'R miss' if no knob meets R on all 6 others", ""]
    L += ["| detector | " + " | ".join(sigs) + " |", "|---" * (len(sigs) + 1) + "|"]
    for det in DETS:
        cells = []
        for sig in sigs:
            r = sh[(sh.det == det) & (sh.signal == sig) & (sh["mode"] == "R")].iloc[0]
            cells.append(f"{r.pct:.2f} ({r.recall:.3f})" if r.feasible else "R miss")
            summ.append(dict(table="shared", mode="R", det=det, signal=sig, pct=r.get("pct", np.nan) if r.feasible else np.nan,
                             recall=r.get("recall", np.nan) if r.feasible else np.nan, struct=r.get("struct", "") if r.feasible else ""))
        L.append(f"| {NAMES[det]} | " + " | ".join(cells) + " |")
    L += ["", "## Shared knob, byte budget (every other signal rho <= 2): held-out recall (rho)", ""]
    L += ["| detector | " + " | ".join(sigs) + " | mean |", "|---" * (len(sigs) + 2) + "|"]
    for det in DETS:
        cells, vals = [], []
        for sig in sigs:
            r = sh[(sh.det == det) & (sh.signal == sig) & (sh["mode"] == "rho2")].iloc[0]
            if r.feasible:
                cells.append(f"{r.recall:.3f} ({r.rho:.2f})")
                vals.append(r.recall)
            else:
                cells.append("-")
            summ.append(dict(table="shared", mode="rho2", det=det, signal=sig, recall=r.get("recall", np.nan) if r.feasible else np.nan,
                             rho=r.get("rho", np.nan) if r.feasible else np.nan, struct=r.get("struct", "") if r.feasible else ""))
        L.append(f"| {NAMES[det]} | " + " | ".join(cells) + f" | {np.mean(vals) if len(vals) == len(sigs) else np.nan:.3f} |")

    # ---- paired test at the per-signal byte-budget point: recall difference baseline - PACT per group
    L += ["", "## Paired test (per-signal knob, rho <= 2): held-out recall, baseline - PACT, over all groups (Wilcoxon, Holm)", ""]
    pv = []
    pr = ps[(ps["mode"] == "rho2") & ps.feasible].set_index(["signal", "group", "det"]).recall
    for det in BASE + [d for d in ("A1", "A2") if d in DETS]:
        d = []
        for (sig, g, dd), v in pr.items():
            if dd == det and (sig, g, "P") in pr.index:
                d.append(v - pr[(sig, g, "P")])
        d = np.array(d)
        p = wilcoxon(d).pvalue if len(d) > 5 and np.any(d != 0) else np.nan
        pv.append((det, len(d), d.mean() if len(d) else np.nan, np.median(d) if len(d) else np.nan, p))
    order = sorted([x for x in pv if x[0] in BASE and not np.isnan(x[4])], key=lambda x: x[4])
    holm = {}
    for i, x in enumerate(order):
        holm[x[0]] = min(1.0, x[4] * (len(order) - i))
    L += ["| detector | groups | mean diff | median diff | p | p (Holm, baselines) |", "|---|---|---|---|---|---|"]
    for det, n, m, md, p in pv:
        L.append(f"| {NAMES[det]} | {n} | {m:+.3f} | {md:+.3f} | {p:.2g} | {holm.get(det, float('nan')):.2g} |")

    # ---- D0
    d0 = pd.read_csv(RES / f"X2_d0{sfx}.csv", dtype={"group": str})
    d0 = d0[(d0.curve_only == 0) & d0.signal.isin(sigs)]
    d0["pct95"] = 100 * d0.bytes_R95 / (2 * d0.n)
    L += ["", "## D0 (fixed tau per trial chosen with the truth; fixed-threshold bound only): bytes % at R95, trials meeting R95", ""]
    L += ["| signal | bytes % (feasible trials, group mean) | feasible trials |", "|---|---|---|"]
    for sig in sigs:
        s = d0[d0.signal == sig]
        f = s[np.isfinite(s.pct95)]
        L.append(f"| {sig} | {f.groupby('group').pct95.mean().mean():.2f} | {len(f)}/{len(s)} |")

    # ---- figure
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(3.5, 2.6), dpi=200)
    sty = {"P": ("k", "-", 2.0), "A1": ("0.5", "--", 1.0), "A2": ("0.5", ":", 1.2)}
    cols = plt.cm.tab10.colors
    for i, det in enumerate(DETS):
        e = envelope(S, det)
        if not len(e):
            continue
        c, ls, lw = sty.get(det, (cols[i % len(cols)], "-", 1.0))
        ax.plot(e[:, 0], e[:, 1], color=c, ls=ls, lw=lw, label=NAMES[det])
    ax.set_xscale("log")
    ax.set_xlabel("bytes / bytes of true events (geo. mean)", fontsize=7)
    ax.set_ylabel("recall (mean of signals)", fontsize=7)
    ax.set_xlim(0.8, 30)
    ax.set_ylim(0.5, 1.0)
    ax.tick_params(labelsize=6)
    ax.grid(alpha=0.3, lw=0.4)
    ax.legend(fontsize=5, loc="lower right", ncol=2)
    fig.tight_layout()
    fig.savefig(RES / f"fig_X2{sfx}.png")

    pd.DataFrame(summ).to_csv(RES / f"X2_summary{sfx}.csv", index=False)
    (RES / f"X2_report{sfx}.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
