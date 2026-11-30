# X36: energy-optimal answer family by query shape and radio (2026-11-30; exploratory, estimates)

Energy per requested page, uJ: page read 11.35, history read 3.7, core 0.94 per processed page, radio = bytes at recall 0.95 x 4,096 B x 8 x e per requested page + 100 uJ per batch (radio cases). Bytes = geometric mean over the seven signals (X37 for page-local and lookback, X34 selection for stateful exact).

| family | bytes at recall 0.95 (%) |
|---|---|
| page-local (L = 0) | 13.61 |
| lookback L = 1 | 12.05 |
| lookback L = 2 | 11.76 |
| lookback L = 4 | 11.83 |
| stateful exact, Ts <= 512 (L = 4) | 13.03 |
| stateful exact, Ts <= 2,048 (L = 16) | 12.06 |
| stateful exact, all Ts (L = 33) | 11.93 |
| restart every 2 pages | 12.89 |
| restart every 3 pages | 12.68 |
| restart every 5 pages | 12.60 |

## one page (60 requested pages, 60 batches)

| family | buffer | reads / req. page | processed / req. page | local | BLE (14.4 nJ/bit) | IEEE 802.15.4, CC2420 (209 nJ/bit) | LoRa SX1276 SF7 (15.9 uJ/bit) |
|---|---|---|---|---|---|---|---|
| page-local (L = 0) | 4 KB (datapath) | 1.00 (+1.00 H) | 1.00 | 16.0 | 180.2 | 1047.5 | 71084.2 |
| lookback L = 1 | 4 KB (datapath) | 2.00 (+1.00 H) | 2.00 | 28.3 | 185.1 | 952.7 | 62940.4 |
| lookback L = 1 | 2 pages | 2.00 (+1.00 H) | 2.00 | 28.3 | 185.1 | 952.7 | 62940.4 |
| lookback L = 1 | 4 KB, three state slots (datapath) | 2.00 (+1.00 H) | 2.00 | 28.3 | 185.1 | 952.7 | 62940.4 |
| lookback L = 2 | 4 KB (datapath) | 3.00 (+1.00 H) | 3.00 | 40.6 | 196.1 | 945.2 | 61446.3 |
| lookback L = 2 | 3 pages | 3.00 (+1.00 H) | 3.00 | 40.6 | 196.1 | 945.2 | 61446.3 |
| lookback L = 2 | 4 KB, three state slots (datapath) | 3.00 (+1.00 H) | 3.00 | 40.6 | 196.1 | 945.2 | 61446.3 |
| lookback L = 4 | 4 KB (datapath) | 5.00 (+1.00 H) | 5.00 | 65.2 | 221.0 | 974.7 | 61840.3 |
| lookback L = 4 | 5 pages | 5.00 (+1.00 H) | 5.00 | 65.2 | 221.0 | 974.7 | 61840.3 |
| stateful exact, Ts <= 512 (L = 4) | 4 KB (datapath) | 5.00 (+1.00 H) | 5.00 | 65.2 | 226.6 | 1056.9 | 68104.4 |
| stateful exact, Ts <= 2,048 (L = 16) | 4 KB (datapath) | 17.00 (+1.00 H) | 17.00 | 212.6 | 369.5 | 1137.5 | 63156.9 |
| stateful exact, all Ts (L = 33) | 4 KB (datapath) | 34.00 (+1.00 H) | 34.00 | 421.6 | 577.9 | 1338.1 | 62728.4 |
| restart every 2 pages | 4 KB (datapath) | 1.50 (+1.00 H) | 1.50 | 22.1 | 183.0 | 1004.1 | 67317.2 |
| restart every 3 pages | 4 KB (datapath) | 2.00 (+1.00 H) | 2.00 | 28.3 | 188.1 | 995.7 | 66214.1 |
| restart every 5 pages | 4 KB (datapath) | 3.00 (+1.00 H) | 3.00 | 40.6 | 200.0 | 1002.7 | 65826.3 |
| **lowest** | | | | page-local (L = 0) | page-local (L = 0) | lookback L = 2, one buffer | lookback L = 2, one buffer |
| **lowest, implemented datapath** | | | | page-local (L = 0) (16.0) | page-local (L = 0) (180.2) | lookback L = 2 (945.2) | lookback L = 2 (61446.3) |

