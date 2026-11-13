"""Host CLI (SPEC/parts/P6-host.md): load data, run detection, run experiments.

    cd host
    python -m isp.run load    --port COMx --set STAT
    python -m isp.run detect  --port COMx --set STAT --exec HW --mode ADAPTIVE --k 4 [--start 0 --npages 64]
    python -m isp.run exp E5  --port COMx            # writes results/E5_*.csv

`--port fake` uses the in-memory firmware emulation (host/tests/fake_device.py).
The fake device starts with empty flash, so `detect` and `exp` load the set first.

Timing: T_e2e from the host clock only (I1 6), T_dev from END cycles only
(01-conventions 6). HOST mode adds the PC detection time t_pc to T_e2e.
"""

import argparse
import csv
import importlib.util
import math
import sys
import time
from pathlib import Path

import numpy as np

from . import defs, evalm, golden, model, proto
from .gen import load_set

# P6 common CSV columns, exact order. Extra columns go after them.
COLUMNS = ["exp", "set", "exec", "mode", "k", "K", "tau", "start", "npages", "baud", "rep",
           "t_e2e_s", "t_dev_cycles", "t_tx_cycles", "t_pc_s", "bytes_rx", "n_events", "drop",
           "tp", "p_d", "precision", "f1", "p_fa_ev", "alpha", "bitexact"]
EXTRA = ["valid"]                         # 0 if drop > 0 (experiments.md: invalid row)
EXECS = ["HOST", "SW", "HW"]
STD_K = golden.STD_K                      # 2.0 .. 5.0 step 0.5
DEFAULT_REPS = 3
RESULTS = defs.RESULTS                    # --results; results/fake for --port fake


# ---------------------------------------------------------------- device

