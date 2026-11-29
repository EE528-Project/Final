# X5 ECG pipelines (44 MIT-BIH records, 30 min, scored from 5 min, gross)

| method | k | Se % | +P % | bytes % of raw |
|---|---|---|---|---|
| B (PT on node) | - | 99.38 | 99.70 | 1.41 |
| C (lossless raw) | - | 100.00 | 100.00 | 51.48 |
| PACT only | 1.5 | 99.55 | 94.81 | 48.20 |
| PACT only | 2.0 | 99.70 | 97.91 | 47.01 |
| PACT only | 2.5 | 99.70 | 98.68 | 46.73 |
| PACT only | 3.0 | 99.57 | 99.03 | 46.53 |
| PACT only | 3.5 | 99.24 | 99.26 | 46.30 |
| PACT only | 4.0 | 98.88 | 99.44 | 46.05 |
| PACT + host merge (post hoc) | 1.5 | 99.55 | 95.71 | 48.12 |
| PACT + host merge (post hoc) | 2.0 | 99.70 | 98.68 | 46.95 |
| PACT + host merge (post hoc) | 2.5 | 99.70 | 99.34 | 46.69 |
| PACT + host merge (post hoc) | 3.0 | 99.56 | 99.59 | 46.50 |
| PACT + host merge (post hoc) | 3.5 | 99.24 | 99.74 | 46.28 |
| PACT + host merge (post hoc) | 4.0 | 98.87 | 99.87 | 46.04 |
| A1' (events -> host threshold) | 1.5 | 84.64 | 99.94 | 1.48 |
| A1' (events -> host threshold) | 2.0 | 83.84 | 99.95 | 1.44 |
| A1' (events -> host threshold) | 2.5 | 82.47 | 99.95 | 1.43 |
| A1' (events -> host threshold) | 3.0 | 82.44 | 99.94 | 1.42 |
| A1' (events -> host threshold) | 3.5 | 82.34 | 99.94 | 1.41 |
| A1' (events -> host threshold) | 4.0 | 82.19 | 99.96 | 1.40 |
| A2' (events + windows -> host PT) | 1.5 | 98.41 | 99.64 | 48.20 |
| A2' (events + windows -> host PT) | 2.0 | 98.25 | 99.67 | 47.01 |
| A2' (events + windows -> host PT) | 2.5 | 98.19 | 99.74 | 46.73 |
| A2' (events + windows -> host PT) | 3.0 | 98.05 | 99.81 | 46.53 |
| A2' (events + windows -> host PT) | 3.5 | 97.82 | 99.88 | 46.30 |
| A2' (events + windows -> host PT) | 4.0 | 97.21 | 99.91 | 46.05 |

Note: PT in 'B' gives the beat list only (8 B/beat); C is the raw itself (any question later). Bytes for A2' include 8 B per event and the union of 128-sample windows (Q21).

## Record-averaged Se / +P (%) and the three worst records by Se

| method | k | record-avg Se | record-avg +P | worst Se (record) |
|---|---|---|---|---|
| B (PT on node) | - | 99.41 | 99.69 | 94.2 (203), 96.3 (228), 96.6 (201) |
| PACT only | 4.0 | 98.90 | 99.40 | 85.7 (108), 92.5 (207), 93.7 (203) |
| PACT only | 2.5 | 99.70 | 98.60 | 94.7 (108), 98.2 (203), 98.8 (207) |
| PACT + host merge (post hoc) | 4.0 | 98.90 | 99.85 | 85.7 (108), 92.5 (207), 93.7 (203) |
| PACT + host merge (post hoc) | 2.5 | 99.69 | 99.28 | 94.6 (108), 98.2 (203), 98.8 (207) |
