#!/usr/bin/env python3
"""Board power measurement (R4, 2026-11-30): run hw/sw/power_loop.hex and timestamp its phases, then turn the USB
meter readings into energy per page.

Step 1, record (the board already has the bitstream; the BIOS prompt is up):

    python fw/tools/power_run.py record --port /dev/serial/by-id/usb-Digilent_...-if01-port0
        -> loads hw/sw/build/power_loop.hex with load_hex.py --run, prints every phase with the local time and
           writes results/board_v3/R4_power_phases.csv (rep, phase, name, t_start, t_end, pages, cycles)

    While it runs, read the meter once per phase (middle of the 30 s) or let the meter log to a file.

Step 2, analyse:

    python fw/tools/power_run.py analyse --meter results/board_v3/R4_power_meter.csv
        meter CSV columns: rep, phase, volts, milliamps (the mean reading of that phase)
        -> results/board_v3/R4_power.md: board power per phase, the increase over the idle phase of the same rep,
           and energy per page = increase x phase time / pages (mean and spread over the reps)

The board power includes the FPGA's static power, the DDR, the USB bridge and the regulators; only the increase
over idle is attributed to the work of the phase (core polling included). Energies are FPGA prototype numbers, not
the ASIC estimate of the letter.
"""

import argparse
import csv
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results" / "board_v3"
NAMES = {0: "idle", 1: "hw_pact", 2: "hw_rm", 3: "hw_rm_L2", 4: "fw_pact", 5: "hw_rm_rev", 6: "hw_rm_slots", 7: "poll"}
CPU_HZ = 50_000_000


def record(a):
    import serial
    hexf = Path(a.hex)
    print(f"loading {hexf} ...", flush=True)
    subprocess.run([sys.executable, str(ROOT / "fw" / "tools" / "load_hex.py"), "--port", a.port, str(hexf), "--run"],
                   check=True)
    s = serial.Serial(a.port, a.baud, timeout=1.0)
    rows, cur = [], {}
    t_end = time.time() + a.max_s
    buf = b""
    while time.time() < t_end:
        buf += s.read(256)
        while b"\n" in buf:
            line, buf = buf.split(b"\n", 1)
            txt = line.decode(errors="replace").strip()
            if not txt:
                continue
            now = time.time()
            print(f"{time.strftime('%H:%M:%S', time.localtime(now))}  {txt}", flush=True)
            m = re.match(r"POWER 0x([0-9a-f]+) 0x([0-9a-f]+) START", txt)
            if m:
                cur[(int(m.group(1), 16), int(m.group(2), 16))] = now
            m = re.match(r"POWER 0x([0-9a-f]+) 0x([0-9a-f]+) END 0x([0-9a-f]+) 0x([0-9a-f]+)", txt)
            if m:
                r, ph, pages, cyc = (int(v, 16) for v in m.groups())
                rows.append(dict(rep=r, phase=ph, name=NAMES.get(ph, "?"), t_start=cur.get((r, ph), float("nan")),
                                 t_end=now, pages=pages, cycles=cyc))
                write(rows)
            if txt.startswith("RESULT:"):
                write(rows)
                print(f"done: {len(rows)} phases -> {OUT / 'R4_power_phases.csv'}")
                return 0 if "PASS" in txt else 1
    print("timeout before RESULT")
    return 1


