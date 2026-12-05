"""X153 (SPEC/experiments.md X153, fixed before download): event agreement J and distant-P lookups on two open-ocean
water-column hydrophones (NOAA NRS02, NRS04), with the X151 code.

    cd host && python3 -P exp2/x153.py convert <site>      # FLAC 5 kHz -> 50 Hz grid (npy + mask), select.json, catalogs
    cd host && python3 -P exp2/x153.py a <site> <eps> | b <site> | report
"""
import sys as _s, pathlib as _p, os, json, math, subprocess, csv, urllib.request
from datetime import datetime, timedelta, timezone
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
ROOT = _p.Path(__file__).resolve().parents[2]
RES = ROOT / "results"
OUTD = RES / "x153"
RD = ROOT / "host" / "realdata"
FS = 50
SITES = {  # rule in SPEC X153: lat, lon, window start (21 days), hydrophone depth / bottom depth (m)
    "NRS02": dict(lat=50.20075, lon=-145.09797, start="2019-08-12T00:00:00", depth=475, bottom=4223),
    "NRS04": dict(lat=22.33, lon=-157.67, start="2017-08-13T00:00:00", depth=900, bottom=4790),
}
DAYS = 21


def ftime(name):
    s = _p.Path(name).name[6:21]
    return datetime.strptime(s[:8], "%Y%m%d").replace(tzinfo=timezone.utc) + timedelta(
        hours=int(s[9:11]), minutes=int(s[11:13]), seconds=int(s[13:15]))


def comcat(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "fdsn-client"}), timeout=300) as r:
        return r.read()


def convert(site):
    import numpy as np
    from scipy.signal import resample_poly
    v = SITES[site]
    dl = RD / f"dl_{site}"
    out = RD / site.lower(); out.mkdir(exist_ok=True)
    t0 = datetime.fromisoformat(v["start"]).replace(tzinfo=timezone.utc)
    n = DAYS * 86400 * FS
    x = np.zeros(n, np.float32); m = np.zeros(n, bool)
    files = sorted(dl.glob("*.flac"), key=ftime)
    for f in files:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-f", "s16le", "-ac", "1", "-"],
                             capture_output=True, check=True).stdout
        a = np.frombuffer(raw, "<i2").astype(np.float32)
        y = resample_poly(a - np.median(a), 1, 100).astype(np.float32)   # 5000 Hz -> 50 Hz
        i0 = int(round((ftime(f.name) - t0).total_seconds() * FS))
        lo, hi = max(0, i0), min(n, i0 + len(y))
        if hi > lo:
            x[lo:hi] = y[lo - i0:hi - i0]; m[lo:hi] = True
        print(site, f.name, i0, len(y), flush=True)
    np.save(out / f"{site}_50.npy", x); np.save(out / f"{site}_mask.npy", m)
    sel = {"start": v["start"], "days": DAYS, "stations": {site: dict(cha="HYD", lat=v["lat"], lon=v["lon"], rate=float(FS),
                                                                       depth=v["depth"], bottom=v["bottom"])}}
    (out / "select.json").write_text(json.dumps(sel, indent=1))
    a, b = t0, t0 + timedelta(days=DAYS)
    (out / "comcat_m1.csv").write_bytes(comcat(
        f"https://earthquake.usgs.gov/fdsnws/event/1/query?format=csv&starttime={a:%Y-%m-%d}&endtime={b:%Y-%m-%d}"
        f"&minmagnitude=1.0&eventtype=earthquake&latitude={v['lat']}&longitude={v['lon']}&maxradiuskm=200"))
    (out / "comcat_m5_global.csv").write_bytes(comcat(
        f"https://earthquake.usgs.gov/fdsnws/event/1/query?format=csv&starttime={a:%Y-%m-%d}&endtime={b:%Y-%m-%d}"
        "&minmagnitude=5.0&eventtype=earthquake"))
    print(site, "mask share", 1 - m.mean())


def _patch(site):
    """Point the X151 code at the NRS grid: OBS_DIR for sm16, and sm16.load reading the npy grid instead of miniSEED."""
    os.environ["OBS_DIR"] = str(RD / site.lower())
    import numpy as np
    import sm16
    real_seis_grid = sm16.seis.grid

    def grid(files, T0, SECONDS, sr):
        d = RD / site.lower()
        return np.load(d / f"{site}_50.npy").astype(float), np.load(d / f"{site}_mask.npy")
    sm16.seis.grid = grid
    import x151
    x151.DEPS[site] = site.lower()
    x151.OUTD = OUTD
    OUTD.mkdir(exist_ok=True)
    return x151, real_seis_grid


