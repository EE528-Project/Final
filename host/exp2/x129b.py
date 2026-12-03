"""X129 (SPEC/experiments.md X129, fixed before download): fourth OBS deployment, XO (AACSE, new stations), 8 stations x two 21-day windows.

    cd host && python3 -P exp2/x129.py select w1 ; python3 -P exp2/x129.py fetch w1 ; ... fetch w2 ; run w1 ; run w2
(derived from x123.py)

    cd host && python3 -P exp2/x120.py select     # window + station order -> host/realdata/obs_aacse/order.json
    cd host && python3 -P exp2/x120.py fetch      # download in distance order until 4 stations with fill >= 0.95
    cd host && python3 -P exp2/x120.py run        # -> results/X116_obs_confirm.md
"""
import sys as _s, pathlib as _p, os, json, csv, io, gzip
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
ROOT = _p.Path(__file__).resolve().parents[2]
B = False
WIN = _s.argv[2]
D = ROOT / "host" / "realdata" / f"obs_aacse2_{WIN}"
TAG = f"X129b{WIN}"
DAYS = 21
os.environ["OBS_DIR"] = str(D)
from datetime import datetime, timedelta, timezone  # noqa: E402
import numpy as np  # noqa: E402
import sm16_fetch as F  # noqa: E402

W0X = datetime(2018, 8, 1) if WIN == "w1" else datetime(2018, 8, 22)
NSTA = 8


def select():
    """X120 rule: OBS = XO stations with elevation < -100 m; reference = OBS with most other OBS within 150 km;
    window fixed (2018-07-01 + 21 d); station order by distance among stations whose vertical channel spans the window."""
    txt = F.get("https://service.earthscope.org/fdsnws/station/1/query?net=XO&level=channel&cha=HHZ,BHZ,EHZ"
                "&starttime=2018-05-01&endtime=2019-10-01&format=text").decode()
    rank = {"HHZ": 0, "BHZ": 1, "EHZ": 2}
    st = {}
    for line in txt.splitlines()[1:]:
        f = line.split("|")
        sta, cha, la, lo, el = f[1], f[3], float(f[4]), float(f[5]), float(f[6])
        rate, t0, t1 = float(f[14]), F.ts(f[15]), F.ts(f[16])
        if el >= -100 or not (t0 <= datetime(2018, 8, 1) and t1 >= datetime(2018, 9, 12) and sta not in ('LA32', 'LA33', 'LA34', 'LT13')):
            continue
        if sta in st and rank[st[sta]["cha"]] <= rank[cha]:
            continue
        st[sta] = dict(cha=cha, lat=la, lon=lo, rate=rate, t0=t0, t1=t1, el=el)
    allobs = {}
    for line in F.get("https://service.earthscope.org/fdsnws/station/1/query?net=XO&level=station"
                      "&starttime=2018-05-01&endtime=2019-10-01&format=text").decode().splitlines()[1:]:
        f = line.split("|")
        if float(f[4]) < -100:
            allobs.setdefault(f[1], (float(f[2]), float(f[3])))
    names = list(allobs)
    cnt = [sum(1 for m in names if m != n and F.hav(*allobs[n], *allobs[m]) <= 150) for n in names]
    ref = allobs[names[cnt.index(max(cnt))]]
    for v in st.values():
        v["km"] = F.hav(ref[0], ref[1], v["lat"], v["lon"])
    order = sorted(st, key=lambda s: st[s]["km"])
    D.mkdir(parents=True, exist_ok=True)
    out = dict(start=W0X.isoformat(), days=DAYS, n_m2=None, ref=ref, ref_station=names[cnt.index(max(cnt))], order=order,
               meta={s: {k: (v.isoformat() if isinstance(v, datetime) else v) for k, v in st[s].items()} for s in order})
    (D / "order.json").write_text(json.dumps(out, indent=1))
    print("ref", out["ref_station"], ref, "candidates", len(order), order[:8])


