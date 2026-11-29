# X35: accuracy versus reads of a one-page query (X35 run, 2026-11-30)

Bytes = % of raw at held-out recall >= 0.95 (per-signal knob, geometric mean over the seven signals). Ratio = page-restarted / detector per signal, geometric mean with a 95 % t interval over signals (> 1: the detector needs fewer bytes). Reads = pages read for an exact or deterministic one-page answer (stateful: 1 + its exact warm-up for the selected time constants, mean over folds; page-restarted: 1 page + a 30 B history read).

| detector | answer | reads per one-page query | bytes | page-restarted / detector | recall at rho <= 2 |
|---|---|---|---|---|---|
| stateful (exact) | exact | 17.8 (3-34) | 11.93 | 1.141 (0.94-1.39) | 0.957 |
| fixed 4-page warm-up | deterministic, not exact | 5 | 12.04 | 1.131 (0.93-1.37) | 0.958 |
| fixed 2-page warm-up | deterministic, not exact | 3 | 12.13 | 1.123 (0.93-1.36) | 0.957 |
| fixed 1-page warm-up | deterministic, not exact | 2 | 12.61 | 1.080 (0.88-1.33) | 0.953 |
| page-restarted (page-local) | exact | 1 + history | 13.61 | 1.000 (1.00-1.00) | 0.950 |
