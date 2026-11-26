# X5 ECG pipelines (43 MIT-BIH records, 30 min, scored from 5 min, gross)

| method | k | Se % | +P % | bytes % of raw |
|---|---|---|---|---|
| B (PT on node) | - | 99.37 | 99.70 | 1.41 |
| C (lossless raw) | - | 100.00 | 100.00 | 51.46 |
| PACT only | 1.5 | 99.49 | 95.72 | 48.29 |
| PACT only | 2.0 | 99.68 | 98.69 | 47.14 |
| PACT only | 2.5 | 99.69 | 99.34 | 46.88 |
| PACT only | 3.0 | 99.55 | 99.58 | 46.70 |
| PACT only | 3.5 | 99.22 | 99.74 | 46.47 |
| PACT only | 4.0 | 98.85 | 99.86 | 46.22 |
| A1' (events -> host threshold) | 1.5 | 85.28 | 99.93 | 1.47 |
| A1' (events -> host threshold) | 2.0 | 84.76 | 99.86 | 1.43 |
| A1' (events -> host threshold) | 2.5 | 83.77 | 99.86 | 1.42 |
| A1' (events -> host threshold) | 3.0 | 83.79 | 99.88 | 1.42 |
| A1' (events -> host threshold) | 3.5 | 83.80 | 99.91 | 1.41 |
| A1' (events -> host threshold) | 4.0 | 83.68 | 99.95 | 1.40 |
| A2' (events + windows -> host PT) | 1.5 | 98.32 | 99.64 | 48.29 |
| A2' (events + windows -> host PT) | 2.0 | 98.19 | 99.67 | 47.14 |
| A2' (events + windows -> host PT) | 2.5 | 98.15 | 99.74 | 46.88 |
| A2' (events + windows -> host PT) | 3.0 | 98.01 | 99.81 | 46.70 |
| A2' (events + windows -> host PT) | 3.5 | 97.78 | 99.87 | 46.47 |
| A2' (events + windows -> host PT) | 4.0 | 97.16 | 99.91 | 46.22 |

Note: PT in 'B' gives the beat list only (8 B/beat); C is the raw itself (any question later). Bytes for A2' include 8 B per event and the union of 128-sample windows (Q21).
