"""P6 tests: I1 frames, SYNC search, ERR handling, END parsing, end-to-end on the fake device."""

import struct

import numpy as np
import pytest

from isp import defs, golden, proto, run
from isp.gen import load_set

from fake_device import FakeDevice


@pytest.fixture(scope="module", autouse=True)
def vectors():
    """run.py reads vectors/ (I8 1); create the data sets if they are missing."""
    from isp import gen
    for name in gen.SETS:
        if not (defs.VECTORS / name / "samples.bin").exists():
            gen.write_set(name)


class Pipe:
    """Minimal pyserial-like byte source for decoder tests."""
    def __init__(self, data=b""):
        self.buf = bytearray(data)
        self.timeout = 0

    def read(self, n=1):
        out = bytes(self.buf[:n])
        del self.buf[:n]
        return out

    def write(self, data):
        return len(data)

    def flush(self):
        pass


# ---------------------------------------------------------------- frames

def test_frame_round_trip():
    for typ, payload in [(defs.TYPE_ACK, b""), (defs.TYPE_DATA, bytes(range(256)) * 16),
                         (defs.TYPE_RAW, bytes(defs.LEN_MAX))]:
        f = proto.encode_rsp(typ, payload)
        assert f[0] == defs.SYNC_RSP and len(f) == defs.HDR_BYTES + len(payload)
        assert proto.read_frame(Pipe(f), timeout=0.1) == (typ, payload, 0)


def test_request_header_layout():
    f = proto.encode_req(defs.OP_WRITE, b"\x01\x02\x03")
    assert f == bytes([defs.SYNC_REQ, defs.OP_WRITE, 3, 0, 1, 2, 3])   # LEN little-endian


def test_skip_bad_sync_bytes():
    garbage = bytes([0x00, 0xA5, 0xFF, 0x13])               # 0xA5 is the request SYNC
    f = proto.encode_rsp(defs.TYPE_ACK, b"\x07")
    typ, payload, skipped = proto.read_frame(Pipe(garbage + f + f), timeout=0.1)
    assert (typ, payload, skipped) == (defs.TYPE_ACK, b"\x07", len(garbage))


def test_timeout_on_partial_frame():
    f = proto.encode_rsp(defs.TYPE_DATA, b"abcd")
    with pytest.raises(proto.ProtoTimeout):
        proto.read_frame(Pipe(f[:-1]), timeout=0.05)
    with pytest.raises(proto.ProtoTimeout):
        proto.read_frame(Pipe(b"\x00\x01"), timeout=0.05)


def test_len_over_max_rejected():
    hdr = struct.pack("<BBH", defs.SYNC_RSP, defs.TYPE_DATA, defs.LEN_MAX + 1)
    with pytest.raises(proto.ProtoError):
        proto.read_frame(Pipe(hdr), timeout=0.05)


def test_err_frame_raises_with_name():
    dev = proto.Device(Pipe(proto.encode_rsp(defs.TYPE_ERR, bytes([defs.ERR_BAD_RANGE, defs.OP_READ]))), 0.1)
    with pytest.raises(proto.DeviceError) as e:
        dev.read(0, 4)
    assert e.value.code == defs.ERR_BAD_RANGE and e.value.name == "BAD_RANGE"
    assert "BAD_RANGE" in str(e.value) and "READ" in str(e.value)


def test_end_parsing():
    p = proto.END.pack(3, 123456, 7890, 2, 64, defs.END_FLAG_DROP)
    assert len(p) == defs.END_PAYLOAD_BYTES
    assert proto.parse_end(p) == dict(n_events=3, t_dev=123456, t_tx=7890, drop=2,
                                      npages_done=64, flags=defs.END_FLAG_DROP)
    with pytest.raises(proto.ProtoError):
        proto.parse_end(p[:-1])


