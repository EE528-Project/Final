"""X112 (SPEC/experiments.md X112, fixed before the audio was downloaded): one HARP archive, two users.

    cd host && python3 -P exp2/x112.py fetch       # 8 new DCLDE 2015 files -> host/realdata/dec/pcm/<unit>n/ (500 Hz s16)
    cd host && python3 -P exp2/x112.py run         # seismic theta (SM15 pipeline) and whale theta (X75 pipeline)
    cd host && python3 -P exp2/x112.py report      # -> results/X112_two_users.md
"""
import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _jobs import JOBS  # noqa: E402

import csv
import gzip
from multiprocessing import Pool

import numpy as np
import pandas as pd

import x75  # noqa: E402
import sm15  # noqa: E402
from r1 import envelope_at  # noqa: E402
from sm13 import at95, held_out, R10  # noqa: E402
from x13 import ROOT  # noqa: E402

RES = ROOT / "results"
A15 = x75.A15
NEW = {
    "CINMS-B_18n": ("d15:cinms-b", "_cinms-b_18_summer_lf", ["CINMS18B_d06_120626_214731"], "CINMS-B_18"),
    "DCPP-A_01n": ("d15:dcpp-a", "_dcpp-a_01_fall_lf", ["DCPP01A_d01_121106_083945", "DCPP01A_d01_121109_191242",
                                                         "DCPP01A_d01_121115_054102"], "DCPP-A_01"),
    "DCPP-A_02n": ("d15:dcpp-a", "_dcpp-a_02_summer_lf", ["DCPP02A_d11_130714_035358", "DCPP02A_d11_130716_210808"], "DCPP-A_02"),
    "DCPP-C_01n": ("d15:dcpp-c", "_dcpp-c_01_fall_lf", ["DCPP01C_d01_121106_094430", "DCPP01C_d01_121116_093845"], "DCPP-C_01"),
}
for u, (key, d, names, site) in NEW.items():
    x75.UNITS[u] = ("harp", key, x75._x(A15 + d, [n + ".d100.x.flac" for n in names]))
    sm15.SITE[u] = sm15.SITE[site]
WDETS = ["D2p", "R2w", "G2"]
EQ_DETS = ["D2p", "R2w", "G2", "GLs", "FW2"]
WSUMS = RES / "X112_whale_sums.csv.gz"
EQC = RES / "X112_eq_curves.csv.gz"
EQT = RES / "X112_eq_truth.csv"


def eq_files():
    return [(u, str(f)) for u in NEW for f in sorted((x75.PCM / u).glob("*.s16"))]