def write(rows):
    OUT.mkdir(exist_ok=True)
    with open(OUT / "R4_power_phases.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["rep", "phase", "name", "t_start", "t_end", "pages", "cycles"])
        w.writeheader()
        w.writerows(rows)


def analyse(a):
    import numpy as np
    import pandas as pd
    ph = pd.read_csv(OUT / "R4_power_phases.csv")
    me = pd.read_csv(a.meter)
    d = ph.merge(me, on=["rep", "phase"])
    d["mW"] = d.volts * d.milliamps
    idle = d[d.phase == 0].set_index("rep").mW
    d["dmW"] = d.mW - d.rep.map(idle)
    d["s"] = d.cycles / CPU_HZ
    d["uJ_per_page"] = np.where(d.pages > 0, d.dmW * 1e-3 * d.s / d.pages.clip(lower=1) * 1e6, np.nan)
    L = ["# R4: board power by phase (Arty A7-100T, USB meter; 2026-11-30)", "",
         "Board power = volts x milliamps at the USB input (whole board). Increase = phase minus the idle phase of the "
         "same repetition (core spinning). Energy per page = increase x phase time / pages answered. Mean (min-max) "
         "over the repetitions. FPGA prototype numbers; not the ASIC estimate.", "",
         "| phase | board mW | increase over idle (mW) | pages per s | uJ per page |", "|---|---|---|---|---|"]
    for p, g in d.groupby("phase"):
        pps = (g.pages / g.s).mean()
        e = g.uJ_per_page
        L.append(f"| {NAMES.get(p, p)} | {g.mW.mean():.0f} ({g.mW.min():.0f}-{g.mW.max():.0f}) | "
                 f"{g.dmW.mean():.1f} ({g.dmW.min():.1f}-{g.dmW.max():.1f}) | {pps:,.0f} | "
                 + (f"{e.mean():.2f} ({e.min():.2f}-{e.max():.2f})" if p != 0 else "-") + " |")
    (OUT / "R4_power.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    return 0


def xadc(a):
    """X54: per-phase supply power from the on-board sensors logged over JTAG (host/tools/xadc_log.tcl)."""
    import numpy as np
    import pandas as pd
    ph = pd.read_csv(a.phases or (OUT / "R4_power_phases.csv"))
    x = pd.read_csv(a.log)
    for c in x.columns[1:]:
        x[c] = x[c].map(lambda v: int(str(v), 16) >> 4)            # 12-bit results, MSB-justified
    x["t"] = x.t_ms / 1000.0
    x["i_core_A"] = x.vaux10_raw / 4096.0 / 0.5                     # 500 mV/A (reference manual 3.2)
    x["i_5v_A"] = x.vaux9_raw / 4096.0 / 0.25                       # 250 mV/A (3.1)
    x["v_5v"] = x.vaux1_raw / 4096.0 * 5.99                         # divider 5.99 (3.1)
    x["v_core"] = x.vccint_raw / 4096.0 * 3.0                       # on-chip VCCINT sensor, 3 V full scale
    rows = []
    for r in ph.itertuples():
        a0, a1 = r.t_start + a.trim, r.t_end - a.trim                 # drop the edges of each phase
        d = x[(x.t >= a0) & (x.t < a1)]
        if len(d) < 10:
            continue
        rows.append(dict(rep=r.rep, phase=r.phase, n=len(d), s=r.cycles / CPU_HZ, pages=r.pages,
                         core_mW=1e3 * (d.i_core_A * d.v_core).mean(), board_mW=1e3 * (d.i_5v_A * d.v_5v).mean(),
                         i_core_mA=1e3 * d.i_core_A.mean(), i_5v_mA=1e3 * d.i_5v_A.mean(), v_5v=d.v_5v.mean()))
    d = pd.DataFrame(rows)
    for k in ("core_mW", "board_mW"):
        idle = d[d.phase == a.base].set_index("rep")[k]
        d["d_" + k] = d[k] - d.rep.map(idle)
    d["uJ_core"] = np.where(d.pages > 0, d.d_core_mW * 1e-3 * d.s / d.pages.clip(lower=1) * 1e6, np.nan)
    d["uJ_board"] = np.where(d.pages > 0, d.d_board_mW * 1e-3 * d.s / d.pages.clip(lower=1) * 1e6, np.nan)
    sfx = (a.tag or "") + ("" if a.base == 0 else f"_base{a.base}")
    d.to_csv(OUT / f"X54_power_xadc{sfx}.csv", index=False)
    L = ["# X54: board power by phase from the on-board supply sensors (Arty A7-100T, XADC over JTAG; 2026-11-30)", "",
         "FPGA core = VCCINT current (10 mOhm, INA199A1, 500 mV/A) x on-chip VCCINT; board = 5 V input current (5 mOhm, "
         "250 mV/A) x 5 V input (divider 5.99); 256-sample XADC averaging, about 20 reads per second, the first and last "
         f"{a.trim:g} s of every phase dropped. Increase = phase minus the {NAMES.get(a.base, a.base)} phase of the same "
         "repetition (idle: core spinning on the cycle counter; poll: core reading the accelerator STATUS). Energy per page = increase x phase time / pages answered. Mean (min-max) over "
         "the repetitions. FPGA prototype numbers, not an ASIC estimate.", "",
         f"| phase | FPGA core mW | core increase over {NAMES.get(a.base, a.base)} (mW) | board mW | board increase (mW) | pages per s | "
         "core uJ per page | board uJ per page |", "|---|---|---|---|---|---|---|---|"]
    for p, g in d.groupby("phase"):
        pps = (g.pages / g.s).mean()

        def mm(v, f="{:.1f}"):
            return f"{f.format(v.mean())} ({f.format(v.min())}-{f.format(v.max())})"
        L.append(f"| {NAMES.get(p, p)} | {mm(g.core_mW)} | {mm(g.d_core_mW)} | {mm(g.board_mW, '{:.0f}')} | "
                 f"{mm(g.d_board_mW)} | {pps:,.0f} | " + (f"{mm(g.uJ_core, '{:.2f}')} | {mm(g.uJ_board, '{:.2f}')}" if g.pages.min() > 1 else "- | -") + " |")
    (OUT / f"X54_power_xadc{sfx}.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("record")
    r.add_argument("--port", required=True)
    r.add_argument("--baud", type=int, default=115200)
    r.add_argument("--hex", default=str(ROOT / "hw" / "sw" / "build" / "power_loop.hex"))
    r.add_argument("--max-s", type=float, default=600.0)
    n = sub.add_parser("analyse")
    n.add_argument("--meter", required=True)
    x = sub.add_parser("xadc")
    x.add_argument("--log", required=True, help="CSV from host/tools/xadc_log.tcl")
    x.add_argument("--trim", type=float, default=2.0, help="seconds dropped at each phase edge")
    x.add_argument("--base", type=int, default=0, help="baseline phase (0 idle, 7 poll)")
    x.add_argument("--phases", help="phase CSV (default results/board_v3/R4_power_phases.csv)")
    x.add_argument("--tag", help="suffix of the output names, e.g. b for the second run")
    a = ap.parse_args()
    return record(a) if a.cmd == "record" else analyse(a) if a.cmd == "analyse" else xadc(a)


if __name__ == "__main__":
    sys.exit(main())
