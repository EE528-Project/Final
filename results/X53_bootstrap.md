# X53: two-level bootstrap of the page-16 ratios (2026-11-30, exploratory)

Held-out group results of the X48 run (selection unchanged). Bootstrap: 10,000 replicates, signals resampled, then groups within each sampled signal; ratio = per-signal mean bytes over the sampled groups, detector / stateful (all T_s), geometric mean over sampled signals; 95 % percentile interval. Matched recall here is interpolated per group (X48 interpolates the group-mean curve), so the point values differ slightly from X48.

Groups per signal: ECG 41, NSTDB-ECG 2, Noise+inj 3, EEG+inj 2, Seismic+inj 6, Audio+inj 16, Vib+inj 4.

| detector | matched recall: point | bootstrap 95 % | X48 t interval | selected knob: point | bootstrap 95 % |
|---|---|---|---|---|---|
| page-local (L = 0) | 1.150 | 1.00-1.33 | 1.201 (0.98-1.48) | 1.236 | 1.04-1.49 |
| lookback L = 1 | 1.020 | 0.92-1.11 | 1.007 (0.93-1.09) | 1.050 | 1.00-1.12 |
| lookback L = 2 | 0.988 | 0.91-1.05 | 0.990 (0.96-1.02) | 1.039 | 0.99-1.10 |
| backward-pass start | 1.002 | 0.90-1.11 | 1.040 (0.96-1.13) | 1.080 | 1.01-1.17 |
