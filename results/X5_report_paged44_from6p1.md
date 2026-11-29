# X5 ECG pipelines (44 MIT-BIH records, 30 min, scored from minute 6.1, gross)

| method | k | Se % | +P % | bytes % of raw |
|---|---|---|---|---|
| B (PT on node) | - | 99.38 | 99.69 | 1.41 |
| C (lossless raw) | - | 100.00 | 100.00 | 51.48 |
| PACT only | 1.5 | 99.56 | 94.85 | 48.20 |
| PACT only | 2.0 | 99.71 | 97.93 | 47.01 |
| PACT only | 2.5 | 99.72 | 98.70 | 46.73 |
| PACT only | 3.0 | 99.60 | 99.04 | 46.53 |
| PACT only | 3.5 | 99.29 | 99.27 | 46.30 |
| PACT only | 4.0 | 98.96 | 99.44 | 46.05 |
| PACT + host merge (post hoc) | 1.5 | 99.56 | 95.75 | 48.12 |
| PACT + host merge (post hoc) | 2.0 | 99.71 | 98.68 | 46.95 |
| PACT + host merge (post hoc) | 2.5 | 99.72 | 99.35 | 46.69 |
| PACT + host merge (post hoc) | 3.0 | 99.60 | 99.59 | 46.50 |
| PACT + host merge (post hoc) | 3.5 | 99.29 | 99.75 | 46.28 |
| PACT + host merge (post hoc) | 4.0 | 98.96 | 99.87 | 46.04 |
| A1' (events -> host threshold) | 1.5 | 84.72 | 99.94 | 1.48 |
| A1' (events -> host threshold) | 2.0 | 83.88 | 99.95 | 1.44 |
| A1' (events -> host threshold) | 2.5 | 82.44 | 99.96 | 1.43 |
| A1' (events -> host threshold) | 3.0 | 82.40 | 99.95 | 1.42 |
| A1' (events -> host threshold) | 3.5 | 82.30 | 99.95 | 1.41 |
| A1' (events -> host threshold) | 4.0 | 82.15 | 99.96 | 1.40 |
| A2' (events + windows -> host PT) | 1.5 | 98.41 | 99.62 | 48.20 |
| A2' (events + windows -> host PT) | 2.0 | 98.24 | 99.66 | 47.01 |
| A2' (events + windows -> host PT) | 2.5 | 98.20 | 99.73 | 46.73 |
| A2' (events + windows -> host PT) | 3.0 | 98.08 | 99.80 | 46.53 |
| A2' (events + windows -> host PT) | 3.5 | 97.86 | 99.87 | 46.30 |
| A2' (events + windows -> host PT) | 4.0 | 97.27 | 99.90 | 46.05 |

Note: PT in 'B' gives the beat list only (8 B/beat); C is the raw itself (any question later). Bytes for A2' include 8 B per event and the union of 128-sample windows (Q21).

## Record-averaged Se / +P (%) and the three worst records by Se

| method | k | record-avg Se | record-avg +P | worst Se (record) |
|---|---|---|---|---|
| B (PT on node) | - | 99.41 | 99.67 | 94.4 (203), 96.4 (201), 96.4 (228) |
| PACT only | 4.0 | 98.98 | 99.40 | 85.2 (108), 93.9 (203), 94.8 (207) |
| PACT only | 2.5 | 99.72 | 98.62 | 94.6 (108), 98.3 (203), 98.9 (105) |
| PACT + host merge (post hoc) | 4.0 | 98.98 | 99.85 | 85.2 (108), 93.8 (203), 94.8 (207) |
| PACT + host merge (post hoc) | 2.5 | 99.72 | 99.29 | 94.5 (108), 98.3 (203), 98.9 (105) |
