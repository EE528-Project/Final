"""X116 (SPEC/experiments.md X116, fixed before download): OBS confirmation on the 2012-13 Cascadia deployment.

    cd host && python3 -P exp2/x116.py select     # window + station order -> host/realdata/obs7d_x116/order.json
    cd host && python3 -P exp2/x116.py fetch      # download in distance order until 4 stations with fill >= 0.95
    cd host && python3 -P exp2/x116.py run        # -> results/X116_obs_confirm.md
"""
import sys as _s, pathlib as _p, os, json, csv, io, gzip
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
ROOT = _p.Path(__file__).resolve().parents[2]
B = "--b" in _s.argv                       # X116b: same stations, 2013-05-03 + 21 days
D = ROOT / "host" / "realdata" / ("obs7d_x116b" if B else "obs7d_x116")
TAG = "X116b" if B else "X116"
DAYS = 21 if B else 7
os.environ["OBS_DIR"] = str(D)
from datetime import datetime, timedelta, timezone  # noqa: E402
import numpy as np  # noqa: E402
import sm16_fetch as F  # noqa: E402

W0, W1 = datetime(2012, 9, 1), datetime(2013, 6, 30)


def select():
    txt = F.get("https://service.earthscope.org/fdsnws/station/1/query?net=7D&level=channel&cha=HHZ,BHZ&latitude=40.5"
                "&longitude=-125.5&maxradius=1.35&format=text").decode()
    st = {}
    for line in txt.splitlines()[1:]:
        f = line.split("|")
        sta, cha, la, lo, rate, t0, t1 = f[1], f[3], float(f[4]), float(f[5]), float(f[14]), F.ts(f[15]), F.ts(f[16])
        km = F.hav(F.REF[0], F.REF[1], la, lo)
        if km > 150 or not sta.endswith("B"):
            continue
        if sta in st and st[sta]["cha"] == "HHZ":
            continue
        st[sta] = dict(cha=cha, lat=la, lon=lo, rate=rate, t0=t0, t1=t1, km=km)
    q = (f"https://earthquake.usgs.gov/fdsnws/event/1/query?format=csv&starttime={W0:%Y-%m-%d}&endtime={W1:%Y-%m-%d}"
         f"&latitude={F.REF[0]}&longitude={F.REF[1]}&maxradiuskm=150&minmagnitude=2.0&eventtype=earthquake")
    ev = [F.ts(r["time"]) for r in csv.DictReader(io.StringIO(F.get(q).decode()))]
    best, day = None, W0
    while day + timedelta(days=7) <= W1:
        a, b = day, day + timedelta(days=7)
        alive = [s for s, v in st.items() if v["t0"] <= a and v["t1"] >= b]
        if len(alive) >= 4:
            n = sum(1 for t in ev if a <= t < b)
            if best is None or n > best[0]:
                best = (n, a, alive)
        day += timedelta(days=1)
    n, a, alive = best
    order = sorted(alive, key=lambda s: st[s]["km"])
    D.mkdir(parents=True, exist_ok=True)
    out = dict(start=a.isoformat(), days=7, n_m2=n, order=order,
               meta={s: {k: (v.isoformat() if isinstance(v, datetime) else v) for k, v in st[s].items()} for s in order})
    (D / "order.json").write_text(json.dumps(out, indent=1))
    print(a, n, order)