## 64-page scan (64 requested pages, 1 batches)

| family | buffer | reads / req. page | processed / req. page | local | BLE (14.4 nJ/bit) | IEEE 802.15.4, CC2420 (209 nJ/bit) | LoRa SX1276 SF7 (15.9 uJ/bit) |
|---|---|---|---|---|---|---|---|
| page-local (L = 0) | 4 KB (datapath) | 1.00 (+0.02 H) | 1.00 | 12.3 | 78.2 | 945.4 | 70982.1 |
| lookback L = 1 | 4 KB (datapath) | 2.00 (+1.00 H) | 2.00 | 28.3 | 86.7 | 854.3 | 62841.9 |
| lookback L = 1 | 2 pages | 1.02 (+0.02 H) | 2.00 | 13.5 | 71.9 | 839.5 | 62827.1 |
| lookback L = 1 | 4 KB, three state slots (datapath) | 1.02 (+0.02 H) | 1.02 | 12.5 | 71.0 | 838.5 | 62826.2 |
| lookback L = 2 | 4 KB (datapath) | 3.00 (+1.00 H) | 3.00 | 40.6 | 97.6 | 846.8 | 61347.9 |
| lookback L = 2 | 3 pages | 1.03 (+0.02 H) | 3.00 | 14.6 | 71.6 | 820.8 | 61321.9 |
| lookback L = 2 | 4 KB, three state slots (datapath) | 1.03 (+0.02 H) | 1.03 | 12.7 | 69.8 | 819.0 | 61320.1 |
| lookback L = 4 | 4 KB (datapath) | 5.00 (+1.00 H) | 5.00 | 65.2 | 122.5 | 876.2 | 61741.9 |
| lookback L = 4 | 5 pages | 1.06 (+0.02 H) | 5.00 | 16.8 | 74.2 | 827.9 | 61693.5 |
| stateful exact, Ts <= 512 (L = 4) | 4 KB (datapath) | 1.06 (+0.02 H) | 1.06 | 13.1 | 76.2 | 906.4 | 67953.9 |
| stateful exact, Ts <= 2,048 (L = 16) | 4 KB (datapath) | 1.25 (+0.02 H) | 1.25 | 15.4 | 73.9 | 841.9 | 62861.3 |
| stateful exact, all Ts (L = 33) | 4 KB (datapath) | 1.52 (+0.02 H) | 1.52 | 18.7 | 76.6 | 836.7 | 62227.1 |
| restart every 2 pages | 4 KB (datapath) | 1.00 (+0.02 H) | 1.00 | 12.3 | 74.7 | 895.9 | 67209.0 |
| restart every 3 pages | 4 KB (datapath) | 1.02 (+0.02 H) | 1.02 | 12.5 | 73.9 | 881.5 | 66099.9 |
| restart every 5 pages | 4 KB (datapath) | 1.00 (+0.02 H) | 1.00 | 12.3 | 73.4 | 876.1 | 65699.6 |
| **lowest** | | | | page-local (L = 0) | lookback L = 2, slots buffer | lookback L = 2, slots buffer | lookback L = 2, slots buffer |
| **lowest, implemented datapath** | | | | page-local (L = 0) (12.3) | lookback L = 2 (three slots) (69.8) | lookback L = 2 (three slots) (819.0) | lookback L = 2 (three slots) (61320.1) |

## catalog pick batches (hourly, 6 stations) (5,942 requested pages, 266 batches)

