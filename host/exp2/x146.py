"""X146 (SPEC/experiments.md X146, fixed before computing): C2 lookups on six BirdVox-full-night recorders —
fixed-start schedule vs continuous warm-up vs streaming (reference model, fixed point).

    cd host && python3 -P exp2/x146.py selftest | run <unit> | report
"""
import sys as _s, pathlib as _p, json, math, subprocess
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
import numpy as np
import pandas as pd
from scipy.signal import firwin
import x136  # noqa: E402
from x136 import golden, defs, x26, P  # noqa: E402
import pairing  # noqa: E402
from x142 import cont  # noqa: E402

ROOT = _p.Path(__file__).resolve().parents[2]
RES = ROOT / "results"
BV = ROOT / "host" / "realdata" / "birdvox"
UNITS = ["01", "02", "03", "05", "07", "10"]
FS = 24000
NBOX, SEED, PAD, QMAX, HALF = 20, 146, 0.25, 32, 0.1
U = 30 * 60 * FS


def h_fe():
    return x26.q15(firwin(16, [2000.0, 10000.0], pass_zero=False, fs=FS), safe=True)


def ann(u):
    a = pd.read_csv(BV / f"BirdVox-full-night_csv-annotations_unit{u}.csv", skipinitialspace=True)
    return np.sort(a.iloc[:, 0].to_numpy(float))


def unit_audio(u, k):
    f = BV / f"BirdVox-full-night_flac-audio_unit{u}.flac"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{k * 1800:.3f}", "-i", str(f), "-t", "1800",
                          "-f", "s16le", "-ac", "1", "-ar", str(FS), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, "<i2").astype(np.float64)


