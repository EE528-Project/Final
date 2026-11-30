# X64: node-level energy per query and lifetime (model; parameters in host/exp2/x64_params.json)

# Scenario: base (104 MHz quad SPI read, 11.35 uJ per 4 KB page)

Energy per requested page in uJ, geometric mean over the seven design signals (range over signals). Datapath processing 1.19 uJ per page (ASIC estimate) and 3.15 uJ (FPGA, measured); MCU software 27.50 uJ per page.

## one page

| option | BLE, DLE (21.4 nJ/bit) | BLE, no DLE (73 nJ/bit) | IEEE 802.15.4 + ACK (345 nJ/bit) | LoRa SF7 (17.5 uJ/bit) |
|---|---|---|---|---|
| page-local | 236.4 (161.2-431.0) | 496.5 (269.8-1190.1) | 1830.1 (841.7-5191.3) | 85469.4 (36816.7-257445.8) |
| backward-pass start | 227.8 (157.6-432.1) | 457.4 (254.5-1191.0) | 1615.7 (765.4-5191.1) | 74031.3 (32884.4-257379.6) |
| lookback L = 1 (slots) | 237.2 (164.4-443.7) | 461.3 (250.4-1203.0) | 1583.8 (703.8-5205.6) | 71638.6 (29194.5-257547.1) |
| lookback L = 2 (slots) | 248.9 (177.8-456.2) | 470.5 (265.7-1215.4) | 1576.1 (729.3-5217.6) | 70489.6 (29865.4-257532.8) |
| stateful, read to convergence | 649.3 (567.3-844.8) | 900.9 (657.3-1603.6) | 2068.5 (1131.2-5603.9) | 71705.6 (30923.7-257797.4) |
| no datapath: lookback L = 2 in MCU software | 332.1 (256.7-535.1) | 561.8 (344.7-1294.4) | 1677.5 (808.2-5296.5) | 70596.7 (29944.3-257611.7) |
| no datapath: send the raw pages | 812.6 (812.6-812.6) | 2503.4 (2503.4-2503.4) | 11416.3 (11416.3-11416.3) | 573451.3 (573451.3-573451.3) |

## 8 contiguous pages

| option | BLE, DLE (21.4 nJ/bit) | BLE, no DLE (73 nJ/bit) | IEEE 802.15.4 + ACK (345 nJ/bit) | LoRa SF7 (17.5 uJ/bit) |
|---|---|---|---|---|
| page-local | 135.5 (70.5-340.3) | 388.4 (179.0-1099.4) | 1716.8 (751.0-5100.5) | 85465.3 (36813.5-257442.5) |
| backward-pass start | 124.7 (66.9-341.4) | 344.3 (163.8-1100.3) | 1495.1 (674.6-5100.4) | 74026.9 (32881.1-257376.3) |
| lookback L = 1 (slots) | 122.3 (62.7-342.0) | 334.9 (148.7-1101.3) | 1448.4 (602.1-5103.9) | 71619.2 (29180.3-257532.8) |
| lookback L = 2 (slots) | 122.6 (65.1-343.5) | 331.8 (153.0-1102.7) | 1427.2 (616.6-5104.9) | 70455.4 (29840.2-257507.6) |
| stateful, read to convergence | 179.3 (114.5-392.0) | 395.4 (204.4-1150.8) | 1504.7 (678.4-5151.0) | 71215.3 (30558.4-257432.1) |
| no datapath: lookback L = 2 in MCU software | 161.2 (98.0-376.4) | 373.8 (185.9-1135.6) | 1471.2 (649.5-5137.8) | 70500.0 (29873.1-257540.5) |
| no datapath: send the raw pages | 725.1 (725.1-725.1) | 2415.9 (2415.9-2415.9) | 11328.8 (11328.8-11328.8) | 573451.3 (573451.3-573451.3) |

## 64-page scan

