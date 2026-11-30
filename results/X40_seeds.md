# X40: injection-seed repeats of the lookback family (2026-11-30)

Five injected signals (the ECG sets do not depend on the injection seed). Bytes = % of raw at held-out recall >= 0.95 (knob per signal), geometric mean over the five signals; ratio = detector / stateful running mean of the same seed, geometric mean with a 95 % t interval over signals (pooled: over the 15 signal x seed pairs, which share five backgrounds; per background: seeds averaged per signal first, t interval over the five backgrounds).

| detector | seed 0 bytes | seed 1 bytes | seed 2 bytes | seed 0 ratio | seed 1 ratio | seed 2 ratio | pooled ratio | per background |
|---|---|---|---|---|---|---|---|---|
| stateful running mean | 7.15 | 7.32 | 7.04 | 1 | 1 | 1 | 1 | 1 |
| page-local (L = 0) | 8.58 | 8.72 | 8.78 | 1.200 (0.89-1.61) | 1.191 (0.97-1.46) | 1.247 (0.94-1.65) | 1.213 (1.09-1.35) | 1.213 (0.95-1.56) |
| lookback L = 1 | 7.24 | 7.70 | 7.35 | 1.013 (0.93-1.10) | 1.051 (0.98-1.13) | 1.044 (0.97-1.12) | 1.036 (1.00-1.07) | 1.036 (0.98-1.10) |
| lookback L = 2 | 7.00 | 7.31 | 6.98 | 0.979 (0.94-1.02) | 0.997 (0.93-1.07) | 0.991 (0.95-1.03) | 0.989 (0.97-1.01) | 0.989 (0.95-1.03) |
| lookback L = 4 | 7.06 | 7.15 | 7.03 | 0.987 (0.95-1.02) | 0.976 (0.94-1.02) | 0.998 (0.96-1.04) | 0.987 (0.97-1.00) | 0.987 (0.95-1.02) |
| restart every 3 pages | 7.78 | 7.96 | 7.82 | 1.088 (0.98-1.20) | 1.086 (0.99-1.19) | 1.110 (1.00-1.23) | 1.095 (1.05-1.14) | 1.095 (1.00-1.19) |
