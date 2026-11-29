"""I1 UART protocol, host side (SPEC/interfaces/I1-uart-protocol.md).

    Host -> Device :  [SYNC_REQ] [OP   u8] [LEN u16] [payload]
    Device -> Host :  [SYNC_RSP] [TYPE u8] [LEN u16] [payload]

`Device` wraps any pyserial-like object (write, read, flush, timeout). A real
port comes from `open_serial(port, baud)`; tests pass `tests/fake_device.FakeDevice`.

Timing (I1 6): T_e2e starts right after the DETECT frame is written and
flushed, and ends when the last byte of END has been received. Only the host
clock is used here (01-conventions 6).
"""

import struct
import time
from dataclasses import dataclass, field

from . import defs

HDR = struct.Struct("<BBH")                       # SYNC, OP/TYPE, LEN
DETECT = struct.Struct("<BBHiHH")                 # exec, mode, K, tau, start_page, npages
END = struct.Struct("<IIIIHH")                    # n_events, t_dev, t_tx, drop, npages_done, flags
EVENT = struct.Struct("<Ii")                      # pos u32, peak i32
PAGE_HDR = struct.Struct("<HH")                   # RAW: page, 0 / EVENTS: page, n
assert HDR.size == defs.HDR_BYTES and DETECT.size == defs.DETECT_PAYLOAD_BYTES
assert END.size == defs.END_PAYLOAD_BYTES and EVENT.size == defs.EVENT_BYTES

DEFAULT_TIMEOUT = 5.0                             # s, max wait for one whole frame

ERR_NAMES = {getattr(defs, n): n[4:] for n in dir(defs) if n.startswith("ERR_")}
OP_NAMES = {getattr(defs, n): n[3:] for n in dir(defs) if n.startswith("OP_")}
TYPE_NAMES = {getattr(defs, n): n[5:] for n in dir(defs) if n.startswith("TYPE_")}
EXEC_BY_NAME = {"HOST": defs.EXEC_HOST, "SW": defs.EXEC_SW_ISP, "HW": defs.EXEC_HW_ISP}
EXEC_NAMES = {v: k for k, v in EXEC_BY_NAME.items()}
MODE_BY_NAME = {"FIXED": defs.MODE_FIXED, "ADAPTIVE": defs.MODE_ADAPTIVE,
                "ROBUST": defs.MODE_ROBUST, "RUNNING": defs.MODE_RUNNING}
MODE_NAMES = {v: k for k, v in MODE_BY_NAME.items()}


class ProtoError(Exception):
    """Malformed or unexpected frame."""


class ProtoTimeout(ProtoError):
    """No complete frame within the timeout."""


class DeviceError(ProtoError):
    """The device answered with an ERR frame."""

    def __init__(self, code, op):
        self.code, self.op = code, op
        self.name = ERR_NAMES.get(code, f"0x{code:02X}")
        super().__init__(f"device ERR {self.name} (code 0x{code:02X}) "
                         f"for op {OP_NAMES.get(op, f'0x{op:02X}')}")


# ---------------------------------------------------------------- frames

def encode(sync, op, payload=b""):
    payload = bytes(payload)
    if len(payload) > 0xFFFF:
        raise ValueError("payload longer than a u16 LEN")
    return HDR.pack(sync, op, len(payload)) + payload


def encode_req(op, payload=b""):
    return encode(defs.SYNC_REQ, op, payload)


def encode_rsp(typ, payload=b""):
    return encode(defs.SYNC_RSP, typ, payload)


def detect_payload(exec_, mode, K, tau, start_page, npages):
    return DETECT.pack(exec_, mode, K, tau, start_page, npages)


def parse_end(payload):
    if len(payload) != defs.END_PAYLOAD_BYTES:
        raise ProtoError(f"END payload {len(payload)} bytes, expected {defs.END_PAYLOAD_BYTES}")
    n, t_dev, t_tx, drop, done, flags = END.unpack(payload)
    return dict(n_events=n, t_dev=t_dev, t_tx=t_tx, drop=drop, npages_done=done, flags=flags)


