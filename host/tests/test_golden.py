"""P1 golden model checks (P1 Done when)."""
import numpy as np
import pytest

from isp import defs, evalm, gen, golden, model


def _settings(vdir, name):
    x, h, truth, meta = gen.load_set(name, vdir)
    return x, h, golden.standard_settings(meta) + golden.EXTRA_SETTINGS


@pytest.mark.parametrize("name", ["STAT", "NONSTAT"])
def test_slow_equals_fast(vdir, name):
    x, h, settings = _settings(vdir, name)
    for mode, K, tau, s, n in settings:
        a = golden.detect_slow(x, h, mode, K, tau, s, n)
        b = golden.detect_fast(x, h, mode, K, tau, s, n)
        assert a.events == b.events, (mode, K, tau, n)
        assert a.pages == b.pages, (mode, K, tau, n)


def test_nonzero_start_page(vdir):
    x, h, _, _ = gen.load_set("NONSTAT", vdir)
    for s in (5, 17, 60):
        a = golden.detect_slow(x, h, defs.MODE_ADAPTIVE, K=1283, start_page=s, npages=4)
        b = golden.detect_fast(x, h, defs.MODE_ADAPTIVE, K=1283, start_page=s, npages=4)
        assert a.events == b.events and a.pages == b.pages


def test_fifo_limit_and_flush(vdir):
    x, h, _, _ = gen.load_set("STAT", vdir)
    r = golden.detect_slow(x, h, defs.MODE_FIXED, tau=0, npages=4)
    assert r.drop > 0
    for p in r.pages[:-1]:
        assert p["n_events"] <= defs.FIFO_DEPTH
    assert r.pages[-1]["n_events"] <= defs.FIFO_DEPTH + 1       # + flush


def test_tau_from_sum_and_K():
    assert golden.k_to_K(4.0) == 1283
    assert golden.tau_from_sum(2048 * 300, 1283) == (1283 * 300) >> 8
    with pytest.raises(AssertionError):
        golden.tau_from_sum(1 << 27, 1283)


def test_range_asserts_hold(vdir):
    """Full-scale input: |acc| < 2^30, SUM < 2^27, K*m < 2^31 never fail."""
    h = [int(v) for v in (vdir / "STAT/coef.txt").read_text().split()]
    x = np.tile(np.array([32767, -32768] * 8 + [-32768] * 16, dtype=np.int16), 2048 // 32 * 2)
    golden.detect_slow(x, h, defs.MODE_ADAPTIVE, K=0xFFFF, npages=2)
    golden.detect_fast(x, h, defs.MODE_ADAPTIVE, K=0xFFFF, npages=2)


def test_expected_files_written(vdir):
    golden.write_all(sets=("STAT",), vdir=vdir)
    f = vdir / "STAT" / "expected_ADAPTIVE_K1283_0_8.csv"
    assert f.read_text().startswith("page,pos,peak\n")
    p = vdir / "STAT" / "expected_ADAPTIVE_K1283_0_8_pages.csv"
    assert p.read_text().startswith("page,sum,tau,n_events,drop\n")
    assert (vdir / "STAT" / "expected_FIXED_T1109_0_64.csv").exists()


def test_nfa_prediction_k25():
    """STAT, ADAPTIVE k = 2.5, 10 seeds: mean false events within 0.5x-2x of the model."""
    K = golden.k_to_K(2.5)
    nfa = []
    for sd in range(1, 11):
        x, truth, _, h = gen.make("STAT", seed=sd)
        r = golden.detect_fast(x, h, defs.MODE_ADAPTIVE, K=K)
        nfa.append(evalm.metrics(r.events, truth)["n_fa"])
    pred = model.predict_adaptive(2.5)["n_fa"]
    assert 0.5 * pred <= np.mean(nfa) <= 2 * pred


def test_match_rules():
    # truth t=100 -> want 115; events at 112 and 118 both dist 3 -> smaller pos wins
    pairs = evalm.match([118, 112], [100])
    assert pairs == [(100, 112)]
    assert evalm.match([124], [100]) == []          # dist 9 > 8
    m = evalm.metrics([(0, 115, 1)], [(100, 1.0)], 0, 1)
    assert m["tp"] == 1 and m["f1"] == 1.0
    assert evalm.metrics([], [(100, 1.0)], 0, 1)["precision"] == 1.0
