"""X148 (SPEC/experiments.md X148, fixed before computing): main OBS test (X135 rules) on the same 20 stations'
pressure channels (HDH hydrophone if present, else BDH differential pressure gauge).

    cd host && python3 -P exp2/x148.py setup | fetch | run | report
    cd host && python3 -P exp2/x148.py dep <tag>      # one deployment (subprocess: sm16 reads OBS_DIR at import)
"""
import sys as _s, pathlib as _p, os, csv, gzip, json, shutil, subprocess, time, urllib.request
from datetime import datetime, timedelta
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
ROOT = _p.Path(__file__).resolve().parents[2]
RES = ROOT / "results"
OUTD = RES / "x148"
RD = ROOT / "host" / "realdata"
DEPS = {"X116b": ("obs7d_x116b", "7D"), "X120": ("obs_aacse", "XO"), "X123": ("obs_gorda", "Z5"),
        "X129bw1": ("obs_aacse2_w1", "XO")}
UA = {"User-Agent": "fdsn-client"}


def get(url, tries=4):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=600) as r:
                return r.read()
        except Exception:  # noqa: BLE001
            if i == tries - 1:
                raise
            time.sleep(10 * (i + 1))


def pdir(tag):
    return RD / ("obsP_" + DEPS[tag][0])


def setup():
    for tag, (d, net) in DEPS.items():
        sel = json.loads((RD / d / "select.json").read_text())
        a = datetime.fromisoformat(sel["start"]); b = a + timedelta(days=sel["days"])
        sta = ",".join(sel["stations"])
        txt = get(f"https://service.earthscope.org/fdsnws/station/1/query?net={net}&sta={sta}&cha=HDH,BDH"
                  f"&starttime={a:%Y-%m-%d}&endtime={b:%Y-%m-%d}&level=channel&format=text").decode()
        ch = {}
        for line in txt.splitlines()[1:]:
            f = line.split("|")
            s, c, r = f[1], f[3], float(f[14])
            if s not in ch or (c == "HDH" and ch[s][0] != "HDH"):
                ch[s] = (c, r)
        for s, v in sel["stations"].items():
            v["cha"], v["rate"] = ch[s]
        sel["net"] = net
        D = pdir(tag); D.mkdir(exist_ok=True)
        (D / "select.json").write_text(json.dumps(sel, indent=1, default=str))
        shutil.copy(RD / d / "comcat_m1.csv", D / "comcat_m1.csv")
        print(tag, {s: v["cha"] + "@" + str(v["rate"]) for s, v in sel["stations"].items()})


def fetch():
    total = 0
    for tag in DEPS:
        D = pdir(tag); sel = json.loads((D / "select.json").read_text())
        a = datetime.fromisoformat(sel["start"])
        for s, v in sel["stations"].items():
            for d in range(sel["days"]):
                t0, t1 = a + timedelta(days=d), a + timedelta(days=d + 1)
                f = D / f"{s}_{v['cha']}_{t0:%Y%m%d}.mseed"
                if not (f.exists() and f.stat().st_size > 0):
                    f.write_bytes(get(f"https://service.earthscope.org/fdsnws/dataselect/1/query?net={sel['net']}&sta={s}"
                                      f"&cha={v['cha']}&starttime={t0:%Y-%m-%dT%H:%M:%S}&endtime={t1:%Y-%m-%dT%H:%M:%S}"))
                total += f.stat().st_size
            print(tag, s, total // 2**20, "MB", flush=True)
    print("total MB", total // 2**20)


def dep(tag):
    os.environ["OBS_DIR"] = str(pdir(tag))
    import sm16
    from multiprocessing import Pool
    with Pool(2) as pool:
        res = pool.map(sm16.run, list(sm16.SEL["stations"]), chunksize=1)
    rows = [r for rs, _, _ in res for r in rs]
    OUTD.mkdir(exist_ok=True)
    with gzip.open(OUTD / f"{tag}_curves.csv.gz", "wt", newline="") as fh:
        w = csv.writer(fh); w.writerow(sm16.sm15.COLS); w.writerows(rows)


def run():
    for tag in DEPS:
        print("===", tag, flush=True)
        subprocess.run([_s.executable, "-P", __file__, "dep", tag], check=True)


def report():
    import numpy as np
    import pandas as pd
    src = (_p.Path(__file__).parent / "x135.py").read_text().split("\nL = [")[0]
    ns = {"__file__": str(_p.Path(__file__).parent / "x135.py")}
    _s.argv = ["x135"]
    exec(compile(src, "x135.py", "exec"), ns)
    held = ns["held"]
    L = ["# X148: main OBS test on the 20 stations' pressure channels (registered; X135 rules)", "",
         "| dep | station | channel | truth | D2p bytes | GLs / D2p | R2w / D2p |", "|---|---|---|---|---|---|---|"]
    a, reach = [], []
    for tag in DEPS:
        sel = json.loads((pdir(tag) / "select.json").read_text())
        df = pd.read_csv(OUTD / f"{tag}_curves.csv.gz")
        df = df[df.n_truth > 0].copy()
        df["recall"] = df.tp / df.n_truth.clip(lower=1)
        nt = df.groupby("group").n_truth.first()
        d, g, r = held(df, "D2p", 0.95), held(df, "GLs", 0.95), held(df, "R2w", 0.95)
        for u in sorted(d):
            gr = g[u] / d[u] if np.isfinite(d[u]) and np.isfinite(g.get(u, np.nan)) else np.nan
            rr = r[u] / d[u] if np.isfinite(d[u]) and np.isfinite(r.get(u, np.nan)) else np.nan
            if np.isfinite(d[u]):
                reach.append(np.isfinite(g.get(u, np.nan)))
            if np.isfinite(gr):
                a.append(gr)
            L.append(f"| {tag} | {u} | {sel['stations'][u]['cha']} | {nt[u]} | {'n.r.' if not np.isfinite(d[u]) else f'{d[u]:.0f}'} | "
                     f"{'n.r.' if not np.isfinite(gr) else f'{gr:.3f}'} | {'n.r.' if not np.isfinite(rr) else f'{rr:.2f}'} |")
    a = np.array(a); ok = int(np.sum(a <= 1.05)); w = ok / len(a) if len(a) else np.nan
    L += ["", "## Decisions (fixed before computing)", "",
          f"- P1 (GLs / D2p within 5 % or lower on >= 90 % of finite stations): {ok} / {len(a)} ({w:.2f}; lower than 0.95 on {int(np.sum(a < 0.95))}) -> **{'supported' if w >= 0.90 else 'not supported'}**",
          f"- P2 (GLs reaches 0.95 wherever D2p does): {sum(reach)} / {len(reach)} -> **{'supported' if all(reach) else 'not supported'}**"]
    txt = "\n".join(L) + "\n"; (RES / "X148_pressure.md").write_text(txt); print(txt)


if __name__ == "__main__":
    c = _s.argv[1]
    dep(_s.argv[2]) if c == "dep" else {"setup": setup, "fetch": fetch, "run": run, "report": report}[c]()