def parse_events(payload):
    """EVENTS payload -> (page, [(pos, peak), ...])."""
    if len(payload) < PAGE_HDR.size:
        raise ProtoError("EVENTS payload too short")
    page, n = PAGE_HDR.unpack_from(payload)
    if len(payload) != PAGE_HDR.size + n * defs.EVENT_BYTES:
        raise ProtoError(f"EVENTS page {page}: n={n} but {len(payload)} payload bytes")
    if n < 1:
        raise ProtoError(f"EVENTS page {page} with n = 0 (I1 4: only pages with n >= 1)")
    return page, [EVENT.unpack_from(payload, PAGE_HDR.size + i * defs.EVENT_BYTES)
                  for i in range(n)]


def parse_raw(payload):
    """RAW payload -> (page, 4096 data bytes)."""
    if len(payload) != PAGE_HDR.size + defs.PAGE_BYTES:
        raise ProtoError(f"RAW payload {len(payload)} bytes")
    page, zero = PAGE_HDR.unpack_from(payload)
    if zero != 0:
        raise ProtoError(f"RAW page {page}: reserved field {zero} != 0")
    return page, payload[PAGE_HDR.size:]


def _read_exact(ser, n, deadline):
    """Read n bytes or raise ProtoTimeout at the deadline."""
    buf = bytearray()
    while len(buf) < n:
        chunk = ser.read(n - len(buf))
        if chunk:
            buf += chunk
        elif time.perf_counter() > deadline:
            raise ProtoTimeout(f"timeout: got {len(buf)} of {n} bytes")
    return bytes(buf)


def read_frame(ser, sync=None, timeout=DEFAULT_TIMEOUT):
    """Read one frame: skip bytes until `sync`, then header and payload.

    Returns (type, payload, skipped) where skipped counts garbage bytes before SYNC.
    """
    sync = defs.SYNC_RSP if sync is None else sync
    deadline = time.perf_counter() + timeout
    skipped = 0
    while _read_exact(ser, 1, deadline)[0] != sync:
        skipped += 1
    typ, n = struct.unpack("<BH", _read_exact(ser, 3, deadline))
    if n > defs.LEN_MAX:
        raise ProtoError(f"frame LEN {n} > LEN_MAX {defs.LEN_MAX}")
    return typ, _read_exact(ser, n, deadline), skipped


def open_serial(port, baud=defs.UART_BAUD_DEFAULT, timeout=0.05, stopbits=1):
    """8N1 (I1). stopbits=2 only for the unchanged P03 board (MS1), whose receiver
    mis-frames back-to-back request bytes (SPEC/QUESTIONS.md Q9)."""
    import serial                                  # pyserial, only for a real board
    return serial.Serial(port, baud, bytesize=8, parity="N", stopbits=stopbits, timeout=timeout)


# ---------------------------------------------------------------- client

@dataclass
class DetectResult:
    exec_: int
    mode: int
    start_page: int
    npages: int
    events: list = field(default_factory=list)      # (page j, pos, peak) in report order
    raw: dict = field(default_factory=dict)         # HOST: page j -> 4096 bytes
    end: dict = field(default_factory=dict)         # parse_end fields
    t_e2e_s: float = 0.0                            # I1 6, device part only (no PC time)
    bytes_rx: int = 0                               # frame bytes device -> host (I1 7)
    skipped: int = 0                                # garbage bytes before SYNC

    def raw_bytes(self):
        return b"".join(self.raw[j] for j in range(self.npages))


