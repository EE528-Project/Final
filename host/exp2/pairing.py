"""One-to-one event pairing within a tolerance (X137): greedy two-pointer on sorted lists, the maximum matching for
1-D points with |a - b| <= tol."""
import numpy as np
from numba import njit


@njit(cache=True)
def _pairs(a, b, tol):
    i = j = n = 0
    while i < len(a) and j < len(b):
        d = a[i] - b[j]
        if -tol <= d <= tol:
            n += 1; i += 1; j += 1
        elif d < 0:
            i += 1
        else:
            j += 1
    return n


def pairs(a, b, tol):
    a = np.sort(np.asarray(a, np.int64)); b = np.sort(np.asarray(b, np.int64))
    return int(_pairs(a, b, np.int64(tol)))


if __name__ == "__main__":
    import itertools
    rng = np.random.default_rng(0)
    for _ in range(300):                       # brute-force check of maximality on small sets
        a = np.sort(rng.integers(0, 40, rng.integers(0, 7))); b = np.sort(rng.integers(0, 40, rng.integers(0, 7))); t = int(rng.integers(0, 5))
        best = 0
        for perm in itertools.permutations(range(len(b)), min(len(a), len(b))):
            for sub in itertools.combinations(range(len(a)), min(len(a), len(b))):
                best = max(best, sum(abs(a[x] - b[y]) <= t for x, y in zip(sub, perm)))
        assert best == pairs(a, b, t), (a, b, t, best, pairs(a, b, t))
    print("pairing: greedy == brute-force maximum on 300 random cases")
