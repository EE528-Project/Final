"""Vectorized Steim1/Steim2 decoder with the same signature as host/realdata/mseed._steim (bit-exact; checked
against it in __main__). Use: import steim_fast; steim_fast.patch()."""
import numpy as np


def _sx(v, bits):
    v = v.astype(np.int64)
    return np.where(v & (1 << (bits - 1)), v - (1 << bits), v)


def steim(frames, nsamp, steim2):
    nf = len(frames) // 64
    w = np.frombuffer(frames[:nf * 64], ">u4").astype(np.int64).reshape(nf, 16)
    ctrl = w[:, 0:1]
    sh = 30 - 2 * np.arange(16)
    c = (ctrl >> sh) & 3                        # (nf, 16)
    v = w
    x0 = int(_sx(np.array([w[0, 1]]), 32)[0])
    c = c.copy(); c[:, 0] = 0; c[0, 1] = 0; c[0, 2] = 0
    slots = np.zeros((nf, 16, 7), np.int64)
    valid = np.zeros((nf, 16, 7), bool)

    def put(mask, shifts, bits):
        if not mask.any():
            return
        vv = v[mask]
        for j, s_ in enumerate(shifts):
            slots[mask, j] = _sx((vv >> s_) & ((1 << bits) - 1), bits)
            valid[mask, j] = True
    put(c == 1, (24, 16, 8, 0), 8)
    d = (v >> 30) & 3
    if not steim2:
        put(c == 2, (16, 0), 16)
        put(c == 3, (0,), 32)
    else:
        put((c == 2) & (d == 1), (0,), 30)
        put((c == 2) & (d == 2), (15, 0), 15)
        put((c == 2) & (d == 3), (20, 10, 0), 10)
        put((c == 3) & (d == 0), (24, 18, 12, 6, 0), 6)
        put((c == 3) & (d == 1), (25, 20, 15, 10, 5, 0), 5)
        put((c == 3) & (d == 2), (24, 20, 16, 12, 8, 4, 0), 4)
    diffs = slots[valid]
    out = np.empty(nsamp, np.int64)
    out[0] = x0
    out[1:] = x0 + np.cumsum(diffs[1:nsamp])
    return out


def patch():
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "realdata"))
    import mseed
    mseed._steim = steim


if __name__ == "__main__":
    import sys, pathlib, struct
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "realdata"))
    import mseed
    slow = mseed._steim
    for p in sys.argv[1:]:
        raw = open(p, "rb").read()
        off, n, bad = 0, 0, 0
        while off + 64 <= len(raw) and n < 400:
            nsamp = struct.unpack(">H", raw[off + 30:off + 32])[0]
            data_off = struct.unpack(">H", raw[off + 44:off + 46])[0]
            b = struct.unpack(">H", raw[off + 46:off + 48])[0]
            enc, reclen = None, 512
            while b:
                bt, nx = struct.unpack(">HH", raw[off + b:off + b + 4])
                if bt == 1000:
                    enc = raw[off + b + 4]; reclen = 1 << raw[off + b + 6]
                b = nx
            if nsamp and enc in (10, 11):
                fr = raw[off + data_off:off + reclen]
                bad += not np.array_equal(slow(fr, nsamp, enc == 11), steim(fr, nsamp, enc == 11))
                n += 1
            off += reclen
        print(p, "records", n, "mismatch", bad)
