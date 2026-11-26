"""Process limit for all experiment scripts (user rule, 2026-11-27): at most 2 worker processes,
and 1 BLAS thread per process."""
import os

JOBS = 2
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
