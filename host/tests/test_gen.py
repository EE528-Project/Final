"""P1 data generation checks (02-algorithm 8, 9; I7; I8 3)."""
import json
import math

import numpy as np

from isp import defs, gen, gen_defs


def test_coef_l1_and_shape():
    h = gen.quantize_coef()
    assert len(h) == defs.NTAPS
    assert sum(abs(v) for v in h) <= 32767
    assert h == h[::-1]                      # symmetric pulse -> symmetric filter


def test_tau_fixed_formula(vdir):
    h = [int(v) for v in (vdir / "STAT/coef.txt").read_text().split()]
    meta = json.loads((vdir / "STAT/meta.json").read_text())
    sy = 1000 * math.sqrt(sum(v * v for v in h)) / 32768
    assert meta["tau_fixed"] == int(math.floor(4 * sy + 0.5))
    assert math.isclose(meta["A"], 5 * sy)


def test_deterministic():
    a, ta, _, _ = gen.make("STAT")
    b, tb, _, _ = gen.make("STAT")
    assert np.array_equal(a, b) and ta == tb


def test_files_format(vdir):
    for name, cfg in gen.SETS.items():
        d = vdir / name
        x = np.fromfile(d / "samples.bin", dtype="<i2")
        assert len(x) == 131072
        lines = (d / "samples.memh").read_text().split()
        assert len(lines) == 65536 and all(len(l) == 8 for l in lines[:10])
        w = int(lines[1], 16)                 # word 1 = x[2] (low), x[3] (high)
        s16 = lambda v: v - 0x10000 if v & 0x8000 else v
        assert s16(w & 0xFFFF) == x[2] and s16(w >> 16) == x[3]
        truth = (d / "truth.csv").read_text().splitlines()
        assert truth[0] == "t,a" and len(truth) - 1 == cfg["n_events"]
        meta = json.loads((d / "meta.json").read_text())
        for key in ("seed", "sigma_in", "a", "sigma_y", "A", "tau_fixed", "noise_scale_per_page"):
            assert key in meta
        assert len(meta["noise_scale_per_page"]) == 64


def test_positions_rules():
    for name in gen.SETS:
        _, truth, _, _ = gen.make(name)
        ts = [t for t, _ in truth]
        assert all(b - a >= 64 for a, b in zip(ts, ts[1:]))
        assert all(64 <= t <= 131072 - 80 for t in ts)
        if name == "NONSTAT":
            seg = 16 * 2048
            for g in range(4):
                inside = [t for t in ts if g * seg <= t < (g + 1) * seg]
                assert len(inside) == 13
                assert all(t - g * seg >= 64 and (g + 1) * seg - t >= 80 for t in inside)


def test_generated_defs_match():
    """isp_defs.vh / isp_defs.h on disk equal what defs.py renders."""
    assert defs.VH_PATH.read_text() == gen_defs.render_vh()
    assert defs.H_PATH.read_text() == gen_defs.render_h()
    for n, v, _, _ in defs.ALL:
        assert f"ISP_{n} " in defs.H_PATH.read_text()
