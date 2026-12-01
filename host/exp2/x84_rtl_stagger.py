"""X84 (SPEC/experiments.md X84, rules fixed before running): full-SoC RTL verification of the programmable stagger
(02-algorithm 3.6.4) on the six BirdVox segments of X74, (L, s) = (2, 2), (4, 2) with three state slots.
Whole request vs the reference (page j = golden lookback L_j = j - c(j), history flag) and one-page lookback L_j
requests vs the whole request (rm_check_flash, metadata word 11 = s).

    python3 -P host/exp2/x84_rtl_stagger.py --sim <obj_tb_soc_console/sim> --hex hw/sw/build/rm_check_flash.hex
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

import x28_rtl as XR  # noqa: E402
import x52  # noqa: E402
import x55  # noqa: E402
from x6 import P, ROOT, golden  # noqa: E402
from isp import defs  # noqa: E402

CASES = [(2, 2), (4, 2)]
ARGS = {}


def cj(j, L, st):
    return st * ((j - L) // st) if j >= L else 0


def run(args):
    tid, group, x, h, K, Tb, Ts, L, st = args
    f = golden.rm_tau_field(Tb, Ts) | (L << defs.RM_TAU_L_LSB)
    words, npg = XR.image(x, h, K, f)
    words[(defs.FLASH_PAGES - 1) * defs.PAGE_WORDS + 11] = st
    with tempfile.NamedTemporaryFile("w", suffix=".memh", delete=False) as fh:
        fh.write("\n".join(f"{w:08x}" for w in words) + "\n")
        path = fh.name
    out = subprocess.run([ARGS["sim"], f"+HEX={ARGS['hex']}", f"+FLASH={path}", "+MAXCYC=120000000"],
                         capture_output=True, text=True, timeout=7200).stdout
    _p.Path(path).unlink()
    hw = []
    for m in re.finditer(r"RMEV 0x([0-9a-f]+) 0x([0-9a-f]+) 0x([0-9a-f]+)", out):
        j, pos, pk = (int(v, 16) for v in m.groups())
        hw.append((j, pos, pk - (1 << 32) if pk >= (1 << 31) else pk))
    data = np.asarray(x[:npg * P], np.int64)
    ref = []
    Ls = {j: j - cj(j, L, st) for j in range(npg)}
    for Lp in sorted(set(Ls.values())):
        fp = golden.rm_tau_field(Tb, Ts) | (Lp << defs.RM_TAU_L_LSB)
        res = golden.detect_fast(data, h, defs.MODE_RUNNING, K=K, tau=fp, npages=npg, history=True)
        ref += [e for e in res.events if Ls[e[0]] == Lp]
    get = lambda k: int(re.search(rf"RMCHECK {k} = 0x([0-9a-f]+)", out).group(1), 16) if re.search(rf"RMCHECK {k} =", out) else -1
    return dict(trial=tid, group=group, L=L, s=st, Tb=Tb, Ts=Ts, K=K, pages=get("pages"), stagger=get("stagger"),
                events=len(hw), ref_events=len(ref), bitexact=int(sorted(hw) == sorted(ref) and get("pages") == npg),
                agree=get("agree"), result="PASS" if "RESULT: PASS" in out else "FAIL")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sim", required=True)
    ap.add_argument("--hex", required=True)
    ap.add_argument("--ts8192", action="store_true")
    a = ap.parse_args()
    trs = []
    for u in x52.UNITS:
        ts = x55.unit_trials(u)
        trs.append(max(ts, key=lambda t: len(t["truth"])))
    jobs = []
    long_ts = len(_s.argv) > 1 and "--ts8192" in _s.argv          # X84b: added after X84 (Ts = 8192 only)
    for L, st in CASES:
        for i, t in enumerate(trs):
            Tb, Ts, k = XR.TBS[i % 3], XR.TSS[(i // 3) % 3], XR.KS[(i // 2) % 3]
            if long_ts:
                Ts = 8192
            jobs.append((t["tid"], t["group"], t["x"], t["h"], golden.k_to_K(k), Tb, Ts, L, st))
    with Pool(JOBS, initializer=ARGS.update, initargs=(dict(sim=a.sim, hex=a.hex),)) as pool:
        rows = pool.map(run, jobs, chunksize=1)
    df = pd.DataFrame(rows)
    tag = "X84b" if a.ts8192 else "X84"
    df.to_csv(ROOT / "results" / f"{tag}_rtl_stagger.csv", index=False)
    Lr = [f"# {tag}: full-SoC RTL verification of the programmable stagger (02-algorithm 3.6.4) on BirdVox pages (2026-12-01)", "",
          "Six BirdVox segments (X74), first 63 pages, three state slots; tb_soc_console running hw/sw/build/rm_check_flash.hex "
          "with metadata word 11 = s.", "",
          "| (L, s) | runs | PASS | whole request bit-exact vs reference | pages | one-page lookback L_j = whole request | events |",
          "|---|---|---|---|---|---|---|"]
    for L, st in CASES:
        q = df[(df.L == L) & (df.s == st)]
        Lr.append(f"| ({L}, {st}) | {len(q)} | {int((q.result == 'PASS').sum())} | {int(q.bitexact.sum())} | {int(q.pages.sum())} | "
                  f"{int(q.agree.sum())} | {int(q.events.sum())} |")
    ok = bool((df.bitexact == 1).all() and (df.agree == df.pages).all() and (df.result == "PASS").all())
    Lr += ["", f"**Decision (fixed before running): {'3.6.4 bit-exact in all runs' if ok else 'not all bit-exact (see CSV)'}**"]
    txt = "\n".join(Lr) + "\n"
    (ROOT / "results" / f"{tag}_rtl_stagger.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
