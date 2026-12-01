"""X75 independent confirmatory and SM13 smoke (SPEC/experiments.md X75, SM13; rules fixed before any audio was
downloaded). Sixteen new battery-recorder units, within-unit time-split selection at a budget of 10x.

    cd host && python3 -P exp2/x75.py fetch [unit ...]   # download, decode to f_w (int16), delete the original
    cd host && python3 -P exp2/x75.py sm13               # smoke: D2p only on MB01_02, SB01_01
    cd host && python3 -P exp2/x75.py run                # all detectors, sums per (unit, half, in-span)
    cd host && python3 -P exp2/x75.py report             # -> results/X75_confirmatory.md
"""

import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from _jobs import JOBS  # noqa: E402  (2 processes max)

import csv
import datetime as dt
import gzip
import json
import re
import subprocess
from multiprocessing import Pool

import numpy as np
import pandas as pd
import scipy.signal
import scipy.stats

import core  # noqa: E402
import dets as D  # noqa: E402
import r1b  # noqa: E402
import sm8  # noqa: E402
import sm10  # noqa: E402
import x52  # noqa: E402
import x67c  # noqa: E402
from x52 import P, ROOT, golden, tint  # noqa: E402

NPG = 64
L = NPG * P
A0 = 16 * P
TOL = DMERGE = 2048
DATA = ROOT / "host" / "realdata" / "dec"
LAB = DATA / "labels"
RAW = DATA / "raw"
PCM = DATA / "pcm"
RES = ROOT / "results"
SUMS = RES / "X75_sums.csv.gz"
SM13_SUMS = RES / "smoke" / "SM13_sums.csv.gz"
DETS = ["D2p", "D2", "R2w", "G1", "G2", "RB", "Sp"]
PREFIX = "X75"  # x76.py reuses this module with PREFIX = "X76"
TITLE = "# X75: independent confirmatory on new battery-recorder units, within-unit time-split selection (2026-12-01, confirmatory)"
KIND = {"harp": (500, [20, 100]), "ssb": (250, [15, 60]), "cod": (2000, [50, 400]), "abz": (250, [20, 30])}

G = "https://storage.googleapis.com/noaa-passive-bioacoustic"
A18 = G + "/dclde/2018/audio/dclde_2018"
A15 = G + "/dclde/2015/audio/dclde_2015"
SS = G + "/sanctsound/audio"


def _x(d, names):
    return [f"{d}/audio/{n}" for n in names]