| option | BLE, DLE (21.4 nJ/bit) | BLE, no DLE (73 nJ/bit) | IEEE 802.15.4 + ACK (345 nJ/bit) | LoRa SF7 (17.5 uJ/bit) |
|---|---|---|---|---|
| page-local | 122.0 (59.2-329.0) | 374.3 (167.7-1088.0) | 1702.5 (739.7-5089.2) | 85464.8 (36813.1-257442.1) |
| backward-pass start | 110.6 (55.5-330.1) | 329.3 (152.5-1088.9) | 1479.8 (663.3-5089.1) | 74026.4 (32880.7-257375.9) |
| lookback L = 1 (slots) | 106.5 (50.0-329.3) | 318.1 (136.0-1088.6) | 1431.1 (589.3-5091.1) | 71616.7 (29178.6-257531.1) |
| lookback L = 2 (slots) | 105.2 (51.0-329.4) | 313.3 (139.0-1088.7) | 1408.3 (602.5-5090.8) | 70451.1 (29837.1-257504.5) |
| stateful, read to convergence | 113.4 (57.9-335.3) | 324.0 (147.8-1094.2) | 1429.9 (621.8-5094.4) | 71154.0 (30512.8-257386.4) |
| no datapath: lookback L = 2 in MCU software | 138.2 (78.2-356.6) | 348.7 (166.1-1115.8) | 1444.8 (629.6-5117.9) | 70488.0 (29864.2-257531.6) |
| no datapath: send the raw pages | 714.1 (714.1-714.1) | 2405.0 (2405.0-2405.0) | 11317.9 (11317.9-11317.9) | 573451.3 (573451.3-573451.3) |

## Lowest-energy option

| workload | BLE, DLE (21.4 nJ/bit) | BLE, no DLE (73 nJ/bit) | IEEE 802.15.4 + ACK (345 nJ/bit) | LoRa SF7 (17.5 uJ/bit) |
|---|---|---|---|---|
| one page | backward-pass start | backward-pass start | lookback L = 2 (slots) | lookback L = 2 (slots) |
| 8 contiguous pages | lookback L = 1 (slots) | lookback L = 2 (slots) | lookback L = 2 (slots) | lookback L = 2 (slots) |
| 64-page scan | lookback L = 2 (slots) | lookback L = 2 (slots) | lookback L = 2 (slots) | lookback L = 2 (slots) |

## Lifetime with one-page queries (battery 27000 J, sleep 39.5 uW; sensing and flash writes excluded, common to every option)

| queries per day | option | BLE, DLE (21.4 nJ/bit) | BLE, no DLE (73 nJ/bit) | IEEE 802.15.4 + ACK (345 nJ/bit) | LoRa SF7 (17.5 uJ/bit) |
|---|---|---|---|---|---|
| 10 | page-local | 21.66 y | 21.64 y | 21.56 y | 17.33 y |
| 10 | lookback L = 2 | 21.66 y | 21.65 y | 21.58 y | 17.96 y |
| 10 | raw pages | 21.62 y | 21.52 y | 20.97 y | 8.09 y |
| 100 | page-local | 21.53 y | 21.36 y | 20.57 y | 6.19 y |
| 100 | lookback L = 2 | 21.52 y | 21.38 y | 20.72 y | 7.07 y |
| 100 | raw pages | 21.17 y | 20.19 y | 16.24 y | 1.22 y |
| 1000 | page-local | 20.27 y | 18.92 y | 14.11 y | 0.83 y |
| 1000 | lookback L = 2 | 20.20 y | 19.05 y | 14.83 y | 1.00 y |
| 1000 | raw pages | 17.51 y | 12.50 y | 4.99 y | 0.13 y |
| 10000 | page-local | 12.81 y | 8.83 y | 3.41 y | 0.09 y |
| 10000 | lookback L = 2 | 12.53 y | 9.11 y | 3.86 y | 0.10 y |
| 10000 | raw pages | 6.41 y | 2.60 y | 0.63 y | 0.01 y |

### Same scenario with PHY-only radio costs (the draft's model)

Energy per requested page in uJ, geometric mean over the seven design signals (range over signals). Datapath processing 1.19 uJ per page (ASIC estimate) and 3.15 uJ (FPGA, measured); MCU software 27.50 uJ per page.

## one page

