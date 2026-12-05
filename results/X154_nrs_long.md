# X154: NRS02 / NRS04, next 63 days (three 21-day blocks each) — J and distant-P picks (registered)

- NRS02b1: masked share 0.001
- NRS02b2: masked share 0.001
- NRS02b3: masked share 0.009
- NRS04b1: masked share 0.008
- NRS04b2: masked share 0.008
- NRS04b3: masked share 0.040

## (a) J, eps 0.005, streaming vs fixed-start schedule (m = 2, s = L), one-to-one 1 s

| block | configs | J median | J min | share J >= 0.95 |
|---|---|---|---|---|
| NRS02b1 | 27 | 0.9999 | 0.9992 | 1.00 |
| NRS02b2 | 27 | 0.9998 | 0.9993 | 1.00 |
| NRS02b3 | 27 | 1.0000 | 0.9988 | 1.00 |
| NRS04b1 | 27 | 0.9999 | 0.9996 | 1.00 |
| NRS04b2 | 27 | 0.9998 | 0.9994 | 1.00 |
| NRS04b3 | 27 | 1.0000 | 0.9979 | 1.00 |

## (b) distant P (M >= 5.0, 30-95 deg, 1-10 Hz, SNR 3)

- NRS02b1: visible P 2
- NRS02b2: visible P 3
- NRS02b3: visible P 4
- NRS04b1: visible P 26
- NRS04b2: visible P 17
- NRS04b3: visible P 1
- new blocks pooled, eps 0.005: visible P 53; rows 1431; streaming detected 1277 (0.892); fixed detected 1277; same sample 1.000; detection agreement 1.0000; both / either 1.0000
- new blocks pooled, eps 0.05: visible P 53; rows 1431; streaming detected 1277 (0.892); fixed detected 1280; same sample 1.000; detection agreement 0.9979; both / either 0.9977
- with the X153 window (report only), eps 0.005: visible P 62; rows 1674; streaming detected 1498 (0.895); fixed detected 1498; same sample 1.000; detection agreement 1.0000; both / either 1.0000
- with the X153 window (report only), eps 0.05: visible P 62; rows 1674; streaming detected 1498 (0.895); fixed detected 1501; same sample 1.000; detection agreement 0.9982; both / either 0.9980

## Decisions (fixed before download)

- gate mask <= 10 % each block: met; B judged only if visible P >= 20: 53
- A1 (J median >= 0.99, each block): 6 / 6 -> **supported**
- A2 (share J >= 0.95 >= 0.90, each block): 6 / 6 -> **supported**
- B1 (same sample >= 0.95): 1.000 -> **supported**
- B2 (detection agreement >= 0.99): 1.0000 -> **supported**
- B3 (both / either >= 0.95): 1.0000 -> **supported**

## Note (after the run)

- 8 of the 762 selected FLAC files did not download completely (curl stopped; `.part` left: NRS02b3 1, NRS04b1 1, NRS04b2 1, NRS04b3 5). Their spans are masked, as the rule specifies for missing data; the masked shares above (0.001-0.040) include them and meet the registered gate (<= 10 %). Not re-run.