UNITS = {
    "WAT-BP_01": ("harp", "d18:WAT_BP", _x(A18 + "_wat-bp_01_161002_lf", ["WAT_BP_01_161002_000000.df100.x.flac"])),
    "WAT-HZ_01": ("harp", "d18:WAT_HZ", _x(A18 + "_wat-hz_01_151209_lf", [f"WAT_HZ_01_{t}.df100.x.flac" for t in
                                            ("151209_000000", "160109_000000", "160217_000000", "160217_221115")])
                  + _x(A18 + "_wat-hz_01_151004_lf", ["WAT_HZ_01_160124_000000.df100.x.flac"])),
    "HAT-A_02": ("harp", "d18:HAT_A", _x(A18 + "_hat-a_02_121021_lf", [f"HAT_A_02_{t}.d100.x.flac" for t in
                                          ("121021_000000", "121023_142845", "121027_165729")])),
    "HAT-A_03": ("harp", "d18:HAT_A", _x(A18 + "_hat-a_03_130909_lf", [f"HAT_A_03_{t}.d100.x.flac" for t in
                                          ("130909_000000", "130911_032345")])),
    "CINMS-B_18": ("harp", "d15:cinms-b", _x(A15 + "_cinms-b_18_summer_lf", ["CINMS18B_d06_120622_055731.d100.x.flac"])),
    "CINMS-B_19": ("harp", "d15:cinms-b", _x(A15 + "_cinms-b_19_fall_lf", [f"CINMS19B_d06_{t}.d100.x.flac" for t in
                                             ("121030_215730", "121104_134730")])),
    "DCPP-A_01": ("harp", "d15:dcpp-a", _x(A15 + "_dcpp-a_01_fall_lf", ["DCPP01A_d01_121112_122652.d100.x.flac"])),
    "DCPP-A_02": ("harp", "d15:dcpp-a", _x(A15 + "_dcpp-a_02_summer_lf", ["DCPP02A_d11_130719_142218.d100.x.flac"])),
    "DCPP-C_01": ("harp", "d15:dcpp-c", _x(A15 + "_dcpp-c_01_fall_lf", ["DCPP01C_d01_121111_174845.d100.x.flac"])),
    "CI03_04": ("ssb", "ssb:ci03_04", [SS + "/ci03/sanctsound_ci03_04/audio/SanctSound_CI03_04_671625254_200930100647.flac"]),
    "MB01_02": ("ssb", "ssb:mb01_02", [SS + "/mb01/sanctsound_mb01_02/audio/SanctSound_MB01_02_671391784_190730164312.flac"]),
    "CI01_05": ("ssb", "ssb:ci01_05", [SS + f"/ci01/sanctsound_ci01_05/audio/SanctSound_CI01_05_671391784_{t}.flac"
                                        for t in ("200824065755", "200906044630")]),
    "SB01_01": ("cod", "cod:sb01_01", [SS + f"/sb01/sanctsound_sb01_01/audio/SanctSound_SB01_01_1678032935_{t}.flac"
                                        for t in ("20181207T191857Z", "20181225T191608Z")]),
    "SB01_12": ("cod", "cod:sb01_12", [SS + f"/sb01/sanctsound_sb01_12/audio/SanctSound_SB01_12_67678214_{t}.flac"
                                        for t in ("201026172217", "201106012217", "201117172218", "201118132218")]),
    "greenwich2015": ("abz", "abz:greenwich2015", []),
    "kerguelen2005": ("abz", "abz:kerguelen2005", []),
}
ORDER = ["MB01_02", "SB01_01"] + [u for u in UNITS if u not in ("MB01_02", "SB01_01")]
SITE = {"CINMS-B_18": "CINMS-B", "CINMS-B_19": "CINMS-B", "DCPP-A_01": "DCPP-A", "DCPP-A_02": "DCPP-A",
        "HAT-A_02": "HAT-A", "HAT-A_03": "HAT-A", "SB01_01": "SB01", "SB01_12": "SB01"}


# ---------------------------------------------------------------- time stamps and labels
def file_start(name):
    m = re.search(r"_(\d{8}T\d{6})Z", name)
    if m:
        return np.datetime64(dt.datetime.strptime(m.group(1), "%Y%m%dT%H%M%S"), "ms")
    m = re.search(r"_(\d{12})\.", name)
    if m:
        return np.datetime64(dt.datetime.strptime(m.group(1), "%y%m%d%H%M%S"), "ms")
    m = re.search(r"_(\d{6}_\d{6})", name)
    if m:
        return np.datetime64(dt.datetime.strptime(m.group(1), "%y%m%d_%H%M%S"), "ms")
    return sm10.file_start(name)


def _iso(s):
    t = dt.datetime.fromisoformat(s.strip().replace("Z", "+00:00"))
    if t.tzinfo is not None:
        t = t.astimezone(dt.timezone.utc).replace(tzinfo=None)
    return t


