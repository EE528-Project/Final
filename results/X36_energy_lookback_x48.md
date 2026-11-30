# X36: energy-optimal answer family by query shape and radio (2026-11-30; exploratory, estimates)

Energy per requested page, uJ: page read 11.35, history read 3.7, core 0.94 per processed page, radio = bytes at recall 0.95 x 4,096 B x 8 x e per requested page + 100 uJ per batch (radio cases). Bytes = geometric mean over the seven signals (X48: matched held-out recall 0.95, every detector scored from page 16).

| family | bytes at recall 0.95 (%) |
|---|---|
| page-local (L = 0) | 14.90 |
| lookback L = 1 | 12.49 |
| lookback L = 2 | 12.28 |
| lookback L = 4 | 12.32 |
| stateful exact, Ts <= 512 (L = 4) | 12.97 |
| stateful exact, Ts <= 2,048 (L = 16) | 12.27 |
| stateful exact, all Ts (L = 33) | 12.40 |
| restart every 2 pages | 14.19 |
| restart every 3 pages | 13.20 |
| restart every 5 pages | 13.38 |

## one page (60 requested pages, 60 batches)

| family | buffer | reads / req. page | processed / req. page | local | BLE (14.4 nJ/bit) | IEEE 802.15.4, CC2420 (209 nJ/bit) | LoRa SX1276 SF7 (15.9 uJ/bit) |
|---|---|---|---|---|---|---|---|
| page-local (L = 0) | 4 KB (datapath) | 1.00 (+1.00 H) | 1.00 | 16.0 | 186.3 | 1135.5 | 77790.6 |
| lookback L = 1 | 4 KB (datapath) | 2.00 (+1.00 H) | 2.00 | 28.3 | 187.2 | 982.6 | 65213.4 |
| lookback L = 1 | 2 pages | 2.00 (+1.00 H) | 2.00 | 28.3 | 187.2 | 982.6 | 65213.4 |
| lookback L = 1 | 4 KB, three state slots (datapath) | 2.00 (+1.00 H) | 2.00 | 28.3 | 187.2 | 982.6 | 65213.4 |
| lookback L = 2 | 4 KB (datapath) | 3.00 (+1.00 H) | 3.00 | 40.6 | 198.5 | 980.9 | 64166.0 |
| lookback L = 2 | 3 pages | 3.00 (+1.00 H) | 3.00 | 40.6 | 198.5 | 980.9 | 64166.0 |
| lookback L = 2 | 4 KB, three state slots (datapath) | 3.00 (+1.00 H) | 3.00 | 40.6 | 198.5 | 980.9 | 64166.0 |
| lookback L = 4 | 4 KB (datapath) | 5.00 (+1.00 H) | 5.00 | 65.2 | 223.3 | 1008.0 | 64376.8 |
| lookback L = 4 | 5 pages | 5.00 (+1.00 H) | 5.00 | 65.2 | 223.3 | 1008.0 | 64376.8 |
| stateful exact, Ts <= 512 (L = 4) | 4 KB (datapath) | 5.00 (+1.00 H) | 5.00 | 65.2 | 226.4 | 1052.8 | 67794.0 |
| stateful exact, Ts <= 2,048 (L = 16) | 4 KB (datapath) | 17.00 (+1.00 H) | 17.00 | 212.6 | 370.5 | 1152.4 | 64293.8 |
| stateful exact, all Ts (L = 33) | 4 KB (datapath) | 34.00 (+1.00 H) | 34.00 | 421.6 | 580.1 | 1370.2 | 65178.6 |
| restart every 2 pages | 4 KB (datapath) | 1.50 (+1.00 H) | 1.50 | 22.1 | 189.1 | 1093.1 | 74095.5 |
| restart every 3 pages | 4 KB (datapath) | 2.00 (+1.00 H) | 2.00 | 28.3 | 190.5 | 1031.1 | 68913.8 |
| restart every 5 pages | 4 KB (datapath) | 3.00 (+1.00 H) | 3.00 | 40.6 | 203.7 | 1055.8 | 69871.2 |
| **lowest** | | | | page-local (L = 0) | page-local (L = 0) | lookback L = 2, one buffer | lookback L = 2, one buffer |
| **lowest, implemented datapath** | | | | page-local (L = 0) (16.0) | page-local (L = 0) (186.3) | lookback L = 2 (980.9) | lookback L = 2 (64166.0) |

