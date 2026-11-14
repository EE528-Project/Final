"""Minimal miniSEED reader (Steim1 / Steim2, big-endian records with blockette 1000)."""

import struct

import numpy as np


def _signed(v, bits):
    return v - (1 << bits) if v & (1 << (bits - 1)) else v


def _steim(frames, nsamp, steim2):
    diffs = []
    x0 = None
    for f in range(len(frames) // 64):
        w = struct.unpack(">16I", frames[64 * f:64 * (f + 1)])
        ctrl = w[0]
        for i in range(1, 16):
            c = (ctrl >> (30 - 2 * i)) & 3
            v = w[i]
            if f == 0 and i in (1, 2):
                if i == 1:
                    x0 = _signed(v, 32)
                continue
            if c == 0:
                continue
            if c == 1:
                diffs += [_signed((v >> s) & 0xFF, 8) for s in (24, 16, 8, 0)]
            elif not steim2:
                if c == 2:
                    diffs += [_signed((v >> s) & 0xFFFF, 16) for s in (16, 0)]
                else:
                    diffs.append(_signed(v, 32))
            elif c == 2:
                d = v >> 30
                if d == 1:
                    diffs.append(_signed(v & 0x3FFFFFFF, 30))
                elif d == 2:
                    diffs += [_signed((v >> s) & 0x7FFF, 15) for s in (15, 0)]
                elif d == 3:
                    diffs += [_signed((v >> s) & 0x3FF, 10) for s in (20, 10, 0)]
            else:
                d = v >> 30
                if d == 0:
                    diffs += [_signed((v >> s) & 0x3F, 6) for s in (24, 18, 12, 6, 0)]
                elif d == 1:
                    diffs += [_signed((v >> s) & 0x1F, 5) for s in (25, 20, 15, 10, 5, 0)]
                elif d == 2:
                    diffs += [_signed((v >> s) & 0xF, 4) for s in (24, 20, 16, 12, 8, 4, 0)]
    out = np.empty(nsamp, np.int64)
    out[0] = x0
    out[1:] = x0 + np.cumsum(np.array(diffs[1:nsamp], np.int64))
    return out


def read(path):
    raw = open(path, "rb").read()
    off = 0
    parts = []
    while off + 64 <= len(raw):
        nsamp = struct.unpack(">H", raw[off + 30:off + 32])[0]
        data_off = struct.unpack(">H", raw[off + 44:off + 46])[0]
        b = struct.unpack(">H", raw[off + 46:off + 48])[0]
        enc, reclen = None, 512
        while b:
            btype, nxt = struct.unpack(">HH", raw[off + b:off + b + 4])
            if btype == 1000:
                enc = raw[off + b + 4]
                reclen = 1 << raw[off + b + 6]
            b = nxt
        if nsamp:
            assert enc in (10, 11), f"encoding {enc}"
            parts.append(_steim(raw[off + data_off:off + reclen], nsamp, enc == 11))
        off += reclen
    return np.concatenate(parts)
