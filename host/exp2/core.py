"""Common rules of SPEC/experiments.md v2.1 (1.3, 1.4): events, merging, bytes, scoring."""

import numpy as np
from numba import njit

W2 = 128          # raw window per event sent to the second stage (samples)
REC = 8           # bytes per event record


@njit(cache=True)
def events(z, s, on, off, ext, dmerge):
    """Runs of z > on (stay open while z > off); location = argmax s over [start - ext, end).
    Then events within dmerge samples are merged (larger s kept). Returns sorted positions."""
    n = len(z)
    pos = np.empty(n // 2 + 1, np.int64)
    m = 0
    i = 0
    while i < n:
        if z[i] > on:
            st = i
            while i < n and z[i] > off:
                i += 1
            lo = st - ext
            if lo < 0:
                lo = 0
            best = lo
            for j in range(lo, i):
                if s[j] > s[best]:
                    best = j
            pos[m] = best
            m += 1
        else:
            i += 1
    pos = pos[:m]
    if m == 0:
        return pos
    pos = np.sort(pos)
    out = np.empty(m, np.int64)
    k = 0
    cur = pos[0]
    for j in range(1, m):
        if pos[j] - pos[j - 1] <= dmerge:
            if s[pos[j]] > s[cur]:
                cur = pos[j]
        else:
            out[k] = cur
            k += 1
            cur = pos[j]
    out[k] = cur
    k += 1
    return out[:k]


@njit(cache=True)
def match(det, truth, tol):
    """bench10 make_scorer: for each truth in order, the closest free detection within tol."""
    used = np.zeros(len(det), np.bool_)
    tp = 0
    lo = 0
    for w in truth:
        while lo < len(det) and det[lo] < w - tol:
            lo += 1
        best = -1
        bd = tol + 1
        j = lo
        while j < len(det) and det[j] <= w + tol:
            if not used[j]:
                d = abs(det[j] - w)
                if d < bd:
                    bd = d
                    best = j
            j += 1
        if best >= 0:
            used[best] = True
            tp += 1
    return tp


@njit(cache=True)
def union_len(pos, n, w):
    """Samples covered by windows [p - w/2, p + w/2) clipped to [0, n)."""
    tot = 0
    end = -1
    h = w // 2
    for p in pos:
        a = p - h
        b = p + h
        if a < 0:
            a = 0
        if b > n:
            b = n
        if a < end:
            a = end
        if b > a:
            tot += b - a
            end = b
    return tot


def nbytes(pos, n):
    return REC * len(pos) + 2 * union_len(np.asarray(pos, np.int64), n, W2)


def ideal_bytes(truth, n):
    return nbytes(np.asarray(truth, np.int64), n)


@njit(cache=True)
def match_used(det, truth, tol):
    """Same greedy rule as match(); returns the mask of detections matched to a truth."""
    used = np.zeros(len(det), np.bool_)
    lo = 0
    for w in truth:
        while lo < len(det) and det[lo] < w - tol:
            lo += 1
        best = -1
        bd = tol + 1
        j = lo
        while j < len(det) and det[j] <= w + tol:
            if not used[j]:
                d = abs(det[j] - w)
                if d < bd:
                    bd = d
                    best = j
            j += 1
        if best >= 0:
            used[best] = True
    return used


def events_paged(z, s, on, off, ext, dmerge, P=2048):
    """X17 / v3 rule: events extracted within each page (runs and merges never cross a page boundary)."""
    out = [events(z[a:a + P], s[a:a + P], on, off, ext, dmerge) + a for a in range(0, len(z), P)]
    return np.concatenate(out) if out else np.zeros(0, np.int64)
