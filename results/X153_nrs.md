# X153: open-ocean water-column hydrophones (NOAA NRS02, NRS04) — J and distant-P lookups (registered)

- NRS02: masked share 0.001
- NRS04: masked share 0.000

## (a) J, X131 grid, streaming vs fixed-start schedule (m = 2, s = L), one-to-one 1 s

| site | eps | configs | J median | J min | share J >= 0.95 |
|---|---|---|---|---|---|
| NRS02 | 0.005 | 27 | 0.9998 | 0.9993 | 1.00 |
| NRS02 | 0.05 | 27 | 0.9928 | 0.9896 | 1.00 |
| NRS04 | 0.005 | 27 | 0.9998 | 0.9992 | 1.00 |
| NRS04 | 0.05 | 27 | 0.9939 | 0.9883 | 1.00 |

## (b) distant P (M >= 5.0, 30-95 deg, 1-10 Hz, SNR 3)

- eps 0.005: visible P 9; rows 243; streaming detected 221 (0.909); same sample 1.000; detection agreement 1.0000; both / either 1.0000
- eps 0.05: visible P 9; rows 243; streaming detected 221 (0.909); same sample 1.000; detection agreement 1.0000; both / either 1.0000

## Decisions (fixed before download)

- gate mask <= 10 % each site: met; B judged only if visible P >= 20: 9
- A1 (J median >= 0.99, each site): 2 / 2 -> **supported**
- A2 (share J >= 0.95 >= 0.90, each site): 2 / 2 -> **supported**
- B: not judgeable (visible P < 20)
