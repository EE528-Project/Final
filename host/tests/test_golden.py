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
    for mode in (defs.MODE_ADAPTIVE, defs.MODE_ROBUST):
        for s in (5, 17, 60):
            a = golden.detect_slow(x, h, mode, K=1283, start_page=s, npages=4)
            b = golden.detect_fast(x, h, mode, K=1283, start_page=s, npages=4)
            assert a.events == b.events and a.pages == b.pages and a.blocks == b.blocks


@pytest.mark.parametrize("mode,K,tau", [(defs.MODE_FIXED, None, 0), (defs.MODE_ROBUST, 1, None)])
def test_fifo_limit_and_flush(vdir, mode, K, tau):
    x, h, _, _ = gen.load_set("STAT", vdir)
    r = golden.detect_slow(x, h, mode, K=K, tau=tau, npages=4)
    assert r.drop > 0
    flush_every_page = 1 if defs.PAGE_SCOPED_EVENTS else 0     # v3: every page flushes its open event
    for p in r.pages[:-1]:
        assert p["n_events"] <= defs.FIFO_DEPTH + flush_every_page
    assert r.pages[-1]["n_events"] <= defs.FIFO_DEPTH + 1       # + flush


def test_page_scoped_events_match_one_page_queries(vdir):
    """v3 rule: with page-scoped events, page j of a long request equals a one-page request at page j
    that reads the same 15-sample filter history (here: started one page earlier), for every mode."""
    if not defs.PAGE_SCOPED_EVENTS:
        pytest.skip("v2.1 rule")
    P = defs.PAGE_SAMPLES
    x, h, _, _ = gen.load_set("NONSTAT", vdir)
    for mode, K, tau in ((defs.MODE_ADAPTIVE, 1283, None), (defs.MODE_ROBUST, 1283, None), (defs.MODE_FIXED, None, 1109)):
        full = golden.detect_fast(x, h, mode, K=K, tau=tau, npages=8)
        for j in range(1, 8):
            one = golden.detect_fast(x, h, mode, K=K, tau=tau, start_page=j - 1, npages=2)
            got = [(p + (j - 1) * P, k) for jj, p, k in one.events if jj == 1]
            exp = [(p, k) for jj, p, k in full.events if jj == j]
            assert got == exp, (mode, j)

def test_history_flag_gives_exact_one_page_answers(vdir):
    """v3 DETECT_FLAG_HISTORY: a one-page request at page j that starts the filter from the 15 samples before it
    equals page j of the whole request (page-scoped events), for every mode; slow and fast paths agree."""
    if not defs.PAGE_SCOPED_EVENTS:
        pytest.skip("v2.1 rule")
    P = defs.PAGE_SAMPLES
    x, h, _, _ = gen.load_set("NONSTAT", vdir)
    for mode, K, tau in ((defs.MODE_ADAPTIVE, 1283, None), (defs.MODE_ROBUST, 1283, None), (defs.MODE_FIXED, None, 1109),
                         (defs.MODE_RUNNING, 1283, golden.rm_tau_field(128, 2048))):
        full = golden.detect_fast(x, h, mode, K=K, tau=tau, npages=8)
        for j in range(8):
            one = golden.detect_fast(x, h, mode, K=K, tau=tau, start_page=j, npages=1, history=True)
            got = [(p + j * P, k) for _, p, k in one.events]
            assert got == [(p, k) for jj, p, k in full.events if jj == j], (mode, j)
            if j in (1, 5):
                slow = golden.detect_slow(x, h, mode, K=K, tau=tau, start_page=j, npages=1, history=True)
                assert slow.events == one.events, (mode, j)
        # without the history the answer generally differs (filter starts from zeros)
        no = golden.detect_fast(x, h, mode, K=K, tau=tau, start_page=3, npages=1)
        assert no.pages[0]["sum"] != golden.detect_fast(x, h, mode, K=K, tau=tau, start_page=3, npages=1, history=True).pages[0]["sum"]


