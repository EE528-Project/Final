"""Talk video demo (slides/final_v2/VIDEO_PLAN.md): one board lookup on a sea-floor pressure record, printed large.
Same procedure as X150 (x150.dep): the host loads the lookup's pages into the flash emulator, sends two overlapping
requests with the fixed-start schedule, and compares the board's events with the PC model bit for bit.
Default lookup: one of the X150 board lookups (Gorda 2014, station GB220, ComCat nc72161976, M3.37, SNR 10).

    cd host && python3 -P exp2/demo_video.py /dev/ttyUSB1 [station] [event_id] [Ts] [k]
"""
import sys as _s, pathlib as _p, os, math, time
from datetime import datetime, timedelta, timezone
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
ROOT = _p.Path(__file__).resolve().parents[2]
os.environ["OBS_DIR"] = str(ROOT / "host" / "realdata" / "obsP_obs_gorda")

PAUSE = 1.2          # seconds between lines, so the video can follow


def say(s="", pause=PAUSE):
    print(s, flush=True)
    time.sleep(pause)


def main(port, sta="GB220", eid="nc72161976", Ts=2048, kk=4.5, eps=0.005):
    import numpy as np
    from scipy.signal import firwin
    import sm16
    import x136
    from x136 import golden, defs, x26, P
    from isp.run import open_device
    fs = sm16.FS
    DAYS = 86400 * fs
    x136.EPS = eps
    xi, ev, _ = sm16.load(sta)
    r = next(e for e in ev if e["id"] == eid)
    d = r["a"] // DAYS
    seg = xi[d * DAYS:(d + 1) * DAYS]
    n = (len(seg) // P) * P; seg = seg[:n]
    h = x26.q15(firwin(16, sm16.BAND, pass_zero=False, fs=fs), safe=True)
    yu = golden.filter_y(seg, h, 0, n // P)
    s, e = (r["a"] - d * DAYS) // P, (min(r["b"], (d + 1) * DAYS - 1) - d * DAYS) // P
    q = int(min(e - s + 1, 32))
    L, st = x136.lstar(Ts), x136.stride(x136.lstar(Ts))
    assert L <= defs.RM_L_MAX, f"L = {L} does not fit the board request (L <= {defs.RM_L_MAX})"
    f = x136.tau_field(Ts, L, st)
    A, ch = x136.chunk_of(seg, s, L, st, x136.NPG)
    sl = s - A; need = sl + q + 1
    Wmap = {k: k - (x136.cpage(k + A, L, st) - A) for k in range(sl, sl + q + 1)}
    K = golden.k_to_K(kk)
    t0 = datetime.fromisoformat(sm16.SEL["start"]).replace(tzinfo=timezone.utc)
    tq = t0 + timedelta(seconds=r["tp"] / fs)
    cs = x136.cpage(s, L, st)
    reads = q + (s - cs) + (1 if cs > 0 else 0)

    say("=" * 60, 0.3)
    say("  PACT demo: one lookup on the FPGA board (Arty-A7, 50 MHz)", 0.3)
    say("=" * 60)
    say(f"  Record : sea-floor pressure, station {sta} (Gorda, {tq:%Y-%m-%d})")
    say(f"  Quake  : M{r['mag']:.1f}, P wave at {tq:%H:%M:%S} UTC")
    say(f"  Lookup : pages {s}-{s + q - 1} ({q} pages), running-mean trigger, k = {kk:g}")
    say(f"  Start  : each page warms up from a fixed page (L = {L}, s = {st})")
    say()

    dev = open_device(port, defs.UART_BAUD_DEFAULT, timeout=10.0)
    assert dev.ping() == defs.PROTO_VERSION
    dev.setcoef([int(v) for v in h])
    raw = ch.astype("<i2").tobytes()
    for pg in range(need):
        dev.write(pg * defs.PAGE_BYTES, raw[pg * defs.PAGE_BYTES:(pg + 1) * defs.PAGE_BYTES])

    out = []
    for dj, name in ((0, "request A"), (1, "request B (starts one page later)")):
        say(f"  Laptop -> board : {name}", 0.6)
        rb = dev.detect(defs.EXEC_HW_ISP, defs.MODE_RUNNING, K=K, tau=f, start_page=sl + dj, npages=q, history=True)
        ref = x136.ref_lookback(ch, h, K, Ts, Wmap, sl + dj, q)
        out.append((sorted(rb.events), ref, rb.end))
        t_ms = (rb.end["t_dev"] - rb.end["t_tx"]) / 50e3
        say(f"  Board  -> laptop: {len(rb.events)} events, board time {t_ms:.1f} ms")
    (e1, r1, _), (e2, r2, _) = out
    shared = all(sorted((p - P, k) for j, p, k in e1 if j == jj + 1) == sorted((p, k) for j, p, k in e2 if j == jj)
                 for jj in range(q - 1))
    say()
    say(f"  PC model        : {len(r1)} events (A), {len(r2)} events (B)")
    say(f"  Pages read (A)  : {reads}  (query {q} + warm-up {s - cs} + 1)")
    say()
    say(f"  BIT-EXACT vs PC model ........ {'YES' if (e1 == r1 and e2 == r2) else 'NO'}", 0.8)
    say(f"  SAME ANSWER on shared pages .. {'YES' if shared else 'NO'}", 0.8)
    say("=" * 60, 0)


if __name__ == "__main__":
    a = _s.argv[1:]
    main(a[0], *(a[1:3]), *([int(a[3])] if len(a) > 3 else []), *([float(a[4])] if len(a) > 4 else []))
