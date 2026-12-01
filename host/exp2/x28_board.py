"""X28 (b) on the board: the accelerator's RUNNING mode on evaluation trials (SPEC/experiments.md X28).

Same trials as X25 (one per (signal, group), first min(64, pages) pages written over UART) and the knob cycle of
x28_rtl.py. Checks: (1) HW RUNNING whole request == reference model (golden.detect_fast); (2) for every page j,
one-page request with DETECT_FLAG_HISTORY == page j of the whole request.

    cd host && python exp2/x28_board.py --port /dev/serial/by-id/...-if01-port0
    -> results/board_v3/X28_board_running.md, X28_board_running.csv
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))

import argparse
import time

import numpy as np
import pandas as pd

import trials as T  # noqa: E402
from x6 import P, ROOT, golden  # noqa: E402
from x28_rtl import TBS, TSS, KS  # noqa: E402
from isp import defs  # noqa: E402
from isp.run import open_device  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", required=True)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--pages", type=int, default=defs.FLASH_PAGES)
    ap.add_argument("--L", type=int, default=0, help="X38b: lookback pages (02-algorithm 3.6.1)")
    ap.add_argument("--stem", help="output name (X45: three-slot runs)")
    ap.add_argument("--rev", action="store_true", help="X51: backward-pass start (02-algorithm 3.6.3, needs L = 0)")
    ap.add_argument("--sa", type=int, default=0, help="X96: recursive STA/LTA, STA shift sa (02-algorithm 3.7); K = k in Q8.8")
    a = ap.parse_args()
    lb = a.L > 0
    stem = a.stem or ("X51_board_backward" if a.rev else "X28_board_running" if not lb else f"X38_board_lookback_L{a.L}")
    dev = open_device(a.port, defs.UART_BAUD_DEFAULT, timeout=5.0)
    assert dev.ping() == defs.PROTO_VERSION
    seen, trs = set(), []
    for t in T.all_trials():
        if not t["curve_only"] and (t["sig"], t["group"]) not in seen:
            seen.add((t["sig"], t["group"]))
            trs.append(t)
    if a.limit:
        trs = trs[:a.limit]
    out = ROOT / "results" / "board_v3"
    out.mkdir(exist_ok=True)
    rows = []
    t0 = time.time()
    for i, t in enumerate(trs):
        Tb, Ts, k = TBS[i % 3], TSS[(i // 3) % 3], KS[(i // 9) % 3]
        K, f = golden.k_to_K(k), golden.rm_tau_field(Tb, Ts) | (a.L << defs.RM_TAU_L_LSB) | (defs.RM_TAU_REV if a.rev else 0)
        if a.sa:                                    # X96: 02-algorithm 3.7 (ratio threshold, no C)
            K, f = int(k * (1 << defs.K_FRAC_BITS) + 0.5), f | (a.sa << defs.RM_TAU_SA_LSB)
        x = np.asarray(t["x"], np.int64)
        npg = min(a.pages, defs.FLASH_PAGES, len(x) // P)
        data = np.zeros(defs.FLASH_PAGES * P, np.int16)
        data[:npg * P] = x[:npg * P].astype(np.int16)
        raw = data.astype("<i2").tobytes()
        for pg in range(npg):
            off = pg * defs.PAGE_BYTES
            dev.write(off, raw[off:off + defs.PAGE_BYTES])
        dev.setcoef([int(v) for v in t["h"]])
        whole = dev.detect(defs.EXEC_HW_ISP, defs.MODE_RUNNING, K=K, tau=f, start_page=0, npages=npg, history=lb)
        ref = golden.detect_fast(data, t["h"], defs.MODE_RUNNING, K=K, tau=f, npages=npg, history=lb)
        exact = sorted(whole.events) == sorted(ref.events)
        by = {j: sorted((p, kk) for jj, p, kk in whole.events if jj == j) for j in range(npg)}
        agree = 0
        for j in range(npg):
            one = dev.detect(defs.EXEC_HW_ISP, defs.MODE_RUNNING, K=K, tau=f, start_page=j, npages=1, history=True)
            agree += sorted((p + j * P, kk) for _, p, kk in one.events) == by[j]
        rows.append(dict(signal=t["sig"], group=t["group"], trial=t["tid"], K=K, tau_field=f, pages=npg,
                         events=len(whole.events), whole_bitexact=int(exact), pages_agree=agree))
        print(f"[{i + 1}/{len(trs)}] {t['tid']}: {npg} pages, {len(whole.events)} events, bit-exact {int(exact)}, "
              f"agree {agree}/{npg} ({time.time() - t0:.0f} s)", flush=True)
        pd.DataFrame(rows).to_csv(out / f"{stem}.csv", index=False)
    df = pd.DataFrame(rows)
    L = ["# X28 (b): board RUNNING mode on evaluation trials (one per group, 2026-11-30)" if not lb else
         f"# X38b: board RUNNING lookback L = {a.L} (RM_CTL.KEEP) on evaluation trials (one per group, 2026-11-30)", "",
         "Arty A7-100T, page-local datapath with the RUNNING mode (02-algorithm 3.6); knobs cycle over Tb 32/128/512, "
         "Ts 512/2048/8192, k 2.5/4/5.5.", "",
         f"- trials: {len(df)}; whole request bit-exact with the reference model: {int(df.whole_bitexact.sum())} / {len(df)} "
         f"({int(df.events.sum()):,} events)",
         f"- pages where the one-page request (history read) equals the whole request: **{int(df.pages_agree.sum()):,} / "
         f"{int(df.pages.sum()):,}**", "", "| signal | trials | pages | events | bit-exact trials | pages agree |",
         "|---|---|---|---|---|---|"]
    for sig, d in df.groupby("signal", sort=False):
        L.append(f"| {sig} | {len(d)} | {int(d.pages.sum())} | {int(d.events.sum())} | {int(d.whole_bitexact.sum())} | "
                 f"{int(d.pages_agree.sum())} |")
    (out / f"{stem}.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