| option | BLE PHY (14.4 nJ/bit) | IEEE 802.15.4 PHY (209 nJ/bit) | LoRa PHY (15.9 uJ/bit) |
|---|---|---|---|
| page-local | 199.3 (146.5-328.1) | 1164.9 (555.7-3190.7) | 77783.8 (33552.1-234009.3) |
| backward-pass start | 194.3 (144.5-329.2) | 1038.8 (510.0-3191.1) | 67400.9 (29979.4-233949.3) |
| lookback L = 1 (slots) | 204.4 (152.8-340.7) | 1025.3 (477.1-3204.3) | 65229.2 (26628.0-234102.5) |
| lookback L = 2 (slots) | 216.3 (165.9-353.2) | 1026.3 (497.5-3216.5) | 64185.7 (27238.6-234090.7) |
| stateful, read to convergence | 611.9 (555.2-741.8) | 1497.6 (894.2-3603.8) | 65336.3 (28235.8-234366.7) |
| no datapath: lookback L = 2 in MCU software | 297.9 (244.8-432.1) | 1125.0 (576.4-3295.4) | 64292.8 (27317.6-234169.7) |
| no datapath: send the raw pages | 583.2 (583.2-583.2) | 6959.9 (6959.9-6959.9) | 521122.5 (521122.5-521122.5) |

## 8 contiguous pages

| option | BLE PHY (14.4 nJ/bit) | IEEE 802.15.4 PHY (209 nJ/bit) | LoRa PHY (15.9 uJ/bit) |
|---|---|---|---|
| page-local | 100.9 (55.8-237.3) | 1052.7 (465.0-3099.9) | 77668.7 (33461.4-233918.6) |
| backward-pass start | 94.4 (53.7-238.5) | 919.9 (419.2-3100.3) | 67277.5 (29888.7-233858.6) |
| lookback L = 1 (slots) | 93.0 (51.1-239.0) | 891.8 (375.4-3102.6) | 65090.1 (26526.3-234000.8) |
| lookback L = 2 (slots) | 93.7 (53.2-240.5) | 879.8 (384.8-3103.8) | 64032.7 (27126.0-233978.0) |
| stateful, read to convergence | 148.4 (102.3-289.0) | 951.2 (441.4-3150.9) | 64729.0 (27782.9-233913.9) |
| no datapath: lookback L = 2 in MCU software | 131.0 (86.1-273.4) | 923.3 (417.7-3136.7) | 64077.4 (27158.8-234010.9) |
| no datapath: send the raw pages | 495.7 (495.7-495.7) | 6872.4 (6872.4-6872.4) | 521035.0 (521035.0-521035.0) |

## 64-page scan

| option | BLE PHY (14.4 nJ/bit) | IEEE 802.15.4 PHY (209 nJ/bit) | LoRa PHY (15.9 uJ/bit) |
|---|---|---|---|
| page-local | 87.7 (44.4-226.0) | 1038.4 (453.7-3088.6) | 77654.3 (33450.1-233907.3) |
| backward-pass start | 80.7 (42.4-227.1) | 904.7 (407.9-3089.0) | 67262.1 (29877.3-233847.3) |
| lookback L = 1 (slots) | 77.6 (38.4-226.3) | 874.7 (362.7-3089.9) | 65072.7 (26513.5-233988.1) |
| lookback L = 2 (slots) | 76.7 (39.1-226.4) | 860.9 (370.7-3089.7) | 64013.6 (27111.9-233964.0) |
| stateful, read to convergence | 84.5 (45.7-232.4) | 877.0 (384.8-3094.3) | 64652.9 (27726.3-233857.3) |
| no datapath: lookback L = 2 in MCU software | 108.8 (66.2-253.6) | 897.1 (397.9-3116.9) | 64050.4 (27139.0-233991.1) |
| no datapath: send the raw pages | 484.8 (484.8-484.8) | 6861.4 (6861.4-6861.4) | 521024.1 (521024.1-521024.1) |

## Lowest-energy option

| workload | BLE PHY (14.4 nJ/bit) | IEEE 802.15.4 PHY (209 nJ/bit) | LoRa PHY (15.9 uJ/bit) |
|---|---|---|---|
| one page | backward-pass start | lookback L = 1 (slots) | lookback L = 2 (slots) |
| 8 contiguous pages | lookback L = 1 (slots) | lookback L = 2 (slots) | lookback L = 2 (slots) |
| 64-page scan | lookback L = 2 (slots) | lookback L = 2 (slots) | lookback L = 2 (slots) |
# Scenario: 32 MHz QSPI read (27 uJ per 4 KB page)

