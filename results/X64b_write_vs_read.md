# X64b: write-time sketch against read-time lookback (model; parameters in host/exp2/x64_params.json x64b)

## Per-operation energy (uJ)

| quantity | value |
|---|---|
| 4 KB page write (program + transfer + erase share), typical / maximum | 48.1 / 188.1 |
| lookback extra per one-page query, L = 1 / L = 2 | 12.54 / 25.08 |
| sketch storage per page written (294 B, 16-bit values) | 3.45 |
| sketch computation per page written, ASIC write path | 0.59 |
| sketch computation per page written, MCU firmware (1038 cycles per sample, estimate) | 328.9 |
| sketch total per page written, ASIC / MCU | 4.05 / 332.3 |
| sketch read per query (array read + 294 B) | 3.98 |

## Break-even: one-page queries per page written above which the sketch costs less

| case | L = 1 | L = 2 |
|---|---|---|
| typical, 16-bit values, ASIC write path | 0.473 | 0.192 |
| typical, 16-bit values, MCU firmware | 38.819 | 15.749 |
| datasheet maximum, 16-bit values, ASIC write path | 1.646 | 0.668 |
| datasheet maximum, 16-bit values, MCU firmware | 39.993 | 16.225 |
| typical, 32-bit values, ASIC write path | 0.905 | 0.360 |
| typical, 32-bit values, MCU firmware | 40.545 | 16.126 |

## Per node type (typical values, 16-bit sketch, ASIC write path unless noted)

| node | pages written per day | raw page writes (J/day) | sketch, ASIC (J/day) | sketch, MCU (J/day) | break-even one-page queries per day, L = 2 (ASIC / MCU) |
|---|---|---|---|---|---|
| acoustic 24 kHz | 1,012,500 | 48.69 | 4.097 | 336.47 | 194,160 / 15,945,941 |
| vibration 1 kHz | 42,188 | 2.03 | 0.171 | 14.02 | 8,090 / 664,414 |
| ECG patch 250 Hz | 10,547 | 0.51 | 0.043 | 3.50 | 2,022 / 166,104 |

## Lifetime (battery 27000 J, sleep 39.5 uW, raw page writes included, sensing excluded; one-page queries)

| node | queries per day | page-local (no extra) | lookback L = 2 | sketch, ASIC | sketch, MCU |
|---|---|---|---|---|---|
| acoustic 24 kHz | 10 | 1.42 y | 1.42 y | 1.32 y | 0.19 y |
| acoustic 24 kHz | 100 | 1.42 y | 1.42 y | 1.32 y | 0.19 y |
| acoustic 24 kHz | 1,000 | 1.42 y | 1.42 y | 1.32 y | 0.19 y |
| acoustic 24 kHz | 10,000 | 1.42 y | 1.41 y | 1.32 y | 0.19 y |
| vibration 1 kHz | 10 | 13.59 y | 13.59 y | 13.18 y | 3.80 y |
| vibration 1 kHz | 100 | 13.59 y | 13.59 y | 13.18 y | 3.80 y |
| vibration 1 kHz | 1,000 | 13.59 y | 13.53 y | 13.17 y | 3.80 y |
| vibration 1 kHz | 10,000 | 13.59 y | 13.00 y | 13.09 y | 3.79 y |
| ECG patch 250 Hz | 10 | 18.87 y | 18.87 y | 18.67 y | 9.96 y |
| ECG patch 250 Hz | 100 | 18.87 y | 18.86 y | 18.67 y | 9.96 y |
| ECG patch 250 Hz | 1,000 | 18.87 y | 18.75 y | 18.65 y | 9.96 y |
| ECG patch 250 Hz | 10,000 | 18.87 y | 17.74 y | 18.48 y | 9.91 y |

Notes: storage grows by 7.2 % (16-bit) or 14.4 % (32-bit) of the raw log; the sketch serves only the 9 (Tb, Ts) pairs fixed at write time (16 values per pair plus 3 baselines), so a menu of every power-of-two pair would not fit in a page; the lookback cost is paid only by queried pages.
