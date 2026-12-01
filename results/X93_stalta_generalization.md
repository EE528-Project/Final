# X93: recursive STA/LTA - page-local loss, lookback recovery, synthetic self-masking (2026-12-02)

X55's 360 segments (BirdVox, six units; same dataset: a generalization across detectors, not across data), same front-end, +-1,200-sample matching, 1,200-sample merging, scoring from page 16, held-out knob at a budget of 10 x the true-event bytes. Structures Tb in (32, 128), Ta in (8, 32), Ts in (512, 2048, 8192); k in 1.25..8.0 (20, geometric).

| detector | held-out recall per unit | mean | difference to stateful (95 % t) |
|---|---|---|---|
| stateful recursive STA/LTA | 0.62, 0.42, 0.49, 0.55, 0.31, 0.73 | 0.520 | - |
| page-local (L = 0) | 0.00, 0.25, 0.20, 0.36, 0.09, 0.13 | 0.173 | -0.347 (-0.563 to -0.131) |
| lookback L = 2 | 0.15, 0.47, 0.34, 0.64, 0.30, 0.49 | 0.398 | -0.122 (-0.342 to +0.099) |

Selected structures (held-out, per unit): S2: S2(Tb=128,Ta=32,Ts=2048), S2(Tb=32,Ta=32,Ts=2048), S2(Tb=32,Ta=8,Ts=2048), S2(Tb=32,Ta=8,Ts=8192); S2w: S2w(Tb=128,Ta=32,Ts=2048), S2w(Tb=128,Ta=8,Ts=8192), S2w(Tb=32,Ta=8,Ts=2048); SG2: SG2(Tb=128,Ta=8,Ts=8192), SG2(Tb=32,Ta=32,Ts=8192)

## Judgement (fixed in SPEC/experiments.md X93)

- feasibility (stateful mean recall >= 0.3): **feasible** (0.520)
- G-1 page-local cost: -0.347 (-0.563 to -0.131) -> **cost confirmed**
- G-2 lookback L = 2: -0.122 (-0.342 to +0.099) -> **equivalence not shown**

## Synthetic check (generalized Proposition 3; page-local, Tb = 128, Ta = 32, kappa = 0.604)

| k | Ts | onset | predicted rho* | first missed share | agrees |
|---|---|---|---|---|---|
| 2 | 2048 | 100 | 0.869 | 0.49 | no |
| 2 | 2048 | 600 | 1.110 | 0.625 | no |
| 2 | 8192 | 100 | 0.838 | 0.5 | no |
| 2 | 8192 | 600 | 0.891 | 0.53 | no |
| 3 | 2048 | 100 | 0.579 | 0.305 | no |
| 3 | 2048 | 600 | 0.740 | 0.39 | no |
| 3 | 8192 | 100 | 0.559 | 0.325 | no |
| 3 | 8192 | 600 | 0.594 | 0.345 | no |
| 4 | 2048 | 100 | 0.435 | 0.215 | no |
| 4 | 2048 | 600 | 0.555 | 0.275 | no |
| 4 | 8192 | 100 | 0.419 | 0.24 | no |
| 4 | 8192 | 600 | 0.445 | 0.255 | no |

Agreement in 0 of 12 combinations (prediction: at least 10).
