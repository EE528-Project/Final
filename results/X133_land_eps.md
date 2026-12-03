# X133: warm-up residual eps at dense operating points, land seismic (2026-12-04, registered)

Same grid, metric and preprocessing as X131. L = ceil(Ts/P ln(1/eps)). J = pairs / union against the streaming trigger, units pooled per configuration.

| set | units | configs | J median | J min | share J >= 0.95 | truth | median abs detection diff |
|---|---|---|---|---|---|---|---|
| conf_e0.005 | 6 | 27 | 0.9999 | 0.9988 | 1.00 | 177 | 0.0000 |
| conf_e0.05 | 6 | 27 | 0.9971 | 0.9759 | 1.00 | 177 | 0.0000 |
| mech_e0.005 | 6 | 27 | 0.9998 | 0.9965 | 1.00 | 1230 | 0.0000 |

## Decisions (fixed before download)

- M1 (X131 land, eps 0.05: Spearman(events/day, 1 - J) >= 0.5 over unit-configs): -0.230 -> **not supported**
- M2 (X131 land, eps 0.005: share J >= 0.95 >= 0.90): 1.00 -> **supported**
- C1 (new window, eps 0.005: J median >= 0.99): 0.9999 -> **supported**
- C2 (share J >= 0.95 >= 0.90): 1.00 -> **supported**
- C3 (median |detection diff| <= 0.02): 0.0000 -> **supported**
