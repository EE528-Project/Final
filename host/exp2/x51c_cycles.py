"""X51c: board cycles of the backward-pass start (02-algorithm 3.6.3) against page-local detection and lookback L = 2.
STAT vectors (64 pages written over UART), Tb 128, Ts 2,048, k = 8 so that most pages return no event; history flag.
One-page queries on pages 4-63 (median over pages without events) and 32-page contiguous queries from page 8 (median of
3 repetitions, cycles per requested page). Every answer is compared with the reference model.

    cd host && python exp2/x51c_cycles.py --port /dev/serial/by-id/...-if01-port0   # -> results/board_v3/X51c_cycles.md
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))

import argparse

import numpy as np
import pandas as pd

from x13 import ROOT  # noqa: E402
from isp import defs, golden  # noqa: E402
from isp.gen import load_set  # noqa: E402
from isp.run import open_device  # noqa: E402

FAMS = [("page-local (L = 0)", 0), ("backward-pass start", defs.RM_TAU_REV), ("lookback L = 2", 2 << defs.RM_TAU_L_LSB)]
START, Q, REPS = 8, 32, 3


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", required=True)
    a = ap.parse_args()
    dev = open_device(a.port, defs.UART_BAUD_DEFAULT, timeout=20.0)
    assert dev.ping() == defs.PROTO_VERSION
    x, h, _, _ = load_set("STAT")
    raw = np.asarray(x[:defs.FLASH_PAGES * defs.PAGE_SAMPLES], np.int16).astype("<i2").tobytes()
    for pg in range(defs.FLASH_PAGES):
        off = pg * defs.PAGE_BYTES
        dev.write(off, raw[off:off + defs.PAGE_BYTES])
    dev.setcoef([int(v) for v in h])
    K = golden.k_to_K(8.0)
    one, rng = [], []
    for name, bits in FAMS:
        f = golden.rm_tau_field(128, 2048) | bits
        for j in range(4, defs.FLASH_PAGES):
            r = dev.detect(defs.EXEC_HW_ISP, defs.MODE_RUNNING, K=K, tau=f, start_page=j, npages=1, history=True)
            ref = golden.detect_fast(x, h, defs.MODE_RUNNING, K=K, tau=f, start_page=j, npages=1, history=True)
            one.append(dict(family=name, page=j, t_dev=r.end["t_dev"], events=len(r.events), exact=int(r.events == ref.events)))
        ref = golden.detect_fast(x, h, defs.MODE_RUNNING, K=K, tau=f, start_page=START, npages=Q, history=True)
        for rep in range(REPS):
            r = dev.detect(defs.EXEC_HW_ISP, defs.MODE_RUNNING, K=K, tau=f, start_page=START, npages=Q, history=True)
            rng.append(dict(family=name, rep=rep, t_dev=r.end["t_dev"], events=len(r.events), exact=int(r.events == ref.events)))
    d1, d2 = pd.DataFrame(one), pd.DataFrame(rng)
    out = ROOT / "results" / "board_v3"
    d1.to_csv(out / "X51c_cycles_one.csv", index=False)
    d2.to_csv(out / "X51c_cycles_range.csv", index=False)
    L = ["# X51c: board cycles of the backward-pass start (2026-11-30)", "",
         "STAT vectors, Tb 128, Ts 2,048, k = 8, history flag; t_dev from the command to END (50 MHz cycles). One-page: "
         "median over pages 4-63 without events. 32-page: contiguous query from page 8, median of 3 repetitions, per "
         "requested page in brackets (L = 2 takes the three-slot path).", "",
         "| family | one-page query: median cycles | bit-exact one-page | 32-page query: cycles (per page) | bit-exact 32-page |",
         "|---|---|---|---|---|"]
    for name, _ in FAMS:
        a1, a2 = d1[d1.family == name], d2[d2.family == name]
        m1 = a1[a1.events == 0].t_dev.median()
        m2 = a2.t_dev.median()
        L.append(f"| {name} | {m1:,.0f} | {int(a1.exact.sum())} / {len(a1)} | {m2:,.0f} ({m2 / Q:,.0f}) | "
                 f"{int(a2.exact.sum())} / {len(a2)} |")
    txt = "\n".join(L) + "\n"
    (out / "X51c_cycles.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
