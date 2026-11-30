"""X38c (SPEC/experiments.md X38): device cycles of a one-page RUNNING query (history flag) for lookback L = 0, 1, 2, 4
on the board. STAT vectors (64 pages written over UART), Tb 128, Ts 2,048, k = 8 so that most pages return no event;
t_dev = cycles from the command to END (includes the emulator's DMA, the history read and any event frames), median over
the pages >= 4 that return no event.

    cd host && python exp2/x38c_cycles.py --port /dev/serial/by-id/...-if01-port0   # -> results/board_v3/X38c_cycles.md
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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", required=True)
    a = ap.parse_args()
    dev = open_device(a.port, defs.UART_BAUD_DEFAULT, timeout=10.0)
    assert dev.ping() == defs.PROTO_VERSION
    x, h, _, _ = load_set("STAT")
    raw = np.asarray(x[:defs.FLASH_PAGES * defs.PAGE_SAMPLES], np.int16).astype("<i2").tobytes()
    for pg in range(defs.FLASH_PAGES):
        off = pg * defs.PAGE_BYTES
        dev.write(off, raw[off:off + defs.PAGE_BYTES])
    dev.setcoef([int(v) for v in h])
    K = golden.k_to_K(8.0)
    rows = []
    for L in (0, 1, 2, 4):
        f = golden.rm_tau_field(128, 2048) | (L << defs.RM_TAU_L_LSB)
        for j in range(4, defs.FLASH_PAGES):
            r = dev.detect(defs.EXEC_HW_ISP, defs.MODE_RUNNING, K=K, tau=f, start_page=j, npages=1, history=True)
            ref = golden.detect_fast(x, h, defs.MODE_RUNNING, K=K, tau=f, start_page=j, npages=1, history=True)
            rows.append(dict(L=L, page=j, t_dev=r.end["t_dev"], events=len(r.events), exact=int(r.events == ref.events)))
    df = pd.DataFrame(rows)
    out = ROOT / "results" / "board_v3"
    df.to_csv(out / "X38c_cycles.csv", index=False)
    q = df[df.events == 0].groupby("L").t_dev.median()
    L0 = q.loc[0]
    lines = ["# X38c: board cycles of a one-page running-mean query versus lookback L (2026-11-30)", "",
             "STAT vectors, Tb 128, Ts 2,048, k = 8, history flag; t_dev from the command to END (50 MHz), median over pages "
             "4-63 without events. Extra = cycles added per lookback page.", "",
             "| L | pages without events | median cycles | extra per lookback page | events bit-exact (all pages) |",
             "|---|---|---|---|---|"]
    for L in (0, 1, 2, 4):
        d = df[df.L == L]
        extra = "-" if L == 0 else f"{(q.loc[L] - L0) / L:,.0f}"
        lines.append(f"| {L} | {int((d.events == 0).sum())} | {q.loc[L]:,.0f} | {extra} | {int(d.exact.sum())} / {len(d)} |")
    txt = "\n".join(lines) + "\n"
    (out / "X38c_cycles.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
