"""X136 (SPEC/experiments.md X136, fixed before running): read-bound reference deployment C2 on the FPGA.

Powdermill AudioMoth record (X131 acoustic preprocessing), lookups at analyst boxes, programmable stagger (02-algorithm
3.6.4) on the board's three state slots; checks against the fixed-point reference (page warm-up W(k) = k - c(k)) and
the fixed-point streaming trigger (one run over the 30-min unit), reads, t_dev, flash energy, link share.

    cd host && python3 -P exp2/x136.py --port /dev/serial/by-id/...-if01-port0     # -> results/X136_c2_board.md
    cd host && python3 -P exp2/x136.py --selftest                                   # reference checks, no board
"""
import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))

import argparse
import csv
import glob
import json
import math
import time
from datetime import datetime

import numpy as np
from numba import njit
from scipy.io import wavfile
from scipy.signal import firwin

import core  # noqa: E402
import pairing  # noqa: E402
import x26  # noqa: E402
from x13 import ROOT  # noqa: E402
from isp import defs, golden  # noqa: E402

P = defs.PAGE_SAMPLES
F = defs.RM_FRAC_BITS
NPG = defs.FLASH_PAGES
D = ROOT / "host" / "realdata" / "x131_acoustic" / "x"
OUT = ROOT / "results" / "X136_rows.jsonl"
RECS = {"Recording_1": "05:32", "Recording_2": "05:32", "Recording_4": "06:19"}   # README start times (EDT)
TB, TSS, KS = 128, (512, 2048, 8192), (3.0, 4.5)
NBOX, SEED, PAD, QMAX = 20, 136, 0.25, 32
EPJ = (9.7e-6, 31e-6)          # flash read energy per 4 KiB page (J), cost section
BUDGET = 74.0                  # daily energy budget (J)
LINK_BPS, SBD, DIAL = 2400, 72, 4e6


EPS = 0.05


def lstar(Ts):
    return math.ceil(Ts / P * math.log(1.0 / EPS))


def stride(L):
    return max(1, math.ceil(L / (defs.RM_SLOTS - 1)))


