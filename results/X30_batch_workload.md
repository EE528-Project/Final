# X30: batch query workload from the real analyst pick times (2026-11-30)

One page per analyst P pick (Ridgecrest, 6 stations x 48 h at 20 Hz, 2,048 samples = 102.4 s per page); the device sorts each batch into runs of contiguous pages. Stateful: running mean, L = 2. Energy per batch, flash + core (datasheet model); a radio connection (100 uJ per batch) comes on top.

## 48-h batch per station

| station | picks | requested pages | runs | stateful reads | page-local reads (+ history reads) | stateful mJ | page-local mJ (history read) | page-local mJ (history stored) | saved |
|---|---|---|---|---|---|---|---|---|---|
| CLC | 1,474 | 769 | 99 | 876 | 769 (+98) | 10.35 | 9.45 | 9.09 | 9 % |
| JRC2 | 2,553 | 1,401 | 234 | 1,670 | 1,401 (+233) | 19.74 | 17.42 | 16.56 | 12 % |
| TEH | 775 | 631 | 371 | 1,241 | 631 (+370) | 14.67 | 8.83 | 7.46 | 40 % |
| SRT | 2,509 | 1,409 | 239 | 1,675 | 1,409 (+238) | 19.80 | 17.53 | 16.65 | 11 % |
| MPM | 2,081 | 1,287 | 312 | 1,663 | 1,287 (+311) | 19.66 | 16.36 | 15.21 | 17 % |
| WAS2 | 499 | 445 | 326 | 997 | 445 (+326) | 11.78 | 6.47 | 5.26 | 45 % |
| all | 9,891 | 5,942 | 1,581 | 8,122 | 5,942 (+1,576) | 96.00 | 76.07 | 70.23 | 21 % (history stored: 27 %) |

## hourly batches

| station | picks | requested pages | runs | stateful reads | page-local reads (+ history reads) | stateful mJ | page-local mJ (history read) | page-local mJ (history stored) | saved |
|---|---|---|---|---|---|---|---|---|---|
| CLC | 1,474 | 769 | 121 | 922 | 769 (+120) | 10.90 | 9.53 | 9.09 | 13 % |
| JRC2 | 2,553 | 1,401 | 268 | 1,750 | 1,401 (+267) | 20.69 | 17.55 | 16.56 | 15 % |
| TEH | 775 | 631 | 379 | 1,265 | 631 (+378) | 14.95 | 8.86 | 7.46 | 41 % |
| SRT | 2,509 | 1,409 | 274 | 1,755 | 1,409 (+273) | 20.74 | 17.66 | 16.65 | 15 % |
| MPM | 2,081 | 1,287 | 340 | 1,732 | 1,287 (+339) | 20.47 | 16.47 | 15.21 | 20 % |
| WAS2 | 499 | 445 | 329 | 1,009 | 445 (+329) | 11.93 | 6.48 | 5.26 | 46 % |
| all | 9,891 | 5,942 | 1,711 | 8,433 | 5,942 (+1,706) | 99.68 | 76.55 | 70.23 | 23 % (history stored: 30 %) |

