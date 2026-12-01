"""SM14 smoke and X76 confirmatory (SPEC/experiments.md SM14, X76; rules fixed before any audio was downloaded).
Reuses the X75 machinery (x75.py) with the X76 units, labels and windows.

    cd host && python3 -P exp2/x76.py fetch C 20C       # gibbon C (first 2 h), fin CINMS20C
    cd host && python3 -P exp2/x76.py sm14               # D2p only -> results/smoke/SM14_gibbon_fin.md
    cd host && python3 -P exp2/x76.py fetch              # remaining units of the GO kinds (+ cod)
    cd host && python3 -P exp2/x76.py run p|s            # primary / secondary detectors
    cd host && python3 -P exp2/x76.py report             # -> results/X76_confirmatory.md
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _jobs import JOBS  # noqa: E402,F401  (2 processes max)

import csv
import datetime as dt
import json
import struct
import subprocess
import urllib.request
import zlib

import numpy as np
import pandas as pd

import x75  # noqa: E402
from x52 import ROOT, tint  # noqa: E402

DATA = ROOT / "host" / "realdata" / "x76"
LAB = DATA / "labels"
RAW = DATA / "raw"
PCM = DATA / "pcm"
RES = ROOT / "results"
KINDS_FILE = RES / "smoke" / "SM14_kinds.json"
BASE = np.datetime64("2000-01-01T00:00:00", "ms")  # gibbon / fin labels are offsets from the file start
GIB_ZIP = "https://zenodo.org/api/records/3991714/files/Train.zip/content"
FIN_ZIP = "https://zenodo.org/api/records/4661495/files/TemporalContext-2021-FinWhale.zip/content"
SS = x75.SS

GIB = {"B": ("20160305_060000", 4), "BD": ("20160401_053700", 4), "AC": ("20160309_055600", 4),
       "SOL": ("20160405_053400", 4), "D": ("20160429_051600", 6), "C": ("20160501_051500", 2)}
FIN = {"16C": "CINMS16C/CINMS16C_disks02-04_df100/CINMS1$_disk04_110603_183500.df100.x",
       "17C": "CINMS17C/CINMS17C_disks01-04_df100/CINMS17C_d03_111211_113845.df100.x",
       "20C": "CINMS20C/CINMS20C_disks05-08_df100/CINMS20C_d07_130226_125845.d100.x",
       "23C": "CINMS23C/CINMS23C_disks05-09_df100/CINMS23C_d05_140224_064307.d100.x"}
COD = {"SB01_06": [SS + f"/sb01/sanctsound_sb01_06/audio/SanctSound_SB01_06_1677758490_{t}.flac" for t in ("191119173338", "191121093338")],
       "SB01_07": [SS + f"/sb01/sanctsound_sb01_07/audio/SanctSound_SB01_07_67403784_{t}.flac" for t in ("191210105804", "191214185804")]}

ALL = {**{u: ("cod", f"cod:{u}", COD[u]) for u in COD},
       **{f"gibbon_{u}": ("gib", f"gib:{u}", []) for u in GIB},
       **{f"fin_{u}": ("fin", f"fin:{u}", []) for u in FIN}}
SITE = {**{u: "SB01" for u in COD}, **{f"gibbon_{u}": "gibbon" for u in GIB}, **{f"fin_{u}": "CINMS-C" for u in FIN}}


# ---------------------------------------------------------------- labels
def fin_rows(key):
    f = LAB / ("annotations__raven_tables__" + FIN[key].replace("/", "__").replace("$", "S") + ".selections.txt")
    out = []
    with open(f, newline="", encoding="utf-8", errors="replace") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            if r["Species Code"].strip() == "Bp":
                a = float(r["File Offset (s)"])
                d = float(r["End Time (s)"]) - float(r["Begin Time (s)"])
                out.append((a, d))
    return sorted(out)


def labels(unit):
    src, key = x75.UNITS[unit][1].split(":")
    if src == "cod":
        out = []
        with open(LAB / f"SanctSound_{key}_atlanticcod.csv", newline="", encoding="utf-8-sig") as fh:
            for r in csv.DictReader(fh):
                ta, tb = x75._iso(r["ISOStartTime"]), x75._iso(r["ISOEndTime"])
                d = max(0.0, (tb - ta).total_seconds())
                out.append((np.datetime64(ta + dt.timedelta(seconds=d / 2), "ms"), d))
    elif src == "gib":
        out = []
        with open(LAB / f"g_HGSM3{key}_0+1_{GIB[key][0]}.data", newline="", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                a, b = float(r["Start"]), float(r["End"])
                out.append((BASE + np.timedelta64(int(round((a + b) / 2 * 1000)), "ms"), b - a))
    else:
        out = [(BASE + np.timedelta64(int(round((a + d / 2) * 1000)), "ms"), d) for a, d in fin_rows(key)]
    out.sort()
    return np.array([t for t, _ in out], dtype="datetime64[ms]"), np.array([d for _, d in out], float)


def unit_files(u):
    out = []
    for f in sorted((PCM / u).glob("*.s16")):
        meta = f.with_suffix(".json")
        t0 = np.datetime64(json.loads(meta.read_text())["t0"], "ms") if meta.exists() else x75.file_start(f.name)
        out.append((f, t0, f.stat().st_size // 2))
    return sorted(out, key=lambda r: r[1])


# ---------------------------------------------------------------- fetch
def _member(cdfile, name):
    for line in open(cdfile, encoding="utf-8"):
        p = line.split()
        if " ".join(p[:-4]) == name:
            m, cs, us, off = map(int, p[-4:])
            return m, cs, us, off
    raise KeyError(name)


def _get(url, a, b=None):
    rng = f"bytes={a}-" + ("" if b is None else str(b))
    return urllib.request.urlopen(urllib.request.Request(url, headers={"Range": rng, "User-Agent": "curl/8"}), timeout=300)


def _data_start(url, off):
    h = _get(url, off, off + 29).read()
    assert h[:4] == b"PK\x03\x04", "local header"
    n, e = struct.unpack("<HH", h[26:30])
    return off + 30 + n + e


def fetch_gibbon(key):
    u = f"gibbon_{key}"
    od = PCM / u
    od.mkdir(parents=True, exist_ok=True)
    stamp, hours = GIB[key]
    name = f"HGSM3{key}_0+1_{stamp}.wav"
    dst = od / (name[:-4] + ".s16")
    if dst.exists():
        return
    m, cs, us, off = _member(LAB / "cd_Train.txt", name)
    assert m == 8
    start = _data_start(GIB_ZIP, off)
    resp = _get(GIB_ZIP, start, start + cs - 1)
    dec = zlib.decompressobj(-15)
    buf, hdr, need, got, comp = b"", None, None, 0, 0
    tmp = dst.with_suffix(".part")
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", "9600", "-ac", "2", "-i", "pipe:0",
                           "-af", "pan=mono|c0=c0,aresample=resampler=soxr", "-ar", "4800", "-f", "s16le", str(tmp)],
                          stdin=subprocess.PIPE)
    while True:
        chunk = resp.read(1 << 20)
        if not chunk:
            break
        comp += len(chunk)
        out = dec.decompress(chunk)
        if hdr is None:
            buf += out
            i = buf.find(b"data")
            if i < 0:
                continue
            fmt = buf.find(b"fmt ")
            ch, sr = struct.unpack("<HI", buf[fmt + 10:fmt + 16])
            bits = struct.unpack("<H", buf[fmt + 22:fmt + 24])[0]
            assert (ch, sr, bits) == (2, 9600, 16), (ch, sr, bits)
            hdr = i + 8
            need = hours * 3600 * 9600 * 4
            out = buf[hdr:]
        take = out[:max(0, need - got)]
        ff.stdin.write(take)
        got += len(take)
        if got >= need:
            break
    resp.close()
    ff.stdin.close()
    assert ff.wait() == 0
    assert got == need, (got, need)
    tmp.rename(dst)
    dst.with_suffix(".json").write_text(json.dumps({"t0": str(BASE), "window_h": hours}))
    with open(od / "fetched.txt", "a") as fh:
        fh.write(f"{name}\t{comp}\n")
    print(u, name, f"{comp / 1e9:.3f} GB", flush=True)


def fetch_fin(key):
    u = f"fin_{key}"
    od = PCM / u
    od.mkdir(parents=True, exist_ok=True)
    name = "audio/" + FIN[key] + ".flac"
    dst = od / (FIN[key].rsplit("/", 1)[1].split(".")[0] + ".s16")
    if dst.exists():
        return
    m, cs, us, off = _member(LAB / "cd_fin.txt", name)
    start = _data_start(FIN_ZIP, off)
    data = _get(FIN_ZIP, start, start + cs - 1).read()
    assert len(data) == cs
    raw = RAW / (key + ".flac")
    raw.parent.mkdir(parents=True, exist_ok=True)
    raw.write_bytes(zlib.decompress(data, -15) if m == 8 else data)
    full = dst.with_suffix(".full")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af", "aresample=resampler=soxr", "-ar", "125",
                    "-ac", "1", "-f", "s16le", str(full)], check=True)
    raw.unlink()
    rows = fin_rows(key)
    a = int(np.floor(rows[0][0]))
    b = int(np.ceil(max(x + d for x, d in rows)))
    x = np.fromfile(full, dtype="<i2")
    x[a * 125:b * 125].tofile(dst)
    full.unlink()
    dst.with_suffix(".json").write_text(json.dumps({"t0": str(BASE + np.timedelta64(a * 1000, "ms")), "window_s": [a, b],
                                                     "file_s": len(x) / 125}))
    with open(od / "fetched.txt", "a") as fh:
        fh.write(f"{name}\t{cs}\n")
    print(u, name, f"{cs / 1e9:.3f} GB", flush=True)


def fetch(units):
    for u in units:
        kind = ALL[u][0]
        if kind == "gib":
            fetch_gibbon(u.split("_", 1)[1])
        elif kind == "fin":
            fetch_fin(u.split("_", 1)[1])
        else:
            x75.UNITS, x75.PCM, x75.RAW = {u: ALL[u]}, PCM, RAW
            x75.fetch([u])


# ---------------------------------------------------------------- wiring
def use(units):
    x75.UNITS = {u: ALL[u] for u in units}
    x75.KIND.update({"gib": (4800, [500, 2000]), "fin": (125, [15, 30])})
    x75.PCM = PCM
    x75.labels = labels
    x75.unit_files = unit_files
    x75.SITE = SITE
    x75.PREFIX = "X76"
    x75.TITLE = "# X76: second independent confirmatory on new units of feasible kinds, within-unit time-split selection (2026-12-01, confirmatory)"


def go_units():
    kinds = json.loads(KINDS_FILE.read_text())
    return [u for u in ALL if ALL[u][0] == "cod" or kinds.get(ALL[u][0], False)]


def sm14():
    units = ["gibbon_C", "fin_20C"]
    use(units)
    path = RES / "smoke" / "SM14_sums.csv.gz"
    x75.run(units, ["D2p"], path)
    df = pd.read_csv(path)
    expect = {"gibbon_C": 99, "fin_20C": 489}
    Lr = ["# SM14 smoke: feasibility per data kind, Hainan gibbon C and fin whale CINMS20C (2026-12-01, D2p only)", "",
          "| unit | hours in window | labels in window / expected | calls A / B | D2p held-out recall | checks |", "|---|---|---|---|---|---|"]
    kinds = {}
    for u in units:
        c = x75.label_check(u)
        val, na, nb = x75.unit_values(df, u, ["D2p"])
        good = c["inside"] >= 0.95 * expect[u] and min(na, nb) >= 10 and not np.isnan(val["D2p"]) and val["D2p"] >= 0.3
        kinds[ALL[u][0]] = bool(good)
        Lr.append(f"| {u} | {c['hours']:.1f} | {c['inside']} / {expect[u]} | {na} / {nb} | {val['D2p']:.3f} | {'GO' if good else 'NO-GO'} |")
    Lr += ["", "**Go/no-go per kind (fixed before the audio was downloaded):** " +
           "; ".join(f"{k}: {'GO (enters X76)' if v else 'NO-GO (left out of X76)'}" for k, v in kinds.items()) +
           ". Page-local and the other detectors were not computed; the smoke units stay in X76 if their kind is GO."]
    txt = "\n".join(Lr) + "\n"
    (RES / "smoke" / "SM14_gibbon_fin.md").write_text(txt)
    KINDS_FILE.write_text(json.dumps(kinds))
    print(txt)


def combined():
    a = pd.read_csv(RES / "X75_units.csv")
    b = pd.read_csv(RES / "X76_units.csv")
    d = pd.concat([x[x.excluded.isna() | (x.excluded == "")] for x in (a, b)])
    dd = (d.rec_R2w - d.rec_D2p).dropna()
    m, lo, hi, n = tint(dd)
    line = (f"\n## Combined with the seven feasible X75 units (descriptive, not a decision)\n\n"
            f"page-local minus D2p {m:+.3f} ({lo:+.3f} to {hi:+.3f}), {int((dd < 0).sum())} of {n} units negative, "
            f"exact sign-flip p = {x75.r1b.signflip(dd.values):.4f}\n")
    with open(RES / "X76_confirmatory.md", "a") as fh:
        fh.write(line)
    print(line)


if __name__ == "__main__":
    cmd = _s.argv[1] if len(_s.argv) > 1 else "report"
    if cmd == "fetch":
        names = _s.argv[2:]
        if names:
            fetch([("gibbon_" + n) if n in GIB else ("fin_" + n) if n in FIN else n for n in names])
        else:
            fetch(go_units())
    elif cmd == "sm14":
        sm14()
    elif cmd == "check":
        us = _s.argv[2:] or go_units()
        use(us)
        for u in us:
            print(u, x75.label_check(u), len(x75.segments(u)))
    elif cmd == "run":
        us = go_units()
        use(us)
        dets = ["D2p", "R2w"] if _s.argv[2] == "p" else ["D2", "G1", "G2", "RB", "Sp"]
        x75.run(us, dets, RES / f"X76_sums_{_s.argv[2]}.csv.gz")
    else:
        use(go_units())
        x75.report()
        combined()
