# X11 ECG patch: one-strip morphology learning and re-search of the stored log (rules 27d669c)

## MITDB: V analysis on 23 records (>= 10 V beats, probe found); pre-probe V beats 751 of 6931

| L | method | V Se | V +P | pre-probe V Se | PVC burden err (%p, median) | non-V acc | bytes % raw | energy % of U |
|---|---|---|---|---|---|---|---|---|
| 16 | F | 0.251 | 0.420 | 0.000 | 4.36 | 0.948 | 10.75 | 17.5 |
| 16 | T | 0.591 | 0.667 | 0.502 | 2.42 | 0.957 | 13.55 | 20.2 |
| 16 | R | 0.282 | 0.437 | 0.285 | 4.59 | 0.947 | 10.85 | 24.6 |
| 16 | Rp | 0.328 | 0.631 | 0.333 | 4.44 | 0.888 | 10.85 | 24.6 |
| 32 | F | 0.328 | 0.692 | 0.000 | 4.65 | 0.948 | 10.76 | 17.5 |
| 32 | T | 0.744 | 0.890 | 0.586 | 1.72 | 0.985 | 15.24 | 21.9 |
| 32 | R | 0.368 | 0.687 | 0.374 | 4.44 | 0.946 | 10.86 | 24.6 |
| 32 | Rp | 0.419 | 0.638 | 0.426 | 4.11 | 0.903 | 10.86 | 24.6 |
| 64 | F | 0.321 | 0.808 | 0.000 | 4.44 | 0.951 | 10.77 | 17.5 |
| 64 | T | 0.813 | 0.930 | 0.790 | 0.75 | 0.990 | 16.08 | 22.7 |
| 64 | R | 0.362 | 0.816 | 0.374 | 4.02 | 0.951 | 10.87 | 24.6 |
| 64 | Rp | 0.467 | 0.584 | 0.449 | 4.70 | 0.902 | 10.87 | 24.6 |
| - | U | 1.000 | 1.000 | 1.000 | 0.00 | 1.000 | 100.00 | 100.0 |
| - | U-lossless | 1.000 | 1.000 | 1.000 | 0.00 | 1.000 | 51.55 | 52.7 |

- L=16: own bank V Se 0.331 (np.float64(0.208), np.float64(0.46)) vs population 0.243 (np.float64(0.152), np.float64(0.348)); +P 0.612 (np.float64(0.449), np.float64(0.755)) vs 0.638 (np.float64(0.467), np.float64(0.796))
- L=32: own bank V Se 0.361 (np.float64(0.227), np.float64(0.51)) vs population 0.315 (np.float64(0.211), np.float64(0.426)); +P 0.636 (np.float64(0.476), np.float64(0.784)) vs 0.681 (np.float64(0.51), np.float64(0.828))
- L=64: own bank V Se 0.351 (np.float64(0.213), np.float64(0.498)) vs population 0.354 (np.float64(0.246), np.float64(0.465)); +P 0.612 (np.float64(0.447), np.float64(0.762)) vs 0.688 (np.float64(0.524), np.float64(0.833))

## SVDB: V analysis on 52 records (>= 10 V beats, probe found); pre-probe V beats 1214 of 9819

| L | method | V Se | V +P | pre-probe V Se | PVC burden err (%p, median) | non-V acc | bytes % raw | energy % of U |
|---|---|---|---|---|---|---|---|---|
| 16 | F | 0.285 | 0.186 | 0.000 | 4.44 | 0.582 | 12.17 | 18.9 |
| 16 | T | 0.757 | 0.394 | 0.654 | 1.57 | 0.875 | 57.33 | 63.0 |
| 16 | R | 0.321 | 0.178 | 0.290 | 4.97 | 0.567 | 12.54 | 26.3 |
| 16 | Rp | 0.437 | 0.149 | 0.360 | 10.92 | 0.388 | 12.54 | 26.3 |
| 32 | F | 0.319 | 0.302 | 0.000 | 3.45 | 0.629 | 12.18 | 18.9 |
| 32 | T | 0.813 | 0.559 | 0.676 | 0.76 | 0.919 | 57.27 | 62.9 |
| 32 | R | 0.359 | 0.300 | 0.326 | 3.01 | 0.624 | 12.55 | 26.3 |
| 32 | Rp | 0.393 | 0.256 | 0.346 | 5.90 | 0.498 | 12.55 | 26.3 |
| 64 | F | 0.364 | 0.567 | 0.000 | 2.97 | 0.674 | 12.21 | 18.9 |
| 64 | T | 0.852 | 0.763 | 0.774 | 0.59 | 0.950 | 56.60 | 62.3 |
| 64 | R | 0.410 | 0.563 | 0.368 | 2.57 | 0.671 | 12.58 | 26.3 |
| 64 | Rp | 0.335 | 0.101 | 0.297 | 10.02 | 0.318 | 12.58 | 26.3 |
| - | U | 1.000 | 1.000 | 1.000 | 0.00 | 1.000 | 100.00 | 100.0 |
| - | U-lossless | 1.000 | 1.000 | 1.000 | 0.00 | 1.000 | 72.77 | 73.4 |

- L=16: own bank V Se 0.349 (np.float64(0.25), np.float64(0.453)) vs population 0.392 (np.float64(0.287), np.float64(0.503)); +P 0.363 (np.float64(0.257), np.float64(0.479)) vs 0.148 (np.float64(0.094), np.float64(0.215))
- L=32: own bank V Se 0.346 (np.float64(0.253), np.float64(0.445)) vs population 0.395 (np.float64(0.291), np.float64(0.504)); +P 0.426 (np.float64(0.32), np.float64(0.537)) vs 0.315 (np.float64(0.226), np.float64(0.412))
- L=64: own bank V Se 0.373 (np.float64(0.278), np.float64(0.471)) vs population 0.367 (np.float64(0.262), np.float64(0.478)); +P 0.494 (np.float64(0.381), np.float64(0.611)) vs 0.249 (np.float64(0.159), np.float64(0.348))


## Verdict (criteria 27d669c, written after the run)

- Recovery (R pre-probe V Se >= 0.80 and >= F + 0.30 at L = 16): **fail** on both sets (MITDB 0.285, SVDB 0.290; F is 0 by construction, so the +0.30 margin is not met either).
- Code accuracy (R V Se, +P >= 0.80 at L = 16): **fail** (MITDB 0.282 / 0.437, SVDB 0.321 / 0.178). L = 32 / 64 do not reach it either (best R: MITDB 0.368 / 0.816 at L = 64) -> recorded as "16 tap insufficient", and longer templates are not enough with a single mean template per class.
- Bytes (R <= 2 % raw and < T): **fail** on the 2 % bound (10.9-12.6 %), dominated by the two 90-s raw strips in a 30-min record (in a 14-day log the strips would be < 0.1 %); R < T holds.
- Own vs population bank: no CI-separated difference in V Se; on SVDB own bank has higher +P (0.36-0.49 vs 0.15-0.31).
- Diagnosis (after the result): a single mean template per class with a 0.7 correlation gate rejects most V beats (variable morphology); the host-labelled windows of the Toumaz-style method (T) reach V Se 0.59-0.85. The on-node classifier, not the re-search, is the bottleneck.