def test_tau_from_sum_and_K():
    assert golden.k_to_K(4.0) == 1283
    assert golden.tau_from_sum(2048 * 300, 1283) == (1283 * 300) >> 8
    with pytest.raises(AssertionError):
        golden.tau_from_sum(1 << 27, 1283)
    # ROBUST: S_c* <= 2048 * 65534 -> m <= 65534, K*m < 2^32 (uint32 in the firmware)
    big = 2048 * 65534
    assert golden.tau_from_sum(big, 0xFFFF, defs.MODE_ROBUST) == (0xFFFF * 65534) >> 8
    with pytest.raises(AssertionError):
        golden.tau_from_sum(big, 0xFFFF)                       # ADAPTIVE range: K*m < 2^31


def test_range_asserts_hold(vdir):
    """Full-scale input: |acc| < 2^30, SUM < 2^27, K*m < 2^31 never fail."""
    h = [int(v) for v in (vdir / "STAT/coef.txt").read_text().split()]
    x = np.tile(np.array([32767, -32768] * 8 + [-32768] * 16, dtype=np.int16), 2048 // 32 * 2)
    for mode in (defs.MODE_ADAPTIVE, defs.MODE_ROBUST):
        a = golden.detect_slow(x, h, mode, K=0xFFFF, npages=2)
        b = golden.detect_fast(x, h, mode, K=0xFFFF, npages=2)
        assert a.events == b.events and a.pages == b.pages


def test_expected_files_written(vdir):
    golden.write_all(sets=("STAT",), vdir=vdir)
    f = vdir / "STAT" / "expected_ADAPTIVE_K1283_0_8.csv"
    assert f.read_text().startswith("page,pos,peak\n")
    p = vdir / "STAT" / "expected_ADAPTIVE_K1283_0_8_pages.csv"
    assert p.read_text().startswith("page,sum,tau,n_events,drop\n")
    assert (vdir / "STAT" / "expected_FIXED_T1109_0_64.csv").exists()
    stem = vdir / "STAT" / "expected_ROBUST_K1283_0_8"
    assert stem.with_name(stem.name + ".csv").read_text().startswith("page,pos,peak\n")
    pages = golden.read_pages(stem.with_name(stem.name + "_pages.csv"))
    assert list(pages[0]) == ["page", "sum", "tau", "n_events", "drop",
                              "cand", "s0", "s1", "s2", "s3", "s4"]
    assert all(p["sum"] == p[f"s{p['cand']}"] == min(p[f"s{c}"] for c in range(5))
               for p in pages)
    blk = stem.with_name(stem.name + "_blocks.csv").read_text().splitlines()
    assert blk[0] == "page," + ",".join(f"b{b}" for b in range(16)) and len(blk) == 9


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


def test_match_tol_and_ignore():
    """Real data scoring (S1, Q14): own tolerance; events near an ignore peak are not FP."""
    assert evalm.match([124], [100], tol=9) == [(100, 124)]
    ev = [(0, 140, 1), (0, 300, 1), (0, 500, 1)]
    m = evalm.metrics(ev, [(100, 1.0)], 0, 1, tol=30)
    assert (m["tp"], m["n_fa"], m["m_out"]) == (1, 2, 3)
    m = evalm.metrics(ev, [(100, 1.0)], 0, 1, tol=30, ignore=[310])
    assert (m["tp"], m["n_fa"]) == (1, 1) and m["precision"] == 0.5
    m = evalm.metrics(ev, [(100, 1.0)], 0, 1, ignore=[310])       # default tol 8: 300 is 10 away
    assert m["n_fa"] == 3 and m["tp"] == 0


# ---------------------------------------------------------------- ROBUST (02-algorithm 3.5)

def test_robust_rules_by_hand():
    """Block means m[b] = B[b] / 128, worked out by hand from the 3.5 rules."""
    m = [10, -20, 30, 40, -50, 60, 70, 80, -90, 100, 110, 120, 130, -140, 150, 160]
    L = golden.robust_locations([v * 128 for v in m])
    assert golden.med([3, 1, 2]) == 2 and golden.med([4, 1, 2, 3]) == 2 \
        and golden.med([-3, -2]) == -3                          # even: (sum) >> 1, floor
    assert L[0] == [0] * 16
    assert L[1] == [65] * 16                                    # med of 16 means: (60+70)>>1
    assert L[4][0] == 5 and L[4][1] == 30 and L[4][5] == 55     # guard: b itself excluded
    assert L[2][0] == 50                                        # 512-blocks: 15, 40, 67, 75
    assert golden.robust_select([5, 3, 3, 9, 4]) == 1           # tie -> smaller c


def test_robust_cand0_equals_adaptive(vdir):
    """S_0 = SUM, so a page that picks c* = 0 has the ADAPTIVE tau of that page."""
    x, h, _, _ = gen.load_set("NONSTAT", vdir)
    a = golden.detect_fast(x, h, defs.MODE_ADAPTIVE, K=1283)
    r = golden.detect_fast(x, h, defs.MODE_ROBUST, K=1283)
    for pa, pr in zip(a.pages, r.pages):
        assert pr["s0"] == pa["sum"]
        if pr["cand"] == 0:
            assert pr["tau"] == pa["tau"]


def test_robust_survives_baseline_drift(vdir):
    """Why V9 (Q10): a slow baseline breaks ADAPTIVE; ROBUST keeps F1 (k = 4, STAT)."""
    x, h, truth, _ = gen.load_set("STAT", vdir)
    n = np.arange(len(x))
    K = golden.k_to_K(4.0)
    drift = {"DC +3000": 3000 + 0 * n,
             "ramp -4000..4000": -4000 + 8000 * n / len(n),
             "sine 3000, period 8192": 3000 * np.sin(2 * np.pi * n / 8192)}
    for name, base in drift.items():
        xb = np.clip(np.rint(x + base), -32768, 32767).astype(np.int16)
        fa = evalm.metrics(golden.detect_fast(xb, h, defs.MODE_ADAPTIVE, K=K).events, truth)["f1"]
        fr = evalm.metrics(golden.detect_fast(xb, h, defs.MODE_ROBUST, K=K).events, truth)["f1"]
        assert fa < 0.2 and fr > 0.6, (name, fa, fr)
    fa = evalm.metrics(golden.detect_fast(x, h, defs.MODE_ADAPTIVE, K=K).events, truth)["f1"]
    fr = evalm.metrics(golden.detect_fast(x, h, defs.MODE_ROBUST, K=K).events, truth)["f1"]
    assert fr > fa - 0.05                                       # no drift: about the same


def test_running_mode_matches_float_r2w_and_slow_path(vdir):
    """v3 RUNNING (02-algorithm 3.6): slow == fast on every shift pair used in the evaluation, and the fixed-point
    residual and scale follow the float page-restarted running mean (dets.d2_running_pageinit) closely."""
    if not defs.PAGE_SCOPED_EVENTS:
        pytest.skip("v2.1 rule")
    P = defs.PAGE_SAMPLES
    x, h, _, _ = gen.load_set("NONSTAT", vdir)
    for Tb, Ts in ((32, 512), (128, 2048), (512, 8192)):
        f = golden.rm_tau_field(Tb, Ts)
        for K in (1283, 2566, 1):
            fast = golden.detect_fast(x, h, defs.MODE_RUNNING, K=K, tau=f, npages=4)
            slow = golden.detect_slow(x, h, defs.MODE_RUNNING, K=K, tau=f, npages=4)
            assert fast.events == slow.events and fast.pages == slow.pages, (Tb, Ts, K)
    # float reference: same recursion order, C folded into K
    yi = golden.filter_y(x, h, 0, 1)
    y = yi.astype(float)
    a, m = 1 / 128, y.mean()
    b, s = m, np.abs(y - m).mean()
    sb, ss = 7, 11
    Sy = int(yi.sum())
    Bm, Sd = Sy << 5, int(np.abs(yi - (Sy >> 11)).sum()) << 5
    worst = 0.0
    for n in range(P):
        b = (1 - a) * b + a * y[n]
        s = (1 - 1 / 2048) * s + abs(y[n] - b) / 2048
        Bm = Bm + (((int(yi[n]) << 16) - Bm) >> sb)
        d = int(yi[n]) - (Bm >> 16)
        Sd = Sd + (((abs(d) << 16) - Sd) >> ss)
        worst = max(worst, abs(d - (y[n] - b)), abs(Sd / 65536 - s))
    assert worst < 2.0, worst
    with pytest.raises(AssertionError):
        golden.detect_fast(x, h, defs.MODE_RUNNING, K=1283, tau=16 | (3 << 8), npages=1)   # sb = 16 > max


def test_running_lookback_definition(vdir):
    """v3 RUNNING lookback (02-algorithm 3.6.1, Q29): slow == fast with and without the history flag; page a's answer
    is the same whether it is asked alone or inside a longer request; L = 15 from page 0 equals one run that keeps
    Bm, Sd over every page (the accelerator's KEEP bit), computed here independently; L > RM_L_MAX is rejected."""
    if not defs.PAGE_SCOPED_EVENTS:
        pytest.skip("v2.1 rule")
    P = defs.PAGE_SAMPLES
    x, h, _, _ = gen.load_set("NONSTAT", vdir)
    for mode, K, tau, s0, n in golden.EXTRA_SETTINGS:
        if mode != defs.MODE_RUNNING or not golden.rm_fields(tau)[2]:
            continue
        for hist in (False, True):
            a = golden.detect_slow(x, h, mode, K, tau, s0, n, history=hist)
            b = golden.detect_fast(x, h, mode, K, tau, s0, n, history=hist)
            assert a.events == b.events and a.pages == b.pages, (tau, s0, n, hist)
    for mode, K, tau, s0, n in golden.HIST_SETTINGS:                    # staggered-lookback test vectors (3.6.2)
        a = golden.detect_slow(x, h, mode, K, tau, s0, n, history=True)
        b = golden.detect_fast(x, h, mode, K, tau, s0, n, history=True)
        assert a.events == b.events and a.pages == b.pages, (tau, s0, n)
    f = golden.rm_tau_field(128, 2048) | (2 << defs.RM_TAU_L_LSB)
    full = golden.detect_fast(x, h, defs.MODE_RUNNING, K=1283, tau=f, start_page=4, npages=10, history=True)
    for j in range(10):
        one = golden.detect_fast(x, h, defs.MODE_RUNNING, K=1283, tau=f, start_page=4 + j, npages=1, history=True)
        assert [(p, k) for _, p, k in one.events] == [(p - j * P, k) for jj, p, k in full.events if jj == j], j
    # one KEEP run from page 0 (independent of the golden code)
    yp = golden.filter_y(x, h, 0, 8).reshape(8, P).astype(np.int64)
    Sy = int(yp[0].sum())
    Bm, Sd = Sy << 5, int(np.abs(yp[0] - (Sy >> 11)).sum()) << 5
    ev = []
    for j in range(8):
        is_open = False
        for i in range(P):
            v = int(yp[j, i])
            Bm = Bm + (((v << 16) - Bm) >> 7)
            d = v - (Bm >> 16)
            Sd = Sd + (((abs(d) << 16) - Sd) >> 11)
            if d > (1283 * (Sd >> 8)) >> 16:
                if not is_open:
                    is_open, pos, pk = True, j * P + i, d
                elif d > pk:
                    pos, pk = j * P + i, d
            elif is_open:
                ev.append((j, pos, pk))
                is_open = False
        if is_open:
            ev.append((j, pos, pk))
    f15 = golden.rm_tau_field(128, 2048) | (15 << defs.RM_TAU_L_LSB)
    assert golden.detect_fast(x, h, defs.MODE_RUNNING, K=1283, tau=f15, npages=8).events == ev
    with pytest.raises(AssertionError):                                 # Q31: bit 16 is now REV, so L >= 16 sets bit 17
        golden.detect_fast(x, h, defs.MODE_RUNNING, K=1283, tau=golden.rm_tau_field(128, 2048) | (32 << 12), npages=1)


def test_running_revstart_definition(vdir):
    """v3 RUNNING backward-pass start (02-algorithm 3.6.3, Q31): slow == fast with and without the history flag; a
    page's answer is the same alone or inside a longer request; the first pages match an independent computation
    (reversed raw page, zero filter history, recursion from the page statistics, then forward); REV with L > 0 is
    rejected."""
    if not defs.PAGE_SCOPED_EVENTS:
        pytest.skip("v2.1 rule")
    P, F = defs.PAGE_SAMPLES, defs.RM_FRAC_BITS
    x, h, _, _ = gen.load_set("NONSTAT", vdir)
    sets = [st for st in golden.EXTRA_SETTINGS + golden.HIST_SETTINGS
            if st[0] == defs.MODE_RUNNING and golden.rm_rev(st[2])]
    assert len(sets) >= 3
    for mode, K, tau, s0, n in sets:
        for hist in (False, True):
            a = golden.detect_slow(x, h, mode, K, tau, s0, n, history=hist)
            b = golden.detect_fast(x, h, mode, K, tau, s0, n, history=hist)
            assert a.events == b.events and a.pages == b.pages, (tau, s0, n, hist)
    f = golden.rm_tau_field(128, 2048) | defs.RM_TAU_REV
    full = golden.detect_fast(x, h, defs.MODE_RUNNING, K=1283, tau=f, start_page=4, npages=6, history=True)
    for j in range(6):
        one = golden.detect_fast(x, h, defs.MODE_RUNNING, K=1283, tau=f, start_page=4 + j, npages=1, history=True)
        assert [(p, k) for _, p, k in one.events] == [(p - j * P, k) for jj, p, k in full.events if jj == j], j
    # independent computation for pages 0 and 1 of a request from page 0 (no history flag)
    sb, ss, _ = golden.rm_fields(f)
    res = golden.detect_fast(x, h, defs.MODE_RUNNING, K=1283, tau=f, start_page=0, npages=2)
    y = golden.filter_y(x, h, 0, 2)
    hh = np.asarray(h, np.int64)
    for j in range(2):
        yp = y[j * P:(j + 1) * P].astype(np.int64)
        Sy = int(yp.sum())
        Bm, Sd = Sy << (F - defs.PAGE_SAMPLES_LOG2), int(np.abs(yp - (Sy >> defs.PAGE_SAMPLES_LOG2)).sum()) << (F - defs.PAGE_SAMPLES_LOG2)
        yr = np.convolve(np.asarray(x[j * P:(j + 1) * P], np.int64)[::-1], hh)[:P] >> 15
        for v in yr:
            v = int(v)
            Bm = Bm + (((v << F) - Bm) >> sb)
            Sd = Sd + (((abs(v - (Bm >> F)) << F) - Sd) >> ss)
        ev, is_open = [], False
        for i, v in enumerate(yp):
            v = int(v)
            Bm = Bm + (((v << F) - Bm) >> sb)
            d = v - (Bm >> F)
            Sd = Sd + (((abs(d) << F) - Sd) >> ss)
            t = (1283 * (Sd >> 8)) >> 16
            if d > t:
                if not is_open:
                    is_open, pos, peak = True, j * P + i, d
                elif d > peak:
                    pos, peak = j * P + i, d
            elif is_open:
                ev.append((pos, peak))
                is_open = False
        ev = ev[:defs.FIFO_DEPTH] + ([(pos, peak)] if is_open else [])
        assert ev == [(p, k) for jj, p, k in res.events if jj == j], j
    with pytest.raises(AssertionError):
        golden.rm_fields(f | (1 << defs.RM_TAU_L_LSB))