## 64-page scan (64 requested pages, 1 batches)

| family | buffer | reads / req. page | processed / req. page | local | BLE (14.4 nJ/bit) | IEEE 802.15.4, CC2420 (209 nJ/bit) | LoRa SX1276 SF7 (15.9 uJ/bit) |
|---|---|---|---|---|---|---|---|
| page-local (L = 0) | 4 KB (datapath) | 1.00 (+0.02 H) | 1.00 | 12.3 | 84.2 | 1033.4 | 77688.5 |
| lookback L = 1 | 4 KB (datapath) | 2.00 (+1.00 H) | 2.00 | 28.3 | 88.8 | 884.1 | 65114.9 |
| lookback L = 1 | 2 pages | 1.02 (+0.02 H) | 2.00 | 13.5 | 73.9 | 869.3 | 65100.1 |
| lookback L = 1 | 4 KB, three state slots (datapath) | 1.02 (+0.02 H) | 1.02 | 12.5 | 73.0 | 868.4 | 65099.2 |
| lookback L = 2 | 4 KB (datapath) | 3.00 (+1.00 H) | 3.00 | 40.6 | 100.1 | 882.5 | 64067.5 |
| lookback L = 2 | 3 pages | 1.03 (+0.02 H) | 3.00 | 14.6 | 74.1 | 856.5 | 64041.5 |
| lookback L = 2 | 4 KB, three state slots (datapath) | 1.03 (+0.02 H) | 1.03 | 12.7 | 72.3 | 854.7 | 64039.7 |
| lookback L = 4 | 4 KB (datapath) | 5.00 (+1.00 H) | 5.00 | 65.2 | 124.8 | 909.5 | 64278.4 |
| lookback L = 4 | 5 pages | 1.06 (+0.02 H) | 5.00 | 16.8 | 76.5 | 861.2 | 64230.1 |
| stateful exact, Ts <= 512 (L = 4) | 4 KB (datapath) | 1.06 (+0.02 H) | 1.06 | 13.1 | 75.9 | 902.3 | 67643.5 |
| stateful exact, Ts <= 2,048 (L = 16) | 4 KB (datapath) | 1.25 (+0.02 H) | 1.25 | 15.4 | 74.9 | 856.8 | 63998.1 |
| stateful exact, all Ts (L = 33) | 4 KB (datapath) | 1.52 (+0.02 H) | 1.52 | 18.7 | 78.8 | 868.9 | 64677.3 |
| restart every 2 pages | 4 KB (datapath) | 1.00 (+0.02 H) | 1.00 | 12.3 | 80.9 | 984.9 | 73987.3 |
| restart every 3 pages | 4 KB (datapath) | 1.02 (+0.02 H) | 1.02 | 12.5 | 76.4 | 917.0 | 68799.6 |
| restart every 5 pages | 4 KB (datapath) | 1.00 (+0.02 H) | 1.00 | 12.3 | 77.0 | 929.2 | 69744.5 |
| **lowest** | | | | page-local (L = 0) | lookback L = 2, slots buffer | lookback L = 2, slots buffer | stateful exact, Ts <= 2,048 (L = 16) |
| **lowest, implemented datapath** | | | | page-local (L = 0) (12.3) | lookback L = 2 (three slots) (72.3) | lookback L = 2 (three slots) (854.7) | stateful exact, Ts <= 2,048 (L = 16) (63998.1) |

## catalog pick batches (hourly, 6 stations) (5,942 requested pages, 266 batches)

