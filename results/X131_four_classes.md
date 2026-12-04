# X131: same-configuration event agreement on four more signal classes (2026-12-03, registered)

Per configuration (structure x k), units pooled. J = pairs / union against the streaming trigger. Fixed start = schedule, m = 2.

| class | units | configs | J median | J min | share J >= 0.95 | truth | median abs detection diff | page-local J median | page-local detection diff median |
|---|---|---|---|---|---|---|---|---|---|
| acoustic | 14 | 27 | 0.9922 | 0.9683 | 1.00 | 15666 | 0.0003 | 0.4328 | -0.0456 |
| infra | 5 | 27 | 0.9910 | 0.9856 | 1.00 | 0 | - | 0.7028 | - |
| land | 6 | 27 | 0.9910 | 0.9310 | 0.85 | 1230 | 0.0000 | 0.7732 | -0.0114 |
| struct | 2 | 27 | 0.9937 | 0.9862 | 1.00 | 3 | 0.0000 | 0.7124 | +0.0000 |

## Decisions (fixed before download)

- acoustic: P1 (J median >= 0.99) **supported**; P2 (>= 90 % of configs J >= 0.95) **supported**; P3 (median |detection diff| <= 0.02) **supported**
- infra: P1 (J median >= 0.99) **supported**; P2 (>= 90 % of configs J >= 0.95) **supported**
- land: P1 (J median >= 0.99) **supported**; P2 (>= 90 % of configs J >= 0.95) **not supported**; P3 (median |detection diff| <= 0.02) **supported**
- struct: P1 (J median >= 0.99) **supported**; P2 (>= 90 % of configs J >= 0.95) **supported**; P3 (median |detection diff| <= 0.02) **supported**

> Note (2026-12-04): J values above use the min of two one-directional counts. The manuscript reports one-to-one re-scored values (X137: acoustic 0.9834, land 0.9905, struct 0.9925) with intervals in X145_j_ci.md.
