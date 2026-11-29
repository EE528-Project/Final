"""X30: batch query workload from the real analyst pick times (SPEC/experiments.md X30, 2026-11-30).

The host asks, for every analyst P pick at a Ridgecrest station, for the events of the page that holds the pick. A batch
is the station's 48 h, or one hour of picks; the device sorts the requested pages into contiguous runs. Reads follow the
read model per run (L + M + H): stateful running mean L = 2 (union of [a - 2, b] over runs), page-local with the
15-sample history read (requested pages + one history array read per run whose previous page is not requested), and
page-local with the history stored with each page (requested pages only). Energy: X15 datasheet model.

    cd host && python exp2/x30.py      # -> results/X30_batch_workload.md
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))

import numpy as np

import x13  # noqa: E402
import x26  # noqa: E402
from x13 import ROOT  # noqa: E402

P = 2048
L_WARM = 2
E_PAGE, E_HIST, E_CORE = 11.35, 3.7, 0.47          # uJ: 4 KB page read, history array read, accelerator core per page
CONN = 100.0                                       # uJ per batch (radio connection), reported separately


def runs(pages):
    pages = np.unique(pages)
    if len(pages) == 0:
        return []
    cut = np.flatnonzero(np.diff(pages) > 1) + 1
    return [(int(r[0]), int(r[-1])) for r in np.split(pages, cut)]


def count(pages):
    rs = runs(pages)
    req = sum(b - a + 1 for a, b in rs)
    st = set()
    for a, b in rs:
        st.update(range(max(0, a - L_WARM), b + 1))
    hist = sum(1 for a, _ in rs if a > 0)
    return dict(req=req, runs=len(rs), stateful=len(st), pl_hist=req, pl_hist_reads=hist, pl_h0=req)


def energy(c):
    st = c["stateful"] * (E_PAGE + E_CORE)
    pl = c["req"] * (E_PAGE + E_CORE) + c["pl_hist_reads"] * E_HIST
    h0 = c["req"] * (E_PAGE + E_CORE)
    return st, pl, h0


def main():
    L = ["# X30: batch query workload from the real analyst pick times (2026-11-30)", "",
         "One page per analyst P pick (Ridgecrest, 6 stations x 48 h at 20 Hz, 2,048 samples = 102.4 s per page); the device "
         "sorts each batch into runs of contiguous pages. Stateful: running mean, L = 2. Energy per batch, flash + core "
         "(datasheet model); a radio connection (100 uJ per batch) comes on top.", ""]
    for label, hours in (("48-h batch per station", 48), ("hourly batches", 1)):
        L += [f"## {label}", "", "| station | picks | requested pages | runs | stateful reads | page-local reads (+ history reads) "
              "| stateful mJ | page-local mJ (history read) | page-local mJ (history stored) | saved |", "|---|---|---|---|---|---|---|---|---|---|"]
        tot = np.zeros(8)
        for sta in x26.STATIONS:
            x, truth, _ = x13.load(sta)
            truth = truth[truth < (len(x) // x26.SEG) * x26.SEG]        # the picks of the evaluated 6-h segments (X26)
            pg = truth // P
            per = int(hours * 3600 * x13.FS // P) if hours < 48 else 10 ** 9
            agg = dict(req=0, runs=0, stateful=0, pl_hist_reads=0)
            E = np.zeros(3)
            nb = 0
            for b in np.unique(pg // per):
                c = count(pg[pg // per == b])
                for k in agg:
                    agg[k] += c[k]
                E += energy(c)
                nb += 1
            sv = 1 - E[1] / E[0]
            L.append(f"| {sta} | {len(truth):,} | {agg['req']:,} | {agg['runs']:,} | {agg['stateful']:,} | {agg['req']:,} (+{agg['pl_hist_reads']:,}) "
                     f"| {E[0] / 1e3:.2f} | {E[1] / 1e3:.2f} | {E[2] / 1e3:.2f} | {100 * sv:.0f} % |")
            tot += np.array([len(truth), agg["req"], agg["runs"], agg["stateful"], agg["pl_hist_reads"], *E])
        L.append(f"| all | {int(tot[0]):,} | {int(tot[1]):,} | {int(tot[2]):,} | {int(tot[3]):,} | {int(tot[1]):,} (+{int(tot[4]):,}) "
                 f"| {tot[5] / 1e3:.2f} | {tot[6] / 1e3:.2f} | {tot[7] / 1e3:.2f} | {100 * (1 - tot[6] / tot[5]):.0f} % (history stored: "
                 f"{100 * (1 - tot[7] / tot[5]):.0f} %) |")
        L.append("")
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X30_batch_workload.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
