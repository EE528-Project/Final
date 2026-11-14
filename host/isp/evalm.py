"""Evaluation metrics (SPEC/02-algorithm.md 6).

events : list of (page, pos, peak) or (pos, peak), pos counted from the request start
truth  : list of (t, a), t counted from sample 0 of the data set
"""

import bisect

from . import defs


def truth_in_request(truth, start_page, npages):
    """Truth starts whose whole pulse lies in the request, shifted to request indices."""
    s0 = start_page * defs.PAGE_SAMPLES
    s1 = s0 + npages * defs.PAGE_SAMPLES
    return [t - s0 for t, _ in truth if s0 <= t and t + defs.FILTER_DELAY < s1]


def match(pos_list, t_list, tol=None):
    """TP matching. Go through truth in t order; take the closest unmatched event
    with |pos - (t + 15)| <= tol (default MATCH_TOL = 8; tie: smaller pos).
    Returns list of (t, pos)."""
    tol = defs.MATCH_TOL if tol is None else tol
    free = sorted(pos_list)
    pairs = []
    for t in sorted(t_list):
        want = t + defs.FILTER_DELAY
        best = None
        for p in free:
            d = abs(p - want)
            if d <= tol and (best is None or d < abs(best - want)):
                best = p                     # strict '<' keeps the smaller pos on ties
        if best is not None:
            free.remove(best)
            pairs.append((t, best))
    return pairs


def _near(sorted_w, p, tol):
    """Is any w in sorted_w within tol of p?"""
    i = bisect.bisect_left(sorted_w, p - tol)
    return i < len(sorted_w) and sorted_w[i] <= p + tol


def raw_bytes(npages):
    """S: raw data size of the request in bytes."""
    return npages * defs.PAGE_BYTES


def metrics(events, truth, start_page=0, npages=64, bytes_rx=None, tol=None, ignore=()):
    """tol, ignore: only for real data sets (S1, meta.json match_tol / ignore_peaks).
    tol replaces MATCH_TOL. ignore = filter peak positions (from sample 0) of known events
    that are not targets (e.g. other planets' transits): an unmatched event within tol of
    one is neither TP nor false alarm. Defaults give the original metrics."""
    tol = defs.MATCH_TOL if tol is None else tol
    pos = [e[-2] for e in events]
    ts = truth_in_request(truth, start_page, npages)
    pairs = match(pos, ts, tol)
    tp = len(pairs)
    n_ev, m_out = len(ts), len(pos)
    s0 = start_page * defs.PAGE_SAMPLES
    ign = sorted(w - s0 for w in ignore)
    n_fa = m_out - tp
    if ign:
        free = list(pos)
        for _, p in pairs:
            free.remove(p)
        n_fa = sum(1 for p in free if not _near(ign, p, tol))
    N = npages * defs.PAGE_SAMPLES
    S = raw_bytes(npages)
    p_d = tp / n_ev if n_ev else 0.0
    precision = tp / (tp + n_fa) if tp + n_fa else 1.0
    f1 = 2 * precision * p_d / (precision + p_d) if (precision + p_d) > 0 else 0.0
    out = dict(tp=tp, n_ev=n_ev, m_out=m_out, p_d=p_d, precision=precision, f1=f1,
               n_fa=n_fa, p_fa_ev=n_fa / N,
               alpha_payload=m_out * defs.EVENT_BYTES / S)
    out["alpha"] = (bytes_rx / S) if bytes_rx is not None else None
    return out


def bytes_isp(events, npages):
    """I1 7: device -> host bytes for an ISP mode run (frame overhead included)."""
    per_page = {}
    for e in events:
        per_page[e[0]] = per_page.get(e[0], 0) + 1
    hdr = defs.HDR_BYTES
    return sum(hdr + 4 + defs.EVENT_BYTES * n for n in per_page.values()) \
        + hdr + defs.END_PAYLOAD_BYTES


def bytes_host(npages):
    """I1 7: device -> host bytes for HOST mode."""
    return npages * (defs.HDR_BYTES + 4 + defs.PAGE_BYTES) + defs.HDR_BYTES + defs.END_PAYLOAD_BYTES
