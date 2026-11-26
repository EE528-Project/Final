"""X8: closed loop. The host's second stage tunes the first stage (template, structure, knob) on a short
probe and re-queries the stored log (SPEC/experiments.md X8; rules committed in e2436b0 before results).

    cd host && python exp2/x8.py        # -> results/X8_rows.csv.gz, X8_report.md, fig_X8.png
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _jobs import JOBS  # noqa: E402  (2 processes max)

import math
import sys
import zlib
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "host"))
sys.path.insert(0, str(ROOT / "host" / "realdata"))
sys.path.insert(0, str(HERE))
import core  # noqa: E402
import dets as D  # noqa: E402
import pt  # noqa: E402
import x1b  # noqa: E402
import x2_energy as XE  # noqa: E402
import x2_report as XR  # noqa: E402
import x3  # noqa: E402

P = 2048
EVAL0 = 8                      # evaluation starts after the p = 8 probe region
PS = [1, 2, 4, 8]
ERRS = {"ideal": (0.0, 0.0), "err10_5": (0.10, 0.05), "err20_10": (0.20, 0.10)}
LOOP_DETS = ["P", "D2", "D3", "D4", "D5", "D6"]
EB, EC = 14.4e-9, 156e-12
CH = x3.CHIPS["SPI-2KB (MX35LF/W25N class, ECC on)"]
PARAM_B = 34                   # template 32 B + knob 2 B


def filt(x, h, a, b):
    """Filter output for samples [a, b) with 15 samples of history before a (Q23)."""
    lo = max(0, a - 15)
    xs = np.asarray(x[lo:b], np.int64)
    acc = np.convolve(xs, np.asarray(h, np.int64))[:len(xs)]
    assert np.all(np.abs(acc) < (1 << 30))
    return (acc >> 15)[a - lo:].astype(float)


def grid_for(det):
    return [(d, fn, kw) for d, fn, kw in D.grid() if d == det]


def run_cfg(y, fn, kw, kb, dmerge):
    z, s, kind = fn(y, **kw)
    off = kb if kind == "k" else 1 + (kb - 1) / 2
    return core.events(z, s, kb, off, kw.get("sta", 0), dmerge)


def learn_template(x, pos, a, b, h0):
    segs = []
    for t in pos:
        lo, hi = int(t) - 72, int(t) + 73
        if lo < a or hi > b:
            continue
        w = x[lo:hi].astype(float)
        med = np.median(w)
        c = lo + int(np.argmax(np.abs(w - med)))
        if c - 8 < a or c + 8 > b:
            continue
        segs.append(x[c - 8:c + 8].astype(float) - med)
    if len(segs) < 4:
        return list(h0), False
    m = np.mean(segs, axis=0)
    m = m - m.mean()
    if not np.any(m):
        return list(h0), False
    hr = m[::-1] / np.abs(m).sum() * 32767
    h = [int(math.floor(abs(v) + 0.5)) * (1 if v >= 0 else -1) for v in hr]
    while sum(abs(v) for v in h) > 32767:
        i = max(range(16), key=lambda k: abs(h[k]))
        h[i] -= 1 if h[i] > 0 else -1
    return h, True


def labels(tr, a, b, mode, rng):
    tru = tr["truth"][(tr["truth"] >= a) & (tr["truth"] < b)]
    if mode == "pt":
        q = pt.detect(tr["x"][a:b].astype(float), fs=128) + a + 7
        return np.array(sorted(q[(q >= a) & (q < b)]), np.int64)
    m, f = ERRS[mode]
    keep = tru[rng.random(len(tru)) >= m]
    fa = rng.integers(a, b, int(round(f * len(tru))))
    return np.array(sorted(np.concatenate([keep, fa])), np.int64)


def choose(y, lab, det, dmerge, tol, n):
    """Rule 2: recall >= 0.95 on the probe with min bytes, else max recall (then min bytes)."""
    best = None
    for d, fn, kw in grid_for(det):
        z, s, kind = fn(y, **kw)
        knobs = D.KGRID if kind == "k" else D.RGRID
        for kb in knobs:
            off = kb if kind == "k" else 1 + (kb - 1) / 2
            pos = core.events(z, s, kb, off, kw.get("sta", 0), dmerge)
            rec = core.match(pos, lab, tol) / max(1, len(lab))
            key = (0 if rec >= 0.95 else 1, core.nbytes(pos, n) if rec >= 0.95 else -rec, core.nbytes(pos, n))
            if best is None or key < best[0]:
                best = (key, D.sname(d, kw), fn, kw, float(kb))
    return best[1:]


def read_uJ(pages, det):
    Lb = pages * 2 * P
    if det == "P":
        r, o, b = x3.simulate(CH, 2 * P, 0, Lb, 3, False)
    else:
        r, o, b = x3.simulate(CH, 2 * P, 0, Lb, 1, False)
    return (r * CH["E_tR"] + o * CH["e_o"] + b * x3.E_SRAM) * 1e6


def radio_uJ(nbytes):
    return 8 * nbytes * EB * 1e6


def run_trial(args):
    k, tr, ops = args
    x, h0 = tr["x"], tr["h"]
    N = len(x) // P
    a_e, b_e = EVAL0 * P, N * P
    E = N - EVAL0
    tol = tr["tol"]
    aux = 36 if tr["sig"].startswith("Spike") else tol
    te = tr["truth"][(tr["truth"] >= a_e) & (tr["truth"] < b_e)] - a_e
    raw_uJ = read_uJ(E, "x") + radio_uJ(2 * E * P)
    rows = []
    base = dict(signal=tr["sig"], trial=tr["tid"], group=tr["group"], n_truth=len(te), raw_uJ=raw_uJ)

    def eval_with(h, det, fn, kw, kb):
        y = filt(x, h, a_e, b_e)
        pos = run_cfg(y, fn, kw, kb, tr["dmerge"])
        nb = core.nbytes(pos, b_e - a_e)
        q = read_uJ(E, det) + radio_uJ(nb) + (3040 * E * EC * 1e6 if det == "P" else 0.0)
        return core.match(pos, te, tol), core.match(pos, te, aux), len(pos), nb, q

    # default-template curves on the evaluation region (for O1 and O2)
    y0 = filt(x, h0, a_e, b_e)
    curve = []
    for det in LOOP_DETS:
        for d, fn, kw in grid_for(det):
            z, s, kind = fn(y0, **kw)
            knobs = D.KGRID if kind == "k" else D.RGRID
            for kb in knobs:
                off = kb if kind == "k" else 1 + (kb - 1) / 2
                pos = core.events(z, s, kb, off, kw.get("sta", 0), tr["dmerge"])
                nb = core.nbytes(pos, b_e - a_e)
                curve.append(dict(base, det=det, struct=D.sname(d, kw), knob=float(kb), tp=core.match(pos, te, tol),
                                  tp_aux=core.match(pos, te, aux), M=len(pos), bytes=nb,
                                  energy_uJ=read_uJ(E, det) + radio_uJ(nb) + (3040 * E * EC * 1e6 if det == "P" else 0.0)))
    # O1: design operating point (ii), default template
    cur = pd.DataFrame(curve)
    for det in LOOP_DETS:
        st, kb = ops[(det, "ii")]
        r = cur[(cur.det == det) & (cur.struct == st) & (cur.knob == kb)].iloc[0]
        rows.append(dict(base, method="O1", det=det, p=0, err="-", struct=st, knob=kb, learned=False, tp=r.tp,
                         tp_aux=r.tp_aux, M=r.M, bytes=r.bytes, energy_uJ=r.energy_uJ))
    # closed loop
    settings = [(p, 0, e) for p in PS for e in ("ideal",)] + [(2, 0, "err10_5"), (2, 0, "err20_10")]
    if tr["sig"] == "SVDB-ECG":
        settings.append((2, 0, "pt"))
    rs = np.random.default_rng(1000 + k).integers(0, EVAL0 - 2 + 1)
    settings.append((2, int(rs), "ideal"))
    for p, start, err in settings:
        rng = np.random.default_rng(zlib.crc32(f"{tr['tid']}|{p}|{start}|{err}".encode()))
        a_p, b_p = start * P, (start + p) * P
        lab = labels(tr, a_p, b_p, err, rng)
        h, learned = learn_template(x, lab, a_p, b_p, h0)
        yp = filt(x, h, a_p, b_p)
        probe_uJ = read_uJ(p, "x") + radio_uJ(2 * p * P) + radio_uJ(PARAM_B)
        for det in LOOP_DETS:
            st, fn, kw, kb = choose(yp, lab - a_p, det, tr["dmerge"], tol, b_p - a_p)
            tp, tpa, M, nb, q = eval_with(h, det, fn, kw, kb)
            rows.append(dict(base, method=f"loop p={p}" + (" rand" if start else ""), det=det, p=p, err=err, struct=st,
                             knob=kb, learned=learned, tp=tp, tp_aux=tpa, M=M, bytes=nb, energy_uJ=q + probe_uJ))
    # lossless
    bits = sum(XE.rice_bits(np.diff(x[j:j + P], 2)) + 32 for j in range(a_e, b_e, P))
    rows.append(dict(base, method="L", det="-", p=0, err="-", struct="", knob=np.nan, learned=False, tp=len(te),
                     tp_aux=len(te), M=0, bytes=bits / 8, energy_uJ=read_uJ(E, "x") + radio_uJ(bits / 8)))
    return rows, curve


def main():
    trs = x1b.svdb_trials() + x1b.spike_trials()
    for tr in trs:
        if tr["sig"].startswith("Spike"):
            n = 128 * P
            tr["x"] = tr["x"][:n]
            tr["truth"] = tr["truth"][tr["truth"] < n - 72]
            tr["tol"] = 72
    ops = x1b.design_ops()
    with Pool(JOBS) as pool:
        out = pool.map(run_trial, [(i, t, ops) for i, t in enumerate(trs)], chunksize=1)
    rows = pd.DataFrame([r for o, _ in out for r in o])
    curve = pd.DataFrame([r for _, c in out for r in c])
    # O2: LOGO inside the data set on the default-template curves (other groups' truth), rule 2
    curve["recall"] = curve.tp / curve.n_truth.clip(lower=1)
    o2 = []
    for sig, cs in curve.groupby("signal"):
        for g in cs.group.unique():
            sel = cs[cs.group != g].groupby(["det", "struct", "knob"]).agg(recall=("recall", "mean"), bytes=("bytes", "mean")).reset_index()
            held = cs[cs.group == g]
            for det in LOOP_DETS:
                sd = sel[sel.det == det]
                ok = sd[sd.recall >= 0.95]
                ch = ok.sort_values("bytes").iloc[0] if len(ok) else sd.sort_values(["recall", "bytes"], ascending=[False, True]).iloc[0]
                for _, r in held[(held.det == det) & (held.struct == ch.struct) & (held.knob == ch.knob)].iterrows():
                    o2.append(dict(signal=sig, trial=r.trial, group=g, n_truth=r.n_truth, raw_uJ=r.raw_uJ, method="O2", det=det,
                                   p=0, err="-", struct=ch.struct, knob=ch.knob, learned=False, tp=r.tp, tp_aux=r.tp_aux,
                                   M=r.M, bytes=r.bytes, energy_uJ=r.energy_uJ))
    rows = pd.concat([rows, pd.DataFrame(o2)], ignore_index=True)
    rows.to_csv(ROOT / "results" / "X8_rows.csv.gz", index=False)
    report(rows)


def report(rows):
    rows = rows.copy()
    rows["recall"] = rows.tp / rows.n_truth.clip(lower=1)
    rows["recall_aux"] = rows.tp_aux / rows.n_truth.clip(lower=1)
    rows["prec"] = np.where(rows.M > 0, rows.tp / rows.M.clip(lower=1), 1.0)
    rows["epct"] = 100 * rows.energy_uJ / rows.raw_uJ
    sigs = ["SVDB-ECG", "Spike-pos", "Spike-neg"]
    gm = lambda d, c: d.groupby("group")[c].mean()
    L = ["# X8 closed loop (rules e2436b0). Evaluation region = pages after the p = 8 probe region.", "",
         "recall (group bootstrap 95 % CI) / precision / node energy % of sending the raw region. Spike tolerance +-72 (aux +-36).", ""]
    meth = ["O1", "O2", "loop p=1", "loop p=2", "loop p=4", "loop p=8", "loop p=2 rand"]
    for sig in sigs:
        L += [f"## {sig}", "", "| method (2nd stage) | " + " | ".join(LOOP_DETS) + " |", "|---|" + "---|" * len(LOOP_DETS)]
        d = rows[rows.signal == sig]
        cases = [(m, "ideal" if m.startswith("loop") else "-") for m in meth] + [("loop p=2", "err10_5"), ("loop p=2", "err20_10")]
        if sig == "SVDB-ECG":
            cases.append(("loop p=2", "pt"))
        for m, e in cases:
            cells = []
            for det in LOOP_DETS:
                x = d[(d.method == m) & (d.err == e) & (d.det == det)]
                if not len(x):
                    cells.append("-")
                    continue
                r = gm(x, "recall")
                lo, hi = XR.boot_ci(r)
                cells.append(f"{r.mean():.3f} ({lo:.2f}-{hi:.2f}) / {gm(x, 'prec').mean():.2f} / {gm(x, 'epct').mean():.1f}%")
            L.append(f"| {m} ({e}) | " + " | ".join(cells) + " |")
        lz = d[d.method == "L"]
        L.append(f"| lossless raw | energy {gm(lz, 'epct').mean():.1f} % |" + " |" * (len(LOOP_DETS) - 1))
        L.append("")
    # verdicts
    L += ["## Verdicts (criteria fixed in e2436b0)", ""]
    for sig in sigs:
        d = rows[rows.signal == sig]
        lp = d[(d.method == "loop p=2") & (d.err == "ideal")]
        o1 = d[d.method == "O1"]
        e1 = d[(d.method == "loop p=2") & (d.err == "err10_5")]
        best = max(LOOP_DETS, key=lambda q: gm(lp[lp.det == q], "recall").mean())
        L.append(f"- {sig}: layer 1 per detector (loop p=2 ideal - O1 recall, energy % raw): " + ", ".join(
            f"{q} {gm(lp[lp.det == q], 'recall').mean() - gm(o1[o1.det == q], 'recall').mean():+.3f} @ {gm(lp[lp.det == q], 'epct').mean():.1f}%"
            for q in LOOP_DETS))
        pr = gm(lp[lp.det == "P"], "recall")
        bb = max([q for q in LOOP_DETS if q != "P"], key=lambda q: gm(lp[lp.det == q], "recall").mean())
        br = gm(lp[lp.det == bb], "recall")
        L.append(f"  layer 2: PACT {pr.mean():.3f} {XR.boot_ci(pr)} vs best baseline {bb} {br.mean():.3f} {XR.boot_ci(br)}; best overall {best}")
        L.append("  layer 3 (err 10/5 drop): " + ", ".join(
            f"{q} {gm(lp[lp.det == q], 'recall').mean() - gm(e1[e1.det == q], 'recall').mean():+.3f}" for q in LOOP_DETS))
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X8_report.md").write_text(txt)
    print(txt)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axs = plt.subplots(1, 3, figsize=(7.2, 2.5), dpi=200)
    mk = {"O1": "x", "O2": "+", "loop p=1": "o", "loop p=2": "s", "loop p=4": "^", "loop p=8": "D"}
    col = dict(zip(LOOP_DETS, ["k", "tab:orange", "tab:green", "tab:red", "tab:purple", "tab:brown"]))
    for ax, sig in zip(axs, sigs):
        d = rows[rows.signal == sig]
        for det in LOOP_DETS:
            for m, s in mk.items():
                x = d[(d.method == m) & (d.det == det) & (d.err.isin(["ideal", "-"]))]
                if len(x):
                    ax.plot(gm(x, "epct").mean(), gm(x, "recall").mean(), s, color=col[det], ms=3,
                            label=f"{det}" if m == "loop p=2" else None)
        ax.axvline(gm(d[d.method == "L"], "epct").mean(), color="0.6", lw=0.8, ls="--")
        ax.set_xscale("log")
        ax.set_title(sig, fontsize=7)
        ax.set_xlabel("node energy (% of raw)", fontsize=6)
        ax.set_ylim(0, 1.02)
        ax.tick_params(labelsize=6)
        ax.grid(alpha=0.3, lw=0.4)
    axs[0].set_ylabel("recall", fontsize=6)
    axs[0].legend(fontsize=5, title="loop p=2 (marker: O1 x, O2 +, p=1 o, 2 s, 4 ^, 8 D)", title_fontsize=4)
    fig.tight_layout()
    fig.savefig(ROOT / "results" / "fig_X8.png")


if __name__ == "__main__":
    main()
