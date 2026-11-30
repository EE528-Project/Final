"""X74 (SPEC/experiments.md X74, rules fixed before running): full-SoC RTL verification on BirdVox pages - six
segments (one per unit, most annotations among the X55 segments), first 63 pages, RUNNING L = 0 / 1 / 2 and the
backward-pass start; whole request vs golden.detect_fast and one-page vs whole-request agreement (x28_rtl.run).

    python host/exp2/x74_rtl_birdvox.py --sim <obj_tb_soc_console/sim> --hex hw/sw/build/rm_check_flash.hex
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _jobs import JOBS  # noqa: E402  (2 processes max)

import argparse
from multiprocessing import Pool

import pandas as pd

import x28_rtl as XR  # noqa: E402
import x52  # noqa: E402
import x55  # noqa: E402
from x6 import ROOT, golden  # noqa: E402
from isp import defs  # noqa: E402

MODES = [("L = 0", 0, False), ("L = 1", 1, False), ("L = 2", 2, False), ("backward start", 0, True)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sim", required=True)
    ap.add_argument("--hex", required=True)
    a = ap.parse_args()
    trs = []
    for u in x52.UNITS:
        ts = x55.unit_trials(u)
        trs.append(max(ts, key=lambda t: len(t["truth"])))
    jobs, meta = [], []
    for mname, L, rev in MODES:
        for i, t in enumerate(trs):
            Tb, Ts, k = XR.TBS[i % 3], XR.TSS[(i // 3) % 3], XR.KS[(i // 2) % 3]
            f = golden.rm_tau_field(Tb, Ts) | (L << defs.RM_TAU_L_LSB) | (defs.RM_TAU_REV if rev else 0)
            jobs.append((t["tid"], "BirdVox", t["group"], t["x"], t["h"], golden.k_to_K(k), f))
            meta.append(dict(mode=mname, Tb=Tb, Ts=Ts, k=k, calls=len(t["truth"])))
    with Pool(JOBS, initializer=XR.ARGS.update, initargs=(dict(sim=a.sim, hex=a.hex),)) as pool:
        rows = pool.map(XR.run, jobs, chunksize=1)
    df = pd.concat([pd.DataFrame(meta), pd.DataFrame(rows)], axis=1)
    df.to_csv(ROOT / "results" / "X74_rtl_birdvox.csv", index=False)
    L = ["# X74: full-SoC RTL verification on BirdVox pages (2026-12-01)", "",
         "Six BirdVox segments (one per unit, the X55 segment with the most annotations), first 63 pages, knobs cycling as in "
         "X28; tb_soc_console running hw/sw/build/rm_check_flash.hex.", "",
         "| mode | trials | PASS | whole request bit-exact | pages | one-page = whole request | events |", "|---|---|---|---|---|---|---|"]
    for m, _, _ in MODES:
        q = df[df["mode"] == m]
        L.append(f"| {m} | {len(q)} | {int((q.result == 'PASS').sum())} | {int(q.bitexact.sum())} | {int(q.pages.sum())} | "
                 f"{int(q.agree.sum())} | {int(q.events.sum())} |")
    ok = bool((df.bitexact == 1).all() and (df.agree == df.pages).all())
    L += ["", f"**Decision (fixed before running): {'bit-exact on BirdVox in every trial and mode' if ok else 'not all bit-exact (see CSV)'}**"]
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X74_rtl_birdvox.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
