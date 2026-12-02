# X80: BirdVox-like recorder night archive, read-path bottleneck and service levels (2026-12-01, analysis)

Workload: 24 kHz, 10 h = 421,875 pages of 4 KB (1.73 GB). Radio: BLE with DLE, 21.4 nJ/bit, 703 kbit/s goodput.

## Per page

| part | time (µs) | energy (µJ) |
|---|---|---|
| quad SPI 104 MHz | 129–199 | 9.7–16.4 |
| quad SPI 32 MHz | 306–376 | 23.0–31.0 |
| firmware, SoC RV32IM 50 MHz (measured) | 9316 | 72.7 |
| firmware, Cortex-M4 64 MHz (estimate) | 2438–3109 | 24.0–31.0 |
| firmware, Cortex-M4 64 MHz, optimized (static bound) | 953–1469 | 9.5–14.7 |
| accelerator, running mean, board cycles; 45 nm estimate | 122–143 | 1.2 |
| accelerator, running mean, board cycles; sky130 (X90), gated idle | 122–143 | 10.2–11.8 |
| radio, detected events only (0.8 % of raw) | 373 | 5.6 |
| radio, raw page | 46625 | 701 |

Recording itself (12/2, J11): writing the night's pages costs 20.3 J typical (27 % of the 74 J daily budget; 79 J at the maximum write energy), before any query. The scan shares below are of the whole daily budget and leave recording, sensing and sleep out.

## Q1: whole-night scan

Raw upload instead: 5.5 h of radio time and 296 J (4.0 days of the battery budget).

| flash | compute | scan time, pipelined (min) | bottleneck | energy (J) | share of the daily budget |
|---|---|---|---|---|---|
| quad SPI 104 MHz | firmware, SoC RV32IM 50 MHz (measured) | 65.5 | compute (47–72x flash) | 37.1–40.0 | 50–54 % |
| quad SPI 104 MHz | firmware, Cortex-M4 64 MHz (estimate) | 17.1–21.9 | compute (12–24x flash) | 16.6–22.4 | 22–30 % |
| quad SPI 104 MHz | firmware, Cortex-M4 64 MHz, optimized (static bound) | 6.7–10.3 | compute (5–11x flash) | 10.5–15.5 | 14–21 % |
| quad SPI 104 MHz | accelerator, running mean, board cycles; 45 nm estimate | 0.9–1.4 | both (compute 1.11x flash at most) | 7.0–9.8 | 9–13 % |
| quad SPI 104 MHz | accelerator, running mean, board cycles; sky130 (X90), gated idle | 0.9–1.4 | both (compute 1.11x flash at most) | 10.8–14.3 | 15–19 % |
| quad SPI 32 MHz | firmware, SoC RV32IM 50 MHz (measured) | 65.5 | compute (25–30x flash) | 42.7–46.1 | 58–62 % |
| quad SPI 32 MHz | firmware, Cortex-M4 64 MHz (estimate) | 17.1–21.9 | compute (6–10x flash) | 22.2–28.5 | 30–39 % |
| quad SPI 32 MHz | firmware, Cortex-M4 64 MHz, optimized (static bound) | 6.7–10.3 | compute (3–5x flash) | 16.1–21.6 | 22–29 % |
| quad SPI 32 MHz | accelerator, running mean, board cycles; 45 nm estimate | 2.2–2.6 | flash (compute 0.47x flash at most) | 12.6–15.9 | 17–22 % |
| quad SPI 32 MHz | accelerator, running mean, board cycles; sky130 (X90), gated idle | 2.2–2.6 | flash (compute 0.47x flash at most) | 16.4–20.4 | 22–28 % |

Ungated clock (X90 design as built): while the accelerator waits for a slower read it still draws the activity-independent 60.4 mW, so per page it costs 9.7, 13.9, 20.4, 24.6 uJ (page-local, + 0.94 uJ core) at reads of 129 / 199 / 306 / 376 us.

Ratios (12/2, J15): optimized Cortex-M4 bound / flash page read 2.5-11.4; night-scan speed-up of the datapath over that bound: quad SPI 104 MHz 4.8-11.4; quad SPI 32 MHz 2.5-4.8 (opposite extremes paired).

Radio stage (reported in addition to the rule's pipelined time): sending the detected events takes 2.6 min for the night (373 µs per page), longer than the accelerated flash-bound scan; after acceleration the radio, not the read path, sets the scan time unless the events are kept on the node until requested.

## Q2: point queries (extra reads of lookback; quad SPI 104 MHz, accelerator, sky130 gated idle)

| query | L = 0 time (ms) / energy (µJ) | L = 2 (three slots) | L = 2 extra |
|---|---|---|---|
| one page (85 ms of audio) | 0.20 / 27 | 0.60 / 80 | 200.0 % |
| one minute (703 pages) | 139.90 / 18686 | 140.30 / 18739 | 0.3 % |
| one hour (42,188 pages) | 8395.41 / 1121360 | 8395.81 / 1121414 | 0.0 % |

## Accuracy on this workload (registered tests, BirdVox, X55 / X62)

At ten times the true-event bytes, page-local detection finds 0.22 / 0.21 (of calls) against 0.41 / 0.34 for the stateful detector and 0.45 / 0.38 for two pages of lookback: a page-local morning report misses about half of the calls the stateful detector finds, at the same bytes.
