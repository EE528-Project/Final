"""X130 (SPEC/experiments.md X130, fixed before computing): lossless compression of the stored record vs the link shares.

    cd host && python3 -P exp2/x130.py all     # 12 OBS stations -> results/X130_compression.md
"""
import sys as _s, pathlib as _p, os, json, subprocess, lzma
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
from datetime import timedelta
ROOT = _p.Path(__file__).resolve().parents[2]
RES = ROOT / "results"
DEPS = [("obs7d_x116b", "X116b"), ("obs_aacse", "X120"), ("obs_gorda", "X123")]
NETS = {"X116b": "7D", "X120": "XO", "X123": "Z5"}
FS = 50
DAY = 86400 * FS
SBD, DIAL = 72, 4e6
OUT = RES / "X130_rows.jsonl"
XDAYS = 3


def flac(x16):
    r = subprocess.run(["ffmpeg", "-v", "error", "-f", "s16le", "-ar", str(FS), "-ac", "1", "-i", "-", "-c:a", "flac",
                        "-compression_level", "12", "-f", "flac", "-"], input=x16.astype("<i2").tobytes(), capture_output=True, check=True)
    return len(r.stdout)


def xz(x16):
    return len(lzma.compress(x16.astype("<i2").tobytes(), preset=9 | lzma.PRESET_EXTREME))


def to16(x):
    import numpy as np
    s = 32767.0 / max(1e-30, np.abs(x).max())
    return np.clip(np.rint(x * s), -32768, 32767).astype(np.int64)


def dep(dirname, tag):
    os.environ["OBS_DIR"] = str(ROOT / "host" / "realdata" / dirname)
    import numpy as np
    from scipy.signal import resample_poly
    import sm16
    import sm16_fetch as F
    sel = sm16.SEL
    xdir = ROOT / "host" / "realdata" / f"x130_{tag}"
    xdir.mkdir(exist_ok=True)
    for u, v in sel["stations"].items():
        xi, _, _ = sm16.load(u)
        nd = len(xi) // DAY
        fl, xzs, ms = [], [], []
        for d in range(nd):
            seg = xi[d * DAY:(d + 1) * DAY]
            fl.append(flac(seg)); xzs.append(xz(seg))
            day = sm16.T0 + timedelta(days=d)
            f = sm16.DD / f"{u}_{v['cha']}_{day:%Y%m%d}.mseed"
            ms.append(f.stat().st_size * FS / float(v["rate"]) if f.exists() else np.nan)   # Steim2, scaled to 50 Hz
        # three days of the other components (horizontal 1, 2 and pressure), stored the same way
        pre = v["cha"][0]
        extra = {}
        for cha in (f"{pre}H1", f"{pre}H2", f"{pre}DH"):
            per = []
            for d in range(XDAYS):
                day = sm16.T0 + timedelta(days=d)
                f = xdir / f"{u}_{cha}_{day:%Y%m%d}.mseed"
                if not f.exists():
                    try:
                        f.write_bytes(F.get(f"https://service.earthscope.org/fdsnws/dataselect/1/query?net={NETS[tag]}&sta={u}&cha={cha}"
                                            f"&starttime={day:%Y-%m-%dT%H:%M:%S}&endtime={day + timedelta(days=1):%Y-%m-%dT%H:%M:%S}"))
                    except Exception:  # noqa: BLE001
                        f.write_bytes(b"")
                if f.stat().st_size == 0:
                    continue
                x, m = sm16.seis.grid([str(f)], day, 86400, float(v["rate"]))
                if m.mean() < 0.9:
                    continue
                x = x - np.median(x[m])
                r = int(round(float(v["rate"]) / FS))
                x = resample_poly(x, 1, r) if r > 1 else x
                x16 = to16(x)
                per.append(min(flac(x16), xz(x16), f.stat().st_size / r))
            if per:
                extra[cha] = float(np.median(per))
        row = dict(tag=tag, unit=u, flac=fl, xz=xzs, mseed=ms, extra=extra, rate=float(v["rate"]))
        print(json.dumps(dict(unit=u, flac_med=float(np.median(fl)), xz_med=float(np.median(xzs)), extra=extra)), flush=True)
        with open(OUT, "a") as fh:
            fh.write(json.dumps(row) + "\n")


def report():
    import numpy as np
    import pandas as pd
    df = pd.DataFrame([json.loads(l) for l in open(OUT)]).drop_duplicates("unit", keep="last")
    L = ["# X130: lossless compression of the stored record vs the link shares (2026-12-03, registered)", "",
         "Vertical channel as stored (16 bit, 50 Hz); per day: FLAC level 12, xz -9e, miniSEED Steim2 as served (scaled to 50 Hz). "
         "Other components: median of 3 days, best of the three. Shares: SBD 72 B/day, dial-up 4 MB/day.", "",
         "| dep | station | raw MB/day | FLAC MB/day | xz MB/day | Steim2 MB/day | best (vertical) | 4-component best MB/day | fits dial-up (vertical / 4-comp) | SBD share of a day |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    fit1 = fit4 = n4 = 0
    sbd = []
    for r in df.itertuples():
        best = np.minimum(np.minimum(np.array(r.flac, float), np.array(r.xz, float)), np.array(r.mseed, float))
        b = float(np.nanmedian(best))
        four = b + sum(r.extra.values()) if len(r.extra) == 3 else np.nan
        fit1 += b <= DIAL
        if np.isfinite(four):
            n4 += 1; fit4 += four <= DIAL
        sbd.append(SBD / b)
        L.append(f"| {r.tag} | {r.unit} | {2 * DAY / 1e6:.2f} | {np.median(r.flac) / 1e6:.2f} | {np.median(r.xz) / 1e6:.2f} | "
                 f"{np.nanmedian(r.mseed) / 1e6:.2f} | {b / 1e6:.2f} | {'-' if not np.isfinite(four) else f'{four / 1e6:.2f}'} | "
                 f"{'yes' if b <= DIAL else 'no'} / {'-' if not np.isfinite(four) else ('yes' if four <= DIAL else 'no')} | {100 * SBD / b:.4f} % |")
    p1, p2, p3 = fit1 >= 8, n4 > 0 and fit4 == 0, max(sbd) < 1e-4
    L += ["", "## Decisions (fixed before computing)", "",
          f"- P1 (vertical channel fits the dial-up share on >= 8 of 12): {fit1} / {len(df)} -> **{'supported' if p1 else 'not supported'}**",
          f"- P2 (4 components exceed the dial-up share on every measured station): {n4 - fit4} / {n4} exceed -> **{'supported' if p2 else 'not supported'}**",
          f"- P3 (SBD share < 0.01 % of a compressed day everywhere): max {100 * max(sbd):.4f} % -> **{'supported' if p3 else 'not supported'}**"]
    txt = "\n".join(L) + "\n"
    (RES / "X130_compression.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    cmd = _s.argv[1]
    if cmd == "dep":
        dep(_s.argv[2], _s.argv[3])
    elif cmd == "report":
        report()
    else:
        OUT.unlink(missing_ok=True)
        for d, t in DEPS:
            subprocess.run([_s.executable, "-P", __file__, "dep", d, t], check=True)
        report()