Energy per requested page in uJ, geometric mean over the seven design signals (range over signals). Datapath processing 1.19 uJ per page (ASIC estimate) and 3.15 uJ (FPGA, measured); MCU software 27.50 uJ per page.

## one page

| option | BLE, DLE (21.4 nJ/bit) | BLE, no DLE (73 nJ/bit) | IEEE 802.15.4 + ACK (345 nJ/bit) | LoRa SF7 (17.5 uJ/bit) |
|---|---|---|---|---|
| page-local | 253.1 (176.9-446.7) | 514.6 (285.4-1205.7) | 1849.4 (857.4-5206.9) | 85489.2 (36832.4-257461.4) |
| backward-pass start | 244.7 (173.3-447.8) | 476.1 (270.2-1206.6) | 1636.1 (781.0-5206.8) | 74052.6 (32900.0-257395.2) |
| lookback L = 1 (slots) | 270.7 (195.7-475.0) | 498.2 (281.7-1234.3) | 1624.7 (735.1-5236.9) | 71681.4 (29225.8-257578.4) |
| lookback L = 2 (slots) | 298.7 (224.7-503.1) | 525.2 (312.7-1262.4) | 1636.7 (776.2-5264.5) | 70553.3 (29912.4-257579.8) |
| stateful, read to convergence | 1185.2 (1099.4-1376.9) | 1454.8 (1189.4-2135.7) | 2685.3 (1663.3-6136.0) | 72417.5 (31455.8-258329.5) |
| no datapath: lookback L = 2 in MCU software | 380.9 (303.7-582.1) | 614.7 (391.6-1341.3) | 1737.0 (855.2-5343.5) | 70660.5 (29991.3-257658.7) |
| no datapath: send the raw pages | 828.2 (828.2-828.2) | 2519.1 (2519.1-2519.1) | 11432.0 (11432.0-11432.0) | 573467.0 (573467.0-573467.0) |

## 8 contiguous pages

| option | BLE, DLE (21.4 nJ/bit) | BLE, no DLE (73 nJ/bit) | IEEE 802.15.4 + ACK (345 nJ/bit) | LoRa SF7 (17.5 uJ/bit) |
|---|---|---|---|---|
| page-local | 153.7 (86.2-356.0) | 407.5 (194.7-1115.0) | 1736.5 (766.6-5116.2) | 85485.1 (36829.2-257458.2) |
| backward-pass start | 143.5 (82.5-357.1) | 364.5 (179.4-1115.9) | 1516.2 (690.3-5116.1) | 74048.2 (32896.8-257392.0) |
| lookback L = 1 (slots) | 143.4 (80.3-359.6) | 357.7 (166.3-1118.9) | 1472.2 (619.7-5121.5) | 71643.3 (29197.9-257550.5) |
| lookback L = 2 (slots) | 145.9 (84.7-363.1) | 357.0 (172.6-1122.3) | 1453.5 (636.2-5124.5) | 70482.0 (29859.8-257527.2) |
| stateful, read to convergence | 266.3 (194.7-472.2) | 491.0 (284.6-1231.0) | 1608.7 (758.6-5231.2) | 71323.1 (30638.6-257512.3) |
| no datapath: lookback L = 2 in MCU software | 183.3 (117.6-396.0) | 398.1 (205.5-1155.2) | 1497.2 (669.0-5157.3) | 70526.6 (29892.7-257560.1) |
| no datapath: send the raw pages | 740.7 (740.7-740.7) | 2431.6 (2431.6-2431.6) | 11344.5 (11344.5-11344.5) | 573467.0 (573467.0-573467.0) |

## 64-page scan

