"""X36: the energy-optimal answer family by query shape and radio cost (SPEC/experiments.md X36, rules fixed before
results; exploratory). Families give the same answer for every query shape: page-local (L = 0), fixed lookback G_L
(L = 1, 2, 4; X37) and the stateful running mean read back to exactness (X34: Ts <= 512 -> L = 4, <= 2,048 -> 16,
all -> 33). Energy: X15 / X30 datasheet model; radio per payload bit from datasheets.

    cd host && python exp2/x36.py [--bytes x48]   # -> results/X36_energy_lookback[_x48].md, X36_sweep[_x48].csv
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))

import numpy as np
import pandas as pd

import x13  # noqa: E402
import x26  # noqa: E402
import x2_report as XR  # noqa: E402
from x13 import ROOT  # noqa: E402

P = 2048
PAGE_B = 4096
E_PAGE, E_HIST, E_PROC, CONN = 11.35, 3.7, 0.94, 100.0   # uJ: page read, history read, core per processed page (RUNNING,
#                                                          awake while polling, Table II), radio connection per batch
RADIOS = [("local", 0.0), ("BLE (14.4 nJ/bit)", 14.4e-9), ("IEEE 802.15.4, CC2420 (209 nJ/bit)", 17.4e-3 * 3.0 / 250e3),
          ("LoRa SX1276 SF7 (15.9 uJ/bit)", 29e-3 * 3.0 / 5469)]
SIGS = XR.SIGS
LIMITS = [("SE4", (512,), 4), ("SE16", (512, 2048), 16), ("SE33", (512, 2048, 8192), 33)]


def gm(v):
    return float(np.exp(np.log(np.asarray(v, float)).mean()))


def sig_bytes(frame, det):
    q = frame[(frame.det == det) & (frame["mode"] == "R") & frame.feasible.astype(bool)]
    return q.groupby("signal").pct.mean().reindex(SIGS)


def accuracy():
    """bytes % at recall 0.95 per signal for every family (X37 for page-local and G_L, X34 selection for stateful)."""
    lg = pd.read_csv(ROOT / "results" / "X2_logo_x37_R95.csv", dtype={"group": str})
    acc = {"PL": sig_bytes(lg, "R2w"), "G1": sig_bytes(lg, "G1"), "G2": sig_bytes(lg, "G2"), "G4": sig_bytes(lg, "G4")}
    k39 = ROOT / "results" / "X2_logo_x39_R95.csv"            # X39: periodic restart (added 2026-11-30)
    if k39.exists():
        lk = pd.read_csv(k39, dtype={"group": str})
        for K in (2, 3, 5):
            acc[f"K{K}"] = sig_bytes(lk, f"K{K}")
    df, _ = XR.load("x28")
    df = df[df.curve_only == 0]
    for lab, ts, _ in LIMITS:
        d2 = df[(df.det == "D2") & df.struct.str.contains("|".join(f"Ts={t}\\)" for t in ts), regex=True)].copy()
        d2["det"] = "D2x"
        XR.DETS = ["D2x"]
        G = XR.group_level(d2)
        acc[lab] = sig_bytes(XR.per_signal(G, 0.95), "D2x")
    return acc


def union_len(intervals):
    """pages in the union of [a, b] intervals and the number of merged intervals (one history read each when a > 0)."""
    iv = sorted(intervals)
    n, k, cur = 0, 0, None
    hist = 0
    for a, b in iv:
        if cur is None or a > cur[1] + 1:
            if cur is not None:
                n += cur[1] - cur[0] + 1
                hist += cur[0] > 0
                k += 1
            cur = [a, b]
        else:
            cur[1] = max(cur[1], b)
    if cur is not None:
        n += cur[1] - cur[0] + 1
        hist += cur[0] > 0
        k += 1
    return n, hist


def runs(pages):
    pages = np.unique(pages)
    if not len(pages):
        return []
    cut = np.flatnonzero(np.diff(pages) > 1) + 1
    return [(int(r[0]), int(r[-1])) for r in np.split(pages, cut)]


def cost(fam, pages, buf):
    """(page reads, history reads, processed pages) for one batch of requested pages. buf: 'one' = the 4 KB page buffer
    of the datapath (every processed page is read), 'multi' = an (L + 1)-page buffer (a page is read once per batch)."""
    req = np.unique(pages)
    if fam == "PL":
        rs = runs(req)
        return len(req), sum(a > 0 for a, _ in rs), len(req)
    if fam.startswith("K"):                       # X39: run from the block start to the last requested page of the block
        K = int(fam[1:])
        iv = {}
        for r in req:
            b = int(r) // K
            iv[b] = max(iv.get(b, b * K), int(r))
        n, h = union_len([(b * K, e) for b, e in iv.items()])
        return n, h, n
    if fam.startswith("G") and buf == "slots":   # three-slot datapath (02 3.6.2, L <= 2): one run per merged interval,
        L = int(fam[1:])                          # every page read and processed once
        n, h = union_len([(max(0, r - L), r) for r in req])
        return n, h, n
    if fam.startswith("G"):
        L = int(fam[1:])
        proc = len(req) * (L + 1)
        if buf == "one":
            starts = np.maximum(req - L, 0)
            return int(sum(r - s + 1 for r, s in zip(req, starts))), int((starts > 0).sum()), int(sum(r - s + 1 for r, s in zip(req, starts)))
        n, h = union_len([(max(0, r - L), r) for r in req])
        return n, h, int(sum(r - max(0, r - L) + 1 for r in req))
    Lx = dict((lab, l) for lab, _, l in LIMITS)[fam]
    n, h = union_len([(max(0, a - Lx), b) for a, b in runs(req)])
    return n, h, n


def energy(c, nreq, nbatch, bytes_pct, e_bit):
    reads, hist, proc = c
    radio = nreq * bytes_pct / 100 * PAGE_B * 8 * e_bit * 1e6 + (nbatch * CONN if e_bit > 0 else 0.0)
    return reads * E_PAGE + hist * E_HIST + proc * E_PROC + radio


def workloads():
    """(name, list of batches of requested pages). One page far from the log start; 64-page scan; X30 hourly batches."""
    wl = [("one page", [np.array([j]) for j in range(100, 160)]),        # 60 separate one-page queries (all page offsets)
          ("64-page scan", [np.arange(100, 164)])]
    batches = []
    for sta in x26.STATIONS:
        x, truth, _ = x13.load(sta)
        truth = truth[truth < (len(x) // x26.SEG) * x26.SEG]
        pg = truth // P
        per = int(3600 * x13.FS // P)
        batches += [pg[pg // per == b] for b in np.unique(pg // per)]
    wl.append(("catalog pick batches (hourly, 6 stations)", batches))
    return wl


FAMS = ["PL", "G1", "G2", "G4", "SE4", "SE16", "SE33", "K2", "K3", "K5"]
FNAME = {"PL": "page-local (L = 0)", "G1": "lookback L = 1", "G2": "lookback L = 2", "G4": "lookback L = 4",
         "SE4": "stateful exact, Ts <= 512 (L = 4)", "SE16": "stateful exact, Ts <= 2,048 (L = 16)",
         "SE33": "stateful exact, all Ts (L = 33)", "K2": "restart every 2 pages", "K3": "restart every 3 pages",
         "K5": "restart every 5 pages"}


def matched_x48():
    """X48: bytes at matched held-out recall 0.95, every detector scored from page 16 (warmed stateful reference)."""
    b = pd.read_csv(ROOT / "results" / "X48_matched_bytes.csv", index_col="signal").reindex(SIGS)
    return {c: b[c] for c in b.columns}


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--bytes", default="x37", choices=["x37", "x48"])
    a = ap.parse_args()
    acc = accuracy() if a.bytes == "x37" else matched_x48()
    sfx = "" if a.bytes == "x37" else "_x48"
    src = ("X37 for page-local and lookback, X34 selection for stateful exact" if a.bytes == "x37" else
           "X48: matched held-out recall 0.95, every detector scored from page 16")
    global FAMS
    FAMS = [f for f in FAMS if f in acc]
    B = {f: gm(acc[f]) for f in FAMS}
    L = ["# X36: energy-optimal answer family by query shape and radio (2026-11-30; exploratory, estimates)", "",
         f"Energy per requested page, uJ: page read {E_PAGE}, history read {E_HIST}, core {E_PROC} per processed page, radio "
         f"= bytes at recall 0.95 x 4,096 B x 8 x e per requested page + {CONN:.0f} uJ per batch (radio cases). Bytes = "
         f"geometric mean over the seven signals ({src}).", "",
         "| family | bytes at recall 0.95 (%) |", "|---|---|"]
    L += [f"| {FNAME[f]} | {B[f]:.2f} |" for f in FAMS]
    rows = []
    for wname, batches in workloads():
        nreq = sum(len(np.unique(b)) for b in batches)
        L += ["", f"## {wname} ({nreq:,} requested pages, {len(batches):,} batches)", "",
              "| family | buffer | reads / req. page | processed / req. page | " + " | ".join(r for r, _ in RADIOS) + " |",
              "|---|---|---|---|" + "---|" * len(RADIOS)]
        best = {r: (None, np.inf) for r, _ in RADIOS}
        best1 = {r: (None, np.inf) for r, _ in RADIOS}          # with the implemented one-page buffer only
        for f in FAMS:
            for buf in ((("one", "multi", "slots") if int(f[1:]) <= 2 else ("one", "multi")) if f.startswith("G") else ("one",)):
                c = np.sum([cost(f, b, buf) for b in batches], axis=0)
                cells = []
                for rname, e in RADIOS:
                    E = energy(c, nreq, len(batches), B[f], e) / nreq
                    cells.append(f"{E:.1f}")
                    if E < best[rname][1]:
                        best[rname] = (f"{FNAME[f]}" + (f", {buf} buffer" if f.startswith("G") else ""), E)
                    if buf in ("one", "slots") and E < best1[rname][1]:
                        best1[rname] = (FNAME[f] + (" (three slots)" if buf == "slots" else ""), E)
                    rows.append(dict(workload=wname, family=f, buffer=buf, radio=rname, uJ_per_page=E))
                bl = {"one": "4 KB (datapath)", "multi": f"{int(f[1:]) + 1 if f.startswith('G') else 1} pages",
                      "slots": "4 KB, three state slots (datapath)"}[buf]
                L.append(f"| {FNAME[f]} | {bl} | {(c[0] + 0) / nreq:.2f} (+{c[1] / nreq:.2f} H) | {c[2] / nreq:.2f} | " + " | ".join(cells) + " |")
        L.append("| **lowest** | | | | " + " | ".join(f"{best[r][0]}" for r, _ in RADIOS) + " |")
        L.append("| **lowest, implemented datapath** | | | | " + " | ".join(f"{best1[r][0]} ({best1[r][1]:.1f})" for r, _ in RADIOS) + " |")

    # break-even radio cost against page-local, one-page query (per page, history read for every family)
    L += ["", "## Break-even radio cost e* against page-local (one-page query)", "",
          "e* = extra (read + core) energy / payload bits saved. Below e* page-local uses less energy; above it the family "
          "does. Per-signal range uses each signal's bytes (no gain: the family never wins on that signal).", "",
          "| family | extra uJ per page | bits saved per page | e* (nJ/bit) | e*, arithmetic-mean bytes | bootstrap 95 % (geo.) | bootstrap 95 % (arith.) | per-signal e* (nJ/bit): median, range | signals with no byte gain |",
          "|---|---|---|---|---|---|---|---|---|"]
    rng = np.random.default_rng(20261130)
    boot = rng.integers(0, len(SIGS), size=(10000, len(SIGS)))
    one = [np.array([j]) for j in range(100, 160)]
    cpl = np.sum([cost("PL", b, "one") for b in one], axis=0) / len(one)
    epl = cpl[0] * E_PAGE + cpl[1] * E_HIST + cpl[2] * E_PROC
    for f in FAMS[1:]:
        c = np.sum([cost(f, b, "one") for b in one], axis=0) / len(one)
        dE = c[0] * E_PAGE + c[1] * E_HIST + c[2] * E_PROC - epl
        dbits = (B["PL"] - B[f]) / 100 * PAGE_B * 8
        es = dE * 1e-6 / dbits * 1e9 if dbits > 0 else np.inf
        per = []
        for s in SIGS:
            db = (acc["PL"][s] - acc[f][s]) / 100 * PAGE_B * 8
            per.append(dE * 1e-6 / db * 1e9 if db > 0 else np.inf)
        fin = [v for v in per if np.isfinite(v)]
        a_pl, a_f = acc["PL"].to_numpy(), acc[f].to_numpy()
        da = (a_pl.mean() - a_f.mean()) / 100 * PAGE_B * 8
        ea = dE * 1e-6 / da * 1e9 if da > 0 else np.inf

        def bci(fn):
            v = []
            for idx in boot:
                db = fn(a_pl[idx]) - fn(a_f[idx])
                v.append(dE * 1e-6 / (db / 100 * PAGE_B * 8) * 1e9 if db > 0 else np.inf)
            lo, hi = np.percentile(v, [2.5, 97.5])
            return f"{lo:.0f}-" + (f"{hi:.0f}" if np.isfinite(hi) else "no gain")
        gmean = lambda v: float(np.exp(np.log(v).mean()))
        L.append(f"| {FNAME[f]} | {dE:.1f} | {dbits:.0f} | {es:.0f} | {ea:.0f} | {bci(gmean)} | {bci(np.mean)} | "
                 f"{np.median(fin):.0f}, {min(fin):.0f}-{max(fin):.0f} | {sum(not np.isfinite(v) for v in per)} |")
    sweep = []
    for e in np.logspace(-10, -4, 61):
        for f in FAMS:
            c = np.sum([cost(f, b, "one") for b in one], axis=0) / len(one)
            sweep.append(dict(e_J_per_bit=e, family=f, uJ_one_page=energy(c, 1, 1, B[f], e)))
    pd.DataFrame(sweep).to_csv(ROOT / "results" / f"X36_sweep{sfx}.csv", index=False)
    pd.DataFrame(rows).to_csv(ROOT / "results" / f"X36_energy{sfx}.csv", index=False)
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / f"X36_energy_lookback{sfx}.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
