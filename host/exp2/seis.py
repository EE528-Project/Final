"""Timed miniSEED reading for X13: record start times from the fixed header, samples placed on a grid."""

import struct
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "realdata"))
import mseed  # noqa: E402


def records(path):
    """Records with big- or little-endian headers (per record: the year must parse); little-endian Steim words
    (blockette 1000 word order 0) are swapped to big-endian before decoding. Bounded blockette chains."""
    raw = open(path, "rb").read()
    off = 0
    while off + 64 <= len(raw):
        e = ">" if 1950 <= struct.unpack(">H", raw[off + 20:off + 22])[0] <= 2100 else "<"
        yr, doy, hh, mm, ss, _, fr = struct.unpack(e + "HHBBBBH", raw[off + 20:off + 30])
        nsamp = struct.unpack(e + "H", raw[off + 30:off + 32])[0]
        fac, mul = struct.unpack(e + "hh", raw[off + 32:off + 36])
        data_off = struct.unpack(e + "H", raw[off + 44:off + 46])[0]
        b = struct.unpack(e + "H", raw[off + 46:off + 48])[0]
        enc, reclen, word, hops = None, 512, 1, 0
        while b and hops < 8 and off + b + 8 <= len(raw):
            btype, nxt = struct.unpack(e + "HH", raw[off + b:off + b + 4])
            if btype == 1000:
                enc = raw[off + b + 4]
                word = raw[off + b + 5]
                reclen = 1 << raw[off + b + 6]
            b = nxt
            hops += 1
        assert 1950 <= yr <= 2100 and 256 <= reclen <= 65536, f"bad record header at {off} in {path}"
        sr = fac * mul if fac > 0 and mul > 0 else (-mul / fac if fac > 0 else (-fac / mul if mul > 0 else 1 / (fac * mul)))
        t = datetime(yr, 1, 1, hh, mm, ss, tzinfo=timezone.utc) + timedelta(days=doy - 1, microseconds=fr * 100)
        if nsamp and enc in (10, 11):
            fr_ = raw[off + data_off:off + reclen]
            if word == 0:
                fr_ = np.frombuffer(fr_[:len(fr_) // 4 * 4], "<u4").astype(">u4").tobytes()
            yield t, float(sr), mseed._steim(fr_, nsamp, enc == 11)
        off += reclen


def grid(paths, t0, seconds, sr=100.0):
    """Samples of all records on a uniform grid from t0 (UTC); gaps stay 0; returns (x, filled mask)."""
    n = int(round(seconds * sr))
    x = np.zeros(n, np.float64)
    m = np.zeros(n, bool)
    for p in paths:
        for t, rsr, v in records(p):
            if abs(rsr - sr) > 1e-6:
                continue
            i0 = int(round((t - t0).total_seconds() * sr))
            a, b = max(0, i0), min(n, i0 + len(v))
            if b > a:
                x[a:b] = v[a - i0:b - i0]
                m[a:b] = True
    return x, m