| option | BLE, DLE (21.4 nJ/bit) | BLE, no DLE (73 nJ/bit) | IEEE 802.15.4 + ACK (345 nJ/bit) | LoRa SF7 (17.5 uJ/bit) |
|---|---|---|---|---|
| page-local | 140.6 (74.8-344.6) | 393.7 (183.3-1103.7) | 1722.2 (755.3-5104.8) | 85484.6 (36828.8-257457.8) |
| backward-pass start | 130.0 (71.2-345.7) | 349.9 (168.1-1104.6) | 1500.9 (678.9-5104.7) | 74047.6 (32896.4-257391.6) |
| lookback L = 1 (slots) | 126.2 (65.9-345.2) | 339.1 (151.9-1104.5) | 1452.7 (605.2-5107.0) | 71638.5 (29194.5-257547.0) |
| lookback L = 2 (slots) | 125.1 (67.2-345.6) | 334.5 (155.1-1104.8) | 1430.0 (618.7-5107.0) | 70473.0 (29853.2-257520.6) |
| stateful, read to convergence | 141.8 (81.6-359.1) | 354.5 (171.5-1117.9) | 1461.4 (645.5-5118.2) | 71185.8 (30536.5-257410.1) |
| no datapath: lookback L = 2 in MCU software | 157.0 (94.3-372.7) | 369.2 (182.2-1131.9) | 1466.3 (645.8-5134.1) | 70509.9 (29880.4-257547.8) |
| no datapath: send the raw pages | 729.8 (729.8-729.8) | 2420.6 (2420.6-2420.6) | 11333.5 (11333.5-11333.5) | 573467.0 (573467.0-573467.0) |

## Lowest-energy option

| workload | BLE, DLE (21.4 nJ/bit) | BLE, no DLE (73 nJ/bit) | IEEE 802.15.4 + ACK (345 nJ/bit) | LoRa SF7 (17.5 uJ/bit) |
|---|---|---|---|---|
| one page | backward-pass start | backward-pass start | lookback L = 1 (slots) | lookback L = 2 (slots) |
| 8 contiguous pages | lookback L = 1 (slots) | lookback L = 2 (slots) | lookback L = 2 (slots) | lookback L = 2 (slots) |
| 64-page scan | lookback L = 2 (slots) | lookback L = 2 (slots) | lookback L = 2 (slots) | lookback L = 2 (slots) |

## Lifetime with one-page queries (battery 27000 J, sleep 39.5 uW; sensing and flash writes excluded, common to every option)

| queries per day | option | BLE, DLE (21.4 nJ/bit) | BLE, no DLE (73 nJ/bit) | IEEE 802.15.4 + ACK (345 nJ/bit) | LoRa SF7 (17.5 uJ/bit) |
|---|---|---|---|---|---|
| 10 | page-local | 21.66 y | 21.64 y | 21.56 y | 17.33 y |
| 10 | lookback L = 2 | 21.66 y | 21.64 y | 21.57 y | 17.96 y |
| 10 | raw pages | 21.62 y | 21.52 y | 20.97 y | 8.09 y |
| 100 | page-local | 21.52 y | 21.35 y | 20.56 y | 6.18 y |
| 100 | lookback L = 2 | 21.49 y | 21.35 y | 20.68 y | 7.07 y |
| 100 | raw pages | 21.16 y | 20.19 y | 16.24 y | 1.22 y |
| 1000 | page-local | 20.18 y | 18.83 y | 14.06 y | 0.83 y |
| 1000 | lookback L = 2 | 19.93 y | 18.78 y | 14.65 y | 1.00 y |
| 1000 | raw pages | 17.44 y | 12.47 y | 4.98 y | 0.13 y |
| 10000 | page-local | 12.45 y | 8.64 y | 3.38 y | 0.09 y |
| 10000 | lookback L = 2 | 11.56 y | 8.54 y | 3.74 y | 0.10 y |
| 10000 | raw pages | 6.33 y | 2.59 y | 0.63 y | 0.01 y |

### Same scenario with PHY-only radio costs (the draft's model)

Energy per requested page in uJ, geometric mean over the seven design signals (range over signals). Datapath processing 1.19 uJ per page (ASIC estimate) and 3.15 uJ (FPGA, measured); MCU software 27.50 uJ per page.

## one page

