"""X131 fetch (SPEC/experiments.md X131): four signal classes into their own directories (untrusted data, nothing executed).

    cd host && python3 -P exp2/x131_fetch.py land|struct|infra|acoustic
"""
import sys as _s, pathlib as _p, zipfile
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from datetime import datetime, timedelta
import sm16_fetch as F
ROOT = _p.Path(__file__).resolve().parents[2]
R = ROOT / "host" / "realdata"


def days(d0, n):
    return [d0 + timedelta(days=i) for i in range(n)]


def fdsn(base, net, sta, cha, t0, t1, f, loc="*"):
    if f.exists() and f.stat().st_size > 0:
        return f.stat().st_size
    try:
        f.write_bytes(F.get(f"{base}?net={net}&sta={sta}&loc={loc}&cha={cha}&starttime={t0:%Y-%m-%dT%H:%M:%S}&endtime={t1:%Y-%m-%dT%H:%M:%S}"))
    except Exception as e:  # noqa: BLE001
        print(net, sta, t0, "no data", e, flush=True)
        f.write_bytes(b"")
    return f.stat().st_size


def land():
    D = R / "x131_land"; D.mkdir(exist_ok=True)
    tot = 0
    for s in "SDH UWB RIMD PUHI SBL WRM".split():
        for d in days(datetime(2021, 8, 20), 21):
            tot += fdsn("https://service.earthscope.org/fdsnws/dataselect/1/query", "HV", s, "HHZ", d, d + timedelta(1), D / f"{s}_HHZ_{d:%Y%m%d}.mseed")
        print(s, tot, flush=True)
    (D / "comcat.csv").write_bytes(F.get("https://earthquake.usgs.gov/fdsnws/event/1/query?starttime=2021-08-19&endtime=2021-09-11"
                                         "&latitude=19.41&longitude=-155.28&maxradiuskm=15&format=csv"))
    (D / "stations.txt").write_bytes(F.get("https://service.earthscope.org/fdsnws/station/1/query?net=HV&sta=SDH,UWB,RIMD,PUHI,SBL,WRM"
                                           "&cha=HHZ&level=channel&starttime=2021-08-20&endtime=2021-09-10&format=text"))
    print("land bytes", tot)


def struct():
    D = R / "x131_struct"; D.mkdir(exist_ok=True)
    tot = 0
    for s in ("MIK", "MIKB"):
        for d in days(datetime(2024, 8, 5), 21):
            tot += fdsn("https://service.scedc.caltech.edu/fdsnws/dataselect/1/query", "CI", s, "HNZ", d, d + timedelta(1), D / f"{s}_HNZ_{d:%Y%m%d}.mseed")
        print(s, tot, flush=True)
    (D / "comcat.csv").write_bytes(F.get("https://earthquake.usgs.gov/fdsnws/event/1/query?starttime=2024-08-04&endtime=2024-08-27"
                                         "&latitude=34.1369&longitude=-118.126&maxradiuskm=50&minmagnitude=1.0&format=csv"))
    (D / "stations.txt").write_bytes(F.get("https://service.scedc.caltech.edu/fdsnws/station/1/query?net=CI&sta=MIK,MIKB&cha=HNZ"
                                           "&level=channel&starttime=2024-08-05T00:00:00&endtime=2024-08-26T00:00:00&format=text"))
    print("struct bytes", tot)


def infra():
    D = R / "x131_infra"; D.mkdir(exist_ok=True)
    tot = 0
    t0, t1 = datetime(2016, 7, 27, 4, 25, 30), datetime(2016, 8, 1, 22, 1, 0)
    for s in "YIF1 YIF2 YIF3 YIF4 YIF5".split():
        t = t0
        while t < t1:
            u = min(t1, t + timedelta(hours=6))
            tot += fdsn("https://service.earthscope.org/fdsnws/dataselect/1/query", "3E", s, "CDF", t, u, D / f"{s}_CDF_{t:%Y%m%dT%H%M%S}.mseed", loc="01")
            t = u
        print(s, tot, flush=True)
    (D / "stations.txt").write_bytes(F.get("https://service.earthscope.org/fdsnws/station/1/query?net=3E&sta=YIF1,YIF2,YIF3,YIF4,YIF5"
                                           "&cha=CDF&level=channel&starttime=2016-07-27&endtime=2016-08-02&format=text"))
    print("infra bytes", tot)


def acoustic():
    D = R / "x131_acoustic"; D.mkdir(exist_ok=True)
    for nm in ("README.txt", "annotation_Files.zip", "wav_Files.zip"):
        f = D / nm
        if not (f.exists() and f.stat().st_size > 0):
            f.write_bytes(F.get(f"https://zenodo.org/records/4656848/files/{nm}"))
        print(nm, f.stat().st_size, flush=True)
    for nm in ("annotation_Files.zip", "wav_Files.zip"):
        with zipfile.ZipFile(D / nm) as z:
            for m in z.infolist():
                q = (D / "x" / m.filename).resolve()
                if not str(q).startswith(str((D / "x").resolve())) or m.is_dir():
                    continue
                if not q.suffix.lower() in (".wav", ".txt", ".csv", ".raven"):
                    continue
                q.parent.mkdir(parents=True, exist_ok=True)
                q.write_bytes(z.read(m))
    print("acoustic extracted")


if __name__ == "__main__":
    {"land": land, "struct": struct, "infra": infra, "acoustic": acoustic}[_s.argv[1]]()