def run():
    files = eq_files()
    assert len(files) == 8, files
    with Pool(min(2, JOBS)) as pool:
        res = pool.map(sm15.run, files, chunksize=1)
    rows = [r for rs, _ in res for r in rs]
    pd.DataFrame([e for _, es in res for e in es]).to_csv(EQT, index=False)
    with gzip.open(EQC, "wt", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(sm15.COLS)
        w.writerows(rows)
    x75.run(list(NEW), WDETS, WSUMS)


def eq_side(snr_min=sm15.SNR_MIN):
    """Bytes at held-out recall 0.95 and recall at 10x per file (files with >= 3 truth)."""
    if snr_min != sm15.SNR_MIN:            # sensitivity: re-derive truth counts only (curves are for SNR >= 5)
        return None
    df = pd.read_csv(EQC)
    ev = pd.read_csv(EQT)
    vis = ev[(ev.snr >= snr_min) & (ev.a >= sm15.A0)]
    per = vis.groupby("file").size()
    keep = sorted(per[per >= 3].index)
    df = df[df.group.isin(keep)].copy()
    df["recall"] = df.tp / df.n_truth.clip(lower=1)
    df["rho"] = df.bytes / df.ideal.clip(lower=1)
    rec10 = lambda g: envelope_at(g.rho.to_numpy(), g.recall.to_numpy(), R10)  # noqa: E731
    A = {d: held_out(df, d, at95) for d in EQ_DETS} if len(keep) >= 2 else {}
    B = {d: held_out(df, d, rec10) for d in EQ_DETS} if len(keep) >= 2 else {}
    return dict(n_cand=len(ev), n_vis=len(vis), per=per, keep=keep, A=A, B=B, ev=ev)


def gmean_ratio(a, b):
    r = np.asarray(a, float) / np.asarray(b, float)
    r = r[np.isfinite(r) & (r > 0)]
    return float(np.exp(np.mean(np.log(r)))) if len(r) else np.nan, len(r)


def whale_side():
    df = pd.read_csv(WSUMS)
    out = []
    for u in NEW:
        val, na, nb = x75.unit_values(df, u, WDETS)
        reason = ("calls per half < 10" if min(na, nb) < 10 else "no configuration within budget" if
                  any(np.isnan(val[d]) for d in ("D2p", "R2w")) else "D2p held-out < 0.3" if val["D2p"] < 0.3 else "")
        out.append(dict(unit=u, calls_A=na, calls_B=nb, **{f"rec_{d}": val[d] for d in WDETS}, excluded=reason))
    return pd.DataFrame(out)


def report():
    E = eq_side()
    W = whale_side()
    W.to_csv(RES / "X112_whale_units.csv", index=False)
    L = ["# X112: one HARP archive, two users - earthquakes (seismic theta) and blue-whale calls (whale theta) "
         "(2026-12-03, confirmatory)", "",
         "Eight DCLDE 2015 HARP files not used in SM15 or X75 (CINMS-B, DCPP-A, DCPP-C). Seismic theta: SM15 pipeline "
         "(50 Hz, [3, 20] Hz, ComCat truth with hydrophone SNR >= 5). Whale theta: X75 pipeline (500 Hz, [20, 100] Hz, "
         "Bm labels, within-unit time-split selection, recall at 10 x the true-event bytes).", "",
         "## Earthquakes", "",
         f"Candidates {E['n_cand']}, truth {E['n_vis']}; per file: " +
         ", ".join(f"{f} {int(E['per'].get(f, 0))}" for f in sorted(E['ev'].file.unique())) +
         f". Files with >= 3 truth: {len(E['keep'])}.", ""]
    feas_e = E["n_vis"] >= 15 and len(E["keep"]) >= 3
    if E["A"]:
        L += ["| detector | (a) bytes at held-out recall 0.95 per file | (a) geo. mean ratio to D2p | (b) recall at 10x (mean) |",
              "|---|---|---|---|"]
        for d in EQ_DETS:
            g, _ = gmean_ratio(E["A"][d], E["A"]["D2p"])
            L.append(f"| {d} | " + ", ".join("-" if np.isnan(v) else f"{v:.0f}" for v in E["A"][d]) +
                     f" | {g:.3f} | {np.nanmean(E['B'][d]):.3f} |")
    rE, nE = gmean_ratio(E["A"]["R2w"], E["A"]["D2p"]) if E["A"] else (np.nan, 0)
    rS, _ = gmean_ratio(E["A"]["GLs"], E["A"]["D2p"]) if E["A"] else (np.nan, 0)
    L += ["", "## Whale calls", "", "| unit | calls A / B | D2p | R2w | G2 | excluded |", "|---|---|---|---|---|---|"]
    for r in W.itertuples():
        L.append(f"| {r.unit} | {r.calls_A} / {r.calls_B} | {r.rec_D2p:.3f} | {r.rec_R2w:.3f} | {r.rec_G2:.3f} | {r.excluded or '-'} |")
    inc = W[W.excluded == ""]
    w1 = float((inc.rec_R2w - inc.rec_D2p).mean()) if len(inc) else np.nan
    w2 = float((inc.rec_G2 - inc.rec_D2p).mean()) if len(inc) else np.nan
    feas_w = len(inc) >= 2
    sE = (rE <= 1.10) if feas_e and not np.isnan(rE) else None
    s1 = (w1 <= -0.03) if feas_w else None
    s2 = (w2 >= -0.02) if feas_w else None
    f = lambda s: "not judged (not feasible)" if s is None else ("supported" if s else "not supported")  # noqa: E731
    L += ["", "## Decisions (fixed before the audio was downloaded)", "",
          f"- E (earthquakes, R2w / D2p geometric mean of (a) <= 1.10; {nE} files): {rE:.3f} -> **{f(sE)}**; "
          f"S1 for G_L* (<= 1.05): {rS:.3f}",
          f"- W1 (whale, mean R2w - D2p <= -0.03; {len(inc)} units): {w1:+.3f} -> **{f(s1)}**",
          f"- W2 (whale, mean G2 - D2p >= -0.02): {w2:+.3f} -> **{f(s2)}**",
          f"- **Overall (P and A' on the same node): "
          f"{'supported' if (sE and s1 and s2) else 'not supported or not judged: see items'}**"]
    txt = "\n".join(L) + "\n"
    (RES / "X112_two_users.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    cmd = _s.argv[1] if len(_s.argv) > 1 else "report"
    if cmd == "fetch":
        x75.fetch(list(NEW))
    elif cmd == "run":
        run()
    else:
        report()
