"""Prediction model (SPEC/02-algorithm.md 7) and E8 calibration.

    cd host && python -m isp.model calibrate     # E8: measure N_EFF, G, C_CL with the Golden Model
    cd host && python -m isp.model table         # predicted P_D, P_FA,ev, F1 for the standard k

Symbols
    k      threshold dial: tau = k * sigma_hat
    N      samples in the request (131072 for 64 pages)
    N_EFF  effective number of independent |y| values per page (sets the spread of sigma_hat)
    s      relative std of sigma_hat = sqrt((pi/2 - 1) / N_EFF)
    G      contamination: pulses raise mean|y| (so tau) by a factor (1 + G)
    C_CL   mean length of one noise exceedance run (samples per false event), depends on k
    A/sigma pulse peak over noise std at the filter output (5 for STAT)
"""

import argparse
import csv
import math

import numpy as np
from scipy.stats import norm

from . import defs

# ---- E8 calibration (fixed values; rerun `python -m isp.model calibrate` to refresh)
N_EFF = 222.1
G = 0.0230
C_CL = {2.0: 5.54, 2.5: 4.71, 3.0: 4.11, 3.5: 3.49}   # only k with >= 100 runs measured
MIN_RUNS = 100
A_OVER_SIGMA = 5.0
N_STAT = defs.FLASH_PAGES * defs.PAGE_SAMPLES
NEV_STAT = 50


def Q(v):
    return float(norm.sf(v))


def c_cl(k):
    """Measured run length, linear between table points. Above the table it follows
    c_cl ~ 1/k (measured k * c_cl is nearly constant, 11-12.5); below, clamp."""
    ks = sorted(C_CL)
    if k <= ks[0]:
        return C_CL[ks[0]]
    if k >= ks[-1]:
        return C_CL[ks[-1]] * ks[-1] / k
    for a, b in zip(ks, ks[1:]):
        if a <= k <= b:
            return C_CL[a] + (C_CL[b] - C_CL[a]) * (k - a) / (b - a)


def s_rel(n_eff=None):
    return math.sqrt((math.pi / 2 - 1) / (n_eff or N_EFF))


def _f1(tp, fp, n_ev):
    p_d = tp / n_ev if n_ev else 0.0
    prec = tp / (tp + fp) if (tp + fp) > 0 else 1.0
    return 2 * prec * p_d / (prec + p_d) if (prec + p_d) > 0 else 0.0, prec


def predict_adaptive(k, N=N_STAT, n_ev=NEV_STAT, a_over_sigma=A_OVER_SIGMA,
                     n_eff=None, g=None):
    """02-algorithm 7.1 for ADAPTIVE mode."""
    g = G if g is None else g
    s = s_rel(n_eff)
    den = math.sqrt(1 + k * k * s * s)
    k_eff = k / den
    p_exc = Q(k * (1 + g) / den)
    n_fa = N * p_exc / c_cl(k)
    p_d = Q((k * (1 + g) - a_over_sigma) / den)
    tp = n_ev * p_d
    f1, prec = _f1(tp, n_fa, n_ev)
    return dict(k=k, k_eff=k_eff, p_exc=p_exc, n_fa=n_fa, p_fa_ev=n_fa / N,
                p_d=p_d, precision=prec, f1=f1, m_out=tp + n_fa)


def predict_fixed(tau_over_sigma, N=N_STAT, n_ev=NEV_STAT, a_over_sigma=A_OVER_SIGMA):
    """FIXED mode: no estimation error, threshold relative to the page's true sigma."""
    u = tau_over_sigma
    n_fa = N * Q(u) / c_cl(u)
    p_d = Q(u - a_over_sigma)
    tp = n_ev * p_d
    f1, prec = _f1(tp, n_fa, n_ev)
    return dict(u=u, p_exc=Q(u), n_fa=n_fa, p_fa_ev=n_fa / N, p_d=p_d,
                precision=prec, f1=f1, m_out=tp + n_fa)


# ---------------------------------------------------------------- time (7.2)

def link_Bps(baud):
    return baud / 10.0                       # 8N1


def bytes_host(npages):
    return npages * (defs.HDR_BYTES + 4 + defs.PAGE_BYTES) + defs.HDR_BYTES + defs.END_PAYLOAD_BYTES


def bytes_isp(m_out, npages):
    """Expected I1 bytes for m_out events spread over npages (Poisson pages-with-events)."""
    pages_ne = npages * (1 - math.exp(-m_out / npages)) if npages else 0
    return pages_ne * (defs.HDR_BYTES + 4) + defs.EVENT_BYTES * m_out \
        + defs.HDR_BYTES + defs.END_PAYLOAD_BYTES


# accelerator passes per page (02-algorithm 7.2): FIXED detect only, ADAPTIVE stats +
# detect, ROBUST block sums + candidate sums + detect (3.5)
PASSES = {defs.MODE_FIXED: 1, defs.MODE_ADAPTIVE: 2, defs.MODE_ROBUST: 3, defs.MODE_RUNNING: 3}
PASSES_BY_NAME = {"FIXED": 1, "ADAPTIVE": 2, "ROBUST": 3, "RUNNING": 3}