def test_detect_frame_stream_parsing():
    """EVENTS + END decoded into events, bytes_rx counts frame bytes (I1 7)."""
    ev = [(5, 2100, 900), (5, 2300, 950), (9, 20000, 1200)]
    stream = b""
    for j in (5, 9):
        recs = [(p, k) for jj, p, k in ev if jj == j]
        stream += proto.encode_rsp(defs.TYPE_EVENTS, proto.PAGE_HDR.pack(j, len(recs))
                                   + b"".join(proto.EVENT.pack(p, k) for p, k in recs))
    stream += proto.encode_rsp(defs.TYPE_END, proto.END.pack(3, 1000, 100, 0, 10, 0))
    r = proto.Device(Pipe(b"\x11" + stream), 0.1).detect(defs.EXEC_HW_ISP, defs.MODE_ADAPTIVE,
                                                         1283, 0, 0, 10)
    assert r.events == ev and r.end["n_events"] == 3 and r.skipped == 1
    from isp import evalm
    assert r.bytes_rx == len(stream) == evalm.bytes_isp(ev, 10)


def test_end_count_mismatch_detected():
    stream = proto.encode_rsp(defs.TYPE_END, proto.END.pack(1, 0, 0, 0, 1, 0))
    with pytest.raises(proto.ProtoError):
        proto.Device(Pipe(stream), 0.1).detect(defs.EXEC_SW_ISP, defs.MODE_FIXED, 0, 100, 0, 1)


# ---------------------------------------------------------------- fake device

@pytest.fixture
def fake():
    return proto.Device(FakeDevice(), timeout=0.2)


def test_ping_write_read(fake):
    assert fake.ping() == defs.PROTO_VERSION
    data = bytes((i * 7) & 0xFF for i in range(defs.PAGE_BYTES))
    fake.write(5 * defs.PAGE_BYTES, data)
    assert fake.read(5 * defs.PAGE_BYTES, defs.PAGE_BYTES) == data
    assert fake.read(5 * defs.PAGE_BYTES + 8, 4) == data[8:12]


def test_garbage_before_answers():
    dev = proto.Device(FakeDevice(garbage=b"\x00\xA5\x5B"), timeout=0.2)
    assert dev.ping() == defs.PROTO_VERSION


def _err(dev, op, payload):
    dev.send(op, payload)
    with pytest.raises(proto.DeviceError) as e:
        dev.recv(op)
    return e.value.name, e.value.op


def _det(exec_=defs.EXEC_SW_ISP, mode=defs.MODE_ADAPTIVE, K=1283, tau=0, s=0, n=1):
    return proto.detect_payload(exec_, mode, K, tau, s, n)


