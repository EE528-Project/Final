# X15d (post hoc): where page-locality saves energy (2026-11-29; estimates, not measurements)

Exact 1-page query on SPI-2KB NAND (4 KB logical page = two 2 KB physical pages). Page-local = PACT with the
buffer (1 page + the 15-sample history read); stateful = running mean with L = 2 warm-up pages (exact, X6b).

## 1. Firmware vs accelerator (no radio), uJ per query

| compute | page-local (PACT) | stateful (running mean, L = 2) | saving from page-locality |
|---|---|---|---|
| Accelerator (core share, SoC sim.) | 15.5 | 35.3 | 19.8 |
| Firmware, Cortex-M4 (est.; PACT 121-268 k cycles incl. a dual-MAC filter) | 34-57 | 107-127 | 50-93 |

Flash reads: page-local 15.0 uJ, stateful 33.9 uJ. The stateful detector must also filter and update its
state over the warm-up pages, so in firmware page-locality saves more than with the accelerator. Table III of the
letter charges the running mean the accelerator's compute per page (a running-mean accelerator, not built).

## 2. What the accelerator adds over an MCU filter unit, uJ per page

- firmware statistics after an FMAC / LEA-class FIR unit (Cortex-M4 est.): 12.5-16.9 (FIR unit energy not counted)
- accelerator, core share (SoC sim.): 0.47; accelerator dynamic energy, ASIC est. incl. 7,718 flip-flops clocked for 3,122 cycles: 0.14-0.68

## 3. Fixed per-query costs (BLE), saving of an exact 1-page query as a share of the stateful query

| fixed cost per query (wake-up, connection event; assumed) | share saved |
|---|---|
| 0 uJ | 16.7 % |
| 20 uJ | 14.3 % |
| 100 uJ | 9.1 % |

Radio for one page's events: 83.0 uJ (BLE 14.4 nJ/bit, no protocol overhead).

## 4. Daily significance and leakage

- 360 Hz ECG node: 15,188 pages / day x 45.1 uJ = 0.68 J / day of flash writes (a lower bound on the node's daily energy)
- saving with the accelerator: 19.8 uJ per query -> 1 % of the flash-write energy at 346 queries / day; in firmware (50-93 uJ) at 74-137 queries / day
- leakage: every 1 uW left on costs 86.4 mJ / day, the saving of 4,368 one-page queries; the accelerator and its 4 KB buffer must be power-gated between queries (wake-up cost goes into the fixed cost above)
- reads per exact 1-page query: page-local 1 page + one history read; stateful 3 pages

## 5. Long scans: detection energy relative to the flash read of a page (q = 64)

Flash read per page (page-local, history read amortized): 11.35 uJ.

| detection | uJ per page | relative to the read |
|---|---|---|
| PACT firmware, Cortex-M4 compiled C | 32.6-41.8 | 2.9-3.7x |
| PACT firmware, Cortex-M4 hand-written dual-MAC filter (121-160 k cycles) | 18.9-25.0 | 1.7-2.2x |
| running-mean firmware, Cortex-M4 compiled C | 24.3-31.0 | 2.1-2.7x |
| PACT firmware statistics after an FMAC / LEA-class FIR unit | 12.5-16.9 | 1.1-1.5x |
| accelerator, core active (2,998 cycles) | 0.47 | 4.1 % |
| accelerator, core awake while polling (8,621 cycles) | 1.34 | 11.8 % |
| accelerator own dynamic energy, ASIC est. | 0.14-0.68 | 1.2-6.0 % |

Re-scan of a 4,096-page archive after a filter change (flash + detection, no radio), mJ:

- accelerator: 48.4 (core active) to 54.8 (awake + ASIC upper)
- firmware PACT: 180-218; firmware running mean: 146-174; firmware PACT after an FIR unit: 98-116

## 6. Storing raw-domain sufficient statistics instead (16-tap filter: 136 lag products, 4 B each)

- 544 B per 4 KB page; write energy 11.0 nJ/B -> 6.0 uJ per page; 360 Hz ECG node: 91 mJ / day
- equals the page-local saving of 4,599 one-page queries per day (accelerator case); it also supports only squared-deviation statistics


## 7. A batch of m scattered pages in one request (accelerator; each page is its own run)

Array reads: stateful 3m (L = 2 per run), page-local 2m (page + 15-sample history read; m with the history stored with each page). Energy per requested page, uJ; BLE includes the page's events and a 100 uJ connection cost shared by the batch.

| m | page-local, no radio | stateful, no radio | saved, no radio | saved with BLE (100 uJ / batch) |
|---|---|---|---|---|
| 1 | 15.5 | 35.3 | 56 % | 9.1 % |
| 4 | 15.5 | 35.3 | 56 % | 13.8 % |
| 10 | 15.5 | 35.3 | 56 % | 15.4 % |
| 100 | 15.5 | 35.3 | 56 % | 16.6 % |

A contiguous 4-page query saves 19.8 uJ in all (4.0 % with BLE and one connection); 4 scattered pages save 4 x that amount.


## 8. Exact one-page query versus the stateful detector's warm-up L (X32: L = 2 for Ts = 512, 8-16 for Ts = 2,048, >= 32 for Ts = 8,192)

| L | stateful page reads | stateful, accelerator uJ | page-local uJ | saved (no radio) | saved with BLE | stateful, firmware uJ (Cortex-M4) |
|---|---|---|---|---|---|---|
| 2 | 3 | 35.3 | 15.5 | 56 % | 17 % | 107-127 |
| 4 | 5 | 58.8 | 15.5 | 74 % | 31 % | 178-212 |
| 8 | 9 | 105.8 | 15.5 | 85 % | 48 % | 321-381 |
| 16 | 17 | 199.8 | 15.5 | 92 % | 65 % | 606-720 |
| 32 | 33 | 387.9 | 15.5 | 96 % | 79 % | 1176-1397 |
