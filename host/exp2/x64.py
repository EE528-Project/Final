"""X64: node-level energy and lifetime model (SPEC/experiments.md X64; parameters from sources fixed in
host/exp2/x64_params.json before computing; analysis, no decision).

Per query: flash page reads, history reads, processed pages (X36 cost model) x per-operation energies, plus the radio
energy of the returned bytes at an effective energy per payload bit that includes protocol overhead, plus a per-batch
radio cost. Options: the datapath families (page-local, backward-pass start, lookback L = 1, 2 on the slots, stateful
read to convergence) with bytes at matched recall 0.95 per design signal (X48), a node without the datapath that runs
the same lookback in MCU software, and a node that sends the raw pages. Lifetime: battery energy over sleep power plus
queries per day x energy per query.

    cd host && python exp2/x64.py   # -> results/X64_node_energy.md
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))

import json

import numpy as np
import pandas as pd

import x36  # noqa: E402
from x13 import ROOT  # noqa: E402

PRM = json.loads((_p.Path(__file__).resolve().parent / "x64_params.json").read_text())
P = 2048
PAGE_B = 4096
FAMS = {"PL": "page-local", "RB": "backward-pass start", "G1": "lookback L = 1 (slots)",
        "G2": "lookback L = 2 (slots)", "SE33": "stateful, read to convergence"}


def bytes_table():
    b = pd.read_csv(ROOT / "results" / "X48_matched_bytes.csv", index_col=0)
    return b[list(FAMS)]


def per_query(fam, pages, pct, radio, proc_uJ):
    """Energy (uJ) of one batch: reads, history reads and processed pages from the X36 cost model."""
    c = x36.cost("G" + fam[1:] if fam in ("G1", "G2") else fam if fam != "RB" else "PL", pages,
                 "slots" if fam in ("G1", "G2") else "one")
    reads, hist, proc = c
    if fam == "RB":                                   # backward pass: one more processed page per requested page
        proc = proc + len(np.unique(pages))
    flash = reads * PRM["E_PAGE_uJ"] + hist * PRM["E_HIST_uJ"]
    radio = (len(np.unique(pages)) * pct / 100 * PAGE_B * 8 * radio["e_bit_J"] * 1e6 + radio["batch_uJ"])
    return flash + proc * proc_uJ + radio


def main():
    out = []
    base = dict(PRM)
    for title, over in PRM["scenarios"]:
        PRM.clear()
        PRM.update(base)
        PRM.update(over)
        out += [f"# Scenario: {title}", ""] + report(PRM["radios"]) + ["", "### Same scenario with PHY-only radio costs (the draft's model)", ""] + report(PRM["radios_phy"], short=True)
    PRM.clear()
    PRM.update(base)
    txt = "\n".join(["# X64: node-level energy per query and lifetime (model; parameters in host/exp2/x64_params.json)", ""] + out) + "\n"
    (ROOT / "results" / "X64_node_energy.md").write_text(txt)
    print(txt)


def report(radios, short=False):
    B = bytes_table()
    work = [("one page", [np.array([j]) for j in range(100, 160)]), ("8 contiguous pages", [np.arange(100, 108)]),
            ("64-page scan", [np.arange(100, 164)])]
    L = ["Energy per requested page in uJ, geometric mean over the seven design signals (range over signals). "
         f"Datapath processing {PRM['E_PROC_ASIC_uJ']} uJ per page (ASIC estimate) and {PRM['E_PROC_FPGA_uJ']} uJ "
         f"(FPGA, measured); MCU software {PRM['E_MCU_uJ']:.2f} uJ per page.", ""]
    best = {}
    for wname, batches in work:
        npages = sum(len(np.unique(b)) for b in batches)
        L += [f"## {wname}", "", "| option | " + " | ".join(r["name"] for r in radios) + " |",
              "|---|" + "---|" * len(radios)]
        rows = {}
        opts = [(FAMS[f], f, PRM["E_PROC_ASIC_uJ"]) for f in FAMS] + \
               [("no datapath: lookback L = 2 in MCU software", "G2", PRM["E_MCU_uJ"])]
        for lab, f, pe in opts:
            vals = []
            for r in radios:
                per_sig = [sum(per_query(f, b, B.loc[s, f], r, pe) for b in batches) / npages for s in B.index]
                vals.append((np.exp(np.mean(np.log(per_sig))), min(per_sig), max(per_sig)))
            rows[lab] = vals
        raw = []
        for r in radios:
            e = sum(len(b) * PRM["E_PAGE_uJ"] + len(b) * PAGE_B * 8 * r["e_bit_J"] * 1e6 + r["batch_uJ"]
                    for b in batches) / npages
            raw.append((e, e, e))
        rows["no datapath: send the raw pages"] = raw
        for lab, vals in rows.items():
            L.append(f"| {lab} | " + " | ".join(f"{v[0]:.1f} ({v[1]:.1f}-{v[2]:.1f})" for v in vals) + " |")
        for i, r in enumerate(radios):
            best[(wname, r["name"])] = min(rows, key=lambda k: rows[k][i][0])
        L.append("")
    L += ["## Lowest-energy option", "", "| workload | " + " | ".join(r["name"] for r in radios) + " |",
          "|---|" + "---|" * len(radios)]
    for wname, _ in work:
        L.append(f"| {wname} | " + " | ".join(best[(wname, r["name"])] for r in radios) + " |")
    if short:
        return L
    E_bat = PRM["battery_J"]
    sleep_W = PRM["sleep_W"]
    L += ["", f"## Lifetime with one-page queries (battery {E_bat:.0f} J, sleep {sleep_W * 1e6:.1f} uW; sensing and "
          "flash writes excluded, common to every option)", "",
          "| queries per day | option | " + " | ".join(r["name"] for r in radios) + " |",
          "|---|---|" + "---|" * len(radios)]
    one = [np.array([120])]
    for q in (10, 100, 1000, 10000):
        for lab, f, pe in [("page-local", "PL", PRM["E_PROC_ASIC_uJ"]), ("lookback L = 2", "G2", PRM["E_PROC_ASIC_uJ"]),
                           ("raw pages", None, 0.0)]:
            cells = []
            for r in radios:
                if f is None:
                    e = PRM["E_PAGE_uJ"] + PAGE_B * 8 * r["e_bit_J"] * 1e6 + r["batch_uJ"]
                else:
                    e = np.exp(np.mean(np.log([per_query(f, one[0], B.loc[s, f], r, pe) for s in B.index])))
                days = E_bat / (sleep_W * 86400 + q * e * 1e-6)
                cells.append(f"{days / 365:.2f} y")
            L.append(f"| {q} | {lab} | " + " | ".join(cells) + " |")
    return L


if __name__ == "__main__":
    main()