| family | buffer | reads / req. page | processed / req. page | local | BLE (14.4 nJ/bit) | IEEE 802.15.4, CC2420 (209 nJ/bit) | LoRa SX1276 SF7 (15.9 uJ/bit) |
|---|---|---|---|---|---|---|---|
| page-local (L = 0) | 4 KB (datapath) | 1.00 (+0.29 H) | 1.00 | 13.4 | 88.1 | 1037.4 | 77692.4 |
| lookback L = 1 | 4 KB (datapath) | 2.00 (+1.00 H) | 2.00 | 28.3 | 91.7 | 887.0 | 65117.8 |
| lookback L = 1 | 2 pages | 1.29 (+0.13 H) | 2.00 | 17.0 | 80.4 | 875.7 | 65106.6 |
| lookback L = 1 | 4 KB, three state slots (datapath) | 1.29 (+0.13 H) | 1.29 | 16.3 | 79.7 | 875.1 | 65105.9 |
| lookback L = 2 | 4 KB (datapath) | 3.00 (+1.00 H) | 3.00 | 40.5 | 103.0 | 885.4 | 64070.4 |
| lookback L = 2 | 3 pages | 1.42 (+0.09 H) | 3.00 | 19.3 | 81.7 | 864.1 | 64049.1 |
| lookback L = 2 | 4 KB, three state slots (datapath) | 1.42 (+0.09 H) | 1.42 | 17.8 | 80.2 | 862.6 | 64047.7 |
| lookback L = 4 | 4 KB (datapath) | 4.99 (+1.00 H) | 4.99 | 65.1 | 127.7 | 912.4 | 64281.2 |
| lookback L = 4 | 5 pages | 1.59 (+0.07 H) | 4.99 | 23.0 | 85.6 | 870.3 | 64239.1 |
| stateful exact, Ts <= 512 (L = 4) | 4 KB (datapath) | 1.59 (+0.07 H) | 1.59 | 19.8 | 85.5 | 911.9 | 67653.1 |
| stateful exact, Ts <= 2,048 (L = 16) | 4 KB (datapath) | 2.18 (+0.04 H) | 2.18 | 26.9 | 89.3 | 871.2 | 64012.5 |
| stateful exact, all Ts (L = 33) | 4 KB (datapath) | 2.92 (+0.04 H) | 2.92 | 36.1 | 99.1 | 889.2 | 64697.6 |
| restart every 2 pages | 4 KB (datapath) | 1.13 (+0.22 H) | 1.13 | 14.8 | 86.2 | 990.2 | 73992.7 |
| restart every 3 pages | 4 KB (datapath) | 1.21 (+0.19 H) | 1.21 | 15.6 | 82.3 | 922.9 | 68805.6 |
| restart every 5 pages | 4 KB (datapath) | 1.32 (+0.13 H) | 1.32 | 16.7 | 84.3 | 936.4 | 69751.7 |
| **lowest** | | | | page-local (L = 0) | lookback L = 1, slots buffer | lookback L = 2, slots buffer | stateful exact, Ts <= 2,048 (L = 16) |
| **lowest, implemented datapath** | | | | page-local (L = 0) (13.4) | lookback L = 1 (three slots) (79.7) | lookback L = 2 (three slots) (862.6) | stateful exact, Ts <= 2,048 (L = 16) (64012.5) |

## Break-even radio cost e* against page-local (one-page query)

e* = extra (read + core) energy / payload bits saved. Below e* page-local uses less energy; above it the family does. Per-signal range uses each signal's bytes (no gain: the family never wins on that signal).

| family | extra uJ per page | bits saved per page | e* (nJ/bit) | e*, arithmetic-mean bytes | bootstrap 95 % (geo.) | bootstrap 95 % (arith.) | per-signal e* (nJ/bit): median, range | signals with no byte gain |
|---|---|---|---|---|---|---|---|---|
| lookback L = 1 | 12.3 | 791 | 16 | 27 | 9-118 | 14-135 | 18, 9-27 | 3 |
| lookback L = 2 | 24.6 | 858 | 29 | 46 | 17-90 | 25-132 | 37, 16-3655 | 2 |
| lookback L = 4 | 49.2 | 846 | 58 | 95 | 35-213 | 53-277 | 66, 34-80897 | 2 |
| stateful exact, Ts <= 512 (L = 4) | 49.2 | 631 | 78 | 133 | 41-564 | 65-724 | 131, 35-6380 | 2 |
| stateful exact, Ts <= 2,048 (L = 16) | 196.6 | 861 | 228 | 385 | 142-830 | 216-1152 | 299, 136-94977 | 1 |
| stateful exact, all Ts (L = 33) | 405.6 | 818 | 496 | 746 | 287-1702 | 418-2658 | 703, 275-195890 | 1 |
| restart every 2 pages | 6.1 | 233 | 26 | 37 | 15-243 | 20-214 | 18, 16-39 | 3 |
| restart every 3 pages | 12.3 | 559 | 22 | 40 | 13-163 | 20-282 | 23, 12-4732 | 2 |
| restart every 5 pages | 24.6 | 499 | 49 | 117 | 25-no gain | 40-no gain | 63, 21-10623 | 2 |
