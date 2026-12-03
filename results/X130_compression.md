# X130: lossless compression of the stored record vs the link shares (2026-12-03, registered)

Vertical channel as stored (16 bit, 50 Hz); per day: FLAC level 12, xz -9e, miniSEED Steim2 as served (scaled to 50 Hz). Other components: median of 3 days, best of the three. Shares: SBD 72 B/day, dial-up 4 MB/day.

| dep | station | raw MB/day | FLAC MB/day | xz MB/day | Steim2 MB/day | best (vertical) | 4-component best MB/day | fits dial-up (vertical / 4-comp) | SBD share of a day |
|---|---|---|---|---|---|---|---|---|---|
| X116b | G10B | 8.64 | 3.04 | 4.17 | 17.56 | 3.04 | 16.48 | yes / no | 0.0024 % |
| X116b | FS20B | 8.64 | 5.90 | 5.98 | 9.54 | 5.90 | 19.46 | no / no | 0.0012 % |
| X116b | FS01B | 8.64 | 3.62 | 4.67 | 17.56 | 3.62 | 10.20 | yes / no | 0.0020 % |
| X116b | FS05B | 8.64 | 3.20 | 3.93 | 4.48 | 3.20 | - | yes / - | 0.0022 % |
| X120 | LA33 | 8.64 | 3.81 | 4.51 | 2.92 | 2.92 | - | yes / - | 0.0025 % |
| X120 | LA34 | 8.64 | 3.98 | 4.80 | 3.06 | 3.06 | - | yes / - | 0.0023 % |
| X120 | LA32 | 8.64 | 3.60 | 4.45 | 3.23 | 3.23 | - | yes / - | 0.0022 % |
| X120 | LT13 | 8.64 | 2.90 | 4.16 | 3.49 | 2.90 | - | yes / - | 0.0025 % |
| X123 | GB100 | 8.64 | 3.63 | 5.00 | 8.89 | 3.63 | 15.90 | yes / no | 0.0020 % |
| X123 | GB210 | 8.64 | 5.72 | 6.24 | 13.79 | 5.72 | 21.29 | no / no | 0.0013 % |
| X123 | GB220 | 8.64 | 5.28 | 6.05 | 15.46 | 5.28 | 21.16 | no / no | 0.0014 % |
| X123 | GB030 | 8.64 | 5.66 | 5.48 | 4.02 | 4.02 | 16.59 | no / no | 0.0018 % |

## Decisions (fixed before computing)

- P1 (vertical channel fits the dial-up share on >= 8 of 12): 8 / 12 -> **supported**
- P2 (4 components exceed the dial-up share on every measured station): 7 / 7 exceed -> **supported**
- P3 (SBD share < 0.01 % of a compressed day everywhere): max 0.0025 % -> **supported**
