# X98: matched bytes, one reference, page-local vs sketch vs lookback on fresh segments (2026-12-02)

BirdVox-full-night, 300 fresh 64-page segments per unit (disjoint from X52, X55, X62, X81), scored from page 16. Primary metric: recall at exactly 10 x the true-event bytes (held-out structure, upper envelope interpolated). Reference: stateful running mean with page-scoped events (D2p), run from the segment start (16 pages of warm-up before scoring).

Calls scored per unit: 01: 64, 02: 159, 03: 274, 05: 135, 07: 201, 10: 304.

| detector | recall per unit | mean | difference to reference (95 % t), sign-flip p |
|---|---|---|---|
| stateful, page-scoped events (reference) | 0.24, 0.27, 0.51, 0.34, 0.39, 0.59 | 0.391 | - |
| page-local | 0.10, 0.15, 0.32, 0.14, 0.19, 0.31 | 0.200 | -0.191 (-0.248 to -0.135), p = 0.031 |
| stored 17-value sketch | 0.21, 0.28, 0.53, 0.34, 0.31, 0.57 | 0.372 | -0.020 (-0.058 to +0.019), p = 0.281 |
| lookback L = 1 | 0.21, 0.27, 0.53, 0.33, 0.33, 0.58 | 0.374 | -0.017 (-0.049 to +0.015), p = 0.281 |
| lookback L = 2 | 0.23, 0.29, 0.54, 0.40, 0.39, 0.65 | 0.417 | +0.026 (-0.006 to +0.057), p = 0.125 |
| previous-page statistics (oracle) | 0.19, 0.28, 0.53, 0.33, 0.32, 0.60 | 0.376 | -0.015 (-0.053 to +0.023), p = 0.438 |
| stateful, events across pages (report) | 0.22, 0.27, 0.48, 0.34, 0.35, 0.55 | 0.367 | -0.024 (-0.041 to -0.007), p = 0.031 |

## Judgement (fixed in SPEC/experiments.md X98)

- Q1 page-local - reference: -0.191 (-0.248 to -0.135), p = 0.031 -> **loss confirmed (matched bytes)**
- Q2 sketch - lookback L = 2: -0.045 (-0.078 to -0.012), p = 0.031 -> **lookback better**
- Q3 lookback L = 2 - reference: +0.026 (-0.006 to +0.057), p = 0.125 -> **equivalence not shown**
