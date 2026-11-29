# X5 ECG pipelines (43 MIT-BIH records, 30 min, scored from 5 min, gross)

| method | k | Se % | +P % | bytes % of raw |
|---|---|---|---|---|
| B (PT on node) | - | 99.37 | 99.70 | 1.41 |
| C (lossless raw) | - | 100.00 | 100.00 | 51.46 |
| PACT only | 1.5 | 99.54 | 94.74 | 48.43 |
| PACT only | 2.0 | 99.69 | 97.89 | 47.21 |
| PACT only | 2.5 | 99.70 | 98.67 | 46.93 |
| PACT only | 3.0 | 99.56 | 99.02 | 46.73 |
| PACT only | 3.5 | 99.23 | 99.26 | 46.49 |
| PACT only | 4.0 | 98.86 | 99.43 | 46.24 |
| A1' (events -> host threshold) | 1.5 | 84.34 | 99.94 | 1.49 |
| A1' (events -> host threshold) | 2.0 | 83.53 | 99.94 | 1.44 |
| A1' (events -> host threshold) | 2.5 | 82.14 | 99.95 | 1.43 |
| A1' (events -> host threshold) | 3.0 | 82.10 | 99.94 | 1.43 |
| A1' (events -> host threshold) | 3.5 | 82.00 | 99.94 | 1.42 |
| A1' (events -> host threshold) | 4.0 | 81.85 | 99.96 | 1.41 |
| A2' (events + windows -> host PT) | 1.5 | 98.38 | 99.63 | 48.43 |
| A2' (events + windows -> host PT) | 2.0 | 98.22 | 99.67 | 47.21 |
| A2' (events + windows -> host PT) | 2.5 | 98.16 | 99.74 | 46.93 |
| A2' (events + windows -> host PT) | 3.0 | 98.01 | 99.81 | 46.73 |
| A2' (events + windows -> host PT) | 3.5 | 97.78 | 99.87 | 46.49 |
| A2' (events + windows -> host PT) | 4.0 | 97.16 | 99.91 | 46.24 |

Note: PT in 'B' gives the beat list only (8 B/beat); C is the raw itself (any question later). Bytes for A2' include 8 B per event and the union of 128-sample windows (Q21).
