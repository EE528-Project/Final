# X68: fin whale 20 Hz pulses, negative control on six further days (2026-12-01, confirmatory)

492 segments; metric: R1b (held-out knob, interpolated) at 3x against D2p.

| detector | recall (mean) | minus D2p (95 % t; sign-flip p) |
|---|---|---|
| D2p | 0.297 | +0.000 (+0.000 to +0.000; p = 1.000) |
| D2 | 0.266 | -0.031 (-0.047 to -0.016; p = 0.031) |
| R2w | 0.293 | -0.004 (-0.007 to -0.001; p = 0.062) |
| G1 | 0.297 | -0.000 (-0.000 to -0.000; p = 0.031) |
| G2 | 0.297 | +0.000 (-0.000 to +0.000; p = 0.906) |
| Sp | 0.280 | -0.017 (-0.025 to -0.009; p = 0.031) |

## Decisions (fixed before running)

- Feasibility (D2p mean >= 0.3): 0.297
- F1: page-local minus D2p -0.004 (-0.007 to -0.001) -> **not testable**
- F2: L = 1 equivalent, L = 2 equivalent

Per day (D2p / R2w / G2): 20090329: 0.303 / 0.303 / 0.303; 20090330: 0.283 / 0.278 / 0.283; 20090331: 0.298 / 0.291 / 0.298; 20090401: 0.281 / 0.277 / 0.281; 20090402: 0.282 / 0.276 / 0.282; 20090403: 0.338 / 0.335 / 0.338
