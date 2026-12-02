# X111: continuous warm-up - dependence on the query cut (E1) and 3-of-6 network triggers (E2) (2026-12-02)

Ridgecrest, 6 stations x 48 h, 20 Hz, page = 102.4 s. A page answered at the start of a query (warm-up W = L) against the same page 32 pages into the query (W = L + 32); fraction of pages with an event in either answer whose page event sets differ, pooled over stations and thresholds. The staggered schedule answers every page with W = L whatever the cut (0 by construction).

| family | structure | T_s | L | pages with events | differing | fraction |
|---|---|---|---|---|---|---|
| RM | RM(Tb=128,Ts=512) | 512 | 1 | 29437 | 1137 | 3.86 % |
| RM | RM(Tb=128,Ts=512) | 512 | 2 | 29371 | 41 | 0.14 % |
| RM | RM(Tb=32,Ts=512) | 512 | 1 | 30084 | 1197 | 3.98 % |
| RM | RM(Tb=32,Ts=512) | 512 | 2 | 30018 | 57 | 0.19 % |
| RM | RM(Tb=512,Ts=512) | 512 | 1 | 29339 | 1117 | 3.81 % |
| RM | RM(Tb=512,Ts=512) | 512 | 2 | 29276 | 47 | 0.16 % |
| RM | RM(Tb=128,Ts=2048) | 2048 | 2 | 26676 | 9190 | 34.45 % |
| RM | RM(Tb=128,Ts=2048) | 2048 | 3 | 26129 | 5329 | 20.39 % |
| RM | RM(Tb=32,Ts=2048) | 2048 | 2 | 27133 | 9477 | 34.93 % |
| RM | RM(Tb=32,Ts=2048) | 2048 | 3 | 26589 | 5571 | 20.95 % |
| RM | RM(Tb=512,Ts=2048) | 2048 | 2 | 26624 | 9162 | 34.41 % |
| RM | RM(Tb=512,Ts=2048) | 2048 | 3 | 26081 | 5324 | 20.41 % |
| RM | RM(Tb=128,Ts=8192) | 8192 | 2 | 26369 | 20382 | 77.30 % |
| RM | RM(Tb=128,Ts=8192) | 8192 | 12 | 22529 | 5706 | 25.33 % |
| RM | RM(Tb=32,Ts=8192) | 8192 | 2 | 26494 | 20315 | 76.68 % |
| RM | RM(Tb=32,Ts=8192) | 8192 | 12 | 22837 | 5798 | 25.39 % |
| RM | RM(Tb=512,Ts=8192) | 8192 | 2 | 26369 | 20405 | 77.38 % |
| RM | RM(Tb=512,Ts=8192) | 8192 | 12 | 22496 | 5725 | 25.45 % |
| SL | SL(Tb=128,Ta=32,Ts=512) | 512 | 1 | 17477 | 1366 | 7.82 % |
| SL | SL(Tb=128,Ta=32,Ts=512) | 512 | 2 | 17397 | 85 | 0.49 % |
| SL | SL(Tb=128,Ta=8,Ts=512) | 512 | 1 | 26653 | 1726 | 6.48 % |
| SL | SL(Tb=128,Ta=8,Ts=512) | 512 | 2 | 26578 | 69 | 0.26 % |
| SL | SL(Tb=32,Ta=32,Ts=512) | 512 | 1 | 17956 | 1534 | 8.54 % |
| SL | SL(Tb=32,Ta=32,Ts=512) | 512 | 2 | 17888 | 78 | 0.44 % |
| SL | SL(Tb=32,Ta=8,Ts=512) | 512 | 1 | 27173 | 1819 | 6.69 % |
| SL | SL(Tb=32,Ta=8,Ts=512) | 512 | 2 | 27090 | 76 | 0.28 % |
| SL | SL(Tb=128,Ta=32,Ts=2048) | 2048 | 2 | 18323 | 8470 | 46.23 % |
| SL | SL(Tb=128,Ta=32,Ts=2048) | 2048 | 3 | 17772 | 5796 | 32.61 % |
| SL | SL(Tb=128,Ta=8,Ts=2048) | 2048 | 2 | 24352 | 11031 | 45.30 % |
| SL | SL(Tb=128,Ta=8,Ts=2048) | 2048 | 3 | 23752 | 7008 | 29.50 % |
| SL | SL(Tb=32,Ta=32,Ts=2048) | 2048 | 2 | 18700 | 8749 | 46.79 % |
| SL | SL(Tb=32,Ta=32,Ts=2048) | 2048 | 3 | 18134 | 6078 | 33.52 % |
| SL | SL(Tb=32,Ta=8,Ts=2048) | 2048 | 2 | 24660 | 11265 | 45.68 % |
| SL | SL(Tb=32,Ta=8,Ts=2048) | 2048 | 3 | 24112 | 7274 | 30.17 % |
| SL | SL(Tb=128,Ta=32,Ts=8192) | 8192 | 2 | 18850 | 14797 | 78.50 % |
| SL | SL(Tb=128,Ta=32,Ts=8192) | 8192 | 12 | 14805 | 5999 | 40.52 % |
| SL | SL(Tb=128,Ta=8,Ts=8192) | 8192 | 2 | 24236 | 20404 | 84.19 % |
| SL | SL(Tb=128,Ta=8,Ts=8192) | 8192 | 12 | 20052 | 7442 | 37.11 % |
| SL | SL(Tb=32,Ta=32,Ts=8192) | 8192 | 2 | 18847 | 14680 | 77.89 % |
| SL | SL(Tb=32,Ta=32,Ts=8192) | 8192 | 12 | 15053 | 6113 | 40.61 % |
| SL | SL(Tb=32,Ta=8,Ts=8192) | 8192 | 2 | 24202 | 20206 | 83.49 % |
| SL | SL(Tb=32,Ta=8,Ts=8192) | 8192 | 12 | 20262 | 7352 | 36.28 % |

