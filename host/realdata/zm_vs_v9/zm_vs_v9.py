"""Zero-mean filter (coefficients only, no HW change) vs V9 (ROBUST) on the bench10 trials.

    cd host && python realdata/zm_vs_v9/zm_vs_v9.py  -> prints tables, writes results.json (about 10 min)

Detectors (all integer, same as the repo Golden Model):
    V0      trial filter h,   ADAPTIVE  (tau_j = (K * (SUM_j >> 11)) >> 8, events on y)
    V9      trial filter h,   ROBUST    (golden._robust_fast)
    ZM      zero-mean h_zm,   ADAPTIVE
    ZM+V9   zero-mean h_zm,   ROBUST
h_zm = h - mean(h), re-quantized with the repo rule (L1 = 1, Q1.15, sum|h| <= 32767).
ORACLE_G = best single fixed tau per trial chosen WITH the truth, on the trial filter's y
(reused from oracle_fixed_k.json, same trials and filter; ORACLE_G_ZM not computed).
"""
import json, sys
from pathlib import Path
import numpy as np
RD = Path(__file__).resolve().parents[1]                # host/realdata
sys.path.insert(0, str(RD))
import bench10 as BB
import run_ecg as E
from isp import golden, defs
P = defs.PAGE_SAMPLES
KS = BB.KS

def zero_mean(h):
    h = np.asarray(h, dtype=float)
    z = h - h.mean()
    return E.quantize(list(z / np.abs(z).sum()))

def adaptive(y, k):
    K = golden.k_to_K(k)
    s = np.abs(y).reshape(-1, P).sum(1)
    tau = np.repeat(np.array([(K * (int(v) >> 11)) >> 8 for v in s], dtype=np.int64), P)
    return BB.runs(y > tau, y)

def robust(y, k):
    d, _, taus, _, _ = golden._robust_fast(y.astype(np.int64), golden.k_to_K(k), len(y) // P)
    return BB.runs(d > np.repeat(np.array(taus, dtype=np.int64), P), d)

DETS = {"V0": ("h", adaptive), "V9": ("h", robust), "ZM": ("zm", adaptive), "ZM+V9": ("zm", robust)}
BB.AB.GAMMA = 1.475
# ORACLE_G per set from the earlier run on the same trials and the same filter (oracle_fixed_k.json)
OG = {k: v["og"] for k, v in json.load(open(Path(__file__).parent / "oracle_fixed_k.json")).items()}
out = {}
for ld in [BB.ds_ecg, BB.ds_nstdb_ecg, lambda: BB.ds_kepler("PDCSAP_FLUX", "3 Kepler PDCSAP"),
           lambda: BB.ds_kepler("SAP_FLUX", "4 Kepler SAP"), BB.ds_nstdb_noise, BB.ds_eeg,
           BB.ds_seis, BB.ds_audio, BB.ds_vib, BB.ds_gw]:
    trials = ld()
    for tr in trials:
        n = len(tr["x"]) // P
        ys = {"h": golden.filter_y(tr["x"], tr["h"], 0, n),
              "zm": golden.filter_y(tr["x"], zero_mean(tr["h"]), 0, n)}
        rec = out.setdefault(tr["ds"], {"f1": {}})
        for name, (fk, fn) in DETS.items():
            for k in KS:
                rec["f1"].setdefault(f"{name}|{k}", []).append(tr["scorer"](fn(ys[fk], k))["f1"])
    print(f"{trials[0]['ds']}: {len(trials)} trials", flush=True)

sets = sorted(out, key=lambda s: int(s.split()[0]))
res = {}
for ds in sets:
    r = out[ds]
    res[ds] = {"og": OG[ds], "og_zm": float("nan"),
               "f1": {key: float(np.mean(v)) for key, v in r["f1"].items()}}
json.dump(res, open(Path(__file__).parent / "results.json", "w"), indent=1)

print("\n(a) best k per data set")
print(f"{'data set':20s} {'ORACLE':>7s} {'OR_ZM':>6s} | " + " ".join(f"{d:>11s}" for d in DETS))
for ds in sets:
    r = res[ds]
    cells = []
    for d in DETS:
        k = max(KS, key=lambda q: r["f1"][f"{d}|{q}"])
        cells.append(f"{r['f1'][f'{d}|{k}']:.2f} k{k:g}")
    print(f"{ds:20s} {r['og']:7.2f} {r['og_zm']:6.2f} | " + " ".join(f"{c:>11s}" for c in cells))

print("\n(b) one k for all data sets (mean F1 over the 10 sets; max gap to ORACLE)")
for d in DETS:
    best = None
    for k in KS:
        f = [res[ds]["f1"][f"{d}|{k}"] for ds in sets]
        gap = max(res[ds]["og"] - res[ds]["f1"][f"{d}|{k}"] for ds in sets)
        line = f"  {d:6s} k={k:<4g} mean {np.mean(f):.3f}  max gap {gap:.3f}  | " + " ".join(f"{v:.2f}" for v in f)
        print(line)
print("  ORACLE              mean %.3f        | " % np.mean([res[ds]['og'] for ds in sets]) + " ".join(f"{res[ds]['og']:.2f}" for ds in sets))
