"""X26b data (SPEC/experiments.md X26b): three more Ridgecrest stations for the natural-event test.

Rule (fixed before any X26 result): for each epicentral distance band [0, 30), [30, 80), [80, 150) km, the CI station
with the most X13 catalog P picks, excluding CLC, JRC2, TEH; HHZ (else EHZ); the same 48 h as X13. A station whose
waveforms cannot be fetched is replaced by the next one in its band (reported).

    cd host && python realdata/fetch_x26b.py      # -> realdata/seis_x13/<STA>/*.mseed, seis_x13/stations_x26b.csv
"""

import csv
import sys
from datetime import timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fetch_x13 as F  # noqa: E402

USED = {"CLC", "JRC2", "TEH"}
BANDS = [(0, 30), (30, 80), (80, 150)]


def fetch(sta):
    d = F.OUT / sta
    d.mkdir(exist_ok=True)
    ok = 0
    for h in range(F.HOURS):
        fn = d / f"{h:02d}.mseed"
        if fn.exists() and fn.stat().st_size > 0:
            ok += 1
            continue
        a, b = F.T0 + timedelta(hours=h), F.T0 + timedelta(hours=h + 1)
        for cha in ("HHZ", "EHZ"):
            data = F.get(f"https://service.scedc.caltech.edu/fdsnws/dataselect/1/query?net=CI&sta={sta}&loc=--&cha={cha}"
                         f"&starttime={F.iso(a)}&endtime={F.iso(b)}")
            if data:
                fn.write_bytes(data)
                (d / "channel.txt").write_text(cha)
                ok += 1
                break
    return ok


def main():
    rows = list(csv.DictReader(open(F.OUT / "picks.csv")))
    cnt = {}
    for r in rows:
        if r["net"] == "CI":
            cnt[r["sta"]] = cnt.get(r["sta"], 0) + 1
    txt = F.get("https://service.scedc.caltech.edu/fdsnws/station/1/query?net=CI&level=station&format=text").decode()
    coord = {}
    for line in txt.splitlines()[1:]:
        p = line.split("|")
        if len(p) > 3:
            coord[p[1]] = (float(p[2]), float(p[3]))
    chosen = []
    for lo, hi in BANDS:
        cands = sorted(((c, s) for s, c in cnt.items() if s in coord and s not in USED
                        and lo <= F.dist_km(F.EPI, coord[s]) < hi), reverse=True)
        for c, s in cands:
            got = fetch(s)
            print(f"band {lo}-{hi}: {s} ({c} picks, {F.dist_km(F.EPI, coord[s]):.1f} km): {got}/{F.HOURS} hours", flush=True)
            if got >= F.HOURS * 0.9:
                chosen.append((f"x26b {lo}-{hi}", s, c, round(F.dist_km(F.EPI, coord[s]), 1), got))
                break
    with open(F.OUT / "stations_x26b.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(("role", "sta", "picks", "dist_km", "hours"))
        w.writerows(chosen)
    print(open(F.OUT / "stations_x26b.csv").read())


if __name__ == "__main__":
    main()