def fetch():
    if B:
        D.mkdir(parents=True, exist_ok=True)
        o = json.loads((D.parent / "obs7d_x116" / "order.json").read_text())
        o["start"] = "2013-05-03T00:00:00"
        o["order"] = ["G10B", "FS20B", "FS01B", "FS05B"] + [x for x in o["order"] if x not in ("G10B", "FS20B", "FS01B", "FS05B")]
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
                    f.write_bytes(F.get(f"https://service.earthscope.org/fdsnws/dataselect/1/query?net=7D&sta={s}&cha={v['cha']}"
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
        if len(chosen) == 4:
            break
    la = sum(v["lat"] for v in chosen.values()) / len(chosen)
    lon = sum(v["lon"] for v in chosen.values()) / len(chosen)
    q = (f"https://earthquake.usgs.gov/fdsnws/event/1/query?format=csv&starttime={a:%Y-%m-%d}&endtime={(a + timedelta(days=DAYS + 1)):%Y-%m-%d}"
         f"&latitude={la:.3f}&longitude={lon:.3f}&maxradiuskm=230&minmagnitude=1.0&eventtype=earthquake")
    (D / "comcat_m1.csv").write_bytes(F.get(q))
    (D / "select.json").write_text(json.dumps(dict(start=o["start"], days=DAYS, n_m2=o["n_m2"], stations=chosen), indent=1))
    print("chosen", list(chosen), "bytes", total)


def run():
    import pandas as pd
    from multiprocessing import Pool
    import sm16
    from sm13 import at95, held_out, R10
    from r1 import envelope_at
    from x114 import held_m
    sel = sm16.SEL
    with Pool(2) as pool:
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
    feas = len(vis) >= 15 and int((per >= 3).sum()) >= 3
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
    L = [f"# {TAG}: autonomous OBS, 2012-13 deployment - earthquakes within budget, page-local (2026-12-03, confirmatory)", "",
         f"Window {sel['start']} + {sel['days']} days (M>=2 within 150 km: {sel['n_m2']}); stations " +
         ", ".join(f"{s} ({v['cha']}, {v['rate']:.0f} Hz, {v['km']:.0f} km)" for s, v in sel["stations"].items()) +
         f". Truth (SNR >= 5): {len(vis)}; per station: " + ", ".join(f"{s} {int(per.get(s, 0))}" for s in sel["stations"]) + ".", "",
         "| detector | (a) bytes per station (" + ", ".join(units) + ") | (c) % of raw | (a) geo. ratio to D2p | (b) recall at 10x | (b) mean |", "|---|---|---|---|---|---|"]
    for d in A:
        L.append(f"| {d} | " + ", ".join("-" if np.isnan(v) else f"{v:.0f}" for v in A[d]) + " | " +
                 ", ".join("-" if np.isnan(v) else f"{100 * v:.3f}" for v in A[d] / nraw) +
                 f" | {gm(A[d], A['D2p']):.3f} | " + ", ".join(f"{v:.2f}" for v in B[d]) + f" | {np.nanmean(B[d]):.3f} |")
    cand = md / days
    L += ["", "(d) D2p candidates/day at held-out recall 0.95: " + ", ".join("-" if np.isnan(v) else f"{v:.0f}" for v in cand) +
          f" (list KB/day max {np.nanmax(cand) * 8 / 1e3:.2f})", ""]
    e1 = np.nanmedian(c) <= 0.01
    e2 = gm(A["R2w"], A["D2p"]) <= 1.10
    e3 = np.nanmean(B["R2w"] - B["D2p"]) >= -0.05
    e4 = gm(A["GLs"], A["D2p"]) <= 1.05
    s2 = bool(np.all(cand[~np.isnan(cand)] <= 4e6 / 8))
    f = lambda x: ("supported" if x else "not supported") if feas else "not judged (not feasible)"  # noqa: E731
    L += ["## Decisions (fixed before download)", "",
          f"- feasible: truth {len(vis)}, stations with >= 3: {int((per >= 3).sum())}, D2p reaches (a): {not np.all(np.isnan(A['D2p']))}",
          f"- E1 (D2p (c) median <= 1 %): {100 * np.nanmedian(c):.3f} % -> **{f(e1)}**",
          f"- E2 (R2w / D2p (a) <= 1.10): {gm(A['R2w'], A['D2p']):.3f} -> **{f(e2)}**",
          f"- E3 ((b) R2w - D2p >= -0.05): {np.nanmean(B['R2w'] - B['D2p']):+.3f} -> **{f(e3)}**",
          f"- E4 (GLs / D2p (a) <= 1.05): {gm(A['GLs'], A['D2p']):.3f} -> **{f(e4)}**",
          f"- S2 (list at recall 0.95 within the dial-up share): **{f(s2)}**; within the SBD share (9/day): "
          f"{'yes' if np.all(cand[~np.isnan(cand)] <= 9) else 'no'} (report only)",
          f"- **Overall: {f(e1 and e2 and e3 and e4)}**"]
    txt = "\n".join(L) + "\n"
    (RES / f"{TAG}_obs_confirm.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    {"select": select, "fetch": fetch, "run": run}[_s.argv[1]]()