def fetch():
    if B:
        D.mkdir(parents=True, exist_ok=True)
        o = json.loads((D.parent / "obs7d_x116" / "order.json").read_text())
        o["start"] = "2013-05-03T00:00:00"
        o["order"] = ["G10B", "FS20B", "FS01B", "FS05B"] + [x for x in o["order"] if x not in ("G10B", "FS20B", "FS01B", "FS05B")]
    elif WIN == "w2":
        o = json.loads((D.parent / "obs_aacse2_w1" / "order.json").read_text())
        w1 = json.loads((D.parent / "obs_aacse2_w1" / "select.json").read_text())["stations"]
        o["start"] = W0X.isoformat()
        o["order"] = [x for x in o["order"] if x in w1]
        D.mkdir(parents=True, exist_ok=True)
    else:
        o = json.loads((D / "order.json").read_text())
    a = datetime.fromisoformat(o["start"])
    if not (D / "select.json").exists():
        (D / "select.json").write_text(json.dumps(dict(start=o["start"], days=DAYS, n_m2=o["n_m2"], stations={})))
    import sm16  # noqa: E402  (reader fix; needs select.json -> write a provisional one)
    chosen, total = {}, 0
    for s in o["order"]:
        v = o["meta"][s]
        for d in range(DAYS):
            t0 = a + timedelta(days=d)
            f = D / f"{s}_{v['cha']}_{t0:%Y%m%d}.mseed"
            if not (f.exists() and f.stat().st_size > 0):
                try:
                    f.write_bytes(F.get(f"https://service.earthscope.org/fdsnws/dataselect/1/query?net=XO&sta={s}&cha={v['cha']}"
                                        f"&starttime={t0:%Y-%m-%dT%H:%M:%S}&endtime={t0 + timedelta(days=1):%Y-%m-%dT%H:%M:%S}"))
                except Exception as e:  # noqa: BLE001
                    print(s, t0, "no data", e)
                    f.write_bytes(b"")
            total += f.stat().st_size
        paths = sorted(str(p) for p in D.glob(f"{s}_{v['cha']}_*.mseed") if p.stat().st_size > 0)
        _, m = sm16.seis.grid(paths, a.replace(tzinfo=timezone.utc), DAYS * 86400, float(v["rate"]))
        fill = float(m.mean())
        print(s, "fill", round(fill, 3), flush=True)
        if fill >= 0.95:
            chosen[s] = v
        if len(chosen) == (NSTA + 4 if WIN == 'w1' else NSTA):
            break
    la = sum(v["lat"] for v in chosen.values()) / len(chosen)
    lon = sum(v["lon"] for v in chosen.values()) / len(chosen)
    q = (f"https://earthquake.usgs.gov/fdsnws/event/1/query?format=csv&starttime={a:%Y-%m-%d}&endtime={(a + timedelta(days=DAYS + 1)):%Y-%m-%d}"
         f"&latitude={la:.3f}&longitude={lon:.3f}&maxradiuskm=230&minmagnitude=1.0&eventtype=earthquake")
    (D / "comcat_m1.csv").write_bytes(F.get(q))
    (D / "select.json").write_text(json.dumps(dict(start=o["start"], days=DAYS, n_m2=o["n_m2"], ref_station=o.get("ref_station"), stations=chosen), indent=1))
    print("chosen", list(chosen), "bytes", total)
    if WIN == "w2":   # final 8 = stations with fill >= 0.95 in both windows; w1 keeps the same 8
        p1 = D.parent / "obs_aacse2_w1" / "select.json"
        j = json.loads(p1.read_text())
        j["stations"] = {k: v for k, v in j["stations"].items() if k in chosen}
        p1.write_text(json.dumps(j, indent=1))
        print("w1 restricted to", list(j["stations"]))


