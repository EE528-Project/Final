"""Smoke-test vector sets (same layout as vectors/<SET>/, I8) in a scratch folder.

    cd host && python realdata/smoke_vectors.py <outdir>

Sets
  ZMSTAT   : STAT samples, zero-mean coefficients (negative taps)
  ZMDRIFT  : STAT samples + slow wander (5 sigma_in), zero-mean coefficients
  SINEDRIFT: same data, current coefficients (the failing case, still must be bit-exact)
  ECG100   : MIT-BIH 100 (clean), zero-mean coefficients
  ECG203   : MIT-BIH 203 (hard), zero-mean coefficients
Expected files come from the repo golden model (golden.write_all), so the RTL / SoC
testbenches can run them unchanged with +VDIR=<outdir> +SET=<name>.
"""

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "host"))
sys.path.insert(0, str(HERE))
from isp import gen, golden  # noqa: E402
import run_ecg  # noqa: E402
import stress  # noqa: E402


def write(out, name, x, h, truth):
    d = out / name
    d.mkdir(parents=True, exist_ok=True)
    x = np.asarray(x).astype("<i2")
    x.tofile(d / "samples.bin")
    (d / "samples.memh").write_text("".join(f"{w:08x}\n" for w in gen.words_of(x)))
    (d / "coef.txt").write_text("".join(f"{v}\n" for v in h))
    (d / "truth.csv").write_text("t,a\n" + "".join(f"{int(t)},1.0\n" for t in truth))
    y = golden.filter_y(x.astype(np.int64), h)
    meta = dict(set=name, tau_fixed=int(round(4 * float(np.std(y)))), n_samples=len(x),
                n_events=len(truth), coef_sum=int(sum(h)))
    (d / "meta.json").write_text(json.dumps(meta, indent=2) + "\n")


def main(out):
    out = Path(out)
    zm, sine = stress.H["zm"], stress.H["sine"]
    xs, _, _, _ = gen.make("STAT")
    truth = [t for t, _ in gen.make("STAT")[1]]
    write(out, "ZMSTAT", xs, zm, truth)
    n = len(xs)
    drift = 5 * 1000 * np.sin(2 * np.pi * np.arange(n) / 3000.0)
    xd = np.clip(np.rint(xs.astype(float) + drift), -32768, 32767).astype(np.int16)
    write(out, "ZMDRIFT", xd, zm, truth)
    write(out, "SINEDRIFT", xd, sine, truth)
    for rec in ("100", "203"):
        x, beats = run_ecg.load(rec)
        write(out, f"ECG{rec}", x, zm, beats)
    names = ["ZMSTAT", "ZMDRIFT", "SINEDRIFT", "ECG100", "ECG203"]
    golden.write_all(sets=names, vdir=out)
    print("coef zm  :", zm, "sum", sum(zm), "L1", sum(abs(v) for v in zm))
    print("coef sine:", sine, "sum", sum(sine))


if __name__ == "__main__":
    main(sys.argv[1])
