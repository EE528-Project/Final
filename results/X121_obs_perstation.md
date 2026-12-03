# X121: OBS per-station values and station-bootstrap 95 % intervals (descriptive, 2026-12-03)

Bytes at held-out recall 0.95 (structure from the other stations of the same deployment); ratio to the streaming trigger D2p; geometric mean over stations where both reach 0.95; 10,000 bootstrap resamples of stations.

## X116b

| station | truth | median M | median km | median SNR | D2p % raw | R2w / D2p | GLs / D2p | recall@10x D2p / R2w / GLs |
|---|---|---|---|---|---|---|---|---|
| FS01B | 7 | 3.0 | 42 | 20 | 0.035 | 0.82 | 1.00 | 0.31 / 0.30 / 0.29 |
| FS05B | 20 | 2.5 | 40 | 28 | 0.043 | 1.07 | 0.99 | 0.67 / 0.55 / 0.67 |
| FS20B | 3 | 3.8 | 46 | 11 | 0.002 | 1.02 | 1.00 | 1.00 / 1.00 / 1.00 |
| G10B | 15 | 2.7 | 90 | 26 | 0.122 | 0.35 | 1.00 | 0.57 / 0.60 / 0.57 |

R2w / D2p: geometric mean 0.75 over 4 of 4 stations, bootstrap 95 % [0.46, 1.05]

GLs / D2p: geometric mean 1.00 over 4 of 4 stations, bootstrap 95 % [1.00, 1.00]

## X120

| station | truth | median M | median km | median SNR | D2p % raw | R2w / D2p | GLs / D2p | recall@10x D2p / R2w / GLs |
|---|---|---|---|---|---|---|---|---|
| LA32 | 4 | 5.4 | 189 | 24 | 0.045 | 15.49 | 1.00 | 0.13 / 0.10 / 0.13 |
| LA33 | 9 | 3.7 | 177 | 14 | 0.022 | 0.97 | 1.00 | 0.52 / 0.42 / 0.53 |
| LA34 | 11 | 3.7 | 150 | 19 | 0.089 | 1.40 | 1.00 | 0.15 / 0.15 / 0.17 |
| LT13 | 6 | 4.5 | 163 | 27 | 1.248 | n.r. | 0.42 | 0.83 / 0.83 / 0.83 |

R2w / D2p: geometric mean 2.76 over 3 of 4 stations, bootstrap 95 % [0.97, 15.49]; not reached on 1 station(s)

GLs / D2p: geometric mean 0.80 over 4 of 4 stations, bootstrap 95 % [0.52, 1.00]

