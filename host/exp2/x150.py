"""X150 (SPEC/experiments.md X150, fixed before computing): board lookups of OBS pressure-channel earthquakes
(X136c procedure, sm16 data and band).

    cd host && python3 -P exp2/x150.py run /dev/ttyUSB1      # all deployments (one subprocess each)
    cd host && python3 -P exp2/x150.py dep <tag> <port>
    cd host && python3 -P exp2/x150.py report
"""
import sys as _s, pathlib as _p, os, json, math, time, subprocess
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
ROOT = _p.Path(__file__).resolve().parents[2]
RES = ROOT / "results"
OUT = RES / "X150_rows.jsonl"
DEPS = {"X116b": "obsP_obs7d_x116b", "X120": "obsP_obs_aacse", "X123": "obsP_obs_gorda", "X129bw1": "obsP_obs_aacse2_w1"}
NLK = 5


def dep(tag, port):
    os.environ["OBS_DIR"] = str(ROOT / "host" / "realdata" / DEPS[tag])
    import numpy as np
    from scipy.signal import firwin
    import sm16
    import x136
    from x136 import golden, defs, x26, P, core
    from isp.run import open_device
    fs = sm16.FS
    DAYS = 86400 * fs
    dev = open_device(port, defs.UART_BAUD_DEFAULT, timeout=10.0)
    assert dev.ping() == defs.PROTO_VERSION
    h = x26.q15(firwin(16, sm16.BAND, pass_zero=False, fs=fs), safe=True)
    dev.setcoef([int(v) for v in h])
    done = set()
    if OUT.exists():
        done = {(r["tag"], r["unit"], r["eid"], r["Ts"], r["eps"]) for r in map(json.loads, open(OUT))}
    t0 = time.time()
    for si, sta in enumerate(sm16.SEL["stations"]):
        xi, ev, _ = sm16.load(sta)
        tru = [r for r in ev if r["snr"] >= sm16.SNR_MIN and r["a"] >= DAYS // 4]
        rng = np.random.default_rng(150 + si)
        pick = [tru[i] for i in sorted(rng.choice(len(tru), size=min(NLK, len(tru)), replace=False))] if tru else []
        for r in pick:
            d = r["a"] // DAYS
            seg = xi[d * DAYS:(d + 1) * DAYS]
            n = (len(seg) // P) * P; seg = seg[:n]
            yu = golden.filter_y(seg, h, 0, n // P)
            s, e = (r["a"] - d * DAYS) // P, (min(r["b"], (d + 1) * DAYS - 1) - d * DAYS) // P
            q = int(min(e - s + 1, 32))
            for eps in (0.05, 0.005):
                x136.EPS = eps
                for Ts in x136.TSS:
                    if (tag, sta, r["id"], Ts, eps) in done:
                        continue
                    L, st = x136.lstar(Ts), x136.stride(x136.lstar(Ts))
                    if s - L - st - 1 < 0 or (s + q + 1) * P > n:
                        continue
                    board = L <= defs.RM_L_MAX
                    f = x136.tau_field(Ts, L, st) if board else None
                    states = x136._stream_states(yu, int(round(math.log2(x136.TB))), int(round(math.log2(Ts))),
                                                 x136.F - defs.PAGE_SAMPLES_LOG2, defs.PAGE_SAMPLES_LOG2)
                    npg = x136.NPG if board else 2 * x136.NPG
                    defs.FLASH_PAGES = npg
                    A, ch = x136.chunk_of(seg, s, L, st, npg)
                    sl = s - A; need = sl + q + 1
                    assert need <= npg
                    raw = ch.astype("<i2").tobytes()
                    for pg in range(need if board else 0):
                        dev.write(pg * defs.PAGE_BYTES, raw[pg * defs.PAGE_BYTES:(pg + 1) * defs.PAGE_BYTES])
                    Wmap = {k: k - (x136.cpage(k + A, L, st) - A) for k in range(sl, sl + q + 1)}
                    for kk in x136.KS:
                        K = golden.k_to_K(kk)
                        res = []
                        for dj in (0, 1):
                            ref = x136.ref_lookback(ch, h, K, Ts, Wmap, sl + dj, q)
                            if board:
                                rb = dev.detect(defs.EXEC_HW_ISP, defs.MODE_RUNNING, K=K, tau=f, start_page=sl + dj, npages=q, history=True)
                                res.append((sorted(rb.events), ref, rb.end))
                            else:
                                res.append((ref, ref, dict(t_dev=-1, t_tx=0, drop=0)))
                        (e1, r1, end1), (e2, r2, end2) = res
                        shared = all(sorted((p - P, k) for j, p, k in e1 if j == jj + 1) == sorted((p, k) for j, p, k in e2 if j == jj)
                                     for jj in range(q - 1))
                        stream = x136.ref_stream(yu, states, K, Ts, s, q)
                        pos_b = [p for _, p, _ in e1]; pos_s = [p for _, p, _ in stream]
                        cs = x136.cpage(s, L, st)
                        reads = q + (s - cs) + (1 if cs > 0 else 0)
                        row = dict(tag=tag, unit=sta, eid=r["id"], k=kk, Ts=Ts, eps=eps, board=int(board), L=L, st=st, start=s, q=q,
                                   bitexact=int(e1 == r1), bitexact2=int(e2 == r2), shared=int(shared),
                                   n_board=len(e1), n_stream=len(stream), p_stream=int(x136.pairs1(pos_b, pos_s, int(0.1 * fs))),
                                   reads=reads, reads_mid=s + q, t_dev=end1["t_dev"], t_tx=end1["t_tx"], drop=end1["drop"])
                        with open(OUT, "a") as fh:
                            fh.write(json.dumps(row) + "\n")
                        print(f"{tag} {sta} {r['id']} eps={eps} Ts={Ts} k={kk} s={s} q={q}: exact {row['bitexact']}/{row['bitexact2']} "
                              f"shared {row['shared']} ev {len(e1)}/{len(stream)} reads {reads} ({time.time() - t0:.0f} s)", flush=True)
                    defs.FLASH_PAGES = x136.NPG


def run(port):
    for tag in DEPS:
        subprocess.run([_s.executable, "-P", __file__, "dep", tag, port], check=True)
    report()


def report():
    import pandas as pd
    df = pd.DataFrame([json.loads(l) for l in open(OUT)])
    b = df[df.board == 1]
    p1 = bool((b.bitexact == 1).all() and (b.bitexact2 == 1).all())
    p2 = bool((df.shared == 1).all())
    p3 = bool((df.reads <= df.q + df.L + df.st).all())
    L = ["# X150: board lookups of OBS pressure-channel earthquakes (registered)", "",
         f"Lookups: {df.groupby(['tag', 'unit', 'eid']).ngroups}; requests on the board: {2 * len(b)}; reference-only rows: {int((df.board == 0).sum())}.", "",
         "| dep | eps | rows | J one-to-one vs streaming | median reads | max reads - (q+L+s) | median midnight / schedule reads |",
         "|---|---|---|---|---|---|---|"]
    p4 = []
    for (tag, eps), g in df.groupby(["tag", "eps"]):
        J = g.p_stream.sum() / max(1, g.n_board.sum() + g.n_stream.sum() - g.p_stream.sum())
        if eps == 0.005:
            p4.append(J >= 0.99)
        L.append(f"| {tag} | {eps:g} | {len(g)} | {J:.4f} | {g.reads.median():.0f} | {int((g.reads - g.q - g.L - g.st).max())} | {(g.reads_mid / g.reads).median():.0f} |")
    p5 = float((df.reads_mid / df.reads).median())
    L += ["", "## Decisions (fixed before computing)", "",
          f"- P1 (board = reference model, every board request): **{'supported' if p1 else 'not supported'}**",
          f"- P2 (shared pages agree, every lookup): **{'supported' if p2 else 'not supported'}**",
          f"- P3 (reads <= q + L + s, every lookup): **{'supported' if p3 else 'not supported'}**",
          f"- P4 (eps 0.005: J >= 0.99 in each deployment): {sum(p4)} / {len(p4)} -> **{'supported' if all(p4) else 'not supported'}**",
          f"- P5 (median midnight-restart / schedule reads >= 10): {p5:.0f} -> **{'supported' if p5 >= 10 else 'not supported'}**"]
    txt = "\n".join(L) + "\n"; (RES / "X150_board_pressure.md").write_text(txt); print(txt)


if __name__ == "__main__":
    c = _s.argv[1]
    dep(_s.argv[2], _s.argv[3]) if c == "dep" else run(_s.argv[2]) if c == "run" else report()
