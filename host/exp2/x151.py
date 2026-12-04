"""X151 (SPEC/experiments.md X151, fixed before computing): (a) truth-free event agreement J on the 20 pressure channels
(X144 procedure); (b) teleseismic P lookups (MERMAID's target) on the same data.

    cd host && python3 -P exp2/x151.py a <tag> <eps> | b <tag> | catalog | all | report
"""
import sys as _s, pathlib as _p, os, math, json, subprocess, csv, io, urllib.request
from datetime import datetime, timedelta, timezone
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
ROOT = _p.Path(__file__).resolve().parents[2]
RES = ROOT / "results"
OUTD = RES / "x151"
RD = ROOT / "host" / "realdata"
DEPS = {"X116b": "obsP_obs7d_x116b", "X120": "obsP_obs_aacse", "X123": "obsP_obs_gorda", "X129bw1": "obsP_obs_aacse2_w1"}
EPSS = ("0.005", "0.05")
TT = [(30, 370), (40, 460), (50, 540), (60, 610), (70, 675), (80, 735), (90, 785), (95, 805)]


def ptime(deg):
    for (d0, t0), (d1, t1) in zip(TT, TT[1:]):
        if d0 <= deg <= d1:
            return t0 + (t1 - t0) * (deg - d0) / (d1 - d0)
    return None


def catalog():
    for tag, d in DEPS.items():
        sel = json.loads((RD / d / "select.json").read_text())
        a = datetime.fromisoformat(sel["start"]); b = a + timedelta(days=sel["days"])
        q = (f"https://earthquake.usgs.gov/fdsnws/event/1/query?format=csv&starttime={a:%Y-%m-%d}&endtime={b:%Y-%m-%d}"
             "&minmagnitude=5.0&eventtype=earthquake")
        with urllib.request.urlopen(urllib.request.Request(q, headers={"User-Agent": "fdsn-client"}), timeout=300) as r:
            (RD / d / "comcat_m5_global.csv").write_bytes(r.read())
        print(tag, sum(1 for _ in open(RD / d / "comcat_m5_global.csv")) - 1)


def setup_env(tag):
    os.environ["OBS_DIR"] = str(RD / DEPS[tag])


