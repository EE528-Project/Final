# X71: node energy with natural flight-call bytes (2026-12-01, analysis)

Bytes and recall from the held-out-knob selection at 10x (R1b) per unit; energy from the X64 model (radio costs with protocol overhead, ASIC datapath). Geometric means over units; uJ.

## first sample (360 segments), one page

| option | recall | bytes (% raw) | BLE, DLE (21.4 nJ/bit): per page / per call | BLE, no DLE (73 nJ/bit): per page / per call | IEEE 802.15.4 + ACK (345 nJ/bit): per page / per call | LoRa SF7 (17.5 uJ/bit): per page / per call |
|---|---|---|---|---|---|---|
| page-local | 0.254 | 0.81 | 121.9 / 37,622 | 135.5 / 41,817 | 205.9 / 63,526 | 4407.4 / 1,360,076 |
| backward-pass start | 0.226 | 0.80 | 123.0 / 42,418 | 136.4 / 47,045 | 206.4 / 71,160 | 4441.0 / 1,531,293 |
| lookback L = 1 (slots) | 0.460 | 0.81 | 134.5 / 22,514 | 148.1 / 24,800 | 219.1 / 36,681 | 4475.5 / 749,316 |
| lookback L = 2 (slots) | 0.500 | 0.81 | 147.0 / 22,511 | 160.7 / 24,607 | 232.1 / 35,540 | 4549.9 / 696,696 |
| stateful, read to convergence | 0.474 | 0.80 | 535.7 / 85,781 | 549.3 / 87,954 | 620.7 / 99,392 | 4983.5 / 798,013 |

Lowest energy per detected call: BLE, DLE (21.4 nJ/bit): lookback L = 2 (slots); BLE, no DLE (73 nJ/bit): lookback L = 2 (slots); IEEE 802.15.4 + ACK (345 nJ/bit): lookback L = 2 (slots); LoRa SF7 (17.5 uJ/bit): lookback L = 2 (slots)

## first sample (360 segments), 64-page scan

| option | recall | bytes (% raw) | BLE, DLE (21.4 nJ/bit): per page / per call | BLE, no DLE (73 nJ/bit): per page / per call | IEEE 802.15.4 + ACK (345 nJ/bit): per page / per call | LoRa SF7 (17.5 uJ/bit): per page / per call |
|---|---|---|---|---|---|---|
| page-local | 0.254 | 0.81 | 19.8 / 6,100 | 33.0 / 10,176 | 101.5 / 31,324 | 4403.5 / 1,358,877 |
| backward-pass start | 0.226 | 0.80 | 20.9 / 7,206 | 34.1 / 11,756 | 103.0 / 35,518 | 4437.2 / 1,529,992 |
| lookback L = 1 (slots) | 0.460 | 0.81 | 20.0 / 3,347 | 33.3 / 5,580 | 102.7 / 17,192 | 4458.6 / 746,485 |
| lookback L = 2 (slots) | 0.500 | 0.81 | 20.2 / 3,094 | 33.6 / 5,152 | 103.9 / 15,905 | 4520.5 / 692,196 |
| stateful, read to convergence | 0.474 | 0.80 | 26.2 / 4,202 | 39.7 / 6,361 | 110.5 / 17,696 | 4567.7 / 731,430 |

Lowest energy per detected call: BLE, DLE (21.4 nJ/bit): lookback L = 2 (slots); BLE, no DLE (73 nJ/bit): lookback L = 2 (slots); IEEE 802.15.4 + ACK (345 nJ/bit): lookback L = 2 (slots); LoRa SF7 (17.5 uJ/bit): lookback L = 2 (slots)

## second sample (1,800 segments), one page

| option | recall | bytes (% raw) | BLE, DLE (21.4 nJ/bit): per page / per call | BLE, no DLE (73 nJ/bit): per page / per call | IEEE 802.15.4 + ACK (345 nJ/bit): per page / per call | LoRa SF7 (17.5 uJ/bit): per page / per call |
|---|---|---|---|---|---|---|
| page-local | 0.201 | 0.80 | 121.8 / 48,778 | 135.2 / 54,133 | 204.9 / 82,033 | 4399.5 / 1,761,784 |
| lookback L = 1 (slots) | 0.374 | 0.79 | 134.3 / 28,397 | 147.5 / 31,195 | 216.5 / 45,775 | 4360.3 / 922,018 |
| lookback L = 2 (slots) | 0.398 | 0.77 | 146.7 / 28,894 | 159.7 / 31,455 | 227.7 / 44,832 | 4334.2 / 853,499 |
| stateful, read to convergence | 0.414 | 0.80 | 535.7 / 100,721 | 549.1 / 103,255 | 620.0 / 116,579 | 4924.1 / 925,904 |

Lowest energy per detected call: BLE, DLE (21.4 nJ/bit): lookback L = 1 (slots); BLE, no DLE (73 nJ/bit): lookback L = 1 (slots); IEEE 802.15.4 + ACK (345 nJ/bit): lookback L = 2 (slots); LoRa SF7 (17.5 uJ/bit): lookback L = 2 (slots)

## second sample (1,800 segments), 64-page scan

| option | recall | bytes (% raw) | BLE, DLE (21.4 nJ/bit): per page / per call | BLE, no DLE (73 nJ/bit): per page / per call | IEEE 802.15.4 + ACK (345 nJ/bit): per page / per call | LoRa SF7 (17.5 uJ/bit): per page / per call |
|---|---|---|---|---|---|---|
| page-local | 0.201 | 0.80 | 19.7 / 7,884 | 32.8 / 13,139 | 101.2 / 40,515 | 4395.7 / 1,760,248 |
| lookback L = 1 (slots) | 0.374 | 0.79 | 19.8 / 4,192 | 32.8 / 6,935 | 100.3 / 21,219 | 4343.5 / 918,458 |
| lookback L = 2 (slots) | 0.398 | 0.77 | 19.9 / 3,924 | 32.7 / 6,444 | 99.6 / 19,611 | 4304.9 / 847,723 |
| stateful, read to convergence | 0.414 | 0.80 | 26.2 / 4,926 | 39.5 / 7,433 | 109.4 / 20,571 | 4505.8 / 847,247 |

Lowest energy per detected call: BLE, DLE (21.4 nJ/bit): lookback L = 2 (slots); BLE, no DLE (73 nJ/bit): lookback L = 2 (slots); IEEE 802.15.4 + ACK (345 nJ/bit): lookback L = 2 (slots); LoRa SF7 (17.5 uJ/bit): stateful, read to convergence