| option | BLE PHY (14.4 nJ/bit) | IEEE 802.15.4 PHY (209 nJ/bit) | LoRa PHY (15.9 uJ/bit) |
|---|---|---|---|
| page-local | 215.7 (162.2-343.7) | 1183.9 (571.4-3206.3) | 77803.6 (33567.8-234025.0) |
| backward-pass start | 210.8 (160.1-344.9) | 1058.8 (525.6-3206.7) | 67422.1 (29995.0-233965.0) |
| lookback L = 1 (slots) | 237.1 (184.1-372.0) | 1065.1 (508.4-3235.6) | 65271.9 (26659.3-234133.8) |
| lookback L = 2 (slots) | 265.0 (212.8-400.1) | 1085.3 (544.5-3263.5) | 64249.4 (27285.6-234137.7) |
| stateful, read to convergence | 1146.0 (1087.3-1273.9) | 2090.2 (1426.3-4135.9) | 66047.3 (28767.9-234898.8) |
| no datapath: lookback L = 2 in MCU software | 346.0 (291.7-479.1) | 1182.6 (623.4-3342.4) | 64356.4 (27364.5-234216.6) |
| no datapath: send the raw pages | 598.9 (598.9-598.9) | 6975.5 (6975.5-6975.5) | 521138.2 (521138.2-521138.2) |

## 8 contiguous pages

| option | BLE PHY (14.4 nJ/bit) | IEEE 802.15.4 PHY (209 nJ/bit) | LoRa PHY (15.9 uJ/bit) |
|---|---|---|---|
| page-local | 118.6 (71.4-253.0) | 1072.3 (480.7-3115.6) | 77688.5 (33477.0-233934.3) |
| backward-pass start | 112.6 (69.4-254.1) | 940.8 (434.9-3116.0) | 67298.8 (29904.3-233874.2) |
| lookback L = 1 (slots) | 113.4 (68.7-256.6) | 915.4 (393.0-3120.2) | 65114.1 (26543.9-234018.4) |
| lookback L = 2 (slots) | 116.2 (72.7-260.1) | 905.8 (404.4-3123.4) | 64059.3 (27145.5-233997.6) |
| stateful, read to convergence | 233.2 (182.5-369.2) | 1053.2 (521.6-3231.1) | 64836.7 (27863.1-233994.1) |
| no datapath: lookback L = 2 in MCU software | 152.4 (105.6-293.0) | 948.9 (437.3-3156.3) | 64103.9 (27178.4-234030.5) |
| no datapath: send the raw pages | 511.4 (511.4-511.4) | 6888.0 (6888.0-6888.0) | 521050.7 (521050.7-521050.7) |

## 64-page scan

| option | BLE PHY (14.4 nJ/bit) | IEEE 802.15.4 PHY (209 nJ/bit) | LoRa PHY (15.9 uJ/bit) |
|---|---|---|---|
| page-local | 105.9 (60.1-241.6) | 1058.1 (469.3-3104.3) | 77674.1 (33465.7-233922.9) |
| backward-pass start | 99.5 (58.0-242.8) | 925.7 (423.5-3104.6) | 67283.4 (29893.0-233862.9) |
| lookback L = 1 (slots) | 96.7 (54.3-242.2) | 896.1 (378.6-3105.8) | 65094.4 (26529.4-234004.0) |
| lookback L = 2 (slots) | 96.1 (55.2-242.6) | 882.5 (386.9-3105.9) | 64035.5 (27128.0-233980.1) |
| stateful, read to convergence | 112.1 (69.4-256.1) | 908.4 (408.5-3118.0) | 64684.8 (27750.0-233881.0) |
| no datapath: lookback L = 2 in MCU software | 126.9 (82.4-269.7) | 918.5 (414.0-3133.0) | 64072.4 (27155.1-234007.2) |
| no datapath: send the raw pages | 500.4 (500.4-500.4) | 6877.1 (6877.1-6877.1) | 521039.8 (521039.8-521039.8) |

## Lowest-energy option

| workload | BLE PHY (14.4 nJ/bit) | IEEE 802.15.4 PHY (209 nJ/bit) | LoRa PHY (15.9 uJ/bit) |
|---|---|---|---|
| one page | backward-pass start | backward-pass start | lookback L = 2 (slots) |
| 8 contiguous pages | backward-pass start | lookback L = 2 (slots) | lookback L = 2 (slots) |
| 64-page scan | lookback L = 2 (slots) | lookback L = 2 (slots) | lookback L = 2 (slots) |
