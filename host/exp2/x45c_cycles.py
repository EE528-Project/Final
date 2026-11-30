"""X45c (SPEC/experiments.md X45): board cycles of contiguous running-mean queries with lookback, the three-slot path
(history flag: one run, q + L reads) against the keep-bit path (no history flag: one run per page, q (L + 1) reads).
STAT vectors, Tb 128, Ts 2,048, k = 8, start page 8; t_dev from the command to END (50 MHz); every answer is compared
with the reference model (history = True / False).

    cd host && python exp2/x45c_cycles.py --port /dev/serial/by-id/...-if01-port0   # -> results/board_v3/X45c_cycles.md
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

START, QS, LS, REPS = 8, (1, 8, 32), (0, 1, 2), 3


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
    rows = []
    for L in LS:
        f = golden.rm_tau_field(128, 2048) | (L << defs.RM_TAU_L_LSB)
        for q in QS:
            for path, hist in (("three-slot", True), ("keep bit", False)):
                if L == 0 and not hist:
                    continue
                ref = golden.detect_fast(x, h, defs.MODE_RUNNING, K=K, tau=f, start_page=START, npages=q, history=hist)
                for rep in range(REPS):
                    r = dev.detect(defs.EXEC_HW_ISP, defs.MODE_RUNNING, K=K, tau=f, start_page=START, npages=q, history=hist)
                    rows.append(dict(L=L, q=q, path=path if L else "page-local", rep=rep, t_dev=r.end["t_dev"],
                                     events=len(r.events), exact=int(r.events == ref.events)))
    df = pd.DataFrame(rows)
    out = ROOT / "results" / "board_v3"
    df.to_csv(out / "X45c_cycles.csv", index=False)
    lines = ["# X45c: board cycles of contiguous running-mean queries with lookback (2026-11-30)", "",
             f"STAT vectors, Tb 128, Ts 2,048, k = 8, start page {START}; median t_dev over {REPS} repetitions (50 MHz cycles), "
             "per requested page in brackets. Three-slot path: history flag, one run (q + L page reads, three passes per "
             "page). Keep-bit path: one run per requested page (q (L + 1) page reads).", "",
             "| L | path | q = 1 | q = 8 | q = 32 | bit-exact runs |", "|---|---|---|---|---|---|"]
    for (L, path), d in df.groupby(["L", "path"], sort=False):
        cells = []
        for q in QS:
            m = d[d.q == q].t_dev.median()
            cells.append(f"{m:,.0f} ({m / q:,.0f})")
        lines.append(f"| {L} | {path} | " + " | ".join(cells) + f" | {int(d.exact.sum())} / {len(d)} |")
    txt = "\n".join(lines) + "\n"
    (out / "X45c_cycles.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
