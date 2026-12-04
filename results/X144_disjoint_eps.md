# X144: event agreement on three OBS windows not used for the eps rule (registered)

X131 grid (9 structures x k 3.0, 4.5, 6.0), streaming vs fixed-start schedule (m = 2, s = L), one-to-one pairs within 1 s, stations pooled per configuration.

| window | eps | configs | J median | J min | share J >= 0.95 | detections stream / fixed |
|---|---|---|---|---|---|---|
| aacse_w2 | 0.005 | 27 | 0.9998 | 0.9984 | 1.00 | 280 / 280 |
| aacse_w2 | 0.05 | 27 | 0.9904 | 0.9689 | 1.00 | 280 / 280 |
| blanco_w1 | 0.005 | 27 | 0.9998 | 0.9984 | 1.00 | 401 / 401 |
| blanco_w1 | 0.05 | 27 | 0.9947 | 0.9682 | 1.00 | 401 / 401 |
| blanco_w2 | 0.005 | 27 | 0.9998 | 0.9984 | 1.00 | 216 / 216 |
| blanco_w2 | 0.05 | 27 | 0.9951 | 0.9689 | 1.00 | 216 / 216 |

## Decisions (fixed before computing)

- E1 (eps 0.005 J median >= 0.99 in each window): aacse_w2 0.9998, blanco_w1 0.9998, blanco_w2 0.9998 -> **supported**
- E2 (eps 0.005 share J >= 0.95 >= 0.90 in each window): aacse_w2 1.00, blanco_w1 1.00, blanco_w2 1.00 -> **supported**