def test_error_codes(fake):
    W, R, C, D = defs.OP_WRITE, defs.OP_READ, defs.OP_SETCOEF, defs.OP_DETECT
    assert _err(fake, 0x77, b"") == ("BAD_OP", 0x77)
    assert _err(fake, defs.OP_PING, b"\x00") == ("BAD_LEN", defs.OP_PING)
    # SETCOEF never sent yet -> ISP DETECT is BAD_PARAM (I1 2)
    assert _err(fake, D, _det()) == ("BAD_PARAM", D)
    assert _err(fake, W, struct.pack("<I", 0) + b"\x01\x02") == ("BAD_LEN", W)
    assert _err(fake, W, struct.pack("<I", 2) + bytes(4)) == ("BAD_RANGE", W)
    assert _err(fake, W, struct.pack("<I", defs.FLASH_BYTES - 4) + bytes(8)) == ("BAD_RANGE", W)
    assert _err(fake, R, struct.pack("<I", 0)) == ("BAD_LEN", R)
    assert _err(fake, R, struct.pack("<II", 0, 0)) == ("BAD_RANGE", R)
    assert _err(fake, R, struct.pack("<II", 0, defs.RW_MAX_BYTES + 4)) == ("BAD_RANGE", R)
    assert _err(fake, R, struct.pack("<II", 0, 6)) == ("BAD_RANGE", R)
    assert _err(fake, R, struct.pack("<II", defs.FLASH_BYTES, 4)) == ("BAD_RANGE", R)
    assert _err(fake, C, bytes(30)) == ("BAD_LEN", C)
    assert _err(fake, C, struct.pack("<16h", *([3000] * 16))) == ("BAD_PARAM", C)
    _, h, _, _ = load_set("STAT")
    fake.setcoef(h)
    assert _err(fake, D, _det()[:-1]) == ("BAD_LEN", D)
    assert _err(fake, D, _det(exec_=3)) == ("BAD_PARAM", D)
    assert _err(fake, D, _det(mode=3)) == ("BAD_PARAM", D)                  # 2 = ROBUST
    assert _err(fake, D, _det(K=0)) == ("BAD_PARAM", D)
    assert _err(fake, D, _det(mode=defs.MODE_ROBUST, K=0)) == ("BAD_PARAM", D)
    assert _err(fake, D, _det(mode=defs.MODE_FIXED, tau=-1)) == ("BAD_PARAM", D)
    assert _err(fake, D, _det(s=64)) == ("BAD_RANGE", D)
    assert _err(fake, D, _det(n=0)) == ("BAD_RANGE", D)
    assert _err(fake, D, _det(s=60, n=5)) == ("BAD_RANGE", D)
    # LEN > LEN_MAX: device answers BAD_LEN and resyncs
    fake.ser.write(struct.pack("<BBH", defs.SYNC_REQ, W, defs.LEN_MAX + 1))
    with pytest.raises(proto.DeviceError) as e:
        fake.recv(W)
    assert e.value.name == "BAD_LEN"
    # HOST ignores mode / K / tau (I1 3): bad values still give RAW + END
    r = fake.detect(defs.EXEC_HOST, 7, 0, -5, 0, 1)
    assert len(r.raw) == 1
    assert fake.ping() == defs.PROTO_VERSION          # still in sync after all errors


def test_hw_timeout():
    dev = proto.Device(FakeDevice(hw_timeout=True), 0.2)
    _, h, _, _ = load_set("STAT")
    dev.setcoef(h)
    with pytest.raises(proto.DeviceError) as e:
        dev.detect(defs.EXEC_HW_ISP, defs.MODE_ADAPTIVE, 1283, 0, 0, 1)
    assert e.value.name == "HW_TIMEOUT"


# ---------------------------------------------------------------- end to end

@pytest.fixture(scope="module")
def loaded():
    """One fake device per set, loaded through run.do_load (WRITE + READ verify + SETCOEF)."""
    out = {}
    for s in ("STAT", "NONSTAT"):
        dev = proto.Device(FakeDevice(), 0.5)
        run.do_load(dev, s, quiet=True)
        out[s] = dev
    return out


@pytest.mark.parametrize("set_name", ["STAT", "NONSTAT"])
@pytest.mark.parametrize("exec_name", ["HOST", "SW", "HW"])
@pytest.mark.parametrize("mode", ["ADAPTIVE", "FIXED", "ROBUST"])
def test_load_detect_bitexact(loaded, set_name, exec_name, mode):
    vec = run.Vectors()
    row, events = run.run_once(loaded[set_name], vec, "test", set_name, exec_name, mode,
                               k=4.0, npages=64)
    assert row["bitexact"] == 1 and row["valid"] == 1
    x, h, _, meta = vec(set_name)
    m = proto.MODE_BY_NAME[mode]
    ref = golden.detect_fast(x, h, m, K=golden.k_to_K(4.0) if m else None,
                             tau=None if m else meta["tau_fixed"])
    assert events == ref.events
    if exec_name != "HOST":
        from isp import evalm
        assert row["bytes_rx"] == evalm.bytes_isp(ref.events, 64)
    else:
        assert row["bytes_rx"] == run.evalm.bytes_host(64)
    assert list(row)[:len(run.COLUMNS)] == run.COLUMNS