def open_device(port, baud, timeout=proto.DEFAULT_TIMEOUT, stopbits=1):
    if port is None:
        sys.exit("this command needs --port (COMx, /dev/ttyUSBx, or 'fake')")
    if port == "fake":
        path = defs.ROOT / "host/tests/fake_device.py"
        spec = importlib.util.spec_from_file_location("fake_device", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return proto.Device(mod.FakeDevice(baud=baud), timeout)
    if stopbits == 1:                       # keeps host/baseline/run2stop.py's patch working
        return proto.Device(proto.open_serial(port, baud), timeout)
    return proto.Device(proto.open_serial(port, baud, stopbits=stopbits), timeout)


def is_fake(dev):
    return type(dev.ser).__name__ == "FakeDevice"


def do_load(dev, set_name, quiet=False):
    """T6.2: PING, WRITE 4 KB per page, READ back and compare, SETCOEF."""
    x, h, _, _ = load_set(set_name)
    ver = dev.ping()
    if ver != defs.PROTO_VERSION:
        raise proto.ProtoError(f"PING version {ver:#x} != {defs.PROTO_VERSION:#x}")
    data = x.astype("<i2").tobytes()
    assert len(data) == defs.FLASH_BYTES
    t0 = time.perf_counter()
    for p in range(defs.FLASH_PAGES):
        off = p * defs.PAGE_BYTES
        page = data[off:off + defs.PAGE_BYTES]
        dev.write(off, page)
        back = dev.read(off, defs.PAGE_BYTES)
        if back != page:
            bad = next(i for i in range(len(page)) if page[i] != back[i])
            raise proto.ProtoError(f"verify failed: page {p}, byte {bad}")
    dev.setcoef(h)
    if not quiet:
        print(f"loaded {set_name}: {defs.FLASH_PAGES} pages written + verified, "
              f"coef set ({time.perf_counter() - t0:.1f} s)")


# ---------------------------------------------------------------- one run

class Vectors:
    """Cache of load_set results."""
    def __init__(self):
        self._c = {}

    def __call__(self, name):
        if name not in self._c:
            self._c[name] = load_set(name)
        return self._c[name]


def run_once(dev, vec, exp, set_name, exec_name, mode_name, k=None, tau=None,
             start=0, npages=64, baud=defs.UART_BAUD_DEFAULT, rep=1):
    """One DETECT. Returns (row dict, events list)."""
    x, h, truth, meta = vec(set_name)
    ex = proto.EXEC_BY_NAME[exec_name]
    mode = proto.MODE_BY_NAME[mode_name]
    if mode == defs.MODE_ADAPTIVE:
        K, tau = golden.k_to_K(k), None
    else:
        K, k = None, None
        tau = meta["tau_fixed"] if tau is None else tau
    ref = golden.detect_fast(x, h, mode, K=K, tau=tau, start_page=start, npages=npages)

    r = dev.detect(ex, mode, K or 0, tau or 0, start, npages)
    t_pc = 0.0
    if ex == defs.EXEC_HOST:
        t0 = time.perf_counter()               # PC detection time, counted in T_e2e (I1 6)
        xr = np.frombuffer(r.raw_bytes(), dtype="<i2")
        pc = golden.detect_fast(xr, h, mode, K=K, tau=tau, start_page=0, npages=npages)
        t_pc = time.perf_counter() - t0
        events, drop = pc.events, pc.drop
        s0, s1 = start * defs.PAGE_SAMPLES, (start + npages) * defs.PAGE_SAMPLES
        bitexact = np.array_equal(xr, x[s0:s1]) and events == ref.events
    else:
        events, drop = r.events, r.end["drop"]
        bitexact = events == ref.events and drop == ref.drop
    m = evalm.metrics(events, truth, start, npages, r.bytes_rx)
    row = dict(exp=exp, set=set_name, exec=exec_name, mode=mode_name,
               k="" if k is None else k, K="" if K is None else K,
               tau="" if tau is None else tau, start=start, npages=npages, baud=baud, rep=rep,
               t_e2e_s=r.t_e2e_s + t_pc, t_dev_cycles=r.end["t_dev"],
               t_tx_cycles=r.end["t_tx"], t_pc_s=t_pc, bytes_rx=r.bytes_rx,
               n_events=len(events), drop=drop, tp=m["tp"], p_d=m["p_d"],
               precision=m["precision"], f1=m["f1"], p_fa_ev=m["p_fa_ev"], alpha=m["alpha"],
               bitexact=int(bitexact), valid=int(drop == 0))
    return row, events


# ---------------------------------------------------------------- CSV

def fmt(v):
    if isinstance(v, float):
        return f"{v:.6g}" if abs(v) >= 1e-3 or v == 0 else f"{v:.6e}"
    return str(v)


class CsvOut:
    """Writes rows as they come, so a long experiment keeps partial results."""
    def __init__(self, path, columns=COLUMNS + EXTRA):
        self.path, self.columns = Path(path), columns
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.f = open(path, "w", newline="")
        self.w = csv.writer(self.f)
        self.w.writerow(columns)

    def add(self, row):
        self.w.writerow([fmt(row.get(c, "")) for c in self.columns])
        self.f.flush()

    def close(self):
        self.f.close()
        try:
            shown = self.path.resolve().relative_to(defs.ROOT)
        except ValueError:
            shown = self.path
        print(f"wrote {shown}")


def write_rows(path, rows, columns):
    out = CsvOut(path, columns)
    for r in rows:
        out.add(r)
    out.close()


def read_rows(path):
    with open(path, newline="") as f:
        return [{k: _num(v) for k, v in r.items()} for r in csv.DictReader(f)]


def _num(v):
    try:
        return int(v)
    except (TypeError, ValueError):
        try:
            return float(v)
        except (TypeError, ValueError):
            return v


def mean_of(rows, col):
    vals = [r[col] for r in rows if isinstance(r.get(col), (int, float))]
    return sum(vals) / len(vals) if vals else math.nan


def group(rows, keys):
    """Valid rows grouped by keys -> {key tuple: [rows]} (drop > 0 rows skipped)."""
    out = {}
    for r in rows:
        if r.get("valid", 1) == 0:
            continue
        out.setdefault(tuple(r[k] for k in keys), []).append(r)
    return out


def print_row(row):
    print(",".join(COLUMNS + EXTRA))
    print(",".join(fmt(row.get(c, "")) for c in COLUMNS + EXTRA))


# ---------------------------------------------------------------- experiments

def run_plan(dev, vec, exp, plan, reps, baud, out_path, load=True, on_row=None):
    """plan: list of dict(set, exec, mode, k, tau, npages). Loads each set once
    before its runs (data sets are grouped in plan order)."""
    out = CsvOut(out_path)
    rows, loaded = [], None
    try:
        for item in plan:
            if load and item["set"] != loaded:
                do_load(dev, item["set"])
                loaded = item["set"]
            for rep in range(1, reps + 1):
                row, events = run_once(dev, vec, exp, item["set"], item["exec"], item["mode"],
                                       item.get("k"), item.get("tau"), item.get("start", 0),
                                       item.get("npages", 64), baud, rep)
                out.add(row)
                rows.append(row)
                if on_row:
                    on_row(row, events)
                flag = "" if row["valid"] else "  INVALID (drop > 0)"
                print(f"{exp} {item['set']} {item['exec']:4s} {item['mode']:8s} "
                      f"k={row['k']!s:4s} tau={row['tau']!s:5s} npages={row['npages']:2d} "
                      f"rep {rep}: T_e2e {row['t_e2e_s']:.4f} s, {row['n_events']} ev, "
                      f"bitexact {row['bitexact']}{flag}")
    finally:
        out.close()
    return rows


def plan_modes(set_name, execs, k=4.0, fixed=True, npages=64):
    p = [dict(set=set_name, exec=e, mode="ADAPTIVE", k=k, npages=npages) for e in execs]
    if fixed:
        p += [dict(set=set_name, exec=e, mode="FIXED", npages=npages) for e in execs]
    return p


def speedup_table(rows, keys=("mode",)):
    """Mean T_e2e per (keys, exec) and speedup = T_HOST / T_mode."""
    g = group(rows, list(keys) + ["exec"])
    out = []
    for key, rs in sorted(g.items(), key=lambda kv: str(kv[0])):
        host = g.get(key[:-1] + ("HOST",))
        t = mean_of(rs, "t_e2e_s")
        th = mean_of(host, "t_e2e_s") if host else math.nan
        out.append(dict(zip(list(keys) + ["exec"], key), t_e2e_s=t, speedup=th / t,
                        n=len(rs)))
    return out


def summarize_e1(rows):
    """MS1 table from HOST and SW rows: B_L, R_D,SW, R_H, T_host, T_SW-ISP.
    Each number uses one clock only (01-conventions 6)."""
    g = group(rows, ["exec"])
    host, sw = g.get(("HOST",), []), g.get(("SW",), [])
    out = {}
    if host:
        S = host[0]["npages"] * defs.PAGE_BYTES
        out["T_host_s"] = mean_of(host, "t_e2e_s")
        out["t_pc_s"] = mean_of(host, "t_pc_s")
        # host clock: link time ~ T_e2e - t_pc (includes the small device read time)
        out["B_L_Bps"] = mean_of(host, "bytes_rx") / (out["T_host_s"] - out["t_pc_s"])
        out["R_H_Bps"] = S / out["t_pc_s"] if out["t_pc_s"] > 0 else math.nan
    if sw:
        S = sw[0]["npages"] * defs.PAGE_BYTES
        t_proc = (mean_of(sw, "t_dev_cycles") - mean_of(sw, "t_tx_cycles")) / defs.CPU_HZ
        out["T_sw_isp_s"] = mean_of(sw, "t_e2e_s")
        out["R_D_SW_Bps"] = S / t_proc if t_proc > 0 else math.nan
        out["c_sw_cycles_per_sample"] = t_proc * defs.CPU_HZ / (sw[0]["npages"] * defs.PAGE_SAMPLES)
    return out


def e1_files():
    return sorted(p for p in RESULTS.glob("E1_*.csv") if p.name != "E1_summary.csv")


def exp_E1(a, dev, vec):
    """MS1 baseline (T6.0). The T5.0 firmware on unmodified P03 speaks I1, so this
    command is the baseline script (Q2, Q9): `exp E1 --port ... --no-load --stopbits 2`
    runs STAT 8 pages, ADAPTIVE k=4, HOST and SW, and saves results/E1_i1fw.csv."""
    if dev is not None:
        run_plan(dev, vec, "E1", plan_modes("STAT", ["HOST", "SW"], 4.0, False, 8),
                 a.reps or DEFAULT_REPS, a.baud, RESULTS / "E1_i1fw.csv", not a.no_load)
    files = e1_files()
    if not files:
        print("no results/E1_*.csv yet: run `exp E1 --port ... --no-load --stopbits 2` "
              "with the T5.0 firmware (fw/baseline_sw)")
        return
    rows = [r for p in files for r in read_rows(p)]
    s = summarize_e1(rows)
    write_rows(RESULTS / "E1_summary.csv", [s], list(s))
    for k, v in s.items():
        print(f"  {k:24s} {v:.6g}")


def exp_E2(a, dev, vec):
    plan = [dict(set="STAT", exec=e, mode="ADAPTIVE", k=k, npages=a.npages or 64)
            for k in STD_K for e in ("HOST", "SW")]
    run_plan(dev, vec, "E2", plan, a.reps or DEFAULT_REPS, a.baud,
             RESULTS / "E2_time.csv", not a.no_load)


def exp_E3(a, dev, vec):
    """Bit-exact table: STAT, NONSTAT x I8 standard settings (+ drop vectors) x {SW, HW}."""
    plan = []
    for s in ("STAT", "NONSTAT"):
        for npg in golden.STD_NPAGES:
            for e in ("SW", "HW"):
                plan += [dict(set=s, exec=e, mode="ADAPTIVE", k=k, npages=npg) for k in STD_K]
                plan.append(dict(set=s, exec=e, mode="FIXED", npages=npg))
        for _, _, tau, st, npg in golden.EXTRA_SETTINGS:     # FIXED tau=0: drop path
            plan += [dict(set=s, exec=e, mode="FIXED", tau=tau, start=st, npages=npg)
                     for e in ("SW", "HW")]
    rows = run_plan(dev, vec, "E3", plan, a.reps or 1, a.baud,
                    RESULTS / "E3_bitexact.csv", not a.no_load)
    bad = [r for r in rows if not r["bitexact"]]
    print(f"E3: {len(rows) - len(bad)} / {len(rows)} runs bit-exact")
    for r in bad:
        print(f"  FAIL {r['set']} {r['exec']} {r['mode']} k={r['k']} tau={r['tau']} npages={r['npages']}")


def exp_E4(a, dev, vec):
    rows = run_plan(dev, vec, "E4", plan_modes("STAT", EXECS, 4.0, True, a.npages or 64),
                    a.reps or 5, a.baud, RESULTS / "E4_modes.csv", not a.no_load)
    for t in speedup_table(rows):
        print(f"  {t['mode']:8s} {t['exec']:4s} T_e2e {t['t_e2e_s']:.4f} s  speedup {t['speedup']:.2f}")


def exp_E5(a, dev, vec):
    plan = [dict(set="STAT", exec=e, mode="ADAPTIVE", k=k, npages=a.npages or 64)
            for k in STD_K for e in EXECS]
    run_plan(dev, vec, "E5", plan, a.reps or DEFAULT_REPS, a.baud,
             RESULTS / "E5_k_sweep.csv", not a.no_load)


def segments(meta, start=0, npages=64):
    """Runs of equal noise scale within the request: list of (first page j, npages, scale)."""
    sc = meta["noise_scale_per_page"][start:start + npages]
    out, j0 = [], 0
    for j in range(1, len(sc) + 1):
        if j == len(sc) or sc[j] != sc[j0]:
            out.append((j0, j - j0, sc[j0]))
            j0 = j
    return out


def segment_metrics(events, truth, meta, start, npages):
    """E6: metrics per noise segment. Events belong to the page they closed in."""
    out = []
    for g, (j0, n, scale) in enumerate(segments(meta, start, npages)):
        off = j0 * defs.PAGE_SAMPLES
        ev = [(j - j0, pos - off, pk) for j, pos, pk in events if j0 <= j < j0 + n]
        m = evalm.metrics(ev, truth, start + j0, n)
        out.append(dict(segment=g, first_page=j0, seg_pages=n, noise_scale=scale,
                        n_ev=m["n_ev"], m_out=m["m_out"], tp=m["tp"], p_d=m["p_d"],
                        p_fa_ev=m["p_fa_ev"], f1=m["f1"]))
    return out


SEG_COLUMNS = ["exp", "set", "exec", "mode", "k", "K", "tau", "rep", "valid", "segment",
               "first_page", "seg_pages", "noise_scale", "n_ev", "m_out", "tp", "p_d",
               "p_fa_ev", "f1"]


def exp_E6(a, dev, vec):
    _, _, truth, meta = vec("NONSTAT")
    seg = CsvOut(RESULTS / "E6_segments.csv", SEG_COLUMNS)

    def on_row(row, events):
        for s in segment_metrics(events, truth, meta, row["start"], row["npages"]):
            seg.add({**{c: row[c] for c in SEG_COLUMNS if c in row}, **s})
    try:
        run_plan(dev, vec, "E6", plan_modes("NONSTAT", ["HW"], 4.0, True, 64),
                 a.reps or DEFAULT_REPS, a.baud, RESULTS / "E6_nonstat.csv",
                 not a.no_load, on_row)
    finally:
        seg.close()


def exp_E7(a, dev, vec):
    """One baud per call: the baud is fixed by the bitstream (T4.8), so rerun with each
    working baud. Each call writes results/E7_baud<baud>.csv."""
    run_plan(dev, vec, "E7", plan_modes("STAT", EXECS, 4.0, False, a.npages or 64),
             a.reps or DEFAULT_REPS, a.baud, RESULTS / f"E7_baud{a.baud}.csv", not a.no_load)


def exp_E8(a, dev, vec):
    """Golden Model only (no board): N_EFF, G, C_CL(k)."""
    r = model.calibrate()
    rows = [dict(name="N_EFF", k="", value=f"{r['n_eff']:.3f}", runs="", n_seeds=r["n_seeds"]),
            dict(name="G", k="", value=f"{r['g']:.5f}", runs="", n_seeds=r["n_seeds"])]
    rows += [dict(name="C_CL", k=k, value=f"{v:.4f}", runs=r["runs"][k], n_seeds=r["n_seeds"])
             for k, v in r["c_cl"].items()]
    write_rows(RESULTS / "E8_calibration.csv", rows, ["name", "k", "value", "runs", "n_seeds"])
    print(f"N_EFF = {r['n_eff']:.1f}, G = {r['g']:.4f}, C_CL = "
          + ", ".join(f"{k}: {v:.2f}" for k, v in r["c_cl"].items()))
    print("(model.py keeps its fixed values; copy them there if they changed)")


def adaptivity_cost(rows):
    """E9: HW_ISP FIXED vs ADAPTIVE, per-page T_dev difference and its share of T_e2e."""
    g = group([r for r in rows if r["exec"] == "HW"], ["mode"])
    if ("FIXED",) not in g or ("ADAPTIVE",) not in g:
        return []
    out = {}
    for m in ("FIXED", "ADAPTIVE"):
        rs = g[(m,)]
        npg = rs[0]["npages"]
        proc = mean_of(rs, "t_dev_cycles") - mean_of(rs, "t_tx_cycles")
        out[m] = dict(mode=m, npages=npg, t_dev_cycles=mean_of(rs, "t_dev_cycles"),
                      t_proc_cycles=proc, t_proc_per_page_cycles=proc / npg,
                      t_e2e_s=mean_of(rs, "t_e2e_s"))
    d = out["ADAPTIVE"]["t_proc_per_page_cycles"] - out["FIXED"]["t_proc_per_page_cycles"]
    for m in out.values():
        # device clock / host clock are used separately: the cycle difference is converted
        # to seconds with CPU_HZ and then compared with the host-measured T_e2e
        m["delta_per_page_cycles"] = d
        m["delta_total_s"] = d * m["npages"] / defs.CPU_HZ
        m["delta_over_t_e2e"] = m["delta_total_s"] / m["t_e2e_s"]
    return list(out.values())


def exp_E9(a, dev, vec):
    if dev is not None:
        src = RESULTS / "E9_runs.csv"
        run_plan(dev, vec, "E9", plan_modes("STAT", ["HW"], 4.0, True, 64),
                 a.reps or 5, a.baud, src, not a.no_load)
    else:
        src = RESULTS / "E4_modes.csv"
        if not src.exists():
            sys.exit("E9 needs --port or an existing results/E4_modes.csv")
    t = adaptivity_cost(read_rows(src))
    if t:
        write_rows(RESULTS / "E9_adaptivity.csv", t, list(t[0]))
        for r in t:
            print(f"  {r['mode']:8s} T_proc/page {r['t_proc_per_page_cycles']:.0f} cyc, "
                  f"delta {r['delta_per_page_cycles']:.0f} cyc/page = "
                  f"{100 * r['delta_over_t_e2e']:.3f} % of T_e2e")


def stage_split(row):
    """E10: split END cycles into stages. tR and DMA from the definition (TR_CYCLES,
    PAGE_WORDS per pass), UART = t_tx, the rest = compute + firmware."""
    n = row["npages"]
    tr = n * defs.TR_CYCLES
    passes = 2 if row["mode"] == "ADAPTIVE" else 1
    dma = n * passes * defs.PAGE_WORDS if row["exec"] == "HW" else 0
    uart = row["t_tx_cycles"]
    rest = row["t_dev_cycles"] - uart - tr - dma
    return dict(exp="E10", exec=row["exec"], mode=row["mode"], npages=n, rep=row["rep"],
                t_dev_cycles=row["t_dev_cycles"], tR_cycles=tr, dma_cycles=dma,
                compute_fw_cycles=rest, uart_cycles=uart,
                source="tR, DMA from definition; UART = t_tx; rest = t_dev - others")


def exp_E10(a, dev, vec):
    rows = run_plan(dev, vec, "E10", plan_modes("STAT", ["SW", "HW"], 4.0, True, 64),
                    a.reps or DEFAULT_REPS, a.baud, RESULTS / "E10_runs.csv", not a.no_load)
    st = [stage_split(r) for r in rows if r["valid"]]
    if st:
        write_rows(RESULTS / "E10_breakdown.csv", st, list(st[0]))


EXPS = {f"E{i}": globals()[f"exp_E{i}"] for i in range(1, 11)}
NO_BOARD = {"E8"}                     # never needs a port
OPTIONAL_BOARD = {"E1", "E9"}         # summarise existing CSVs without a port


# ---------------------------------------------------------------- CLI

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["load", "detect", "exp"])
    ap.add_argument("exp_id", nargs="?", help="E1 .. E10 (for exp)")
    ap.add_argument("--port", help="serial port, or 'fake' for the emulated device")
    ap.add_argument("--set", default="STAT", choices=["STAT", "NONSTAT"])
    ap.add_argument("--exec", dest="exec_", default="HW", choices=EXECS)
    ap.add_argument("--mode", default="ADAPTIVE", choices=list(proto.MODE_BY_NAME))
    ap.add_argument("--k", type=float, default=4.0)
    ap.add_argument("--tau", type=int, help="FIXED tau (default: meta.json tau_fixed)")
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--npages", type=int, help="pages (detect default 64; exp: override)")
    ap.add_argument("--baud", type=int, default=defs.UART_BAUD_DEFAULT)
    ap.add_argument("--stopbits", type=int, default=1, choices=[1, 2],
                    help="PC -> board stop bits: 2 only for the unchanged P03 board (MS1, Q9)")
    ap.add_argument("--reps", type=int, help="repetitions (detect 1, exp 3, E4/E9 5, E3 1)")
    ap.add_argument("--timeout", type=float, default=proto.DEFAULT_TIMEOUT,
                    help="max seconds to wait for one frame")
    ap.add_argument("--no-load", action="store_true",
                    help="exp: skip loading the set (flash already holds it)")
    ap.add_argument("--out", help="detect: also write the rows to this CSV")
    ap.add_argument("--results", help="output folder (default results/, results/fake with --port fake)")
    a = ap.parse_args(argv)
    global RESULTS
    RESULTS = Path(a.results) if a.results else \
        (defs.RESULTS / "fake" if a.port == "fake" else defs.RESULTS)
    vec = Vectors()

    if a.cmd == "exp":
        if a.exp_id not in EXPS:
            ap.error(f"exp needs one of {', '.join(EXPS)}")
        need = a.exp_id not in NO_BOARD and not (a.exp_id in OPTIONAL_BOARD and a.port is None)
        dev = open_device(a.port, a.baud, a.timeout, a.stopbits) if need else None
        if dev is not None and is_fake(dev):
            a.no_load = False                 # fresh fake flash: always load
        EXPS[a.exp_id](a, dev, vec)
        return

    dev = open_device(a.port, a.baud, a.timeout, a.stopbits)
    if a.cmd == "load":
        do_load(dev, a.set)
        return

    if is_fake(dev):
        do_load(dev, a.set, quiet=True)       # the fake device has no persistent flash
    npages = a.npages or 64
    out = CsvOut(a.out) if a.out else None
    for rep in range(1, (a.reps or 1) + 1):
        row, _ = run_once(dev, vec, "detect", a.set, a.exec_, a.mode, a.k, a.tau,
                          a.start, npages, a.baud, rep)
        print_row(row)
        if out:
            out.add(row)
        if not row["bitexact"]:
            print("# NOT bit-exact vs Golden", file=sys.stderr)
        if not row["valid"]:
            print("# drop > 0: row is invalid", file=sys.stderr)
    if out:
        out.close()


if __name__ == "__main__":
    main()
