"""X25: page agreement and bit-exactness on the board, evaluation trials (SPEC/experiments.md X25, 2026-11-30).

One trial per group (the first), first min(64, pages) pages written to the board flash over UART with the trial's
filter; HW_ISP ROBUST k = 4. Checks: (1) whole-request events == reference model (golden.detect_fast); (2) for every
page j, one-page request with DETECT_FLAG_HISTORY == page j of the whole request.

    cd host && python exp2/x25_board_pages.py --port /dev/serial/by-id/...-if01-port0
    -> results/board_v3/X25_board_pages.md, X25_board_pages.csv
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))

import argparse
import time

import numpy as np
import pandas as pd

import trials as T  # noqa: E402
import x6  # noqa: E402
from x6 import P, ROOT, golden  # noqa: E402
from isp import defs, proto  # noqa: E402
from isp.run import open_device  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", required=True)
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    dev = open_device(a.port, defs.UART_BAUD_DEFAULT, timeout=5.0)
    assert dev.ping() == defs.PROTO_VERSION
    st, kb = x6.ops()["P"]
    K = golden.k_to_K(kb)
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
        x = np.asarray(t["x"], np.int64)
        npg = min(defs.FLASH_PAGES, len(x) // P)
        data = np.zeros(defs.FLASH_PAGES * P, np.int16)
        data[:npg * P] = x[:npg * P].astype(np.int16)
        raw = data.astype("<i2").tobytes()
        for pg in range(npg):
            off = pg * defs.PAGE_BYTES
            dev.write(off, raw[off:off + defs.PAGE_BYTES])
        dev.setcoef([int(v) for v in t["h"]])
        whole = dev.detect(defs.EXEC_HW_ISP, defs.MODE_ROBUST, K=K, start_page=0, npages=npg)
        ref = golden.detect_fast(data, t["h"], defs.MODE_ROBUST, K=K, npages=npg)
        exact = sorted(whole.events) == sorted(ref.events)
        by = {j: sorted((p, k) for jj, p, k in whole.events if jj == j) for j in range(npg)}
        agree = 0
        for j in range(npg):
            one = dev.detect(defs.EXEC_HW_ISP, defs.MODE_ROBUST, K=K, start_page=j, npages=1, history=True)
            agree += sorted((p + j * P, k) for _, p, k in one.events) == by[j]
        rows.append(dict(signal=t["sig"], group=t["group"], trial=t["tid"], pages=npg, events=len(whole.events),
                         whole_bitexact=int(exact), pages_agree=agree))
        print(f"[{i + 1}/{len(trs)}] {t['tid']}: {npg} pages, {len(whole.events)} events, bit-exact {int(exact)}, "
              f"agree {agree}/{npg} ({time.time() - t0:.0f} s)", flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(out / "X25_board_pages.csv", index=False)
    L = ["# X25: board page agreement and bit-exactness on evaluation trials (one per group, 2026-11-30)", "",
         f"Arty A7-100T, page-local datapath, HW_ISP ROBUST k = {kb} (K = {K}).", "",
         f"- trials: {len(df)}; whole request bit-exact with the reference model: {int(df.whole_bitexact.sum())} / {len(df)}",
         f"- pages where the one-page request (history read) equals the whole request: **{int(df.pages_agree.sum()):,} / {int(df.pages.sum()):,}**",
         "", "| signal | trials | pages | bit-exact trials | pages agree |", "|---|---|---|---|---|"]
    for sig, d in df.groupby("signal", sort=False):
        L.append(f"| {sig} | {len(d)} | {int(d.pages.sum())} | {int(d.whole_bitexact.sum())} | {int(d.pages_agree.sum())} |")
    (out / "X25_board_pages.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
