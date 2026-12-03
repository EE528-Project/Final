"""SM16 selection and download (SPEC/experiments.md SM16 steps 1-3). Reads FDSN text/CSV/miniSEED as data only.

    cd host && python3 -P exp2/sm16_fetch.py select    # station list + 7-day window -> host/realdata/obs7d/select.json
    cd host && python3 -P exp2/sm16_fetch.py fetch     # miniSEED of the 4 stations x 7 days + ComCat M>=1 catalog
"""
import sys, json, math, time, csv, io, pathlib, urllib.request
from datetime import datetime, timedelta

ROOT = pathlib.Path(__file__).resolve().parents[2]
D = ROOT / "host" / "realdata" / "obs7d"
REF = (40.5, -125.5)
UA = {"User-Agent": "fdsn-client"}


def get(url, tries=4):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=300) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001
            if i == tries - 1:
                raise
            time.sleep(5 * (i + 1))


def hav(a, b, c, d):
    a, b, c, d = map(math.radians, (a, b, c, d))
    return 6371.0 * 2 * math.asin(math.sqrt(math.sin((c - a) / 2) ** 2 + math.cos(a) * math.cos(c) * math.sin((d - b) / 2) ** 2))


def ts(s):
    return datetime.strptime(s[:19], "%Y-%m-%dT%H:%M:%S")


def select():
    txt = get("https://service.earthscope.org/fdsnws/station/1/query?net=7D&level=channel&cha=HHZ,BHZ&latitude=40.5"
              "&longitude=-125.5&maxradius=1.35&format=text").decode()
    st = {}
    for line in txt.splitlines()[1:]:
        f = line.split("|")
        sta, cha, la, lo, rate, t0, t1 = f[1], f[3], float(f[4]), float(f[5]), float(f[14]), ts(f[15]), ts(f[16])
        km = hav(REF[0], REF[1], la, lo)
        if km > 150:
            continue
        if sta in st and st[sta]["cha"] == "HHZ":
            continue
        st[sta] = dict(cha=cha, lat=la, lon=lo, rate=rate, t0=t0, t1=t1, km=km)
    # ComCat M>=2 within 150 km of REF over the 7D span
    t_lo, t_hi = min(v["t0"] for v in st.values()), max(v["t1"] for v in st.values())
    q = (f"https://earthquake.usgs.gov/fdsnws/event/1/query?format=csv&starttime={t_lo:%Y-%m-%d}&endtime={t_hi:%Y-%m-%d}"
         f"&latitude={REF[0]}&longitude={REF[1]}&maxradiuskm=150&minmagnitude=2.0&eventtype=earthquake")
    ev = [ts(r["time"]) for r in csv.DictReader(io.StringIO(get(q).decode()))]
    best = None
    day = t_lo.replace(hour=0, minute=0, second=0) + timedelta(days=1)
    while day + timedelta(days=7) <= t_hi:
        a, b = day, day + timedelta(days=7)
        alive = [s for s, v in st.items() if v["t0"] <= a and v["t1"] >= b]
        if len(alive) >= 4:
            n = sum(1 for t in ev if a <= t < b)
            if best is None or n > best[0]:
                best = (n, a, alive)
        day += timedelta(days=1)
    n, a, alive = best
    pick = sorted(alive, key=lambda s: st[s]["km"])[:4]
    out = dict(start=a.isoformat(), days=7, n_m2=n, n_m2_total=len(ev), stations={s: {k: (v.isoformat() if isinstance(v, datetime) else v)
               for k, v in st[s].items()} for s in pick}, candidates=len(st))
    D.mkdir(parents=True, exist_ok=True)
    (D / "select.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


def fetch():
    sel = json.loads((D / "select.json").read_text())
    a = datetime.fromisoformat(sel["start"])
    total = 0
    for s, v in sel["stations"].items():
        for d in range(sel["days"]):
            t0, t1 = a + timedelta(days=d), a + timedelta(days=d + 1)
            f = D / f"{s}_{v['cha']}_{t0:%Y%m%d}.mseed"
            if f.exists() and f.stat().st_size > 0:
                total += f.stat().st_size
                continue
            data = get(f"https://service.earthscope.org/fdsnws/dataselect/1/query?net=7D&sta={s}&cha={v['cha']}"
                       f"&starttime={t0:%Y-%m-%dT%H:%M:%S}&endtime={t1:%Y-%m-%dT%H:%M:%S}")
            f.write_bytes(data)
            total += len(data)
            print(f.name, len(data), flush=True)
    lo = min(v["lat"] for v in sel["stations"].values()); la = sum(v["lat"] for v in sel["stations"].values()) / 4
    lon = sum(v["lon"] for v in sel["stations"].values()) / 4
    q = (f"https://earthquake.usgs.gov/fdsnws/event/1/query?format=csv&starttime={a:%Y-%m-%d}"
         f"&endtime={(a + timedelta(days=sel['days'] + 1)):%Y-%m-%d}&latitude={la:.3f}&longitude={lon:.3f}&maxradiuskm=230"
         "&minmagnitude=1.0&eventtype=earthquake")
    (D / "comcat_m1.csv").write_bytes(get(q))
    print("total bytes", total)


if __name__ == "__main__":
    {"select": select, "fetch": fetch}[sys.argv[1]]()