class Device:
    """I1 client. One request at a time; each call waits for the full answer."""

    def __init__(self, ser, timeout=DEFAULT_TIMEOUT):
        self.ser = ser
        self.timeout = timeout

    # -- low level
    def send(self, op, payload=b""):
        self.ser.write(encode_req(op, payload))
        self.ser.flush()

    def recv(self, op):
        """Next frame; ERR -> DeviceError. Returns (type, payload, frame bytes)."""
        typ, payload, _ = read_frame(self.ser, defs.SYNC_RSP, self.timeout)
        if typ == defs.TYPE_ERR:
            if len(payload) != 2:
                raise ProtoError(f"ERR payload {len(payload)} bytes")
            raise DeviceError(payload[0], payload[1])
        return typ, payload, defs.HDR_BYTES + len(payload)

    def _expect(self, op, typ_want):
        typ, payload, _ = self.recv(op)
        if typ != typ_want:
            raise ProtoError(f"{OP_NAMES[op]}: got {TYPE_NAMES.get(typ, hex(typ))}, "
                             f"expected {TYPE_NAMES[typ_want]}")
        return payload

    def request(self, op, payload, typ_want):
        self.send(op, payload)
        return self._expect(op, typ_want)

    # -- requests (I1 2)
    def ping(self):
        p = self.request(defs.OP_PING, b"", defs.TYPE_ACK)
        if len(p) != 4:
            raise ProtoError(f"PING ACK payload {len(p)} bytes")
        return struct.unpack("<I", p)[0]

    def write(self, offset, data):
        self.request(defs.OP_WRITE, struct.pack("<I", offset) + bytes(data), defs.TYPE_ACK)

    def read(self, offset, nbytes):
        p = self.request(defs.OP_READ, struct.pack("<II", offset, nbytes), defs.TYPE_DATA)
        if len(p) != nbytes:
            raise ProtoError(f"READ: got {len(p)} bytes, asked {nbytes}")
        return p

    def setcoef(self, h):
        if len(h) != defs.NTAPS:
            raise ValueError(f"need {defs.NTAPS} coefficients")
        self.request(defs.OP_SETCOEF, struct.pack(f"<{defs.NTAPS}h", *h), defs.TYPE_ACK)

    def detect(self, exec_, mode=defs.MODE_ADAPTIVE, K=0, tau=0, start_page=0, npages=1, history=False):
        """Send DETECT, collect RAW / EVENTS until END. Times per I1 6. history=True sets DETECT_FLAG_HISTORY
        (v3): the device starts the filter from the 15 samples before start_page (exact one-page answers)."""
        res = DetectResult(exec_, mode, start_page, npages)
        wire_mode = mode | (defs.DETECT_FLAG_HISTORY if history else 0)
        self.ser.write(encode_req(defs.OP_DETECT,
                                  detect_payload(exec_, wire_mode, K, tau, start_page, npages)))
        self.ser.flush()
        t0 = time.perf_counter()                    # T_e2e start
        while True:
            typ, payload, skipped = read_frame(self.ser, defs.SYNC_RSP, self.timeout)
            if typ == defs.TYPE_END:
                t1 = time.perf_counter()            # T_e2e end: END fully received
            res.skipped += skipped
            res.bytes_rx += defs.HDR_BYTES + len(payload)
            if typ == defs.TYPE_ERR:
                raise DeviceError(payload[0], payload[1]) if len(payload) == 2 \
                    else ProtoError("bad ERR payload")
            if typ == defs.TYPE_END:
                res.end = parse_end(payload)
                res.t_e2e_s = t1 - t0
                break
            if typ == defs.TYPE_RAW and exec_ == defs.EXEC_HOST:
                j, data = parse_raw(payload)
                if j != len(res.raw):
                    raise ProtoError(f"RAW page {j}, expected {len(res.raw)}")
                res.raw[j] = data
            elif typ == defs.TYPE_EVENTS and exec_ != defs.EXEC_HOST:
                j, evs = parse_events(payload)
                if res.events and j <= res.events[-1][0]:
                    raise ProtoError(f"EVENTS page {j} out of order")
                res.events += [(j, p, k) for p, k in evs]
            else:
                raise ProtoError(f"unexpected {TYPE_NAMES.get(typ, hex(typ))} during DETECT "
                                 f"exec={EXEC_NAMES.get(exec_, exec_)}")
        self._check_end(res)
        return res

    @staticmethod
    def _check_end(res):
        e = res.end
        if e["npages_done"] != res.npages:
            raise ProtoError(f"END npages_done {e['npages_done']} != {res.npages}")
        if res.exec_ == defs.EXEC_HOST:
            if len(res.raw) != res.npages:
                raise ProtoError(f"got {len(res.raw)} RAW pages of {res.npages}")
        elif e["n_events"] != len(res.events):
            raise ProtoError(f"END n_events {e['n_events']} != received {len(res.events)}")
        if bool(e["flags"] & defs.END_FLAG_DROP) != (e["drop"] > 0):
            raise ProtoError(f"END flags {e['flags']:#x} inconsistent with drop {e['drop']}")

    # -- helpers on top of WRITE / READ
    def write_flash(self, offset, data, chunk=defs.RW_MAX_BYTES):
        for i in range(0, len(data), chunk):
            self.write(offset + i, data[i:i + chunk])

    def read_flash(self, offset, nbytes, chunk=defs.RW_MAX_BYTES):
        return b"".join(self.read(offset + i, min(chunk, nbytes - i))
                        for i in range(0, nbytes, chunk))
