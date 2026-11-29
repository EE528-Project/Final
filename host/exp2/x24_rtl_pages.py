"""X24: one-page vs whole-request answers in full-SoC RTL simulation on the evaluation trials (2026-11-30).

For every evaluation trial (the X6b / X19 set), the first min(63, pages) pages are written into the flash image with the
trial's filter and the PACT knob (k = 4, K = 1283); the SoC runs hw/sw/page_agree_flash.hex (tb_soc_console +FLASH=),
which compares, page by page, a one-page request with the history read against the whole request on the accelerator.

    python host/exp2/x24_rtl_pages.py --sim <obj_tb_soc_console/sim> --hex <page_agree_flash.hex>
    -> results/X24_rtl_pages.md, X24_rtl_pages.csv
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _jobs import JOBS  # noqa: E402  (2 processes max)

import argparse
import re
import subprocess
import tempfile
from multiprocessing import Pool

import numpy as np
import pandas as pd

import trials as T  # noqa: E402
import x6  # noqa: E402
from x6 import P, ROOT, golden  # noqa: E402
from isp import defs  # noqa: E402

NPG_MAX = defs.FLASH_PAGES - 1
ARGS = {}


def image(x, h, K):
    npg = min(NPG_MAX, len(x) // P)
    words = np.zeros(defs.FLASH_PAGES * defs.PAGE_WORDS, np.uint32)
    s = np.asarray(x[:npg * P], np.int64).astype(np.int16).view(np.uint16).astype(np.uint32)
    words[:npg * P // 2] = s[0::2] | (s[1::2] << 16)
    meta = (defs.FLASH_PAGES - 1) * defs.PAGE_WORDS
    hh = np.asarray(h, np.int64).astype(np.int16).view(np.uint16).astype(np.uint32)
    words[meta:meta + 8] = hh[0::2] | (hh[1::2] << 16)
    words[meta + 8] = npg
    words[meta + 9] = K
    return words, npg


def run(args):
    tid, sig, group, x, h, K = args
    words, npg = image(x, h, K)
    with tempfile.NamedTemporaryFile("w", suffix=".memh", delete=False) as f:
        f.write("\n".join(f"{w:08x}" for w in words) + "\n")
        path = f.name
    out = subprocess.run([ARGS["sim"], f"+HEX={ARGS['hex']}", f"+FLASH={path}", "+MAXCYC=60000000"],
                         capture_output=True, text=True, timeout=3600).stdout
    _p.Path(path).unlink()
    get = lambda k: int(re.search(rf"PAGEAGREE {k} = 0x([0-9a-f]+)", out).group(1), 16) if re.search(rf"PAGEAGREE {k} =", out) else -1
    return dict(trial=tid, signal=sig, group=group, pages=get("pages"), agree=get("agree"), events=get("events"),
                differ_without_history=get("differ_without_history"), result="PASS" if "RESULT: PASS" in out else "FAIL")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sim", required=True)
    ap.add_argument("--hex", required=True)
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    ARGS.update(sim=a.sim, hex=a.hex)
    st, kb = x6.ops()["P"]
    K = golden.k_to_K(kb)
    trs = [t for t in T.all_trials() if not t["curve_only"]]
    if a.limit:
        trs = trs[:a.limit]
    with Pool(JOBS, initializer=ARGS.update, initargs=(dict(sim=a.sim, hex=a.hex),)) as pool:
        rows = pool.map(run, [(t["tid"], t["sig"], t["group"], t["x"], t["h"], K) for t in trs], chunksize=1)
    df = pd.DataFrame(rows)
    df.to_csv(ROOT / "results" / "X24_rtl_pages.csv", index=False)
    tot, ag = int(df.pages.clip(lower=0).sum()), int(df.agree.clip(lower=0).sum())
    ctl = int(df.differ_without_history.clip(lower=0).sum())
    L = ["# X24: one-page vs whole-request answers in full-SoC RTL simulation (evaluation trials, 2026-11-30)", "",
         f"PACT ROBUST, k = {kb} (K = {K}); first min(63, pages) pages of each trial; one-page request = page + history read.", "",
         f"- trials: {len(df)}, PASS {int((df.result == 'PASS').sum())}",
         f"- pages that agree: **{ag:,} / {tot:,}**",
         f"- control (no history), pages that differ: {ctl:,} / {tot - len(df):,}",
         "", "| signal | trials | pages | agree | differ without history |", "|---|---|---|---|---|"]
    for sig, d in df.groupby("signal", sort=False):
        L.append(f"| {sig} | {len(d)} | {int(d.pages.sum())} | {int(d.agree.sum())} | {int(d.differ_without_history.sum())} |")
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X24_rtl_pages.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
