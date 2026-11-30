# SM4: calls missed by page-local detection (smoke, X55 segments, 2026-11-30)

252 calls scored; found by stateful 0.397, by page-local 0.206; lost (stateful finds, page-local misses) 0.222, gained 0.032.

## By SNR (5 ms RMS peak / median)

| tercile | calls | range | lost | found by stateful | found by page-local |
|---|---|---|---|---|---|
| low | 84 | 1.00-1.56 | 0.036 | 0.071 | 0.060 |
| mid | 84 | 1.56-1.91 | 0.202 | 0.333 | 0.155 |
| high | 84 | 1.93-12.54 | 0.429 | 0.786 | 0.405 |

## By share of the page's absolute deviation

| tercile | calls | range | lost | found by stateful | found by page-local |
|---|---|---|---|---|---|
| low | 79 | -0.05-0.01 | 0.089 | 0.165 | 0.101 |
| mid | 78 | 0.01-0.06 | 0.115 | 0.205 | 0.128 |
| high | 79 | 0.06-0.84 | 0.354 | 0.709 | 0.392 |

**Go/no-go (fixed before running): NO-GO**