def part_a(tag, eps):
    setup_env(tag)
    from scipy.signal import firwin
    import steim_fast; steim_fast.patch()  # noqa: E702
    import sm16, x26  # noqa: E401
    from sm13 import P
    from x6 import golden
    import x131, pairing
    e = float(eps)
    x131.lstar = lambda T: max(1, math.ceil(T / P * math.log(1.0 / e)))
    x131.match = lambda a, b, tol: pairing.pairs(a, b, tol)
    OUTD.mkdir(exist_ok=True); x131.RES = OUTD
    cls = f"{tag}_e{eps}"
    (OUTD / f"X131_rows_{cls}.jsonl").unlink(missing_ok=True)
    for u in sorted(sm16.SEL["stations"]):
        xi, ev, _ = sm16.load(u)
        h = x26.q15(firwin(16, sm16.BAND, pass_zero=False, fs=sm16.FS), safe=True)
        y = golden.filter_y(xi, h, 0, len(xi) // P).astype(float)
        y = y[:(len(y) // P) * P]
        tru = [(r["a"], r["b"]) for r in ev if r["snr"] >= sm16.SNR_MIN]
        x131.unit_rows(cls, u, y, float(sm16.FS), tru, int(sm16.FS))


def part_b(tag):
    setup_env(tag)
    import numpy as np
    from scipy.signal import firwin, lfilter
    import steim_fast; steim_fast.patch()  # noqa: E702
    import sm16, x26, core  # noqa: E401
    import dets as D
    from sm13 import P, MERGE, A0
    from x6 import golden
    import x131
    fs = sm16.FS
    BAND = [1.0, 10.0]
    T0 = sm16.T0
    cat = []
    for r in csv.DictReader(open(RD / DEPS[tag] / "comcat_m5_global.csv")):
        t = datetime.strptime(r["time"][:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)
        cat.append((t, float(r["latitude"]), float(r["longitude"]), float(r["mag"]), r["id"]))
    OUTD.mkdir(exist_ok=True)
    out = OUTD / f"tele_{tag}.jsonl"; out.unlink(missing_ok=True)
    for u in sorted(sm16.SEL["stations"]):
        v = sm16.SEL["stations"][u]
        xi, _, _ = sm16.load(u)
        n = (len(xi) // P) * P; xi = xi[:n]
        env = np.sqrt(np.convolve(lfilter(firwin(16, BAND, pass_zero=False, fs=fs), 1, xi.astype(float)) ** 2, np.ones(fs) / fs, mode="same"))
        vis = []
        for t, la, lo, mag, eid in cat:
            deg = x131.hav(v["lat"], v["lon"], la, lo) / 111.195
            pt = ptime(deg)
            if pt is None:
                continue
            ip = int(round(((t - T0).total_seconds() + pt) * fs))
            a, b = ip - 20 * fs, ip + 60 * fs
            if a - 120 * fs < A0 or b > n:
                continue
            pre = env[a - 120 * fs:a]; seg = env[a:b]
            if np.median(pre) <= 0 or seg.max() < 3 * np.median(pre):
                continue
            vis.append((eid, mag, deg, a, b))
        if not vis:
            print(tag, u, "visible 0", flush=True); continue
        h = x26.q15(firwin(16, BAND, pass_zero=False, fs=fs), safe=True)
        y = golden.filter_y(xi, h, 0, n // P).astype(float)
        for eps in (0.005, 0.05):
            x131.lstar = lambda T, e=eps: max(1, math.ceil(T / P * math.log(1.0 / e)))
            for Tb, Ts in x131.S:
                zs, ss = D.d2_running(y, Tb, Ts)[:2]
                zf, sf = x131.schedule(y, Tb, Ts)
                for k in x131.KS:
                    es = core.events_paged(zs, ss, k, k, 0, MERGE); ef = core.events_paged(zf, sf, k, k, 0, MERGE)
                    for eid, mag, deg, a, b in vis:
                        ws, wf = es[(es >= a) & (es < b)], ef[(ef >= a) & (ef < b)]
                        row = dict(tag=tag, unit=u, eid=eid, mag=mag, deg=round(deg, 1), eps=eps, Tb=Tb, Ts=Ts, k=k,
                                   p_str=int(ws[0]) if len(ws) else None, p_fix=int(wf[0]) if len(wf) else None)
                        with open(out, "a") as fh:
                            fh.write(json.dumps(row) + "\n")
                del zs, ss, zf, sf
        print(tag, u, "visible", len(vis), flush=True)


def report():
    import numpy as np
    import pandas as pd
    import x137
    L = ["# X151: pressure channels — truth-free event agreement J and teleseismic P lookups (registered)", "",
         "## (a) J, X131 grid, streaming vs fixed-start schedule (m = 2, s = L), one-to-one 1 s, stations pooled per configuration", "",
         "| dep | eps | configs | J median | J min | share J >= 0.95 |", "|---|---|---|---|---|---|"]
    a1 = []; a2 = []
    for tag in DEPS:
        for eps in EPSS:
            f = OUTD / f"X131_rows_{tag}_e{eps}.jsonl"
            if not f.exists():
                continue
            df, g = x137.jtab(f)
            L.append(f"| {tag} | {eps} | {len(g)} | {g.J.median():.4f} | {g.J.min():.4f} | {(g.J >= 0.95).mean():.2f} |")
            if eps == "0.005":
                a1.append(g.J.median() >= 0.99); a2.append((g.J >= 0.95).mean() >= 0.90)
    L += ["", "## (b) teleseismic P (M >= 5.0, 30-95 deg, 1-10 Hz, SNR 3)", ""]
    fs = [f for f in OUTD.glob("tele_*.jsonl")]
    b1 = b2 = None; nvis = 0
    if fs:
        t = pd.concat([pd.DataFrame([json.loads(l) for l in open(f)]) for f in fs if f.stat().st_size])
        nvis = t.groupby(["tag", "unit", "eid"]).ngroups
        for eps, g in t.groupby("eps"):
            hs = g[g.p_str.notna()]
            same = (hs.p_str == hs.p_fix).mean() if len(hs) else float("nan")
            det = ((g.p_str.notna()) == (g.p_fix.notna())).mean()
            L.append(f"- eps {eps:g}: visible P {nvis}; rows {len(g)}; pick same sample {same:.3f} (of {len(hs)} with a streaming pick); detection agreement {det:.4f}")
            if eps == 0.005:
                b1, b2 = same, det
    L += ["", "## Decisions (fixed before computing)", "",
          f"- A1 (eps 0.005 J median >= 0.99, each deployment): {sum(a1)} / {len(a1)} -> **{'supported' if a1 and all(a1) else 'not supported'}**",
          f"- A2 (eps 0.005 share J >= 0.95 >= 0.90, each deployment): {sum(a2)} / {len(a2)} -> **{'supported' if a2 and all(a2) else 'not supported'}**"]
    if nvis < 10:
        L.append(f"- B: visible P {nvis} < 10 -> not judged (reported only)")
    else:
        L.append(f"- B1 (pick same >= 0.95): {b1:.3f} -> **{'supported' if b1 >= 0.95 else 'not supported'}**")
        L.append(f"- B2 (detection agreement >= 0.99): {b2:.4f} -> **{'supported' if b2 >= 0.99 else 'not supported'}**")
    txt = "\n".join(L) + "\n"; (RES / "X151_pressure_j_tele.md").write_text(txt); print(txt)


if __name__ == "__main__":
    c = _s.argv[1]
    if c == "a":
        part_a(_s.argv[2], _s.argv[3])
    elif c == "b":
        part_b(_s.argv[2])
    elif c == "catalog":
        catalog()
    elif c == "all":
        for tag in DEPS:
            for e in EPSS:
                subprocess.run([_s.executable, "-P", __file__, "a", tag, e], check=True)
            subprocess.run([_s.executable, "-P", __file__, "b", tag], check=True)
        report()
    else:
        report()
