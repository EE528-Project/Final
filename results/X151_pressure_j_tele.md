# X151: pressure channels — truth-free event agreement J and teleseismic P lookups (registered)

## (a) J, X131 grid, streaming vs fixed-start schedule (m = 2, s = L), one-to-one 1 s, stations pooled per configuration

| dep | eps | configs | J median | J min | share J >= 0.95 |
|---|---|---|---|---|---|
| X116b | 0.005 | 27 | 0.9992 | 0.9970 | 1.00 |
| X116b | 0.05 | 27 | 0.9833 | 0.9211 | 0.89 |
| X120 | 0.005 | 27 | 0.9999 | 0.9992 | 1.00 |
| X120 | 0.05 | 27 | 0.9947 | 0.9824 | 1.00 |
| X123 | 0.005 | 27 | 1.0000 | 0.9954 | 1.00 |
| X123 | 0.05 | 27 | 0.9934 | 0.9052 | 0.93 |
| X129bw1 | 0.005 | 27 | 0.9997 | 0.9981 | 1.00 |
| X129bw1 | 0.05 | 27 | 0.9876 | 0.9577 | 1.00 |

## (b) teleseismic P (M >= 5.0, 30-95 deg, 1-10 Hz, SNR 3)

- eps 0.005: visible P 382; rows 10314; pick same sample 0.998 (of 1191 with a streaming pick); detection agreement 0.9998
- eps 0.05: visible P 382; rows 10314; pick same sample 0.966 (of 1191 with a streaming pick); detection agreement 0.9975

## Decisions (fixed before computing)

- A1 (eps 0.005 J median >= 0.99, each deployment): 4 / 4 -> **supported**
- A2 (eps 0.005 share J >= 0.95 >= 0.90, each deployment): 4 / 4 -> **supported**
- B1 (pick same >= 0.95): 0.998 -> **supported**
- B2 (detection agreement >= 0.99): 0.9998 -> **supported**