def test_matches_expected_file_partial_request(loaded):
    """SW_ISP on a short request equals the I8 expected file (when vectors exist)."""
    _, _, _, meta = load_set("STAT")
    p = defs.VECTORS / "STAT" / (golden.expected_name(defs.MODE_FIXED, tau=meta["tau_fixed"],
                                                      npages=8) + ".csv")
    if not p.exists():
        pytest.skip("run python -m isp.golden --all first")
    r = loaded["STAT"].detect(defs.EXEC_SW_ISP, defs.MODE_FIXED, 0, meta["tau_fixed"], 0, 8)
    assert r.events == golden.read_expected(p)


def test_drop_reported(loaded):
    """FIXED tau=0 overflows the 64-event page limit: drop > 0, flags bit0, row invalid."""
    vec = run.Vectors()
    row, _ = run.run_once(loaded["STAT"], vec, "test", "STAT", "HW", "FIXED", tau=0, npages=1)
    assert row["drop"] > 0 and row["valid"] == 0 and row["bitexact"] == 1
    # ROBUST K = 1 (I8 extra vector, given as K): drop path too
    row, _ = run.run_once(loaded["STAT"], vec, "test", "STAT", "SW", "ROBUST", K=1, npages=4)
    assert row["drop"] > 0 and row["valid"] == 0 and row["bitexact"] == 1
    assert row["K"] == 1 and row["k"] == ""


def test_robust_matches_expected_file(loaded):
    """SW_ISP ROBUST equals the I8 expected file, cand per page included (pages file)."""
    stem = golden.expected_name(defs.MODE_ROBUST, K=1283, npages=4)
    p = defs.VECTORS / "STAT" / (stem + ".csv")
    if not p.exists():
        pytest.skip("run python -m isp.golden --all first")
    r = loaded["STAT"].detect(defs.EXEC_SW_ISP, defs.MODE_ROBUST, 1283, 0, 0, 4)
    assert r.events == golden.read_expected(p)
    pages = golden.read_pages(p.with_name(stem + "_pages.csv"))
    x, h, _, _ = load_set("STAT")
    ref = golden.detect_fast(x, h, defs.MODE_ROBUST, K=1283, npages=4)
    assert [q["cand"] for q in pages] == [q["cand"] for q in ref.pages]


def test_e3_plan_covers_all_expected_settings():
    """E3 runs every I8 setting (incl. ROBUST and both drop vectors) on SW and HW."""
    vec = run.Vectors()
    plans = []
    orig = run.run_plan
    try:
        run.run_plan = lambda dev, vec, exp, plan, *a, **k: plans.append(plan) or []
        run.exp_E3(type("A", (), dict(reps=None, baud=115200, no_load=True))(), None, vec)
    finally:
        run.run_plan = orig
    plan = plans[0]
    meta = vec("STAT")[3]
    settings = golden.standard_settings(meta) + golden.EXTRA_SETTINGS
    n_rm = sum(1 for st in settings if st[0] == defs.MODE_RUNNING)       # v3 RUNNING: HW_ISP only (I1 3)
    assert n_rm == 12                                                    # 4 + 5 lookback (3.6.1, Q29) + 3 backward-pass (3.6.3, Q31)
    assert len(plan) == 2 * (2 * (len(settings) - n_rm) + n_rm)          # 2 sets x 2 execs (RUNNING: 1)
    assert all(p["exec"] == "HW" and "tau" in p for p in plan if p["mode"] == "RUNNING")
    assert sum(1 for p in plan if p["mode"] == "ROBUST") == 2 * 2 * (7 * 4 + 2)
    assert {"set": "STAT", "exec": "HW", "mode": "ROBUST", "start": 0, "npages": 1,
            "K": 1} in plan