def run():
    import pandas as pd
    from multiprocessing import Pool
    import sm16
    from sm13 import at95, held_out, R10
    from r1 import envelope_at
    from x114 import held_m
    sel = sm16.SEL
    with Pool(1) as pool:   # one worker (X130 uses the other)
        res = pool.map(sm16.run, list(sel["stations"]), chunksize=1)
    rows = [r for rs, _, _ in res for r in rs]
    evs = pd.DataFrame([e for _, es, _ in res for e in es])
    RES = ROOT / "results"
    evs.to_csv(RES / f"{TAG}_truth.csv", index=False)
    with gzip.open(RES / f"{TAG}_curves.csv.gz", "wt", newline="") as fh:
        w = csv.writer(fh); w.writerow(sm16.sm15.COLS); w.writerows(rows)
    df = pd.DataFrame(rows, columns=sm16.sm15.COLS)
    df = df[df.n_truth > 0].copy()
    df["recall"] = df.tp / df.n_truth.clip(lower=1)
    df["rho"] = df.bytes / df.ideal.clip(lower=1)
    vis = evs[(evs.snr >= sm16.SNR_MIN) & (evs.a >= sm16.A0)]
    per = vis.groupby("file").size()
    feas = len(vis) >= 15 and int((per >= 3).sum()) >= 4
    units = sorted(df.group.unique())
    rec10 = lambda g: envelope_at(g.rho.to_numpy(), g.recall.to_numpy(), R10)  # noqa: E731
    A = {d: held_out(df, d, at95) for d in ["D2p", "R2w", "GLs", "G2", "FW2"]}
    B = {d: held_out(df, d, rec10) for d in ["D2p", "R2w", "GLs", "G2", "FW2"]}
    feas = feas and not np.all(np.isnan(A["D2p"]))
    nraw = np.array([2 * df[df.group == u].n.iloc[0] for u in units])
    days = np.array([df[df.group == u].n.iloc[0] / 50 / 86400 for u in units])
    md, _ = held_m(df, "D2p")

    def gm(a, b):
        r = np.asarray(a, float) / np.asarray(b, float); r = r[np.isfinite(r) & (r > 0)]
        return float(np.exp(np.mean(np.log(r)))) if len(r) else np.nan
    c = A["D2p"] / nraw
    L = [f"# {TAG}: autonomous OBS, XO (AACSE, new stations) - earthquakes within budget, page-local (2026-12-03, confirmatory)", "",
         f"Window {sel['start']} + {sel['days']} days (reference {sel.get('ref_station')}); stations " +
         ", ".join(f"{s} ({v['cha']}, {v['rate']:.0f} Hz, {v['km']:.0f} km)" for s, v in sel["stations"].items()) +
         f". Truth (SNR >= 5): {len(vis)}; per station: " + ", ".join(f"{s} {int(per.get(s, 0))}" for s in sel["stations"]) + ".", "",
         "| detector | (a) bytes per station | (c) % of raw | (a) geo. ratio to D2p | (b) recall at 10x | (b) mean |", "|---|---|---|---|---|---|"]
    for d in A:
        L.append(f"| {d} | " + ", ".join("-" if np.isnan(v) else f"{v:.0f}" for v in A[d]) + " | " +
                 ", ".join("-" if np.isnan(v) else f"{100 * v:.3f}" for v in A[d] / nraw) +
                 f" | {gm(A[d], A['D2p']):.3f} | " + ", ".join(f"{v:.2f}" for v in B[d]) + f" | {np.nanmean(B[d]):.3f} |")
    cand = md / days
    L += ["", "(d) D2p candidates/day at held-out recall 0.95: " + ", ".join("-" if np.isnan(v) else f"{v:.0f}" for v in cand) +
          f" (list KB/day max {np.nanmax(cand) * 8 / 1e3:.2f})", ""]
    e1 = np.nanmedian(c) <= 0.01
    dr, gr = ~np.isnan(A["D2p"]), ~np.isnan(A["GLs"])
    f2 = bool(np.all(gr[dr])) and gm(A["GLs"], A["D2p"]) <= 1.05
    f3 = np.nanmean(B["GLs"] - B["D2p"]) >= -0.02
    s2 = bool(np.all(cand[~np.isnan(cand)] <= 4e6 / 8))
    f = lambda x: ("supported" if x else "not supported") if feas else "not judged (not feasible)"  # noqa: E731
    L += ["Per-station columns are in sorted order: " + ", ".join(units) + ".", "", "## Decisions (fixed before download)", "",
          f"- feasible: truth {len(vis)}, stations with >= 3: {int((per >= 3).sum())}, D2p reaches (a): {not np.all(np.isnan(A['D2p']))}",
          f"- F1 (D2p (c) median <= 1 %): {100 * np.nanmedian(c):.3f} % -> **{f(e1)}**",
          f"- F2 (GLs reaches 0.95 wherever D2p does: {bool(np.all(gr[dr]))}; GLs / D2p (a) <= 1.05: {gm(A['GLs'], A['D2p']):.3f}) -> **{f(f2)}**",
          f"- F3 ((b) GLs - D2p >= -0.02): {np.nanmean(B['GLs'] - B['D2p']):+.3f} -> **{f(f3)}**",
          f"- page-local (report only): R2w / D2p (a) {gm(A['R2w'], A['D2p']):.3f} over stations where both reach; (b) R2w - D2p {np.nanmean(B['R2w'] - B['D2p']):+.3f}",
          f"- S2 (list at recall 0.95 within the dial-up share, report): {s2}",
          f"- **Overall: {f(e1 and f2 and f3)}**"]
    txt = "\n".join(L) + "\n"
    (RES / f"{TAG}_aacse2_confirm.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    {"select": select, "fetch": fetch, "run": run}[_s.argv[1]]()
