# X86: variance vs contamination of the start (T-C), X81 segments (2026-12-01, exploratory)

D2p-found calls: 452; conditional miss (unit mean):

| start | W | 01 | 02 | 03 | 05 | 07 | 10 | mean |
|---|---|---|---|---|---|---|---|---|
| previous page, last W | 128 | 0.400 | 0.333 | 0.299 | 0.394 | 0.431 | 0.284 | 0.357 |
| previous page, last W | 512 | 0.333 | 0.333 | 0.228 | 0.348 | 0.373 | 0.385 | 0.334 |
| previous page, last W | 2048 | 0.400 | 0.267 | 0.165 | 0.273 | 0.510 | 0.318 | 0.322 |
| page j, first W | 128 | 0.500 | 0.333 | 0.283 | 0.348 | 0.471 | 0.311 | 0.374 |
| page j, first W | 512 | 0.767 | 0.567 | 0.354 | 0.485 | 0.627 | 0.561 | 0.560 |
| page j, first W | 2048 | 0.900 | 0.833 | 0.685 | 0.727 | 0.784 | 0.723 | 0.775 |

FIRSTW512 - PREVW512 = +0.227 (+0.107 to +0.346), 6 of 6 units positive; not F2
