# SM13 smoke: SoundTrap ST500 pipeline, MB01_02 (blue B call) and SB01_01 (cod) (2026-12-01, D2p only)

| unit | hours | labels in file spans / expected | max overlap of consecutive files (s; negative = gap) | calls A / B | D2p held-out recall | checks |
|---|---|---|---|---|---|---|
| MB01_02 | 6.0 | 122 / 122 | 0.0 | 21 / 77 | 0.931 | pass |
| SB01_01 | 12.0 | 84 / 84 | -1533431.8 | 33 / 28 | 0.790 | pass |

**Go/no-go (fixed before the audio was downloaded): GO** (decode and time stamps consistent, >= 95 % of the expected calls inside the files, >= 10 calls per half). Page-local and the other detectors were not computed; both units stay in X75.