def report():
    import pandas as pd, numpy as np
    import x137
    L = ["# X153: open-ocean water-column hydrophones (NOAA NRS02, NRS04) — J and distant-P lookups (registered)", ""]
    for site in SITES:
        d = RD / site.lower()
        if (d / f"{site}_mask.npy").exists():
            L.append(f"- {site}: masked share {1 - np.load(d / f'{site}_mask.npy').mean():.3f}")
    L += ["", "## (a) J, X131 grid, streaming vs fixed-start schedule (m = 2, s = L), one-to-one 1 s", "",
          "| site | eps | configs | J median | J min | share J >= 0.95 |", "|---|---|---|---|---|---|"]
    a1, a2 = [], []
    for site in SITES:
        for eps in ("0.005", "0.05"):
            f = OUTD / f"X131_rows_{site}_e{eps}.jsonl"
            if not f.exists():
                continue
            df, g = x137.jtab(f)
            L.append(f"| {site} | {eps} | {len(g)} | {g.J.median():.4f} | {g.J.min():.4f} | {(g.J >= 0.95).mean():.2f} |")
            if eps == "0.005":
                a1.append(g.J.median() >= 0.99); a2.append((g.J >= 0.95).mean() >= 0.90)
    L += ["", "## (b) distant P (M >= 5.0, 30-95 deg, 1-10 Hz, SNR 3)", ""]
    fs = [f for f in OUTD.glob("tele_*.jsonl") if f.stat().st_size]
    nvis = 0; b = {}
    if fs:
        t = pd.concat([pd.DataFrame([json.loads(l) for l in open(f)]) for f in fs])
        nvis = t.groupby(["tag", "unit", "eid"]).ngroups
        for eps, g in t.groupby("eps"):
            s, f_ = g.p_str.notna(), g.p_fix.notna()
            hs = g[s]
            same = (hs.p_str == hs.p_fix).mean() if len(hs) else float("nan")
            det = (s == f_).mean(); both = (s & f_).sum() / max(1, (s | f_).sum())
            L.append(f"- eps {eps:g}: visible P {nvis}; rows {len(g)}; streaming detected {int(s.sum())} ({s.mean():.3f}); "
                     f"same sample {same:.3f}; detection agreement {det:.4f}; both / either {both:.4f}")
            if eps == 0.005:
                b = dict(b1=same, b2=det, b3=both)
    gate_mask = all(1 - np.load(RD / s.lower() / f"{s}_mask.npy").mean() <= 0.10 for s in SITES
                    if (RD / s.lower() / f"{s}_mask.npy").exists())
    L += ["", "## Decisions (fixed before download)", "",
          f"- gate mask <= 10 % each site: {'met' if gate_mask else 'NOT met'}; B judged only if visible P >= 20: {nvis}",
          f"- A1 (J median >= 0.99, each site): {sum(a1)} / {len(a1)} -> **{'supported' if a1 and all(a1) else 'not supported'}**",
          f"- A2 (share J >= 0.95 >= 0.90, each site): {sum(a2)} / {len(a2)} -> **{'supported' if a2 and all(a2) else 'not supported'}**"]
    if nvis >= 20 and b:
        L += [f"- B1 (same sample >= 0.95): {b['b1']:.3f} -> **{'supported' if b['b1'] >= 0.95 else 'not supported'}**",
              f"- B2 (detection agreement >= 0.99): {b['b2']:.4f} -> **{'supported' if b['b2'] >= 0.99 else 'not supported'}**",
              f"- B3 (both / either >= 0.95): {b['b3']:.4f} -> **{'supported' if b['b3'] >= 0.95 else 'not supported'}**"]
    else:
        L.append("- B: not judgeable (visible P < 20)")
    (RES / "X153_nrs.md").write_text("\n".join(L) + "\n"); print("\n".join(L))


if __name__ == "__main__":
    cmd = _s.argv[1]
    if cmd == "convert":
        convert(_s.argv[2])
    elif cmd == "a":
        x151, _ = _patch(_s.argv[2]); x151.part_a(_s.argv[2], _s.argv[3])
    elif cmd == "b":
        x151, _ = _patch(_s.argv[2]); x151.part_b(_s.argv[2])
    elif cmd == "report":
        report()