def labels(unit):
    """Return (truth times datetime64[ms], durations in s or NaN)."""
    src, key = UNITS[unit][1].split(":")
    rows = set()
    if src in ("d18", "d15"):
        files = (sorted(LAB.glob(f"{key}_LF_*.csv")) if src == "d18" else
                 [LAB / f"{key}_annotations_lf_eval.csv", LAB / f"{key}_seasonal_annotations_lf_dev.csv"])
        for f in files:
            if not f.exists():
                continue
            with open(f, newline="", encoding="utf-8-sig", errors="replace") as fh:
                for r in csv.reader(fh):
                    if len(r) >= 5 and r[2].strip() == "Bm":
                        rows.add((r[3].strip(), r[4].strip()))
        out = []
        for a, b in rows:
            ta, tb = _iso(a), _iso(b)
            out.append((ta + (tb - ta) / 2, (tb - ta).total_seconds()))
    elif src == "ssb":
        with open(LAB / f"sanctsound_{key}_bluewhale_manual.csv", newline="", encoding="utf-8-sig") as fh:
            out = [(_iso(r["ISOStartTime"]) + dt.timedelta(seconds=5), np.nan) for r in csv.DictReader(fh)]
    elif src == "cod":
        out = []
        with open(LAB / f"sanctsound_{key}_atlanticcod.csv", newline="", encoding="utf-8-sig") as fh:
            for r in csv.DictReader(fh):
                ta, tb = _iso(r["ISOStartTime"]), _iso(r["ISOEndTime"])
                d = max(0.0, (tb - ta).total_seconds())
                out.append((ta + dt.timedelta(seconds=d / 2), d))
    else:  # abz, as sm10.labels
        out = []
        with open(DATA / "abz" / "train" / "annotations" / f"{key}.csv", newline="", encoding="utf-8", errors="replace") as fh:
            for r in csv.DictReader(fh):
                if r["annotation"] in sm10.POS:
                    ta, tb = _iso(r["start_datetime"]), _iso(r["end_datetime"])
                    out.append((ta + (tb - ta) / 2, (tb - ta).total_seconds()))
    out.sort()
    return np.array([t for t, _ in out], dtype="datetime64[ms]"), np.array([d for _, d in out], float)


# ---------------------------------------------------------------- fetch and decode
def fetch(units):
    RAW.mkdir(parents=True, exist_ok=True)
    for u in units:
        kind, _, urls = UNITS[u]
        fw = KIND[kind][0]
        od = PCM / u
        od.mkdir(parents=True, exist_ok=True)
        if kind == "abz":
            if not any((DATA / "abz" / "train" / "audio" / UNITS[u][1].split(":")[1]).glob("*.wav")):
                subprocess.run([_s.executable, "-P", str(_p.Path(__file__).parent / "x75_zipfetch.py"), str(LAB),
                                str(DATA / "abz"), UNITS[u][1].split(":")[1]], check=True)
            continue
        for url in urls:
            name = url.rsplit("/", 1)[1]
            dst = od / (name.split(".")[0] + ".s16")
            if dst.exists():
                continue
            raw = RAW / name
            subprocess.run(["curl", "-sS", "--fail", "--retry", "8", "--retry-all-errors", "-C", "-", "-o", str(raw), url], check=True)
            tmp = dst.with_suffix(".part")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af", "aresample=resampler=soxr",
                            "-ar", str(fw), "-ac", "1", "-f", "s16le", str(tmp)], check=True)
            tmp.rename(dst)
            sz = raw.stat().st_size
            raw.unlink()
            with open(od / "fetched.txt", "a") as fh:
                fh.write(f"{name}\t{sz}\n")
            print(u, name, f"{sz / 1e9:.3f} GB", flush=True)


