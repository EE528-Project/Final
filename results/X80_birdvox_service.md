# X80: BirdVox-like recorder night archive, read-path bottleneck and service levels (2026-12-01, analysis)

Workload: 24 kHz, 10 h = 421,875 pages of 4 KB (1.73 GB). Radio: BLE with DLE, 21.4 nJ/bit, 703 kbit/s goodput.

## Per page

| part | time (µs) | energy (µJ) |
|---|---|---|
| quad SPI 104 MHz | 129–199 | 9.7–16.4 |
| quad SPI 32 MHz | 306–376 | 23.0–31.0 |
| firmware, SoC RV32IM 50 MHz (measured) | 9316 | 72.7 |
| firmware, Cortex-M4 64 MHz (estimate) | 2438–3109 | 24.0–31.0 |
| accelerator, SoC 50 MHz (measured) | 172 | 1.2–1.3 |
| radio, detected events only (0.8 % of raw) | 373 | 5.6 |
| radio, raw page | 46625 | 701 |

## Q1: whole-night scan

Raw upload instead: 5.5 h of radio time and 296 J (4.0 days of the battery budget).

| flash | compute | scan time, pipelined (min) | bottleneck | energy (J) | share of the daily budget |
|---|---|---|---|---|---|
| quad SPI 104 MHz | firmware, SoC RV32IM 50 MHz (measured) | 65.5 | compute (47–72x flash) | 37.1–40.0 | 50–54 % |
| quad SPI 104 MHz | firmware, Cortex-M4 64 MHz (estimate) | 17.1–21.9 | compute (12–24x flash) | 16.6–22.4 | 22–30 % |
| quad SPI 104 MHz | accelerator, SoC 50 MHz (measured) | 1.2–1.4 | both (compute 1.33x flash at most) | 7.0–9.9 | 9–13 % |
| quad SPI 32 MHz | firmware, SoC RV32IM 50 MHz (measured) | 65.5 | compute (25–30x flash) | 42.7–46.1 | 58–62 % |
| quad SPI 32 MHz | firmware, Cortex-M4 64 MHz (estimate) | 17.1–21.9 | compute (6–10x flash) | 22.2–28.5 | 30–39 % |
| quad SPI 32 MHz | accelerator, SoC 50 MHz (measured) | 2.2–2.6 | flash (compute 0.56x flash at most) | 12.6–16.0 | 17–22 % |

Radio stage (reported in addition to the rule's pipelined time): sending the detected events takes 2.6 min for the night (373 µs per page), longer than the accelerated flash-bound scan; after acceleration the radio, not the read path, sets the scan time unless the events are kept on the node until requested.

## Q2: point queries (extra reads of lookback; quad SPI 104 MHz, accelerator)

| query | L = 0 time (ms) / energy (µJ) | L = 2 (three slots) | L = 2 extra |
|---|---|---|---|
| one page (85 ms of audio) | 0.20 / 18 | 0.60 / 53 | 200.0 % |
| one minute (703 pages) | 139.90 / 12366 | 140.30 / 12401 | 0.3 % |
| one hour (42,188 pages) | 8395.41 / 742087 | 8395.81 / 742122 | 0.0 % |

## Accuracy on this workload (registered tests, BirdVox, X55 / X62)

At ten times the true-event bytes, page-local detection finds 0.22 / 0.21 (of calls) against 0.41 / 0.34 for the stateful detector and 0.45 / 0.38 for two pages of lookback: a page-local morning report misses about half of the calls the stateful detector finds, at the same bytes.