## Decisions (fixed before running)

- E1a (running mean, L = 2: T_s = 512 below 1 %, T_s = 8,192 above 1 %, Spearman rho > 0.5 over 9 structures): max at 512 = 0.19 %, min at 8,192 = 76.68 %, rho = 0.95 (p = 0.000) -> **supported**
- E1b (L = L*: every structure <= 2 %): max = 40.61 % -> **not supported**

## E1c (exploratory, added after E1 was seen; fixed before computing): events present in one answer only (no event of the other within +-1 s), share of all events of both answers

| family | structure | T_s | L | events (start, deep) | present in one only | share |
|---|---|---|---|---|---|---|
| RM | RM(Tb=128,Ts=512) | 512 | 1 | 101784, 101306 | 1233 | 0.61 % |
| RM | RM(Tb=128,Ts=512) | 512 | 2 | 101195, 101195 | 40 | 0.02 % |
| RM | RM(Tb=32,Ts=512) | 512 | 1 | 107055, 106568 | 1319 | 0.62 % |
| RM | RM(Tb=32,Ts=512) | 512 | 2 | 106456, 106451 | 55 | 0.03 % |
| RM | RM(Tb=512,Ts=512) | 512 | 1 | 100866, 100447 | 1231 | 0.61 % |
| RM | RM(Tb=512,Ts=512) | 512 | 2 | 100347, 100338 | 47 | 0.02 % |
| RM | RM(Tb=128,Ts=2048) | 2048 | 2 | 94321, 88834 | 15335 | 8.37 % |
| RM | RM(Tb=128,Ts=2048) | 2048 | 3 | 90646, 88761 | 7625 | 4.25 % |
| RM | RM(Tb=32,Ts=2048) | 2048 | 2 | 97726, 92510 | 16159 | 8.49 % |
| RM | RM(Tb=32,Ts=2048) | 2048 | 3 | 94345, 92433 | 8040 | 4.30 % |
| RM | RM(Tb=512,Ts=2048) | 2048 | 2 | 93908, 88390 | 15251 | 8.37 % |
| RM | RM(Tb=512,Ts=2048) | 2048 | 3 | 90270, 88318 | 7579 | 4.24 % |
| RM | RM(Tb=128,Ts=8192) | 8192 | 2 | 105855, 76923 | 62277 | 34.07 % |
| RM | RM(Tb=128,Ts=8192) | 8192 | 12 | 77992, 76553 | 8644 | 5.59 % |
| RM | RM(Tb=32,Ts=8192) | 8192 | 2 | 106205, 78952 | 61796 | 33.37 % |
| RM | RM(Tb=32,Ts=8192) | 8192 | 12 | 79824, 78570 | 8912 | 5.63 % |
| RM | RM(Tb=512,Ts=8192) | 8192 | 2 | 105919, 76504 | 62489 | 34.26 % |
| RM | RM(Tb=512,Ts=8192) | 8192 | 12 | 77592, 76124 | 8606 | 5.60 % |
| SL | SL(Tb=128,Ta=32,Ts=512) | 512 | 1 | 34231, 34085 | 1305 | 1.91 % |
| SL | SL(Tb=128,Ta=32,Ts=512) | 512 | 2 | 34053, 34055 | 78 | 0.11 % |
| SL | SL(Tb=128,Ta=8,Ts=512) | 512 | 1 | 98904, 98320 | 1871 | 0.95 % |
| SL | SL(Tb=128,Ta=8,Ts=512) | 512 | 2 | 98229, 98237 | 64 | 0.03 % |
| SL | SL(Tb=32,Ta=32,Ts=512) | 512 | 1 | 35753, 35540 | 1469 | 2.06 % |
| SL | SL(Tb=32,Ta=32,Ts=512) | 512 | 2 | 35511, 35511 | 62 | 0.09 % |
| SL | SL(Tb=32,Ta=8,Ts=512) | 512 | 1 | 101538, 100971 | 1948 | 0.96 % |
| SL | SL(Tb=32,Ta=8,Ts=512) | 512 | 2 | 100886, 100882 | 67 | 0.03 % |
| SL | SL(Tb=128,Ta=32,Ts=2048) | 2048 | 2 | 38384, 35835 | 12256 | 16.51 % |
| SL | SL(Tb=128,Ta=32,Ts=2048) | 2048 | 3 | 36739, 35796 | 7529 | 10.38 % |
| SL | SL(Tb=128,Ta=8,Ts=2048) | 2048 | 2 | 95157, 88994 | 19985 | 10.85 % |
| SL | SL(Tb=128,Ta=8,Ts=2048) | 2048 | 3 | 91153, 88900 | 10691 | 5.94 % |
| SL | SL(Tb=32,Ta=32,Ts=2048) | 2048 | 2 | 39234, 37022 | 12591 | 16.51 % |
| SL | SL(Tb=32,Ta=32,Ts=2048) | 2048 | 3 | 37800, 36983 | 7903 | 10.57 % |
| SL | SL(Tb=32,Ta=8,Ts=2048) | 2048 | 2 | 96340, 90672 | 20337 | 10.87 % |
| SL | SL(Tb=32,Ta=8,Ts=2048) | 2048 | 3 | 92726, 90578 | 11109 | 6.06 % |
| SL | SL(Tb=128,Ta=32,Ts=8192) | 8192 | 2 | 43404, 30221 | 31761 | 43.14 % |
| SL | SL(Tb=128,Ta=32,Ts=8192) | 8192 | 12 | 30648, 30044 | 8081 | 13.31 % |
| SL | SL(Tb=128,Ta=8,Ts=8192) | 8192 | 2 | 106450, 73398 | 71879 | 39.97 % |
| SL | SL(Tb=128,Ta=8,Ts=8192) | 8192 | 12 | 74581, 73047 | 12140 | 8.22 % |
| SL | SL(Tb=32,Ta=32,Ts=8192) | 8192 | 2 | 42581, 30884 | 30783 | 41.90 % |
| SL | SL(Tb=32,Ta=32,Ts=8192) | 8192 | 12 | 31317, 30733 | 8248 | 13.29 % |
| SL | SL(Tb=32,Ta=8,Ts=8192) | 8192 | 2 | 103369, 74643 | 68714 | 38.60 % |
| SL | SL(Tb=32,Ta=8,Ts=8192) | 8192 | 12 | 75744, 74305 | 12114 | 8.07 % |

