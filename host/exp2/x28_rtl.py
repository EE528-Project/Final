"""X28 (b): the accelerator's RUNNING mode in full-SoC RTL simulation on evaluation trials (SPEC/experiments.md X28).

One trial per (signal, group) (as X25), first min(63, pages) pages in the flash image; knobs cycle over the
evaluation grid (Tb in 32 / 128 / 512, Ts in 512 / 2048 / 8192, k in 2.5 / 4 / 5.5). The SoC runs
hw/sw/rm_check_flash.hex: (1) HW whole request, every event printed -> compared with golden.detect_fast;
(2) every page: one-page request with the history read == page j of the whole request.

    python host/exp2/x28_rtl.py --sim <obj_tb_soc_console/sim> --hex <rm_check_flash.hex>
    -> results/X28_rtl_running.md, X28_rtl_running.csv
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
from x6 import P, ROOT, golden  # noqa: E402
from isp import defs  # noqa: E402

NPG_MAX = defs.FLASH_PAGES - 1
TBS, TSS, KS = (32, 128, 512), (512, 2048, 8192), (2.5, 4.0, 5.5)
ARGS = {}


def image(x, h, K, f):
    npg = min(NPG_MAX, len(x) // P)
    words = np.zeros(defs.FLASH_PAGES * defs.PAGE_WORDS, np.uint32)
    s = np.asarray(x[:npg * P], np.int64).astype(np.int16).view(np.uint16).astype(np.uint32)
    words[:npg * P // 2] = s[0::2] | (s[1::2] << 16)
    meta = (defs.FLASH_PAGES - 1) * defs.PAGE_WORDS
    hh = np.asarray(h, np.int64).astype(np.int16).view(np.uint16).astype(np.uint32)
    words[meta:meta + 8] = hh[0::2] | (hh[1::2] << 16)
    words[meta + 8], words[meta + 9], words[meta + 10] = npg, K, f
    return words, npg


def run(args):
    tid, sig, group, x, h, K, f = args
    words, npg = image(x, h, K, f)
    with tempfile.NamedTemporaryFile("w", suffix=".memh", delete=False) as fh:
        fh.write("\n".join(f"{w:08x}" for w in words) + "\n")
        path = fh.name
    out = subprocess.run([ARGS["sim"], f"+HEX={ARGS['hex']}", f"+FLASH={path}", "+MAXCYC=80000000"],
                         capture_output=True, text=True, timeout=7200).stdout
    _p.Path(path).unlink()
    hw = []
    for m in re.finditer(r"RMEV 0x([0-9a-f]+) 0x([0-9a-f]+) 0x([0-9a-f]+)", out):
        j, pos, pk = (int(v, 16) for v in m.groups())
        hw.append((j, pos, pk - (1 << 32) if pk >= (1 << 31) else pk))
    data = np.asarray(x[:npg * P], np.int64)
    lb = golden.rm_fields(f)[2] > 0                  # X38 lookback: the firmware uses the history flag
    ref = golden.detect_fast(data, h, defs.MODE_RUNNING, K=K, tau=f, npages=npg, history=lb)
    get = lambda k: int(re.search(rf"RMCHECK {k} = 0x([0-9a-f]+)", out).group(1), 16) if re.search(rf"RMCHECK {k} =", out) else -1
    return dict(trial=tid, signal=sig, group=group, K=K, tau_field=f, pages=get("pages"), events=len(hw),
                staggered=int(get("staggered") == 1),                       # X45: path taken by the whole request
                ref_events=len(ref.events), bitexact=int(sorted(hw) == sorted(ref.events) and get("pages") == npg),
                agree=get("agree"), result="PASS" if "RESULT: PASS" in out else "FAIL")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sim", required=True)
    ap.add_argument("--hex", required=True)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--L", type=int, default=0, help="X38: lookback pages (02-algorithm 3.6.1)")
    ap.add_argument("--jobs", type=int, default=JOBS)
    ap.add_argument("--stem", help="output name (X45: three-slot runs)")
    ap.add_argument("--rev", action="store_true", help="X51: backward-pass start (02-algorithm 3.6.3, needs L = 0)")
    a = ap.parse_args()
    ARGS.update(sim=a.sim, hex=a.hex)
    seen, trs = set(), []
    for t in T.all_trials():
        if not t["curve_only"] and (t["sig"], t["group"]) not in seen:
            seen.add((t["sig"], t["group"]))
            trs.append(t)
    if a.limit:
        trs = trs[:a.limit]
    jobs = []
    for i, t in enumerate(trs):
        Tb, Ts, k = TBS[i % 3], TSS[(i // 3) % 3], KS[(i // 9) % 3]
        jobs.append((t["tid"], t["sig"], t["group"], t["x"], t["h"], golden.k_to_K(k),
                     golden.rm_tau_field(Tb, Ts) | (a.L << defs.RM_TAU_L_LSB) | (defs.RM_TAU_REV if a.rev else 0)))
    with Pool(min(a.jobs, JOBS), initializer=ARGS.update, initargs=(dict(sim=a.sim, hex=a.hex),)) as pool:
        rows = pool.map(run, jobs, chunksize=1)
    df = pd.DataFrame(rows)
    stem = a.stem or ("X51_rtl_backward" if a.rev else "X28_rtl_running" if a.L == 0 else f"X38_rtl_lookback_L{a.L}")
    df.to_csv(ROOT / "results" / f"{stem}.csv", index=False)
    L = ["# X28 (b): accelerator RUNNING mode in full-SoC RTL simulation (evaluation trials, 2026-11-30)" if a.L == 0 else
         f"# X38a: RUNNING lookback L = {a.L} (RM_CTL.KEEP) in full-SoC RTL simulation (evaluation trials, 2026-11-30)", "",
         "One trial per (signal, group); first min(63, pages) pages; knobs cycle over Tb 32/128/512, Ts 512/2048/8192, "
         "k 2.5/4/5.5 (02-algorithm 3.6).", "",
         f"- trials: {len(df)}, PASS {int((df.result == 'PASS').sum())}",
         f"- whole request bit-exact with the reference model: **{int(df.bitexact.sum())} / {len(df)}** trials "
         f"({int(df.events.sum()):,} events)",
         f"- pages where the one-page request (history read) equals the whole request: **{int(df.agree.clip(lower=0).sum()):,} / "
         f"{int(df.pages.clip(lower=0).sum()):,}**", "",
         "| signal | trials | pages | events | bit-exact trials | pages agree |", "|---|---|---|---|---|---|"]
    for sig, d in df.groupby("signal", sort=False):
        L.append(f"| {sig} | {len(d)} | {int(d.pages.sum())} | {int(d.events.sum())} | {int(d.bitexact.sum())} | {int(d.agree.sum())} |")
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / f"{stem}.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
