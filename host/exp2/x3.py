"""X3: window size, alignment, read mode and warm-up (SPEC/experiments.md v2.1, X3).

    cd host && python exp2/x3.py acc        # accuracy of PACT-W (W, offset) on the 7 signals
    cd host && python exp2/x3.py energy     # read-path energy model per chip / read mode / query length

acc   -> results/X3_curves.csv.gz (same columns as X2 curves, det = "W<W>o<o>"), X3_acc.md
energy-> results/X3_energy.csv, X3_energy.md, fig_X3.png
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _jobs import JOBS  # noqa: E402  (2 processes max)


import csv
import gzip
import math
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "host"))
sys.path.insert(0, str(ROOT / "host" / "realdata"))
sys.path.insert(0, str(HERE))
from isp import defs, golden  # noqa: E402
import core  # noqa: E402
import local_cfar as LC  # noqa: E402
import run_x2 as RX  # noqa: E402
import trials as T  # noqa: E402

P = defs.PAGE_SAMPLES
BLK = 128
C = math.sqrt(math.pi / 2)
WS = [512, 1024, 2048, 4096, 8192]


# ---------------------------------------------------------------- accuracy

def pact_rows(rows, W):
    nb = W // BLK
    bm = rows.reshape(rows.shape[0], nb, BLK).mean(2)
    cands = [np.zeros_like(rows), np.repeat(np.median(bm, axis=1, keepdims=True), W, axis=1)]
    for L in (512, 256, 128):
        if W // L >= 4:                                    # rule: >= 4 groups inside the window
            mu = LC.nbr_median(rows.reshape(rows.shape[0], W // L, L).mean(2))
            cands.append(np.repeat(mu, L, axis=1))
    res = np.stack([np.abs(rows - c).mean(1) for c in cands])
    pick = res.argmin(0)
    loc = np.stack([cands[pick[j]][j] for j in range(rows.shape[0])])
    return loc, C * res.min(0) + 1e-9


def pact_w(y, W, o):
    """Windows [o + jW, o + (j+1)W) clipped to the query; statistics from the full W window shifted inward."""
    n = len(y)
    j0 = -1 if o else 0
    starts = np.arange(o + j0 * W, n, W)
    src = np.clip(starts, 0, n - W)
    rows = np.stack([y[s:s + W] for s in src])
    loc, sc = pact_rows(rows, W)
    b = np.empty(n)
    s = np.empty(n)
    for i, (st, sr) in enumerate(zip(starts, src)):
        a, e = max(st, 0), min(st + W, n)
        b[a:e] = loc[i][a - sr:e - sr]
        s[a:e] = sc[i]
    return (y - b) / s, y - b


def acc_trial(tr):
    y = golden.filter_y(tr["x"], tr["h"], 0, len(tr["x"]) // P).astype(float)
    n = len(y)
    ideal = core.ideal_bytes(tr["truth"], n)
    base = [tr["sig"], tr["tid"], tr["group"], int(tr["curve_only"])]
    rows = []
    for W in WS:
        for o in (0, W // 2):
            z, s = pact_w(y, W, o)
            for kb in np.round(np.arange(1.0, 6.0001, 0.25), 2):
                pos = core.events(z, s, kb, kb, 0, tr["dmerge"])
                pos0 = core.events(z, s, kb, kb, 0, 0)
                rows.append(base + ["W", f"W{W}o{o}", float(kb), len(tr["truth"]), len(pos),
                                    core.match(pos, tr["truth"], tr["tol"]), core.match(pos, tr["truth"], 64),
                                    core.nbytes(pos, n), core.REC * len(pos), len(pos0), core.nbytes(pos0, n), ideal, n])
    return rows


def acc():
    trs = T.all_trials()
    with Pool(JOBS) as pool:
        out = pool.map(acc_trial, trs, chunksize=1)
    with gzip.open(ROOT / "results" / "X3_curves.csv.gz", "wt", newline="") as f:
        w = csv.writer(f)
        w.writerow(RX.COLS)
        for r in out:
            w.writerows(r)
    import pandas as pd
    import x2_report as XR
    df = pd.read_csv(ROOT / "results" / "X3_curves.csv.gz", dtype={"group": str})
    df["recall"] = df.tp / df.n_truth.clip(lower=1)
    df["prec"] = np.where(df.M > 0, df.tp / df.M.clip(lower=1), 1.0)
    df["pct"] = 100 * df.bytes / (2 * df.n)
    df["rho"] = df.bytes / df.ideal
    df["recall64"] = df.tp64 / df.n_truth.clip(lower=1)
    df["det"] = df.struct                                   # one "detector" per (W, o)
    G = XR.group_level(df[df.curve_only == 0])
    XR.DETS[:] = sorted(df.det.unique(), key=lambda s: (int(s[1:].split("o")[0]), int(s.split("o")[1])))
    ps = XR.per_signal(G, 0.95)
    sigs = XR.SIGS
    L = ["# X3 accuracy: PACT with window W and offset o (per-signal knob, LOGO, held-out)", "",
         "| W, offset | recall @ rho<=2 (mean of signals) | signals meeting R95 (all folds) | bytes % @R95 (signals meeting) | recall @k=3.5 | rho @k=3.5 |",
         "|---|---|---|---|---|---|"]
    k35 = XR.sig_level(G)
    for det in XR.DETS:
        r2 = ps[(ps.det == det) & (ps["mode"] == "rho2") & ps.feasible].groupby("signal").recall.mean()
        rR = ps[(ps.det == det) & (ps["mode"] == "R")]
        okS = [s for s in sigs if rR[rR.signal == s].feasible.all()]
        pct = rR[rR.signal.isin(okS) & rR.feasible].groupby("signal").pct.mean()
        kk = k35[(k35.det == det) & (k35.knob == 3.5)]
        L.append(f"| {det} | {r2.mean():.3f} | {len(okS)}/{len(sigs)} | {pct.mean():.2f} | {kk.recall.mean():.3f} | {np.exp(np.log(kk.rho).mean()):.2f} |")
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X3_acc.md").write_text(txt)
    print(txt)


# ---------------------------------------------------------------- energy

# chip settings from results/X0a_nand.csv (datasheet estimates); e_o = output energy per byte
CHIPS = {
    "SPI-2KB (MX35LF/W25N class, ECC on)": dict(Pc=2048, planes=1, E_tR=3.7e-6, e_o=0.95e-9),
    "SPI-4KB (hypothetical, 2KB-chip values)": dict(Pc=4096, planes=1, E_tR=3.7e-6, e_o=0.95e-9),
    "ONFI-2KB x2 plane (MT29F4G08ABADA)": dict(Pc=2048, planes=2, E_tR=2.06e-6, e_o=1.65e-9),
    "ONFI-8KB (v2 model values, unverified)": dict(Pc=8192, planes=1, E_tR=4.1e-6, e_o=0.54e-9),
}
E_SRAM = 1.25e-12            # J/B (Horowitz ISSCC 2014, 45 nm 8 KB cache, 10 pJ / 64 bit)
LOG_PAGE_B = 2 * P           # one logical page of our log = 4 KB


def simulate(chip, Wb, ob, Lb, passes, buffer):
    """Count chip-page reads, output bytes and buffer bytes for a query of Lb bytes processed in windows
    of Wb bytes starting at offset ob (bytes), with `passes` passes per window. The register holds one
    load unit = planes x Pc bytes (multi-plane read of the same page address), reloaded on demand.
    buffer=True: one pass from the register, the window is kept in SRAM for the other passes."""
    U = chip["planes"] * chip["Pc"]
    reads, out, buf = 0, 0, 0
    cur = None
    starts = list(range(ob - Wb if ob else 0, Lb, Wb))      # windows covering [0, Lb)
    for st in starts:
        a, e = st, st + Wb                  # the whole window is needed, even outside the query
        npass = 1 if buffer else passes
        for _ in range(npass):
            u0, u1 = math.floor(a / U), math.ceil(e / U)
            for u in range(u0, u1):
                if u != cur:
                    reads += chip["planes"]
                    cur = u
            out += e - a
        if buffer:
            buf += (e - a) * (1 + (passes - 1))      # write once, read passes-1 times
    return reads, out, buf


def energy():
    rows = []
    for cname, ch in CHIPS.items():
        for Q in (1, 4, 16, 64):
            Lb = Q * LOG_PAGE_B
            for W in WS:
                Wb = 2 * W
                for o in (0, Wb // 2):
                    for mode, passes, buf in (("3-pass re-read", 3, False), ("1-pass + buffer", 3, True)):
                        r, out, bb = simulate(ch, Wb, o, Lb, passes, buf)
                        E = r * ch["E_tR"] + out * ch["e_o"] + bb * E_SRAM
                        rows.append(dict(chip=cname, Q=Q, method="PACT", W=W, offset=o // 2, mode=mode, reads=r,
                                         out_B=out, buf_B=bb, sram_B=Wb if buf else 0, E_uJ=E * 1e6))
            for w in (0, 1, 2):                        # running detector: 1 pass, w warm-up logical pages
                wb = w * LOG_PAGE_B
                U = ch["planes"] * ch["Pc"]
                r = ch["planes"] * math.ceil((Lb + wb) / U)
                out = Lb + wb
                E = r * ch["E_tR"] + out * ch["e_o"]
                rows.append(dict(chip=cname, Q=Q, method=f"running + warm-up {w}", W=0, offset=0, mode="1-pass stream",
                                 reads=r, out_B=out, buf_B=0, sram_B=0, E_uJ=E * 1e6))
    import pandas as pd
    df = pd.DataFrame(rows)
    df.to_csv(ROOT / "results" / "X3_energy.csv", index=False)
    L = ["# X3 read-path energy (datasheet estimates; read + output + buffer only, radio and compute excluded)", "",
         f"e_sram = {E_SRAM * 1e12:.2f} pJ/B. Break-even output energy where 3-pass re-read equals 1-pass + buffer:"
         f" 2 e_o = 3 e_sram -> e_o* = {1.5 * E_SRAM * 1e12:.2f} pJ/B (all chips are 300-1300x above it).", ""]
    for cname in CHIPS:
        L += [f"## {cname}", "", "| query pages | PACT W=2048 aligned 3-pass | aligned + buffer | misaligned 3-pass | misaligned + buffer | running w=0 | w=1 | w=2 |",
              "|---|---|---|---|---|---|---|---|"]
        for Q in (1, 4, 16, 64):
            d = df[(df.chip == cname) & (df.Q == Q)]
            g = lambda m, o, mo: d[(d.method == m) & (d.W == (2048 if m == "PACT" else 0)) & (d.offset == o) & (d["mode"] == mo)].E_uJ.iloc[0]
            L.append(f"| {Q} | {g('PACT', 0, '3-pass re-read'):.1f} | {g('PACT', 0, '1-pass + buffer'):.1f} | "
                     f"{g('PACT', 1024, '3-pass re-read'):.1f} | {g('PACT', 1024, '1-pass + buffer'):.1f} | "
                     + " | ".join(f"{g(f'running + warm-up {w}', 0, '1-pass stream'):.1f}" for w in (0, 1, 2)) + " |")
        L += ["", "Window size (Q = 64 pages, aligned): E in uJ (3-pass / buffer), SRAM bytes for buffer", "",
              "| W | 3-pass | buffer | SRAM B |", "|---|---|---|---|"]
        for W in WS:
            d = df[(df.chip == cname) & (df.Q == 64) & (df.method == "PACT") & (df.W == W) & (df.offset == 0)]
            L.append(f"| {W} | {d[d['mode'] == '3-pass re-read'].E_uJ.iloc[0]:.0f} | {d[d['mode'] == '1-pass + buffer'].E_uJ.iloc[0]:.0f} | {2 * W} |")
        L.append("")
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X3_energy.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    {"acc": acc, "energy": energy}[sys.argv[1]]()