## E2: 3-of-6 network triggers (10 s window) with random query plans (20 seeds), L = 2

| structure | k | reference triggers | mean changed fraction (symmetric difference / union) | max |
|---|---|---|---|---|
| RM(Tb=32,Ts=8192) | 4.0 | 2223 | 4.81 % | 5.40 % |
| RM(Tb=128,Ts=8192) | 4.0 | 2166 | 4.87 % | 5.51 % |
| RM(Tb=512,Ts=8192) | 4.0 | 2157 | 4.78 % | 5.36 % |
| SL(Tb=32,Ta=8,Ts=8192) | 3.0 | 1765 | 4.64 % | 5.17 % |
| SL(Tb=32,Ta=32,Ts=8192) | 3.0 | 926 | 6.24 % | 6.85 % |
| SL(Tb=128,Ta=8,Ts=8192) | 3.0 | 1719 | 4.87 % | 5.74 % |
| SL(Tb=128,Ta=32,Ts=8192) | 3.0 | 897 | 6.23 % | 7.01 % |

- E2 (CW_L, L = 2, T_s = 8,192: mean changed fraction > 1 %; schedule 0 by construction): mean over structures = 5.21 % -> **supported**

## E1c reading (prediction written before E1c finished, ARGUMENT 30: share of events present in one answer only < 10 % at L = L*)

- Running mean: at L = L* the share is 0.02-0.03 % (T_s = 512), 4.2-4.3 % (2,048) and 5.6 % (8,192) -> below 10 % for every structure. At L = 2 and T_s = 8,192 it is 33-34 %.
- Recursive STA/LTA: at L = L* it is 0.03-0.11 % (512), 5.9-10.6 % (2,048) and up to 13.3 % (8,192) -> **above 10 % for some structures**. The prediction holds for the running mean, not for the STA/LTA.
- Most of E1 is boundary jitter (E1 36-41 % against E1c 5.6 % at L* for the running mean), but whole events also come and go: with a short warm-up the first page of a query carries more events (105,855 against 76,923 at L = 2, T_s = 8,192), i.e. extra false alarms at query starts.
