"""In-memory emulation of the FIRMWARE side of I1, as a pyserial-like object.

Lets `isp.run load / detect / exp` and the tests run without a board:

    dev = FakeDevice()
    ser.write(frame) -> the request is parsed and answered at once
    ser.read(n)      -> up to n answer bytes (fewer if not enough: like a timeout)

Detection: SW_ISP uses golden.detect_slow, HW_ISP uses golden.detect_fast, so the
two Golden implementations are cross-checked through the protocol. END cycle
counts come from the model.py time model (plausible, not measured).

Not part of the isp package on purpose: `run.py --port fake` imports it by path.
"""

import struct
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from isp import defs, golden, model, proto  # noqa: E402

# assumed device constants for the END cycle counts (cycles)
C_SW = 100.0       # per sample, SW detection
C_FW = 500.0       # per page, HW driver overhead
C_RD = 4.0         # per word, AHB read loop (HOST mode)
C_SW_ROBUST = 125.0    # per sample, SW ROBUST (measured on the core: 178 vs ADAPTIVE 146)
C_FW_ROBUST = 3000.0   # per page, HW ROBUST driver (candidates + LOC table: ~2,500 more)


class FakeDevice:
    def __init__(self, baud=defs.UART_BAUD_DEFAULT, garbage=b"", realtime=False,
                 hw_timeout=False, timeout=0.0):
        self.baud = baud
        self.timeout = timeout             # pyserial attribute, unused
        self.garbage = bytes(garbage)      # sent before every answer frame (SYNC test)
        self.realtime = realtime           # sleep like a real link (demo only)
        self.hw_timeout = hw_timeout       # HW_ISP answers ERR HW_TIMEOUT
        self.flash = bytearray(defs.FLASH_BYTES)
        self.coef = None                   # None until SETCOEF (I1 2)
        self._in = bytearray()
        self._out = bytearray()
        self._delay = 0.0
        self._tx_bytes = 0                 # bytes sent inside "UART send functions"

    # ------------------------------------------------ pyserial-like surface
    def write(self, data):
        self._in += bytes(data)
        self._process()
        return len(data)

    def read(self, n=1):
        if self.realtime and self._delay:
            time.sleep(self._delay)
            self._delay = 0.0
        out = bytes(self._out[:n])
        del self._out[:n]
        if self.realtime and out:
            time.sleep(len(out) * 10 / self.baud)
        return out

    def flush(self):
        pass

    @property
    def in_waiting(self):
        return len(self._out)

    def reset_input_buffer(self):
        self._out.clear()

    def close(self):
        pass

    # ------------------------------------------------ firmware
    def _send(self, typ, payload=b""):
        frame = proto.encode_rsp(typ, payload)
        self._out += self.garbage + frame
        self._tx_bytes += len(frame)

    def _err(self, code, op):
        self._send(defs.TYPE_ERR, bytes([code, op]))

    def _process(self):
        while True:
            i = self._in.find(bytes([defs.SYNC_REQ]))
            if i < 0:                                   # no SYNC: drop everything
                self._in.clear()
                return
            del self._in[:i]
            if len(self._in) < defs.HDR_BYTES:
                return
            _, op, n = proto.HDR.unpack_from(self._in)
            if n > defs.LEN_MAX:                        # cannot buffer: answer, resync
                del self._in[:defs.HDR_BYTES]
                self._err(defs.ERR_BAD_LEN, op)
                continue
            if len(self._in) < defs.HDR_BYTES + n:
                return
            payload = bytes(self._in[defs.HDR_BYTES:defs.HDR_BYTES + n])
            del self._in[:defs.HDR_BYTES + n]
            self._handle(op, payload)

    def _handle(self, op, p):
        h = {defs.OP_PING: self._ping, defs.OP_WRITE: self._write, defs.OP_READ: self._read,
             defs.OP_SETCOEF: self._setcoef, defs.OP_DETECT: self._detect}.get(op)
        if h is None:
            return self._err(defs.ERR_BAD_OP, op)
        code = h(p)
        if code:
            self._err(code, op)

    @staticmethod
    def _range_ok(offset, nbytes):
        return (offset % 4 == 0 and nbytes % 4 == 0 and 1 <= nbytes <= defs.RW_MAX_BYTES
                and offset + nbytes <= defs.FLASH_BYTES)

    def _ping(self, p):
        if p:
            return defs.ERR_BAD_LEN
        self._send(defs.TYPE_ACK, struct.pack("<I", defs.PROTO_VERSION))

    def _write(self, p):
        if len(p) < 4 + 4 or (len(p) - 4) % 4:
            return defs.ERR_BAD_LEN
        offset = struct.unpack_from("<I", p)[0]
        data = p[4:]
        if not self._range_ok(offset, len(data)):
            return defs.ERR_BAD_RANGE
        self.flash[offset:offset + len(data)] = data
        self._send(defs.TYPE_ACK)

    def _read(self, p):
        if len(p) != 8:
            return defs.ERR_BAD_LEN
        offset, nbytes = struct.unpack("<II", p)
        if not self._range_ok(offset, nbytes):
            return defs.ERR_BAD_RANGE
        self._send(defs.TYPE_DATA, bytes(self.flash[offset:offset + nbytes]))

    def _setcoef(self, p):
        if len(p) != defs.SETCOEF_BYTES:
            return defs.ERR_BAD_LEN
        h = list(struct.unpack(f"<{defs.NTAPS}h", p))
        if sum(abs(v) for v in h) > 32767:
            return defs.ERR_BAD_PARAM
        self.coef = h
        self._send(defs.TYPE_ACK)

    def _detect(self, p):
        if len(p) != defs.DETECT_PAYLOAD_BYTES:
            return defs.ERR_BAD_LEN
        ex, mode, K, tau, s, n = proto.DETECT.unpack(p)
        hist = bool(mode & defs.DETECT_FLAG_HISTORY)          # v3 history flag (I1)
        mode &= ~defs.DETECT_FLAG_HISTORY & 0xFF
        if ex not in (defs.EXEC_HOST, defs.EXEC_SW_ISP, defs.EXEC_HW_ISP):
            return defs.ERR_BAD_PARAM
        if not (s < defs.FLASH_PAGES and 1 <= n <= defs.FLASH_PAGES and s + n <= defs.FLASH_PAGES):
            return defs.ERR_BAD_RANGE
        if ex != defs.EXEC_HOST:                    # HOST ignores mode, K, tau, coef
            if mode not in (defs.MODE_FIXED, defs.MODE_ADAPTIVE, defs.MODE_ROBUST, defs.MODE_RUNNING):
                return defs.ERR_BAD_PARAM
            M, S = defs.RM_SHIFT_MAX, defs.RM_TAU_SS_LSB
            if mode == defs.MODE_RUNNING and (ex != defs.EXEC_HW_ISP or (tau & ~(M | (M << S))) != 0):
                return defs.ERR_BAD_PARAM                # v3 RUNNING: HW_ISP only, tau = sb | ss << 8 (I1 3)
            if mode != defs.MODE_FIXED and K < 1:
                return defs.ERR_BAD_PARAM
            if mode == defs.MODE_FIXED and tau < 0:
                return defs.ERR_BAD_PARAM
            if self.coef is None:
                return defs.ERR_BAD_PARAM
        if ex == defs.EXEC_HW_ISP and self.hw_timeout:
            return defs.ERR_HW_TIMEOUT

        self._tx_bytes = 0                          # COUNTER_RST
        P = defs.PAGE_BYTES
        if ex == defs.EXEC_HOST:
            for j in range(n):
                off = (s + j) * P
                self._send(defs.TYPE_RAW, proto.PAGE_HDR.pack(j, 0) + bytes(self.flash[off:off + P]))
            n_ev, drop = 0, 0
            t_proc = model.t_proc_host(n, C_RD)
        else:
            x = np.frombuffer(bytes(self.flash), dtype="<i2")
            fn = golden.detect_slow if ex == defs.EXEC_SW_ISP else golden.detect_fast
            res = fn(x, self.coef, mode, K=K, tau=tau, start_page=s, npages=n, history=hist)
            by_page = {}
            for j, pos, peak in res.events:
                by_page.setdefault(j, []).append((pos, peak))
            for j in sorted(by_page):
                body = b"".join(proto.EVENT.pack(pos, peak) for pos, peak in by_page[j])
                self._send(defs.TYPE_EVENTS, proto.PAGE_HDR.pack(j, len(by_page[j])) + body)
            n_ev, drop = len(res.events), res.drop
            robust = mode in (defs.MODE_ROBUST, defs.MODE_RUNNING)
            t_proc = (model.t_proc_sw(n, C_SW_ROBUST if robust else C_SW)
                      if ex == defs.EXEC_SW_ISP
                      else model.t_proc_hw(n, c_fw=C_FW_ROBUST if robust else C_FW,
                                           passes=model.PASSES[mode]))
        t_tx = round(self._tx_bytes * 10 / self.baud * defs.CPU_HZ)
        t_dev = round(t_proc * defs.CPU_HZ) + t_tx
        self._delay = t_proc
        flags = defs.END_FLAG_DROP if drop else 0
        self._send(defs.TYPE_END, proto.END.pack(n_ev, t_dev, t_tx, drop, n, flags))