def cpage(k, L, st):
    """02-algorithm 3.6.4: start page of page k's run (st = 1: 3.6.2, W = L)."""
    if st == 1:
        return max(0, k - L)
    return st * ((k - L) // st) if k >= L else 0


def tau_field(Ts, L, st):
    sh = lambda v: int(round(math.log2(v)))
    f = sh(TB) | (sh(Ts) << defs.RM_TAU_SS_LSB) | (L << defs.RM_TAU_L_LSB)
    return f | ((st << defs.RM_TAU_ST_LSB) if st >= 2 else 0)


def to16(x):
    s = 32767.0 / max(1e-30, np.abs(x).max())
    s = 2.0 ** math.floor(math.log2(s))
    return np.clip(np.rint(x * s), -32768, 32767).astype(np.int64)


# ------------------------------------------------------------------ fixed-point references

def ref_lookback(x, h, K, Ts, Wmap, start, q):
    """Pages start..start+q-1 of chunk x (64 pages), page k answered with warm-up Wmap[k] (start from page k - W's
    statistics, filter history from the page before): golden 3.6.1 lookback per distinct W (W may exceed RM_L_MAX)."""
    sb, ss = int(round(math.log2(TB))), int(round(math.log2(Ts)))
    ev = []
    orig = golden.rm_fields
    try:
        for W in sorted(set(Wmap[k] for k in range(start, start + q))):
            golden.rm_fields = lambda tau, W=W: (sb, ss, W)
            tau = sb | (ss << defs.RM_TAU_SS_LSB) | (1 << defs.RM_TAU_L_LSB)
            r = golden.detect_fast(x, h, defs.MODE_RUNNING, K=K, tau=tau, start_page=start, npages=q, history=True)
            ev += [e for e in r.events if Wmap[start + e[0]] == W]
    finally:
        golden.rm_fields = orig
    return sorted(ev)


@njit(cache=True)
def _stream_states(y, sb, ss, sh, plog):
    n = len(y) // (1 << plog)
    Pn = 1 << plog
    Bs = np.empty(n, np.int64)
    Ss = np.empty(n, np.int64)
    Sy = 0
    for i in range(Pn):
        Sy += y[i]
    m = Sy >> plog
    S1 = 0
    for i in range(Pn):
        S1 += abs(y[i] - m)
    Bm = Sy << sh
    Sd = S1 << sh
    for k in range(n):
        Bs[k] = Bm
        Ss[k] = Sd
        for i in range(k * Pn, (k + 1) * Pn):
            Bm = Bm + (((y[i] << 16) - Bm) >> sb)
            dd = abs(y[i] - (Bm >> 16))
            Sd = Sd + (((dd << 16) - Sd) >> ss)
    return Bs, Ss


def ref_stream(yu, states, K, Ts, start, q):
    """Streaming fixed-point answer of unit pages start..start+q-1 (one run from unit page 0): every page continues
    from the streaming state at its start; events as golden.detect_fast (page-scoped)."""
    sb, ss = int(round(math.log2(TB))), int(round(math.log2(Ts)))
    Bs, Ss = states
    yp = yu[start * P:(start + q) * P].reshape(q, P)
    Bm, Sd = Bs[start:start + q].copy(), Ss[start:start + q].copy()
    d = np.empty_like(yp)
    th = np.empty_like(yp)
    for i in range(P):
        Bm = Bm + (((yp[:, i] << F) - Bm) >> sb)
        d[:, i] = yp[:, i] - (Bm >> F)
        Sd = Sd + (((np.abs(d[:, i]) << F) - Sd) >> ss)
        th[:, i] = (K * (Sd >> 8)) >> 16
    orig_f, orig_lb = golden.rm_fields, golden._running_lookback_fast
    try:
        golden.rm_fields = lambda tau: (sb, ss, 1)
        golden._running_lookback_fast = lambda *a: (d.reshape(-1), th.reshape(-1), [0] * q, [0] * q, [{}] * q)
        dummy = np.zeros(NPG * P, np.int64)
        r = golden.detect_fast(dummy, [0] * (defs.NTAPS - 1) + [1], defs.MODE_RUNNING, K=K, tau=1 << defs.RM_TAU_L_LSB,
                               start_page=0, npages=q, history=True)
    finally:
        golden.rm_fields, golden._running_lookback_fast = orig_f, orig_lb
    return sorted(r.events)


def pairs1(a, b, tol):
    return pairing.pairs(a, b, tol)


def match(a, b, tol):
    a, b = np.sort(np.asarray(a, np.int64)), np.sort(np.asarray(b, np.int64))
    if len(a) == 0 or len(b) == 0:
        return 0
    i = np.clip(np.searchsorted(b, a), 1, len(b) - 1)
    dd = np.minimum(np.abs(b[i - 1] - a), np.abs(b[i] - a)) if len(b) > 1 else np.abs(b[0] - a)
    return int((dd <= tol).sum())


# ------------------------------------------------------------------ data

def recording(rec):
    wavs = sorted(glob.glob(str(D / "**" / f"{rec}_Segment_*.[wW][aA][vV]"), recursive=True),
                  key=lambda w: int(_p.Path(w).stem.split("_")[-1]))
    anns = sorted(glob.glob(str(D / "**" / "*.txt"), recursive=True))
    xs, boxes, off, fs0 = [], [], 0, None
    for w in wavs:
        fs, x = wavfile.read(w)
        fs0 = fs0 or fs
        x = (x if x.ndim == 1 else x[:, 0]).astype(np.float32)
        stem = _p.Path(w).stem
        for a in anns:
            if stem in _p.Path(a).name:
                with open(a, newline="", encoding="utf-8", errors="replace") as fh:
                    for r in csv.DictReader(fh, delimiter="\t"):
                        try:
                            boxes.append((off + int(float(r["Begin Time (s)"]) * fs), off + int(float(r["End Time (s)"]) * fs)))
                        except (KeyError, ValueError):
                            continue
        xs.append(x); off += len(x)
    return np.concatenate(xs), sorted(set(boxes)), int(fs0)


def lookups(rec, x, boxes, fs):
    U = 30 * 60 * fs
    rng = np.random.default_rng(SEED)
    ok = [b for b in boxes if (b[0] // U) == (b[1] // U) and (b[0] // U + 1) * U <= len(x)]
    pick = [ok[i] for i in sorted(rng.choice(len(ok), size=min(NBOX, len(ok)), replace=False))]
    out = []
    for b0, b1 in pick:
        u = b0 // U
        a, b = max(0, b0 - int(PAD * fs) - u * U), min(U - 1, b1 + int(PAD * fs) - u * U)
        s, e = a // P, b // P
        out.append(dict(rec=rec, unit=int(u), box=(int(b0), int(b1)), start=int(s), q=int(min(e - s + 1, QMAX))))
    return out


def unit_signal(x, u, fs, h):
    U = 30 * 60 * fs
    seg = x[u * U:(u + 1) * U]
    xi = to16(seg.astype(np.float64) - float(seg.mean(dtype=np.float64)))
    n = len(xi) // P
    return xi[:n * P], golden.filter_y(xi[:n * P], h, 0, n)


# ------------------------------------------------------------------ run

def chunk_of(xi, start, L, st, npg=NPG):
    c = cpage(start, L, st)
    A = max(0, c - st) if st >= 2 else max(0, start - L - 1)
    ch = np.zeros(npg * P, np.int64)
    m = min(npg * P, len(xi) - A * P)
    ch[:m] = xi[A * P:A * P + m]
    return A, ch


def selftest():
    """(1) streaming reference == golden lookback with W = k (start at page 0) for k <= RM_L_MAX;
       (2) the chunk shift preserves c(k) (A is a multiple of st)."""
    rec = "Recording_2"
    x, boxes, fs = recording(rec)
    h = x26.q15(firwin(16, [640.0, 8000.0], pass_zero=False, fs=fs), safe=True)
    xi, yu = unit_signal(x, 0, fs, h)
    K = golden.k_to_K(KS[1])
    for Ts in TSS:
        st_ = _stream_states(yu, int(round(math.log2(TB))), int(round(math.log2(Ts))), F - defs.PAGE_SAMPLES_LOG2, defs.PAGE_SAMPLES_LOG2)
        ok = 0
        for k in range(1, 16):
            a = ref_stream(yu, st_, K, Ts, k, 1)
            b = ref_lookback(xi[:NPG * P], h, K, Ts, {k: k}, k, 1)
            ok += a == b
        print(f"selftest Ts={Ts}: stream == lookback(W=k) on {ok}/15 pages")
        assert ok == 15
    for L, st in ((3, 2), (12, 6)):
        for start in range(L, 200):
            A, _ = chunk_of(np.zeros(300 * P), start, L, st)
            for k in range(start, start + 10):
                assert cpage(k, L, st) - A == cpage(k - A, L, st), (L, st, start, k)
    print("selftest: chunk shift preserves c(k)")


def run(port):
    from isp.run import open_device
    dev = open_device(port, defs.UART_BAUD_DEFAULT, timeout=10.0)
    assert dev.ping() == defs.PROTO_VERSION
    done = set()
    if OUT.exists():
        done = {(r["rec"], r["box"][0], r["Ts"]) for r in map(json.loads, open(OUT))}
    t0 = time.time()
    for rec in RECS:
        x, boxes, fs = recording(rec)
        h = x26.q15(firwin(16, [640.0, 8000.0], pass_zero=False, fs=fs), safe=True)
        dev.setcoef([int(v) for v in h])
        lk = lookups(rec, x, boxes, fs)
        for u in sorted(set(l["unit"] for l in lk)):
            xi, yu = unit_signal(x, u, fs, h)
            for Ts in TSS:
                L, st = lstar(Ts), stride(lstar(Ts))
                states = None
                board = L <= defs.RM_L_MAX                       # X136c: L above the tau field -> reference only
                f = tau_field(Ts, L, st) if board else None
                for l in [l for l in lk if l["unit"] == u]:
                    if (rec, l["box"][0], Ts) in done:
                        continue
                    if states is None:
                        states = _stream_states(yu, int(round(math.log2(TB))), int(round(math.log2(Ts))),
                                                F - defs.PAGE_SAMPLES_LOG2, defs.PAGE_SAMPLES_LOG2)
                    s, q = l["start"], l["q"]
                    npg = NPG if board else 2 * NPG                  # reference-only rows: a longer chunk (no flash limit)
                    defs.FLASH_PAGES = npg                           # golden's range check (restored below)
                    A, ch = chunk_of(xi, s, L, st, npg)
                    sl = s - A
                    need = sl + q + 1
                    assert need <= npg and (s + q + 1) * P <= len(xi)
                    raw = ch.astype("<i2").tobytes()
                    for pg in range(need if board else 0):
                        dev.write(pg * defs.PAGE_BYTES, raw[pg * defs.PAGE_BYTES:(pg + 1) * defs.PAGE_BYTES])
                    Wmap = {k: k - (cpage(k + A, L, st) - A) for k in range(sl, sl + q + 1)}
                    for kk in KS:
                        K = golden.k_to_K(kk)
                        res = []
                        for dj in (0, 1):                                    # second request: one page later
                            ref = ref_lookback(ch, h, K, Ts, Wmap, sl + dj, q)
                            if board:
                                r = dev.detect(defs.EXEC_HW_ISP, defs.MODE_RUNNING, K=K, tau=f, start_page=sl + dj, npages=q,
                                               history=True)
                                res.append((sorted(r.events), ref, r.end))
                            else:
                                res.append((ref, ref, dict(t_dev=-1, t_tx=0, drop=0)))
                        (e1, r1, end1), (e2, r2, end2) = res
                        shared = all(sorted((p - P, k) for j, p, k in e1 if j == jj + 1) == sorted((p, k) for j, p, k in e2 if j == jj)
                                     for jj in range(q - 1))
                        stream = ref_stream(yu, states, K, Ts, s, q)
                        pos_b = [p for _, p, _ in e1]
                        pos_s = [p for _, p, _ in stream]
                        reads = q + (s - cpage(s, L, st)) + (1 if cpage(s, L, st) > 0 else 0)
                        t_unit = u * 30 * 60 * fs + s * P                     # samples since the recording started
                        hh, mm = map(int, RECS[rec].split(":"))
                        since_mid = int((hh * 3600 + mm * 60) * fs) + t_unit
                        row = dict(rec=rec, unit=u, box=l["box"], k=kk, Ts=Ts, board=int(board), eps=EPS, L=L, st=st, start=s, q=q, A=A,
                                   bitexact=int(e1 == r1), bitexact2=int(e2 == r2), shared=int(shared),
                                   n_board=len(e1), n_stream=len(stream), m_stream=match(pos_b, pos_s, int(0.1 * fs)),
                                   reads=reads, t_dev=end1["t_dev"], t_dev2=end2["t_dev"], drop=end1["drop"],
                                   n_start=sum(1 for k in range(cpage(s, L, st), s + q) if (st == 1 or k % st == 0)),
                                   reads_file=(t_unit // P) + q, reads_mid=(since_mid // P) + q,
                                   ans_bytes=core.nbytes(pos_b, q * P), fs=fs,
                                   t_tx=end1["t_tx"], p_stream=pairs1(pos_b, pos_s, int(0.1 * fs)),
                                   pos_b=[int(v) for v in pos_b], pos_s=[int(v) for v in pos_s])
                        with open(OUT, "a") as fh:
                            fh.write(json.dumps(row) + "\n")
                        print(f"{rec} u{u} k={kk} Ts={Ts} s={s} q={q}: exact {row['bitexact']}/{row['bitexact2']} shared {row['shared']} "
                              f"ev {len(e1)}/{len(stream)} reads {reads} t_dev {end1['t_dev']} ({time.time() - t0:.0f} s)", flush=True)
                    defs.FLASH_PAGES = NPG
    report()


def report():
    import pandas as pd
    df = pd.DataFrame([json.loads(l) for l in open(OUT)])
    df["boxk"] = df.box.map(str)
    df = df.drop_duplicates(["rec", "boxk", "Ts", "k"], keep="last")
    # P4 t_dev model (fixed with the rule): t_dev = a + b * reads + c * (start pages) + d * events, least squares
    X = np.c_[np.ones(len(df)), df.reads, df.n_start, df.n_board]
    coef, *_ = np.linalg.lstsq(X, df.t_dev.astype(float), rcond=None)
    pred = X @ coef
    dev_ = np.abs(df.t_dev - pred) / df.t_dev
    df["e_sched_hi"] = df.reads * EPJ[1]
    df["e_file_lo"] = df.reads_file * EPJ[0]
    df["e_mid_lo"] = df.reads_mid * EPJ[0]
    df["lim"] = df.q + df.L + df.st + 1
    raw_bytes = df.q * defs.PAGE_BYTES
    Lr = ["# X136: read-bound reference deployment C2 on the FPGA (AudioMoth lookups, programmable stagger) "
          f"({datetime.now():%Y-%m-%d %H:%M}, registered)", "",
          "Arty A7-100T, v4 bitstream (SRAM), flash emulator; firmware dispatch of 02-algorithm 3.6.4 (tau bits [23:20] = st). "
          f"Powdermill AudioMoth (44.1 kHz files), {df.groupby(['rec', 'boxk']).ngroups} analyst-box lookups, Tb = {TB}, k = {KS}, "
          "m = 3 slots. Reference: fixed-point model with page warm-up W(k) = k - c(k); streaming: one fixed-point run over the "
          "30-min unit. Energy: flash 9.7-31 uJ per page, budget 74 J/day; link 2.4 kbit/s, SBD 72 B/day, dial-up 4 MB/day.", "",
          "| k | Ts | L | st | lookups | bit-exact (req 1 / req 2) | shared pages agree | board / stream events | J vs streaming | "
          "reads max - (q+L+st+1) | median reads | median t_dev (cycles) | sched. energy median (uJ, 31 uJ/page) | "
          "file-restart median (% budget, 9.7 uJ) | midnight median (% budget, 9.7 uJ) |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    dec = {}
    for (kk, Ts), g in df.groupby(["k", "Ts"]):
        J = g.m_stream.sum() / max(1, g.n_board.sum() + g.n_stream.sum() - g.m_stream.sum())
        dec[(kk, Ts)] = J
        Lr.append(f"| {kk} | {Ts} | {g.L.iloc[0]} | {g.st.iloc[0]} | {len(g)} | {g.bitexact.sum()}/{g.bitexact2.sum()} | {g.shared.sum()}/{len(g)} | "
                  f"{g.n_board.sum()}/{g.n_stream.sum()} | {J:.4f} | {int((g.reads - g.lim).max())} | {g.reads.median():.0f} | "
                  f"{g.t_dev.median():,.0f} | {1e6 * g.e_sched_hi.median():.0f} | {100 * g.e_file_lo.median() / BUDGET:.2f} | "
                  f"{100 * g.e_mid_lo.median() / BUDGET:.1f} |")
    p1 = bool((df.bitexact == 1).all() and (df.bitexact2 == 1).all())
    p2 = bool((df.shared == 1).all())
    p3 = all(v >= 0.99 for (kk, _), v in dec.items() if kk == KS[0])
    p4a = bool((df.reads <= df.lim).all())
    p4b = bool((dev_ <= 0.10).all())
    p5 = bool(df.e_sched_hi.median() <= 1e-4 * BUDGET and df.e_file_lo.median() >= 0.01 * BUDGET)
    tlink = 8 * df.ans_bytes / LINK_BPS
    p6 = bool(df.ans_bytes.median() <= 0.01 * DIAL and tlink.median() <= 60 and
              ((raw_bytes.median() > 0.01 * DIAL) or (8 * raw_bytes.median() / LINK_BPS > 60)))
    Lr += ["", f"t_dev model (least squares, fixed with the rule): {coef[0]:,.0f} + {coef[1]:,.0f} x reads + {coef[2]:,.0f} x start pages + "
           f"{coef[3]:,.0f} x events cycles; largest relative deviation {100 * dev_.max():.1f} %.",
           f"Link: answer median {df.ans_bytes.median():,.0f} B ({tlink.median():.1f} s at 2.4 kbit/s, {100 * df.ans_bytes.median() / DIAL:.3f} % of "
           f"dial-up, {df.ans_bytes.median() / SBD:.0f}x the SBD day); raw window median {raw_bytes.median():,.0f} B "
           f"({8 * raw_bytes.median() / LINK_BPS:.0f} s, {100 * raw_bytes.median() / DIAL:.2f} % of dial-up).", "",
           "## Decisions (fixed before running)", "",
           f"- P1 (board = reference on every request): **{'supported' if p1 else 'not supported'}**",
           f"- P2 (shared pages of the two requests agree): **{'supported' if p2 else 'not supported'}**",
           f"- P3 (J vs streaming >= 0.99 per Ts): {', '.join(f'k {k[0]} Ts {k[1]}: {v:.4f}' for k, v in dec.items())} (judged on k = {KS[0]}) -> **{'supported' if p3 else 'not supported'}**",
           f"- P4 (reads <= q + L + st (+1 history) on every lookup; t_dev within 10 % of the linear model): reads "
           f"{'yes' if p4a else 'no'}, t_dev {'yes' if p4b else 'no'} -> **{'supported' if p4a and p4b else 'not supported'}**",
           f"- P5 (median energy: schedule <= 0.01 % of 74 J at 31 uJ; file-unit restart >= 1 % at 9.7 uJ): **{'supported' if p5 else 'not supported'}**",
           f"- P6 (answer <= 1 % of dial-up and <= 60 s at 2.4 kbit/s; raw window above one of them): **{'supported' if p6 else 'not supported'}**"]
    txt = "\n".join(Lr) + "\n"
    (ROOT / "results" / "X136_c2_board.md").write_text(txt)
    print(txt)


def report_b():
    """X136b decisions (SPEC/experiments.md X136b, fixed before the rerun)."""
    import pandas as pd
    df = pd.DataFrame([json.loads(l) for l in open(OUT)])
    df["boxk"] = df.box.map(str)
    df = df.drop_duplicates(["rec", "boxk", "Ts", "k"], keep="last")
    df["comp"] = df.t_dev - df.t_tx
    X = np.c_[np.ones(len(df)), df.reads, df.n_start]
    coef, *_ = np.linalg.lstsq(X, df.comp.astype(float), rcond=None)
    dev_ = np.abs(df.comp - X @ coef) / df.comp
    df["lim"] = df.q + df.L + df.st + 1
    df["R_mid"] = df.reads_mid / df.reads
    df["R_file"] = df.reads_file / df.reads
    Lr = [f"# X136b: C2 rerun on the board with transmit time and event positions ({datetime.now():%Y-%m-%d %H:%M}, registered)", "",
          "Same lookups and settings as X136. J = one-to-one pairs (0.1 s) / union. Compute cycles = t_dev - t_tx (END, I1 6). "
          "R = restart reads / schedule reads (file unit: from the recording start; midnight: from 00:00, continuous recording assumed).", "",
          "| k | Ts | L | st | lookups | bit-exact (req 1 / 2) | shared agree | events board / stream | J one-to-one | median reads | median compute cycles | median t_tx share | R midnight min / median | R file median |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    dec = {}
    for (kk, Ts), g in df.groupby(["k", "Ts"]):
        J = g.p_stream.sum() / max(1, g.n_board.sum() + g.n_stream.sum() - g.p_stream.sum())
        dec[(kk, Ts)] = J
        Lr.append(f"| {kk} | {Ts} | {g.L.iloc[0]} | {g.st.iloc[0]} | {len(g)} | {g.bitexact.sum()}/{g.bitexact2.sum()} | {g.shared.sum()}/{len(g)} | "
                  f"{g.n_board.sum()}/{g.n_stream.sum()} | {J:.4f} | {g.reads.median():.0f} | {g.comp.median():,.0f} | "
                  f"{(g.t_tx / g.t_dev).median():.2f} | {g.R_mid.min():,.0f} / {g.R_mid.median():,.0f} | {g.R_file.median():,.0f} |")
    p1 = bool((df.bitexact == 1).all() and (df.bitexact2 == 1).all())
    p2 = bool((df.shared == 1).all())
    p3 = all(v >= 0.99 for (kk, _), v in dec.items() if kk == KS[0])
    p4 = bool((dev_ <= 0.10).all()) and bool((df.reads <= df.lim).all())
    p5 = bool((df.R_mid >= 100).all() and df.R_file.median() >= 10)
    Lr += ["", f"Compute model: {coef[0]:,.0f} + {coef[1]:,.0f} x reads + {coef[2]:,.0f} x start pages cycles; largest relative deviation "
           f"{100 * dev_.max():.1f} % (median {100 * dev_.median():.1f} %). Per read at 50 MHz: {coef[1] / 50:.0f} us.",
           f"Energy per lookup (median): schedule {1e3 * df.reads.median() * EPJ[0]:.2f}-{1e3 * df.reads.median() * EPJ[1]:.2f} mJ; midnight restart "
           f"{df.reads_mid.median() * EPJ[0]:.1f}-{df.reads_mid.median() * EPJ[1]:.1f} J ({100 * df.reads_mid.median() * EPJ[0] / BUDGET:.1f}-"
           f"{100 * df.reads_mid.median() * EPJ[1] / BUDGET:.1f} % of 74 J); file-unit restart {df.reads_file.median() * EPJ[0]:.2f}-"
           f"{df.reads_file.median() * EPJ[1]:.2f} J.", "", "## Decisions (fixed before the rerun)", "",
           f"- P1' (board = reference on every request): **{'supported' if p1 else 'not supported'}**",
           f"- P2' (shared pages agree): **{'supported' if p2 else 'not supported'}**",
           f"- P3' (one-to-one J >= 0.99 at k = {KS[0]} per Ts): {', '.join(f'k {a} Ts {b}: {v:.4f}' for (a, b), v in dec.items())} -> **{'supported' if p3 else 'not supported'}**",
           f"- P4' (compute cycles within 10 % of a + b reads + c start pages on every lookup; reads <= q + L + st + 1): **{'supported' if p4 else 'not supported'}**",
           f"- P5' (R midnight >= 100 on every lookup; R file median >= 10): min {df.R_mid.min():.0f}, median {df.R_file.median():.0f} -> **{'supported' if p5 else 'not supported'}**"]
    txt = "\n".join(Lr) + "\n"
    (ROOT / "results" / "X136b_c2_board.md").write_text(txt)
    print(txt)


def report_c():
    """X136c decisions (SPEC/experiments.md X136c)."""
    import pandas as pd
    df = pd.DataFrame([json.loads(l) for l in open(OUT)])
    df["boxk"] = df.box.map(str)
    df = df.drop_duplicates(["rec", "boxk", "Ts", "k"], keep="last")
    df["lim"] = df.q + df.L + df.st + 1
    Lr = [f"# X136c: C2 lookups with residual eps = {EPS} ({datetime.now():%Y-%m-%d %H:%M}, registered)", "",
          "Same lookups as X136/X136b. L = ceil((Ts/P) ln(1/eps)), st = ceil(L/2). Rows with L > 15 (the tau field) are computed "
          "with the reference model only. J = one-to-one pairs (0.1 s) / union against the fixed-point streaming run.", "",
          "| k | Ts | L | st | on board | lookups | bit-exact (board rows) | shared agree | events / stream | J one-to-one | median reads | max reads - limit |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    dec = {}
    for (kk, Ts), g in df.groupby(["k", "Ts"]):
        J = g.p_stream.sum() / max(1, g.n_board.sum() + g.n_stream.sum() - g.p_stream.sum())
        dec[(kk, Ts)] = J
        gb = g[g.board == 1]
        Lr.append(f"| {kk} | {Ts} | {g.L.iloc[0]} | {g.st.iloc[0]} | {'yes' if len(gb) else 'no'} | {len(g)} | "
                  f"{(gb.bitexact & gb.bitexact2).sum() if len(gb) else '-'}{'/' + str(len(gb)) if len(gb) else ''} | {g.shared.sum()}/{len(g)} | "
                  f"{g.n_board.sum()}/{g.n_stream.sum()} | {J:.4f} | {g.reads.median():.0f} | {int((g.reads - g.lim).max())} |")
    b = df[df.board == 1]
    q1 = all(v >= 0.99 for (kk, _), v in dec.items() if kk == KS[0])
    q2 = bool((b.bitexact == 1).all() and (b.bitexact2 == 1).all() and (df.shared == 1).all())
    q3 = bool((df.reads <= df.lim).all())
    Lr += ["", "## Decisions (fixed before running)", "",
           f"- Q1 (one-to-one J >= 0.99 at k = {KS[0]} per Ts): {', '.join(f'k {a} Ts {c}: {v:.4f}' for (a, c), v in dec.items())} -> **{'supported' if q1 else 'not supported'}**",
           f"- Q2 (board rows bit-exact, shared pages agree): **{'supported' if q2 else 'not supported'}**",
           f"- Q3 (reads <= q + L + st + 1): **{'supported' if q3 else 'not supported'}**"]
    txt = "\n".join(Lr) + "\n"
    (ROOT / "results" / "X136c_c2_eps.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--port")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--report", action="store_true")
    ap.add_argument("--b", action="store_true", help="X136b: rows -> X136b_rows.jsonl, report_b")
    ap.add_argument("--c", action="store_true", help="X136c: eps 0.005, rows -> X136c_rows.jsonl, report_c")
    a = ap.parse_args()
    if a.c:
        EPS = 0.005
        OUT = ROOT / "results" / "X136c_rows.jsonl"
        report = report_c
    if a.b:
        OUT = ROOT / "results" / "X136b_rows.jsonl"
        report = report_b
    if a.selftest:
        selftest()
    elif a.report:
        report()
    else:
        run(a.port)
