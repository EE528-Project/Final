# X99b: X99 on the hardware-feasible grid (Ts <= 32,768; Ts = 65,536 removed) - extended Ts grid, converged reference, block normalization, fixed threshold, L sweep (2026-12-02)

BirdVox, 150 trials per unit of 128 pages (two adjacent unused 64-page segments), scored on pages 96-127 (32 pages) after a 96-page warm-up. Structures Tb 32/128 x Ts 512 ... 65,536. Metric (a): structure chosen on the other units, operating point read from the unit's own recall-bytes envelope at exactly 10 x the true-event bytes (per-unit oracle threshold). Metric (b): structure and knob chosen on the other units at rho <= 10 (threshold transferred).

Calls scored per unit: 01: 35, 02: 41, 03: 84, 05: 53, 07: 59, 10: 155.

| detector | (a) recall per unit | (a) mean | (a) diff to REF (95 % t), p | (b) mean | (b) diff to REF (95 % t) |
|---|---|---|---|---|---|
| stateful, 96-page warm-up (reference) | 0.27, 0.23, 0.51, 0.44, 0.30, 0.59 | 0.388 | - | 0.353 | - |
| page-local | 0.16, 0.16, 0.33, 0.29, 0.17, 0.44 | 0.259 | -0.129 (-0.172 to -0.086), p = 0.031 | 0.168 | -0.185 (-0.282 to -0.088) |
| aligned 2-page block | 0.18, 0.20, 0.38, 0.37, 0.19, 0.55 | 0.312 | -0.076 (-0.121 to -0.032), p = 0.031 | 0.234 | -0.119 (-0.210 to -0.028) |
| aligned 4-page block | 0.21, 0.22, 0.45, 0.43, 0.25, 0.61 | 0.362 | -0.026 (-0.060 to +0.008), p = 0.156 | 0.280 | -0.073 (-0.170 to +0.024) |
| lookback L = 1 | 0.24, 0.15, 0.49, 0.40, 0.23, 0.63 | 0.356 | -0.032 (-0.079 to +0.014), p = 0.156 | 0.295 | -0.057 (-0.099 to -0.016) |
| lookback L = 2 | 0.25, 0.20, 0.53, 0.47, 0.34, 0.64 | 0.404 | +0.016 (-0.020 to +0.052), p = 0.312 | 0.335 | -0.018 (-0.048 to +0.013) |
| lookback L = 4 | 0.24, 0.21, 0.50, 0.45, 0.30, 0.59 | 0.381 | -0.007 (-0.021 to +0.007), p = 0.250 | 0.348 | -0.005 (-0.057 to +0.048) |
| lookback L = 8 | 0.24, 0.22, 0.51, 0.46, 0.30, 0.61 | 0.391 | +0.003 (-0.015 to +0.021), p = 0.688 | 0.359 | +0.006 (-0.034 to +0.046) |
| fixed threshold (per-unit noise level) | 0.01, 0.01, 0.14, 0.05, 0.09, 0.57 | 0.146 | -0.242 (-0.386 to -0.099), p = 0.031 | nan | +nan (+nan to +nan) |

Structures chosen under (a), per unit: REF: REF(Tb=32,Ts=8192), REF(Tb=32,Ts=8192), REF(Tb=32,Ts=8192), REF(Tb=32,Ts=8192), REF(Tb=32,Ts=8192), REF(Tb=32,Ts=8192); R2w: R2w(Tb=128,Ts=8192), R2w(Tb=128,Ts=8192), R2w(Tb=128,Ts=8192), R2w(Tb=128,Ts=8192), R2w(Tb=128,Ts=8192), R2w(Tb=128,Ts=8192); B2: B2(Tb=128,Ts=8192), B2(Tb=128,Ts=8192), B2(Tb=128,Ts=8192), B2(Tb=128,Ts=8192), B2(Tb=128,Ts=8192), B2(Tb=128,Ts=8192); B4: B4(Tb=128,Ts=8192), B4(Tb=128,Ts=8192), B4(Tb=128,Ts=8192), B4(Tb=128,Ts=8192), B4(Tb=128,Ts=8192), B4(Tb=128,Ts=8192); G1: G1(Tb=128,Ts=32768), G1(Tb=128,Ts=32768), G1(Tb=128,Ts=32768), G1(Tb=32,Ts=32768), G1(Tb=32,Ts=32768), G1(Tb=128,Ts=32768); G2: G2(Tb=128,Ts=8192), G2(Tb=128,Ts=32768), G2(Tb=128,Ts=8192), G2(Tb=128,Ts=32768), G2(Tb=128,Ts=32768), G2(Tb=128,Ts=32768); G4: G4(Tb=32,Ts=8192), G4(Tb=128,Ts=8192), G4(Tb=32,Ts=8192), G4(Tb=32,Ts=8192), G4(Tb=32,Ts=8192), G4(Tb=128,Ts=8192); G8: G8(Tb=32,Ts=8192), G8(Tb=32,Ts=8192), G8(Tb=32,Ts=8192), G8(Tb=32,Ts=8192), G8(Tb=32,Ts=8192), G8(Tb=32,Ts=8192)

Share of selections with Ts >= 32,768: 10 of 48.

## Judgement (fixed in SPEC/experiments.md X99; metric (a))

- T1 page-local - REF: -0.129 (-0.172 to -0.086), p = 0.031 -> **loss confirmed (extended grid, converged reference)**
- T3 4-page block - lookback L = 2: -0.042 (-0.086 to +0.002), p = 0.062 -> **inconclusive**
- T4 fixed threshold - REF: -0.242 (-0.386 to -0.099), p = 0.031 -> **adaptive threshold needed**
- L sweep (a) vs REF: L = 1 -0.032, L = 2 +0.016, L = 4 -0.007, L = 8 +0.003