# ---------------------------------------------------------------- segments
def unit_files(u):
    kind = UNITS[u][0]
    if kind == "abz":
        d = DATA / "abz" / "train" / "audio" / UNITS[u][1].split(":")[1]
        return [(f, sm10.file_start(f.name), len(sm10.read(f))) for f in sorted(d.glob("*.wav"))]
    out = [(f, file_start(f.name), f.stat().st_size // 2) for f in sorted((PCM / u).glob("*.s16"))]
    return sorted(out, key=lambda r: r[1])


def segments(u):
    fw = KIND[UNITS[u][0]][0]
    segs = []
    for f, t0, n in unit_files(u):
        for k in range(n // L):
            segs.append((f, k, t0 + np.timedelta64(int(round(k * L * 1000 / fw)), "ms")))
    segs.sort(key=lambda s: s[2])
    return segs


def spans(u):
    fw = KIND[UNITS[u][0]][0]
    return [(t0, t0 + np.timedelta64(int(round(n * 1000 / fw)), "ms")) for _, t0, n in unit_files(u)]


def read_seg(u, f, k):
    if UNITS[u][0] == "abz":
        return sm10.read(f)[k * L:(k + 1) * L]
    return np.asarray(np.memmap(f, dtype="<i2", mode="r", offset=2 * k * L, shape=(L,)), dtype=np.int64)


def run_trial(tr, dets):
    """Same as sm8.run_trial, restricted to the detectors in `dets`."""
    y = golden.filter_y(tr["x"], tr["h"], 0, len(tr["x"]) // P).astype(float)
    n = len(y)
    truth = tr["truth"][tr["truth"] >= A0] - A0
    n_s = n - A0
    ideal = core.ideal_bytes(truth, n_s)
    rows = []
    for det, fn, kw in sm8.grid():
        if det not in dets:
            continue
        z, s, _ = fn(y, x=tr["x"], h=tr["h"], **kw) if det == "Sp" else fn(y, **kw)
        ev = core.events if det == "D2" else core.events_paged
        for kb in D.KGRID:
            pos = ev(z, s, kb, kb, 0, tr["dmerge"])
            pos = pos[pos >= A0] - A0
            rows.append((det, D.sname("X", kw), float(kb), len(truth), len(pos), core.match(pos, truth, tr["tol"]),
                         core.match(pos, truth, 64), core.nbytes(pos, n_s), ideal, n_s))
    return rows


def work(task):
    u, items, dets = task
    kind = UNITS[u][0]
    fw, band = KIND[kind]
    h = list(x52.stress.quantize(scipy.signal.firwin(16, band, pass_zero=False, fs=fw)))
    lab, _ = labels(u)
    seglen = np.timedelta64(int(round(L * 1000 / fw)), "ms")
    acc = {}
    for f, k, s0, half, insp in items:
        x = read_seg(u, _p.Path(f), k)
        s0 = np.datetime64(s0, "ms")
        rel = (lab[(lab >= s0) & (lab < s0 + seglen)] - s0) / np.timedelta64(1, "ms") * fw / 1000
        tr = dict(x=x, h=h, truth=np.sort(np.rint(rel).astype(np.int64)), tol=TOL, dmerge=DMERGE)
        for r in run_trial(tr, dets):
            key = (half, insp) + r[:3]
            acc[key] = acc.get(key, 0) + np.array(r[3:], np.int64)
    return u, acc


def tasks(units, dets, chunk=24):
    out = []
    for u in units:
        segs = segments(u)
        lab, _ = labels(u)
        sp = spans(u)
        inl = np.array([any(a <= t < b for a, b in sp) for t in lab], bool)
        lo, hi = (lab[inl].min(), lab[inl].max()) if inl.any() else (None, None)
        fw = KIND[UNITS[u][0]][0]
        seglen = np.timedelta64(int(round(L * 1000 / fw)), "ms")
        nA = len(segs) // 2
        items = []
        for i, (f, k, s0) in enumerate(segs):
            insp = int(lo is not None and s0 + seglen > lo and s0 <= hi)
            items.append((str(f), k, str(s0), "A" if i < nA else "B", insp))
        out += [(u, items[j:j + chunk], dets) for j in range(0, len(items), chunk)]
    return out


def run(units, dets, path):
    T = tasks(units, dets)
    T.sort(key=lambda t: -len(t[1]))
    print(f"{len(T)} tasks", flush=True)
    tot = {}
    with Pool(JOBS) as pool:
        for i, (u, acc) in enumerate(pool.imap_unordered(work, T)):
            for k, v in acc.items():
                kk = (u,) + k
                tot[kk] = tot.get(kk, 0) + v
            if i % 50 == 0:
                print(i, u, flush=True)
    with gzip.open(path, "wt", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["unit", "half", "inspan", "det", "struct", "knob", "n_truth", "M", "tp", "tp64", "bytes", "ideal", "n"])
        for k in sorted(tot):
            w.writerow(list(k) + tot[k].tolist())


# ---------------------------------------------------------------- analysis
def unit_values(df, u, dets, inspan_only=False):
    du = df[df.unit == u]
    if inspan_only:
        du = du[du.inspan == 1]
    pa, pb = x67c.pooled(du[du.half == "A"]), x67c.pooled(du[du.half == "B"])
    na = int(pa[pa.det == "D2p"].n_truth.max()) if len(pa) else 0
    nb = int(pb[pb.det == "D2p"].n_truth.max()) if len(pb) else 0
    val = {}
    for d in dets:
        v = [x67c.fold(pa, pb, d), x67c.fold(pb, pa, d)] if min(na, nb) >= 10 else [np.nan, np.nan]
        val[d] = np.nan if any(np.isnan(v)) else float(np.mean(v))
    return val, na, nb


def label_check(u):
    lab, dur = labels(u)
    sp = spans(u)
    inl = np.array([any(a <= t < b for a, b in sp) for t in lab], bool)
    fw = KIND[UNITS[u][0]][0]
    gaps = [(sp[i][1] - sp[i + 1][0]) / np.timedelta64(1, "s") for i in range(len(sp) - 1)]
    return dict(labels=len(lab), inside=int(inl.sum()), dur_med=float(np.nanmedian(dur[inl])) if inl.any() and
                not np.isnan(dur[inl]).all() else np.nan, page_s=P / fw, overlap_s=max(gaps) if gaps else 0.0,
                hours=sum((b - a) / np.timedelta64(1, "s") for a, b in sp) / 3600)


def sm13():
    units = ["MB01_02", "SB01_01"]
    run(units, ["D2p"], SM13_SUMS)
    df = pd.read_csv(SM13_SUMS)
    expect = {"MB01_02": 122, "SB01_01": 84}
    Lr = ["# SM13 smoke: SoundTrap ST500 pipeline, MB01_02 (blue B call) and SB01_01 (cod) (2026-12-01, D2p only)", "",
          "| unit | hours | labels in file spans / expected | max overlap of consecutive files (s; negative = gap) | calls A / B | D2p held-out recall | checks |",
          "|---|---|---|---|---|---|---|"]
    ok = True
    for u in units:
        c = label_check(u)
        val, na, nb = unit_values(df, u, ["D2p"])
        good = c["overlap_s"] <= 1.0 and c["inside"] >= 0.95 * expect[u] and min(na, nb) >= 10
        ok &= good
        Lr.append(f"| {u} | {c['hours']:.1f} | {c['inside']} / {expect[u]} | {c['overlap_s']:.1f} | {na} / {nb} | "
                  f"{val['D2p']:.3f} | {'pass' if good else 'FAIL'} |")
    Lr += ["", f"**Go/no-go (fixed before the audio was downloaded): {'GO' if ok else 'NO-GO'}** "
           "(decode and time stamps consistent, >= 95 % of the expected calls inside the files, >= 10 calls per half). "
           "Page-local and the other detectors were not computed; both units stay in X75."]
    txt = "\n".join(Lr) + "\n"
    (RES / "smoke" / "SM13_soundtrap.md").write_text(txt)
    print(txt)


def stats_line(dd, eq=None):
    dd = np.asarray(dd, float)
    dd = dd[~np.isnan(dd)]
    if len(dd) < 2:
        return np.nan, np.nan, np.nan, 1.0, len(dd)
    m, lo, hi, n = tint(dd)
    return m, lo, hi, r1b.signflip(dd), n


def report():
    parts = sorted(RES.glob(f"{PREFIX}_sums_*.csv.gz"))
    df = pd.concat([pd.read_csv(f) for f in parts]) if parts else pd.read_csv(SUMS)
    assert not df.duplicated(["unit", "half", "inspan", "det", "struct", "knob"]).any(), "unit in two parts"
    units = list(UNITS)
    rows, notes = [], []
    for u in units:
        c = label_check(u)
        val, na, nb = unit_values(df, u, DETS)
        vs, _, _ = unit_values(df, u, DETS, inspan_only=True)
        allp = x67c.pooled(df[df.unit == u])
        q = allp[allp.det == "D2p"]
        r5 = q[q.rho <= 5].recall.max() if (q.rho <= 5).any() else np.nan
        r20 = q[q.rho <= 20].recall.max() if (q.rho <= 20).any() else np.nan
        du = df[(df.unit == u) & (df.det == "D2p")]
        if du.empty:
            dens = np.nan
        else:
            first = du.groupby(["struct", "knob"]).sum(numeric_only=True).iloc[0]
            dens = first.n_truth / max(1.0, first.n / P)
        reason = ("calls per half < 10" if min(na, nb) < 10 else "no configuration within budget" if
                  any(np.isnan(val[d]) for d in ("D2p", "R2w")) else "D2p held-out < 0.3" if val["D2p"] < 0.3 else "")
        rows.append(dict(unit=u, kind=UNITS[u][0], site=SITE.get(u, u), calls_A=na, calls_B=nb, **c,
                         **{f"rec_{d}": val[d] for d in DETS}, **{f"span_{d}": vs[d] for d in DETS},
                         slope=r20 - r5, density=dens, len_page=c["dur_med"] / c["page_s"], excluded=reason))
    U = pd.DataFrame(rows)
    U.to_csv(RES / f"{PREFIX}_units.csv", index=False)
    inc = U[U.excluded == ""].copy()
    inc["d"] = inc.rec_R2w - inc.rec_D2p
    m, lo, hi, p, n = stats_line(inc.d)
    if n < 8:
        verdict = f"not judged: power insufficient ({n} units included)"
    elif hi < 0 and p <= 0.05:
        verdict = "page-local loss replicated on independent recordings"
    elif lo > -0.03:
        verdict = "no page-local loss on independent recordings"
    else:
        verdict = "inconclusive"
    Lr = [TITLE, "",
          f"Units: {len(U)} defined, {n} included. Excluded: " +
          ("; ".join(f"{r.unit} ({r.excluded})" for r in U.itertuples() if r.excluded) or "none") + ".", "",
          f"**Primary decision (fixed before the audio was downloaded): {verdict}** "
          f"(page-local minus page-scoped stateful {m:+.3f}, 95 % t {lo:+.3f} to {hi:+.3f}, exact sign-flip p = {p:.4f}, "
          f"{int((inc.d < 0).sum())} of {n} units negative)", "",
          "## Secondary (report; G2 equivalence within +-0.05)", "",
          "| detector | recall (mean) | minus D2p (95 % t; sign-flip p) |", "|---|---|---|"]
    for d in DETS:
        dd = inc[f"rec_{d}"] - inc.rec_D2p
        mm, l2, h2, pp, _ = stats_line(dd)
        Lr.append(f"| {d} | {inc[f'rec_{d}'].mean():.3f} | " + ("-" if d == "D2p" else f"{mm:+.3f} ({l2:+.3f} to {h2:+.3f}; p = {pp:.4f})") + " |")
    g2 = (inc.rec_G2 - inc.rec_D2p).dropna()
    mm, l2, h2, _, ng = stats_line(g2)
    need = int(np.ceil((2.0 * g2.std(ddof=1) / 0.05) ** 2)) if ng > 1 else np.nan
    Lr += ["", f"G2 equivalence (95 % interval within +-0.05): {'shown' if (l2 > -0.05 and h2 < 0.05) else 'not shown'} "
           f"({l2:+.3f} to {h2:+.3f}); units needed for a +-0.05 half-width at the observed SD: about {need}.", "",
           "## Sensitivity (does not change the decision)", ""]
    cl = inc.groupby("site").d.mean()
    mm, l2, h2, pp, nn = stats_line(cl)
    Lr.append(f"- (a) site clusters: {mm:+.3f} ({l2:+.3f} to {h2:+.3f}; p = {pp:.4f}; {nn} clusters)")
    ds = inc.span_R2w - inc.span_D2p
    mm, l2, h2, pp, nn = stats_line(ds)
    Lr.append(f"- (b) label span only: {mm:+.3f} ({l2:+.3f} to {h2:+.3f}; p = {pp:.4f}; {nn} units)")
    Lr.append("- (c) by data kind: " + "; ".join(f"{k}: {g.d.mean():+.3f} ({len(g)} units)" for k, g in inc.groupby("kind")))
    Lr += ["", "## Predictors (fixed in advance; supported if |rho| >= 0.4, p <= 0.05, direction as stated)", ""]
    for var, sign, name in (("slope", +1, "(a) D2p recall slope 5x to 20x (steeper -> larger loss)"),
                            ("density", -1, "(b) event density (sparser -> larger loss)"),
                            ("len_page", 0, "(c) label length / page")):
        g = inc[[var, "d"]].dropna()
        if len(g) < 4:
            Lr.append(f"- {name}: too few units ({len(g)})")
            continue
        rho, pv = scipy.stats.spearmanr(g[var], g.d)
        okdir = (sign == 0) or (np.sign(rho) == -sign)
        sup = abs(rho) >= 0.4 and pv <= 0.05 and okdir
        Lr.append(f"- {name}: Spearman rho = {rho:+.2f}, p = {pv:.3f}, {len(g)} units -> {'supported' if sup else 'not supported'}")
    Lr += ["", "## Per unit", "", "| unit | kind | hours | labels in files | calls A / B | D2p | R2w | G2 | Sp | slope | density | length/page | excluded |",
           "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in U.itertuples():
        Lr.append(f"| {r.unit} | {r.kind} | {r.hours:.1f} | {r.inside} / {r.labels} | {r.calls_A} / {r.calls_B} | {r.rec_D2p:.3f} | "
                  f"{r.rec_R2w:.3f} | {r.rec_G2:.3f} | {r.rec_Sp:.3f} | {r.slope:+.2f} | {r.density:.4f} | {r.len_page:.2f} | {r.excluded or '-'} |")
    txt = "\n".join(Lr) + "\n"
    (RES / f"{PREFIX}_confirmatory.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    cmd = _s.argv[1] if len(_s.argv) > 1 else "report"
    if cmd == "fetch":
        fetch(_s.argv[2:] or ORDER)
    elif cmd == "sm13":
        sm13()
    elif cmd == "run":  # run [tag unit ...]: a subset goes to X75_sums_<tag>.csv.gz; report merges all parts
        if len(_s.argv) == 3 and _s.argv[2] in ("p", "s"):  # p: primary detectors first, s: the secondary ones
            run(list(UNITS), ["D2p", "R2w"] if _s.argv[2] == "p" else ["D2", "G1", "G2", "RB", "Sp"],
                RES / f"X75_sums_{_s.argv[2]}.csv.gz")
        elif len(_s.argv) > 3:
            run(_s.argv[3:], DETS, RES / f"X75_sums_{_s.argv[2]}.csv.gz")
        else:
            run(list(UNITS), DETS, SUMS)
    elif cmd == "check":
        for u in _s.argv[2:] or ORDER:
            print(u, label_check(u), len(segments(u)))
    else:
        report()
