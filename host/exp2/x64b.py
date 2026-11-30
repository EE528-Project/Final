"""X64b: write-time state (recency-weighted sketch, 147 values per page) against read-time state (lookback L) at the
node level (SPEC/experiments.md X64b; parameters fixed in host/exp2/x64_params.json["x64b"] before computing; analysis,
no decision).

    cd host && python exp2/x64b.py   # -> results/X64b_write_vs_read.md
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))

import json

from x13 import ROOT  # noqa: E402

PRM = json.loads((_p.Path(__file__).resolve().parent / "x64_params.json").read_text())
B = PRM["x64b"]
PAGE_B = 4096


def e_write_4kb(i):
    """Energy (uJ) to write one 4 KB page (two 2 KB NAND pages) with its share of a 64-page block erase.
    i = 0: datasheet typical values, i = 1: maximum values."""
    v = B["V"]
    prog = B["I_CC3_A"][i] * v * B["t_PP_s"][i] * 1e6
    xfer = B["E_XFER_2KB_uJ"] * B["I_CC3_A"][i] / B["I_CC3_A"][0]   # transfer at the same current as programming
    erase = B["I_CC4_A"][i] * v * B["t_BE_s"][i] * 1e6 / 64
    return 2 * (prog + xfer) + 2 * erase


def sketch_terms(i=0, nbytes=2):
    store_b = B["sketch_values"] * nbytes
    e_store = store_b / PAGE_B * e_write_4kb(i)
    per_sample_pj = B["lag_products_per_sample"] * (B["E_MUL16_pJ"] + 2 * B["E_ADD32_pJ"]) + 12 * B["E_ADD32_pJ"]
    e_asic = 2048 * per_sample_pj * 2 * 1e-6
    ncyc = B["lag_products_per_sample"] * B["cycles_per_lag_update"] + B["cycles_other_per_sample"]
    e_mcu = 2048 * ncyc * B["E_CYC_pJ"] * 1e-6
    e_q = PRM["E_HIST_uJ"] + store_b * B["e_o_nJ_per_B"] * 1e-3
    return dict(store_b=store_b, e_store=e_store, e_asic=e_asic, e_mcu=e_mcu, ncyc=ncyc, e_q=e_q,
                skw_asic=e_asic + e_store, skw_mcu=e_mcu + e_store)


def e_lb(L):
    return L * (PRM["E_PAGE_uJ"] + PRM["E_PROC_ASIC_uJ"])


def main():
    base = sketch_terms(0, 2)
    L = ["# X64b: write-time sketch against read-time lookback (model; parameters in host/exp2/x64_params.json x64b)", "",
         "## Per-operation energy (uJ)", "",
         "| quantity | value |", "|---|---|",
         f"| 4 KB page write (program + transfer + erase share), typical / maximum | {e_write_4kb(0):.1f} / {e_write_4kb(1):.1f} |",
         f"| lookback extra per one-page query, L = 1 / L = 2 | {e_lb(1):.2f} / {e_lb(2):.2f} |",
         f"| sketch storage per page written ({base['store_b']} B, 16-bit values) | {base['e_store']:.2f} |",
         f"| sketch computation per page written, ASIC write path | {base['e_asic']:.2f} |",
         f"| sketch computation per page written, MCU firmware ({base['ncyc']} cycles per sample, estimate) | {base['e_mcu']:.1f} |",
         f"| sketch total per page written, ASIC / MCU | {base['skw_asic']:.2f} / {base['skw_mcu']:.1f} |",
         f"| sketch read per query (array read + {base['store_b']} B) | {base['e_q']:.2f} |", "",
         "## Break-even: one-page queries per page written above which the sketch costs less", "",
         "| case | L = 1 | L = 2 |", "|---|---|---|"]
    cases = [("typical, 16-bit values", 0, 2), ("datasheet maximum, 16-bit values", 1, 2), ("typical, 32-bit values", 0, 4)]
    for lab, i, nb in cases:
        s = sketch_terms(i, nb)
        for path in ("asic", "mcu"):
            cells = []
            for Lk in (1, 2):
                gain = e_lb(Lk) - s["e_q"]
                cells.append(f"{s['skw_' + path] / gain:.3f}" if gain > 0 else "never")
            L.append(f"| {lab}, {'ASIC write path' if path == 'asic' else 'MCU firmware'} | " + " | ".join(cells) + " |")
    L += ["", "## Per node type (typical values, 16-bit sketch, ASIC write path unless noted)", "",
          "| node | pages written per day | raw page writes (J/day) | sketch, ASIC (J/day) | sketch, MCU (J/day) | "
          "break-even one-page queries per day, L = 2 (ASIC / MCU) |", "|---|---|---|---|---|---|"]
    for name, fs in B["node_fs_Hz"].items():
        nw = fs * 86400 / 2048
        gain = e_lb(2) - base["e_q"]
        L.append(f"| {name} | {nw:,.0f} | {nw * e_write_4kb(0) * 1e-6:.2f} | {nw * base['skw_asic'] * 1e-6:.3f} | "
                 f"{nw * base['skw_mcu'] * 1e-6:.2f} | {nw * base['skw_asic'] / gain:,.0f} / {nw * base['skw_mcu'] / gain:,.0f} |")
    L += ["", f"## Lifetime (battery {PRM['battery_J']:.0f} J, sleep {PRM['sleep_W'] * 1e6:.1f} uW, raw page writes "
          "included, sensing excluded; one-page queries)", "",
          "| node | queries per day | page-local (no extra) | lookback L = 2 | sketch, ASIC | sketch, MCU |", "|---|---|---|---|---|---|"]
    for name, fs in B["node_fs_Hz"].items():
        nw = fs * 86400 / 2048
        base_day = PRM["sleep_W"] * 86400 + nw * e_write_4kb(0) * 1e-6
        for q in B["queries_per_day"]:
            def life(extra_day):
                return f"{PRM['battery_J'] / (base_day + extra_day) / 365:.2f} y"
            L.append(f"| {name} | {q:,} | {life(0)} | {life(q * e_lb(2) * 1e-6)} | "
                     f"{life(nw * base['skw_asic'] * 1e-6 + q * base['e_q'] * 1e-6)} | "
                     f"{life(nw * base['skw_mcu'] * 1e-6 + q * base['e_q'] * 1e-6)} |")
    L += ["", "Notes: storage grows by "
          f"{100 * base['store_b'] / PAGE_B:.1f} % (16-bit) or {200 * base['store_b'] / PAGE_B:.1f} % (32-bit) of the raw "
          "log; the sketch serves only the 9 (Tb, Ts) pairs fixed at write time (16 values per pair plus 3 baselines), so "
          "a menu of every power-of-two pair would not fit in a page; the lookback cost is paid only by queried pages."]
    txt = "\n".join(L) + "\n"
    (ROOT / "results" / "X64b_write_vs_read.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
