"""X13 data (SPEC/experiments.md X13): SCEDC Ridgecrest 2019-07-10 .. 07-12 (48 h).

    cd host && python realdata/fetch_x13.py picks      # events + vertical P picks of all stations -> seis_x13/picks.csv
    cd host && python realdata/fetch_x13.py stations   # choose the two auxiliary stations by pick count and distance
    cd host && python realdata/fetch_x13.py waves      # hourly miniSEED for CLC + auxiliary stations

Raw files stay out of git (host/realdata/seis_x13/ is ignored).
"""

import csv
import math
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "seis_x13"
UA = {"User-Agent": "Mozilla/5.0 (research data client)"}
T0 = datetime(2019, 7, 10)
HOURS = 48
BOX = dict(minlatitude=35.3, maxlatitude=36.3, minlongitude=-118.0, maxlongitude=-117.0)
EPI = (35.770, -117.599)
MAIN = "CLC"
NS = "{http://quakeml.org/xmlns/bed/1.2}"


def get(url, tries=4):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=180) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001
            if i == tries - 1:
                raise
            time.sleep(5 * (i + 1))


def iso(t):
    return t.strftime("%Y-%m-%dT%H:%M:%S")


def picks():
    OUT.mkdir(exist_ok=True)
    ev_rows, pk_rows = [], []
    for h in range(HOURS):
        a, b = T0 + timedelta(hours=h), T0 + timedelta(hours=h + 1)
        q = "&".join(f"{k}={v}" for k, v in BOX.items())
        url = f"https://service.scedc.caltech.edu/fdsnws/event/1/query?starttime={iso(a)}&endtime={iso(b)}&{q}&includearrivals=true"
        root = ET.fromstring(get(url))
        for ev in root.iter(NS + "event"):
            eid = ev.get("publicID").split("/")[-1]
            pref_o = ev.findtext(NS + "preferredOriginID")
            pref_m = ev.findtext(NS + "preferredMagnitudeID")
            org = next((o for o in ev.iter(NS + "origin") if o.get("publicID") == pref_o), None)
            mag = next((m for m in ev.iter(NS + "magnitude") if m.get("publicID") == pref_m), None)
            if org is None:
                continue
            t = org.find(NS + "time/" + NS + "value").text
            lat = float(org.find(NS + "latitude/" + NS + "value").text)
            lon = float(org.find(NS + "longitude/" + NS + "value").text)
            dep = org.find(NS + "depth/" + NS + "value")
            m = float(mag.find(NS + "mag/" + NS + "value").text) if mag is not None else float("nan")
            ev_rows.append((eid, t, lat, lon, float(dep.text) / 1000 if dep is not None else float("nan"), m))
            for pk in ev.iter(NS + "pick"):
                ph = pk.findtext(NS + "phaseHint")
                w = pk.find(NS + "waveformID")
                if ph != "P" or w is None or not w.get("channelCode", "").endswith("Z"):
                    continue
                pk_rows.append((eid, w.get("networkCode"), w.get("stationCode"), w.get("channelCode"),
                                pk.find(NS + "time/" + NS + "value").text))
        print(f"hour {h}: events {len(ev_rows)} picks {len(pk_rows)}", flush=True)
    with open(OUT / "events.csv", "w", newline="") as f:
        csv.writer(f).writerows([("event", "time", "lat", "lon", "depth_km", "mag")] + ev_rows)
    with open(OUT / "picks.csv", "w", newline="") as f:
        csv.writer(f).writerows([("event", "net", "sta", "cha", "time")] + pk_rows)


def dist_km(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(h))


def stations():
    rows = list(csv.DictReader(open(OUT / "picks.csv")))
    cnt = {}
    for r in rows:
        if r["net"] == "CI":
            cnt[r["sta"]] = cnt.get(r["sta"], 0) + 1
    txt = get("https://service.scedc.caltech.edu/fdsnws/station/1/query?net=CI&level=station&format=text").decode()
    coord = {}
    for line in txt.splitlines()[1:]:
        p = line.split("|")
        if len(p) > 3:
            coord[p[1]] = (float(p[2]), float(p[3]))
    best = {}
    for sta, c in cnt.items():
        if sta not in coord or sta == MAIN:
            continue
        d = dist_km(EPI, coord[sta])
        band = "30-80" if 30 <= d < 80 else "80-150" if 80 <= d < 150 else None
        if band and (band not in best or c > best[band][1]):
            best[band] = (sta, c, d)
    with open(OUT / "stations.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(("role", "sta", "picks", "dist_km"))
        w.writerow(("main", MAIN, cnt.get(MAIN, 0), round(dist_km(EPI, coord[MAIN]), 1)))
        for band, (sta, c, d) in sorted(best.items()):
            w.writerow((f"aux {band}", sta, c, round(d, 1)))
    print(open(OUT / "stations.csv").read())


def waves():
    stas = [r["sta"] for r in csv.DictReader(open(OUT / "stations.csv"))]
    for sta in stas:
        d = OUT / sta
        d.mkdir(exist_ok=True)
        for h in range(HOURS):
            fn = d / f"{h:02d}.mseed"
            if fn.exists() and fn.stat().st_size > 0:
                continue
            a, b = T0 + timedelta(hours=h), T0 + timedelta(hours=h + 1)
            for cha in ("HHZ", "EHZ"):
                data = get(f"https://service.scedc.caltech.edu/fdsnws/dataselect/1/query?net=CI&sta={sta}&loc=--&cha={cha}"
                           f"&starttime={iso(a)}&endtime={iso(b)}")
                if data:
                    fn.write_bytes(data)
                    (d / "channel.txt").write_text(cha)
                    break
        print(sta, "done", flush=True)


if __name__ == "__main__":
    {"picks": picks, "stations": stations, "waves": waves}[sys.argv[1]]()
