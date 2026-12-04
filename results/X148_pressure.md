# X148: main OBS test on the 20 stations' pressure channels (registered; X135 rules)

| dep | station | channel | truth | D2p bytes | GLs / D2p | R2w / D2p |
|---|---|---|---|---|---|---|
| X116b | FS05B | BDH | 10 | 18894 | 1.024 | 1.50 |
| X116b | G10B | BDH | 2 | 58260 | 1.059 | 0.88 |
| X120 | LA33 | HDH | 1 | n.r. | n.r. | n.r. |
| X123 | GB030 | HDH | 1 | 24440 | 1.000 | 2.44 |
| X123 | GB100 | HDH | 1 | 15372 | 1.000 | 1.01 |
| X123 | GB210 | HDH | 2 | 25884 | 1.000 | 1.03 |
| X123 | GB220 | HDH | 2 | 23658 | 1.000 | 0.99 |
| X129bw1 | LD44 | HDH | 1 | 756502 | 0.981 | 0.66 |
| X129bw1 | LD45 | HDH | 2 | 2047967 | 0.940 | 6.53 |
| X129bw1 | WD52 | HDH | 1 | 30076 | 0.975 | 0.45 |
| X129bw1 | WD61 | HDH | 2 | 31442 | 0.967 | 0.53 |
| X129bw1 | WS74 | BDH | 3 | 2698374 | 1.736 | 26.26 |

## Decisions (fixed before computing)

- P1 (GLs / D2p within 5 % or lower on >= 90 % of finite stations): 9 / 11 (0.82; lower than 0.95 on 1) -> **not supported**
- P2 (GLs reaches 0.95 wherever D2p does): 11 / 11 -> **supported**