def test_s1_golden_only(tmp_path):
    """S1 without a board: Golden rows + best-k summary (STAT stands in for real data)."""
    run.main(["exp", "S1", "--sets", "STAT", "--npages", "8", "--results", str(tmp_path)])
    rows = run.read_rows(tmp_path / "S1_realdata.csv")
    assert len(rows) == 2 * len(run.STD_K) and {r["exec"] for r in rows} == {"GOLDEN"}
    summ = {(r["set"], r["mode"]): r for r in run.read_rows(tmp_path / "S1_summary.csv")}
    assert set(summ) == {("STAT", "ADAPTIVE"), ("STAT", "ROBUST"),
                         ("MEAN", "ADAPTIVE"), ("MEAN", "ROBUST")}
    assert summ[("STAT", "ROBUST")]["f1"] > 0.7


def test_s1_board_fake(tmp_path):
    """S1 with a port: Golden for every set, board (fake) for the --sets, bit-exact."""
    run.main(["exp", "S1", "--sets", "STAT", "--npages", "2", "--port", "fake",
              "--results", str(tmp_path)])
    gold = run.read_rows(tmp_path / "S1_realdata.csv")
    hw = run.read_rows(tmp_path / "S1_board.csv")
    assert len(gold) == len(hw) == 2 * len(run.STD_K)
    assert {r["exec"] for r in hw} == {"HW"} and all(r["bitexact"] == 1 for r in hw)
    by = {(r["mode"], r["k"]): r["f1"] for r in gold}
    assert all(by[(r["mode"], r["k"])] == r["f1"] for r in hw)


def test_s1p_fake(tmp_path):
    """S1P: HOST / SW / HW x ADAPTIVE / ROBUST at the best k from S1_summary, bit-exact."""
    run.main(["exp", "S1", "--sets", "STAT", "--npages", "2", "--results", str(tmp_path)])
    run.main(["exp", "S1P", "--sets", "STAT", "--npages", "2", "--reps", "2", "--port", "fake",
              "--results", str(tmp_path)])
    rows = run.read_rows(tmp_path / "S1_perf.csv")
    assert len(rows) == 2 * len(run.S1P_EXECS) and all(r["bitexact"] == 1 for r in rows)
    summ = run.read_rows(tmp_path / "S1_perf_summary.csv")
    assert {(r["exec"], r["mode"]) for r in summ} == set(run.S1P_EXECS)
    best = {r["mode"]: r["best_k"] for r in run.read_rows(tmp_path / "S1_summary.csv")
            if r["set"] == "STAT"}
    assert all(r["k"] == best[r["mode"]] for r in summ)


def test_raw_pages_equal_flash(loaded):
    r = loaded["STAT"].detect(defs.EXEC_HOST, defs.MODE_FIXED, 0, 0, 3, 2)
    x, _, _, _ = load_set("STAT")
    got = np.frombuffer(r.raw_bytes(), dtype="<i2")
    assert np.array_equal(got, x[3 * defs.PAGE_SAMPLES:5 * defs.PAGE_SAMPLES])


def test_cli_fake(capsys):
    run.main(["detect", "--port", "fake", "--exec", "HW", "--mode", "ADAPTIVE", "--k", "3",
              "--npages", "8"])
    head, line = capsys.readouterr().out.strip().splitlines()[-2:]
    row = dict(zip(head.split(","), line.split(",")))
    assert head.split(",")[:len(run.COLUMNS)] == run.COLUMNS
    assert row["bitexact"] == "1" and row["exec"] == "HW" and row["K"] == str(golden.k_to_K(3))


def test_stopbits_option_reaches_serial(monkeypatch):
    """--stopbits 2 (P03 board, Q9) is passed to open_serial; the default 1 keeps the
    two-argument call that host/baseline/run2stop.py patches."""
    calls = []

    class Dummy:
        def write(self, b): pass
        def read(self, n): return b""

    def fake_open(*args, **kw):
        calls.append((args, kw))
        return Dummy()

    monkeypatch.setattr(proto, "open_serial", fake_open)
    run.open_device("COM9", 115200, 0.1)
    run.open_device("COM9", 115200, 0.1, stopbits=2)
    assert calls[0] == (("COM9", 115200), {})
    assert calls[1] == (("COM9", 115200), {"stopbits": 2})