def t_proc_hw(npages, adaptive=True, c_fw=0.0, passes=None):
    """Device processing seconds for HW_ISP (excludes UART send).
    passes: 1 / 2 / 3 (PASSES); None -> 2 if adaptive else 1."""
    if passes is None:
        passes = 2 if adaptive else 1
    return npages * (defs.TR_CYCLES + passes * defs.PAGE_WORDS + c_fw) / defs.CPU_HZ


def t_proc_sw(npages, c_sw, with_tr=True):
    """Device processing seconds for SW_ISP. c_sw = cycles per sample (E1)."""
    tr = defs.TR_CYCLES if with_tr else 0
    return npages * (tr + defs.PAGE_SAMPLES * c_sw) / defs.CPU_HZ


def t_proc_host(npages, c_rd=0.0, with_tr=True):
    """Device processing seconds for HOST mode: open + read each page (c_rd cycles/word)."""
    tr = defs.TR_CYCLES if with_tr else 0
    return npages * (tr + defs.PAGE_WORDS * c_rd) / defs.CPU_HZ


def t_host(npages, baud, t_proc, t_pc):
    return t_proc + bytes_host(npages) / link_Bps(baud) + t_pc


def t_isp(npages, baud, t_proc, m_out):
    return t_proc + bytes_isp(m_out, npages) / link_Bps(baud)


def speedup_curve(ks, npages=64, baud=defs.UART_BAUD_DEFAULT, exec_="HW",
                  c_sw=None, c_fw=0.0, c_rd=0.0, t_pc=0.0):
    """Predicted (k, F1, speedup) points for the MS5 figure."""
    th = t_host(npages, baud, t_proc_host(npages, c_rd), t_pc)
    out = []
    for k in ks:
        d = predict_adaptive(k, N=npages * defs.PAGE_SAMPLES,
                             n_ev=NEV_STAT * npages / defs.FLASH_PAGES)
        tp = t_proc_hw(npages, True, c_fw) if exec_ == "HW" else t_proc_sw(npages, c_sw)
        out.append({**d, "speedup": th / t_isp(npages, baud, tp, d["m_out"])})
    return out


# ---------------------------------------------------------------- E8 calibration

def calibrate(seeds=range(1, 21), ks=(2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0)):
    """Measure N_EFF, G, C_CL(k) on STAT-like data with the Golden Model."""
    from .gen import make
    from .golden import filter_y
    P = defs.PAGE_SAMPLES
    rel, gs, exc, runs = [], [], {k: 0 for k in ks}, {k: 0 for k in ks}
    for sd in seeds:
        x0, _, _, h = make("STAT", seed=sd, with_pulses=False)
        x1, _, _, _ = make("STAT", seed=sd, with_pulses=True)
        y0, y1 = filter_y(x0, h), filter_y(x1, h)
        m0 = np.abs(y0).reshape(-1, P).mean(1)
        m1 = np.abs(y1).reshape(-1, P).mean(1)
        rel.append(m0.std() / m0.mean())
        gs.append(m1.mean() / m0.mean() - 1)
        sy = y0.std()
        for k in ks:
            a = (y0 > k * sy).astype(np.int8)
            exc[k] += int(a.sum())
            runs[k] += int((np.diff(np.concatenate(([0], a))) == 1).sum())
    s = float(np.mean(rel))
    n_eff = (math.pi / 2 - 1) / s ** 2
    ccl = {k: (exc[k] / runs[k] if runs[k] >= MIN_RUNS else float("nan")) for k in ks}
    return dict(n_eff=n_eff, g=float(np.mean(gs)), c_cl=ccl, runs=runs, n_seeds=len(seeds))


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["calibrate", "table"])
    a = ap.parse_args()
    if a.cmd == "calibrate":
        r = calibrate()
        print(f"N_EFF = {r['n_eff']:.1f}\nG = {r['g']:.4f}")
        for k, v in r["c_cl"].items():
            print(f"C_CL[{k}] = {v:.2f}   (runs counted: {r['runs'][k]})")
        defs.RESULTS.mkdir(exist_ok=True)
        with open(defs.RESULTS / "E8_calibration.csv", "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["name", "k", "value", "runs", "n_seeds"])
            w.writerow(["N_EFF", "", f"{r['n_eff']:.3f}", "", r["n_seeds"]])
            w.writerow(["G", "", f"{r['g']:.5f}", "", r["n_seeds"]])
            for k, v in r["c_cl"].items():
                w.writerow(["C_CL", k, f"{v:.4f}", r["runs"][k], r["n_seeds"]])
        print(f"wrote {(defs.RESULTS / 'E8_calibration.csv').relative_to(defs.ROOT)}")
    else:
        print("k,K_eff,P_D,N_FA,P_FA_ev,F1")
        for k in (2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0):
            d = predict_adaptive(k)
            print(f"{k},{d['k_eff']:.3f},{d['p_d']:.4f},{d['n_fa']:.2f},{d['p_fa_ev']:.2e},{d['f1']:.4f}")


if __name__ == "__main__":
    main()