def lookups(u):
    t = ann(u)
    rng = np.random.default_rng(SEED + int(u))
    b0, b1 = np.rint((t - HALF) * FS).astype(np.int64), np.rint((t + HALF) * FS).astype(np.int64)
    ok = [i for i in range(len(t)) if b0[i] >= 0 and b0[i] // U == b1[i] // U]
    pick = sorted(rng.choice(ok, size=min(NBOX, len(ok)), replace=False))
    out = []
    for i in pick:
        uu = int(b0[i] // U)
        a, b = max(0, b0[i] - int(PAD * FS) - uu * U), min(U - 1, b1[i] + int(PAD * FS) - uu * U)
        s, e = a // P, b // P
        out.append(dict(unit=uu, start=int(s), q=int(min(e - s + 1, QMAX))))
    return out


def signal(u, k, h):
    seg = unit_audio(u, k)
    xi = x136.to16(seg - seg.mean())
    n = len(xi) // P
    return golden.filter_y(xi[:n * P], h, 0, n)


def sched(yu, K, Ts, s, q, L, st):
    """Fixed-start schedule: page j answered by the run started at c(j) (page statistics), positions relative to page s."""
    ev = []
    for j in range(s, s + q):
        c = x136.cpage(j, L, st)
        for jj, p, kk in cont(yu, K, Ts, j, j - c, 1):
            ev.append((j - s, p + (j - s) * P, kk))
    return sorted(ev)


def selftest():
    h = h_fe(); u = UNITS[0]
    lk = lookups(u)[:3]
    x136.EPS = 0.05
    yu = signal(u, lk[0]["unit"], h)
    ok = 0
    for l in [l for l in lk if l["unit"] == lk[0]["unit"]]:
        for Ts in (512, 8192):
            L = x136.lstar(Ts); s, q = l["start"], l["q"]
            if s - L < 0:
                continue
            c = cont(yu, golden.k_to_K(3.0), Ts, s, L, q)
            # schedule with st = 1 and c(j) = s - L for every page is the continuous run: same answer page by page
            ev = []
            for j in range(s, s + q):
                for jj, p, kk in cont(yu, golden.k_to_K(3.0), Ts, j, j - (s - L), 1):
                    ev.append((j - s, p + (j - s) * P, kk))
            ok += int(sorted(ev) == sorted(c)); print(s, Ts, sorted(ev) == sorted(c), len(c))
    print("selftest equal", ok)


def run(u):
    out = RES / f"x146/rows_{u}.jsonl"; out.parent.mkdir(exist_ok=True); out.unlink(missing_ok=True)
    h = h_fe(); lk = lookups(u)
    for k in sorted(set(l["unit"] for l in lk)):
        yu = signal(u, k, h)
        for eps in (0.05, 0.005):
            x136.EPS = eps
            for Ts in x136.TSS:
                L, st = x136.lstar(Ts), x136.stride(x136.lstar(Ts))
                states = x136._stream_states(yu, int(round(math.log2(x136.TB))), int(round(math.log2(Ts))),
                                             x136.F - defs.PAGE_SAMPLES_LOG2, defs.PAGE_SAMPLES_LOG2)
                for l in [l for l in lk if l["unit"] == k]:
                    s, q = l["start"], l["q"]
                    if s - L - st < 0 or (s + q + 1) * P > len(yu):
                        continue
                    for kk in x136.KS:
                        K = golden.k_to_K(kk)
                        stream = [p for _, p, _ in x136.ref_stream(yu, states, K, Ts, s, q)]
                        sc = [p for _, p, _ in sched(yu, K, Ts, s, q, L, st)]
                        c1, c2 = cont(yu, K, Ts, s, L, q), cont(yu, K, Ts, s + 1, L, q)
                        a1 = {jj: sorted((p - P, z) for j, p, z in c1 if j == jj + 1) for jj in range(q - 1)}
                        a2 = {jj: sorted((p, z) for j, p, z in c2 if j == jj) for jj in range(q - 1)}
                        act = [jj for jj in a1 if a1[jj] or a2[jj]]
                        nd = sum(a1[jj] != a2[jj] for jj in act)
                        pc = [p for _, p, _ in c1]
                        tol = int(0.1 * FS)
                        row = dict(rec=u, unit=k, start=s, q=q, eps=eps, Ts=Ts, k=kk, L=L, st=st,
                                   n_str=len(stream), n_sch=len(sc), m_sch=int(pairing.pairs(sc, stream, tol)),
                                   n_con=len(pc), m_con=int(pairing.pairs(pc, stream, tol)),
                                   d1=int(nd > 0), n_act=len(act), n_diff=nd,
                                   reads_con=q + L + 1, reads_sch=q + (s - x136.cpage(s, L, st)) + 1)
                        with open(out, "a") as fh:
                            fh.write(json.dumps(row) + "\n")
        print(u, k, flush=True)


def report():
    df = pd.concat([pd.DataFrame([json.loads(l) for l in open(f)]) for f in sorted((RES / "x146").glob("rows_*.jsonl"))])
    J = lambda g, m, n: g[m].sum() / max(1, g[n].sum() + g.n_str.sum() - g[m].sum())
    L = ["# X146: C2 lookups on six BirdVox-full-night recorders (registered)", "",
         "Host reference model (fixed point). J = one-to-one pairs (0.1 s) / union vs the streaming run, pooled over a "
         "recorder's lookups, Ts and k. D1 = share of lookups whose overlapping requests (start s, s+1) answer a shared "
         "page differently (continuous warm-up; the schedule is 0 by construction). Checkpoint grid: J = 1 and q + 1 reads "
         "by construction (not run).", "",
         "| recorder | eps | lookups x settings | J schedule | J continuous | D1 continuous (k 3) | median reads cont. / sched. | max sched. - cont. - (s-1) |",
         "|---|---|---|---|---|---|---|---|"]
    s1 = s2 = 0; gate = True
    for (u, eps), g in df.groupby(["rec", "eps"]):
        js, jc = J(g, "m_sch", "n_sch"), J(g, "m_con", "n_con")
        d1 = g[g.k == 3.0].d1.mean()
        ex = int((g.reads_sch - g.reads_con - (g.st - 1)).max()); gate &= ex <= 0
        if eps == 0.005: s1 += js >= 0.99
        if eps == 0.05: s2 += d1 > 0
        L.append(f"| {u} | {eps:g} | {len(g)} | {js:.4f} | {jc:.4f} | {d1:.3f} | {g.reads_con.median():.0f} / {g.reads_sch.median():.0f} | {ex} |")
    nrec = df.rec.nunique()
    L += ["", "## Decisions (fixed before computing)", "",
          f"- S3 gate (schedule reads - continuous reads <= s - 1 on every lookup): {'met' if gate else 'NOT MET'}",
          f"- S1 (eps 0.005: schedule J >= 0.99 on >= 5 of 6 recorders): {s1} / {nrec} -> **{'supported' if s1 >= 5 else 'not supported'}**",
          f"- S2 (eps 0.05, k 3: continuous D1 > 0 on >= 4 of 6 recorders): {s2} / {nrec} -> **{'supported' if s2 >= 4 else 'not supported'}**"]
    txt = "\n".join(L) + "\n"; (RES / "X146_c2_sites.md").write_text(txt); print(txt)


if __name__ == "__main__":
    a = _s.argv[1]
    {"selftest": selftest, "report": report}.get(a, lambda: run(_s.argv[2]))()
