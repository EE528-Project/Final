"""X133 (SPEC/experiments.md X133, fixed before download): warm-up residual eps at dense operating points, land seismic.

    cd host && python3 -P exp2/x133.py fetch            # HV 6 stations, 2021-09-10 + 21 d -> realdata/x133_land
    cd host && python3 -P exp2/x133.py run mech 0.005   # X131 land data, eps = 0.005
    cd host && python3 -P exp2/x133.py run conf 0.005   # new window
    cd host && python3 -P exp2/x133.py run conf 0.05    # new window, X131 eps (report)
    cd host && python3 -P exp2/x133.py report           # -> results/X133_land_eps.md
"""
import sys as _s, pathlib as _p, json, math
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from datetime import datetime, timedelta, timezone
ROOT = _p.Path(__file__).resolve().parents[2]
RES = ROOT / "results"
R = ROOT / "host" / "realdata"
OUTD = RES / "x133"
T0C = datetime(2021, 9, 10)


def fetch():
    import x131_fetch as XF
    import sm16_fetch as F
    D = R / "x133_land"; D.mkdir(exist_ok=True)
    tot = 0
    for s in "SDH UWB RIMD PUHI SBL WRM".split():
        for d in XF.days(T0C, 21):
            tot += XF.fdsn("https://service.earthscope.org/fdsnws/dataselect/1/query", "HV", s, "HHZ", d, d + timedelta(1), D / f"{s}_HHZ_{d:%Y%m%d}.mseed")
        print(s, tot, flush=True)
    (D / "comcat.csv").write_bytes(F.get("https://earthquake.usgs.gov/fdsnws/event/1/query?starttime=2021-09-09&endtime=2021-10-02"
                                         "&latitude=19.41&longitude=-155.28&maxradiuskm=15&format=csv"))
    (D / "stations.txt").write_bytes(F.get("https://service.earthscope.org/fdsnws/station/1/query?net=HV&sta=SDH,UWB,RIMD,PUHI,SBL,WRM"
                                           "&cha=HHZ&level=channel&starttime=2021-09-10T00:00:00&endtime=2021-10-01T00:00:00&format=text"))
    print("x133 land bytes", tot)


def run(which, eps):
    import x131
    from sm13 import P
    x131.lstar = lambda T: max(1, math.ceil(T / P * math.log(1.0 / eps)))   # schedule() looks lstar up in x131
    OUTD.mkdir(exist_ok=True)
    x131.RES = OUTD                                                         # rows -> results/x133/X131_rows_<cls>.jsonl
    cls = f"{which}_e{eps:g}"
    if which == "mech":
        x131.seismic_class(cls, R / "x131_land", "{sta}_HHZ_*.mseed", datetime(2021, 8, 20, tzinfo=timezone.utc), 21, [2.0, 25.0], True)
    else:
        x131.seismic_class(cls, R / "x133_land", "{sta}_HHZ_*.mseed", T0C.replace(tzinfo=timezone.utc), 21, [2.0, 25.0], True)


def report():
    import numpy as np
    import pandas as pd
    from scipy.stats import spearmanr
    L = ["# X133: warm-up residual eps at dense operating points, land seismic (2026-12-04, registered)", "",
         "Same grid, metric and preprocessing as X131. L = ceil(Ts/P ln(1/eps)). J = pairs / union against the streaming trigger, units pooled per configuration.", "",
         "| set | units | configs | J median | J min | share J >= 0.95 | truth | median abs detection diff |", "|---|---|---|---|---|---|---|---|"]
    sets = {}
    for f in sorted(OUTD.glob("X131_rows_*.jsonl")):
        df = pd.DataFrame([json.loads(l) for l in open(f)])
        c = df.cls.iloc[0]
        g = df.groupby(["Tb", "Ts", "k"]).sum(numeric_only=True).reset_index()
        g["J"] = g.m_fix / (g.n_str + g.n_fix - g.m_fix).clip(lower=1)
        g["dd"] = (g.d_fix - g.d_str) / g.n_truth.clip(lower=1)
        nt = int(df.groupby("unit").n_truth.first().sum())
        sets[c] = (g, df)
        L.append(f"| {c} | {df.unit.nunique()} | {len(g)} | {g.J.median():.4f} | {g.J.min():.4f} | {(g.J >= 0.95).mean():.2f} | {nt} | {g.dd.abs().median():.4f} |")
    # M1 on X131 land rows (eps = 0.05)
    x = pd.DataFrame([json.loads(l) for l in open(RES / "X131_rows_land.jsonl")])
    x["J"] = x.m_fix / (x.n_str + x.n_fix - x.m_fix).clip(lower=1)
    rho = spearmanr(x.n_str / 21.0, 1 - x.J).correlation
    L += ["", "## Decisions (fixed before download)", "",
          f"- M1 (X131 land, eps 0.05: Spearman(events/day, 1 - J) >= 0.5 over unit-configs): {rho:.3f} -> **{'supported' if rho >= 0.5 else 'not supported'}**"]
    if "mech_e0.005" in sets:
        g = sets["mech_e0.005"][0]
        L.append(f"- M2 (X131 land, eps 0.005: share J >= 0.95 >= 0.90): {(g.J >= 0.95).mean():.2f} -> **{'supported' if (g.J >= 0.95).mean() >= 0.90 else 'not supported'}**")
    if "conf_e0.005" in sets:
        g = sets["conf_e0.005"][0]
        c1, c2, c3 = g.J.median() >= 0.99, (g.J >= 0.95).mean() >= 0.90, g.dd.abs().median() <= 0.02
        L += [f"- C1 (new window, eps 0.005: J median >= 0.99): {g.J.median():.4f} -> **{'supported' if c1 else 'not supported'}**",
              f"- C2 (share J >= 0.95 >= 0.90): {(g.J >= 0.95).mean():.2f} -> **{'supported' if c2 else 'not supported'}**",
              f"- C3 (median |detection diff| <= 0.02): {g.dd.abs().median():.4f} -> **{'supported' if c3 else 'not supported'}**"]
    txt = "\n".join(L) + "\n"
    (RES / "X133_land_eps.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    c = _s.argv[1]
    if c == "fetch":
        fetch()
    elif c == "run":
        run(_s.argv[2], float(_s.argv[3]))
    else:
        report()