| family | buffer | reads / req. page | processed / req. page | local | BLE (14.4 nJ/bit) | IEEE 802.15.4, CC2420 (209 nJ/bit) | LoRa SX1276 SF7 (15.9 uJ/bit) |
|---|---|---|---|---|---|---|---|
| page-local (L = 0) | 4 KB (datapath) | 1.00 (+0.29 H) | 1.00 | 13.4 | 82.1 | 949.3 | 70986.0 |
| lookback L = 1 | 4 KB (datapath) | 2.00 (+1.00 H) | 2.00 | 28.3 | 89.6 | 857.2 | 62844.8 |
| lookback L = 1 | 2 pages | 1.29 (+0.13 H) | 2.00 | 17.0 | 78.3 | 845.9 | 62833.5 |
| lookback L = 1 | 4 KB, three state slots (datapath) | 1.29 (+0.13 H) | 1.29 | 16.3 | 77.6 | 845.2 | 62832.9 |
| lookback L = 2 | 4 KB (datapath) | 3.00 (+1.00 H) | 3.00 | 40.5 | 100.5 | 849.7 | 61350.8 |
| lookback L = 2 | 3 pages | 1.42 (+0.09 H) | 3.00 | 19.3 | 79.2 | 828.4 | 61329.5 |
| lookback L = 2 | 4 KB, three state slots (datapath) | 1.42 (+0.09 H) | 1.42 | 17.8 | 77.8 | 826.9 | 61328.0 |
| lookback L = 4 | 4 KB (datapath) | 4.99 (+1.00 H) | 4.99 | 65.1 | 125.4 | 879.1 | 61744.7 |
| lookback L = 4 | 5 pages | 1.59 (+0.07 H) | 4.99 | 23.0 | 83.3 | 837.0 | 61702.6 |
| stateful exact, Ts <= 512 (L = 4) | 4 KB (datapath) | 1.59 (+0.07 H) | 1.59 | 19.8 | 85.7 | 916.0 | 67963.5 |
| stateful exact, Ts <= 2,048 (L = 16) | 4 KB (datapath) | 2.18 (+0.04 H) | 2.18 | 26.9 | 88.3 | 856.3 | 62875.7 |
| stateful exact, all Ts (L = 33) | 4 KB (datapath) | 2.92 (+0.04 H) | 2.92 | 36.1 | 96.9 | 857.1 | 62247.4 |
| restart every 2 pages | 4 KB (datapath) | 1.13 (+0.22 H) | 1.13 | 14.8 | 80.1 | 901.2 | 67214.3 |
| restart every 3 pages | 4 KB (datapath) | 1.21 (+0.19 H) | 1.21 | 15.6 | 79.9 | 887.5 | 66105.9 |
| restart every 5 pages | 4 KB (datapath) | 1.32 (+0.13 H) | 1.32 | 16.7 | 80.6 | 883.3 | 65706.9 |
| **lowest** | | | | page-local (L = 0) | lookback L = 1, slots buffer | lookback L = 2, slots buffer | lookback L = 2, slots buffer |
| **lowest, implemented datapath** | | | | page-local (L = 0) (13.4) | lookback L = 1 (three slots) (77.6) | lookback L = 2 (three slots) (826.9) | lookback L = 2 (three slots) (61328.0) |

## Break-even radio cost e* against page-local (one-page query)

e* = extra (read + core) energy / payload bits saved. Below e* page-local uses less energy; above it the family does. Per-signal range uses each signal's bytes (no gain: the family never wins on that signal).

| family | extra uJ per page | bits saved per page | e* (nJ/bit) | e*, arithmetic-mean bytes | bootstrap 95 % (geo.) | bootstrap 95 % (arith.) | per-signal e* (nJ/bit): median, range | signals with no byte gain |
|---|---|---|---|---|---|---|---|---|
| lookback L = 1 | 12.3 | 513 | 24 | 45 | 11-no gain | 18-no gain | 38, 9-129 | 3 |
| lookback L = 2 | 24.6 | 607 | 40 | 67 | 20-237 | 33-323 | 74, 18-249 | 2 |
| lookback L = 4 | 49.2 | 584 | 84 | 136 | 42-454 | 67-630 | 174, 37-3202 | 1 |
| stateful exact, Ts <= 512 (L = 4) | 49.2 | 190 | 258 | inf | 51-no gain | 91-no gain | 176, 37-8354 | 4 |
| stateful exact, Ts <= 2,048 (L = 16) | 196.6 | 511 | 385 | 646 | 178-6614 | 292-5367 | 1186, 149-1818 | 2 |
| stateful exact, all Ts (L = 33) | 405.6 | 551 | 736 | 1136 | 344-11556 | 559-6910 | 1661, 308-52957 | 1 |
| restart every 2 pages | 6.1 | 237 | 26 | 39 | 10-no gain | 16-no gain | 46, 7-256 | 2 |
| restart every 3 pages | 12.3 | 307 | 40 | 60 | 16-no gain | 26-1610 | 116, 13-415 | 2 |
| restart every 5 pages | 24.6 | 332 | 74 | 124 | 31-no gain | 49-no gain | 261, 24-1408 | 2 |
