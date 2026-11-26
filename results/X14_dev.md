# X14 development on X13 data (dev set only)

Recall at a telemetry budget (picks/h, knob chosen on the 6-h probe). S = STA/LTA at the same budget.

## CLC (truth 1474)

| budget /h | variant | scheme | S rec (small) | R rec (small) | R before probe | F before probe | R on S-missed | R det/h |
|---|---|---|---|---|---|---|---|---|
| 30 | amp-snr | template | 0.332 (0.203) | 0.337 (0.225) | 0.335 | 0.318 | 0.109 | 65 |
| 30 | amp-snr | union | 0.332 (0.203) | 0.405 (0.264) | 0.402 | 0.318 | 0.109 | 73 |
| 30 | cc-snr | template | 0.332 (0.203) | 0.035 (0.026) | 0.025 | 0.318 | 0.038 | 11 |
| 30 | cc-snr | union | 0.332 (0.203) | 0.345 (0.211) | 0.332 | 0.318 | 0.018 | 41 |
| 30 | cc-div | template | 0.332 (0.203) | 0.037 (0.028) | 0.031 | 0.318 | 0.041 | 13 |
| 30 | cc-div | union | 0.332 (0.203) | 0.349 (0.211) | 0.332 | 0.318 | 0.024 | 42 |
| 60 | amp-snr | template | 0.332 (0.203) | 0.337 (0.225) | 0.335 | 0.318 | 0.109 | 65 |
| 60 | amp-snr | union | 0.332 (0.203) | 0.405 (0.264) | 0.402 | 0.318 | 0.109 | 73 |
| 60 | cc-snr | template | 0.332 (0.203) | 0.094 (0.083) | 0.084 | 0.318 | 0.085 | 26 |
| 60 | cc-snr | union | 0.332 (0.203) | 0.358 (0.223) | 0.335 | 0.318 | 0.038 | 45 |
| 60 | cc-div | template | 0.332 (0.203) | 0.119 (0.107) | 0.098 | 0.318 | 0.111 | 38 |
| 60 | cc-div | union | 0.332 (0.203) | 0.360 (0.224) | 0.338 | 0.318 | 0.041 | 47 |
| 120 | amp-snr | template | 0.419 (0.294) | 0.337 (0.225) | 0.335 | 0.405 | 0.085 | 65 |
| 120 | amp-snr | union | 0.419 (0.294) | 0.405 (0.264) | 0.402 | 0.405 | 0.085 | 73 |
| 120 | cc-snr | template | 0.419 (0.294) | 0.094 (0.083) | 0.084 | 0.405 | 0.082 | 26 |
| 120 | cc-snr | union | 0.419 (0.294) | 0.389 (0.262) | 0.360 | 0.405 | 0.085 | 59 |
| 120 | cc-div | template | 0.419 (0.294) | 0.119 (0.107) | 0.098 | 0.405 | 0.103 | 38 |
| 120 | cc-div | union | 0.419 (0.294) | 0.406 (0.279) | 0.374 | 0.405 | 0.106 | 70 |
| 240 | amp-snr | template | 0.529 (0.438) | 0.471 (0.369) | 0.483 | 0.539 | 0.174 | 115 |
| 240 | amp-snr | union | 0.529 (0.438) | 0.468 (0.334) | 0.464 | 0.539 | 0.089 | 96 |
| 240 | cc-snr | template | 0.529 (0.438) | 0.313 (0.317) | 0.296 | 0.539 | 0.231 | 89 |
| 240 | cc-snr | union | 0.529 (0.438) | 0.466 (0.345) | 0.441 | 0.539 | 0.097 | 83 |
| 240 | cc-div | template | 0.529 (0.438) | 0.119 (0.107) | 0.098 | 0.539 | 0.095 | 38 |
| 240 | cc-div | union | 0.529 (0.438) | 0.478 (0.354) | 0.450 | 0.539 | 0.124 | 93 |

## JRC2 (truth 2564)

| budget /h | variant | scheme | S rec (small) | R rec (small) | R before probe | F before probe | R on S-missed | R det/h |
|---|---|---|---|---|---|---|---|---|
| 30 | amp-snr | template | 0.347 (0.197) | 0.270 (0.155) | 0.263 | 0.314 | 0.067 | 120 |
| 30 | amp-snr | union | 0.347 (0.197) | 0.391 (0.232) | 0.365 | 0.314 | 0.068 | 145 |
| 30 | cc-snr | template | 0.347 (0.197) | 0.050 (0.032) | 0.046 | 0.314 | 0.030 | 24 |
| 30 | cc-snr | union | 0.347 (0.197) | 0.358 (0.205) | 0.327 | 0.314 | 0.017 | 75 |
| 30 | cc-div | template | 0.347 (0.197) | 0.051 (0.032) | 0.071 | 0.314 | 0.027 | 24 |
| 30 | cc-div | union | 0.347 (0.197) | 0.349 (0.199) | 0.324 | 0.314 | 0.005 | 69 |
| 60 | amp-snr | template | 0.347 (0.197) | 0.270 (0.155) | 0.263 | 0.314 | 0.067 | 120 |
| 60 | amp-snr | union | 0.347 (0.197) | 0.391 (0.232) | 0.365 | 0.314 | 0.068 | 145 |
| 60 | cc-snr | template | 0.347 (0.197) | 0.146 (0.116) | 0.130 | 0.314 | 0.105 | 81 |
| 60 | cc-snr | union | 0.347 (0.197) | 0.366 (0.213) | 0.332 | 0.314 | 0.030 | 88 |
| 60 | cc-div | template | 0.347 (0.197) | 0.051 (0.032) | 0.071 | 0.314 | 0.027 | 24 |
| 60 | cc-div | union | 0.347 (0.197) | 0.364 (0.212) | 0.342 | 0.314 | 0.027 | 87 |
| 120 | amp-snr | template | 0.438 (0.297) | 0.270 (0.155) | 0.263 | 0.406 | 0.055 | 120 |
| 120 | amp-snr | union | 0.438 (0.297) | 0.391 (0.232) | 0.365 | 0.406 | 0.060 | 145 |
| 120 | cc-snr | template | 0.438 (0.297) | 0.146 (0.116) | 0.130 | 0.406 | 0.092 | 81 |
| 120 | cc-snr | union | 0.438 (0.297) | 0.415 (0.274) | 0.372 | 0.406 | 0.102 | 139 |
| 120 | cc-div | template | 0.438 (0.297) | 0.051 (0.032) | 0.071 | 0.406 | 0.023 | 24 |
| 120 | cc-div | union | 0.438 (0.297) | 0.364 (0.212) | 0.342 | 0.406 | 0.034 | 87 |
| 240 | amp-snr | template | 0.543 (0.438) | 0.370 (0.266) | 0.360 | 0.508 | 0.135 | 219 |
| 240 | amp-snr | union | 0.543 (0.438) | 0.469 (0.321) | 0.444 | 0.508 | 0.079 | 190 |
| 240 | cc-snr | template | 0.543 (0.438) | 0.146 (0.116) | 0.130 | 0.508 | 0.097 | 81 |
| 240 | cc-snr | union | 0.543 (0.438) | 0.489 (0.356) | 0.441 | 0.508 | 0.119 | 181 |
| 240 | cc-div | template | 0.543 (0.438) | 0.249 (0.214) | 0.245 | 0.508 | 0.170 | 192 |
| 240 | cc-div | union | 0.543 (0.438) | 0.450 (0.307) | 0.426 | 0.508 | 0.055 | 131 |

## TEH (truth 779)

| budget /h | variant | scheme | S rec (small) | R rec (small) | R before probe | F before probe | R on S-missed | R det/h |
|---|---|---|---|---|---|---|---|---|
| 30 | amp-snr | template | 0.295 (0.010) | 0.521 (0.270) | 0.488 | 0.208 | 0.368 | 94 |
| 30 | amp-snr | union | 0.295 (0.010) | 0.553 (0.270) | 0.512 | 0.208 | 0.370 | 112 |
| 30 | cc-snr | template | 0.295 (0.010) | 0.042 (0.059) | 0.096 | 0.208 | 0.042 | 9 |
| 30 | cc-snr | union | 0.295 (0.010) | 0.295 (0.034) | 0.232 | 0.208 | 0.015 | 36 |
| 30 | cc-div | template | 0.295 (0.010) | 0.041 (0.059) | 0.088 | 0.208 | 0.047 | 17 |
| 30 | cc-div | union | 0.295 (0.010) | 0.302 (0.034) | 0.248 | 0.208 | 0.024 | 39 |
| 60 | amp-snr | template | 0.316 (0.010) | 0.521 (0.270) | 0.488 | 0.232 | 0.358 | 94 |
| 60 | amp-snr | union | 0.316 (0.010) | 0.555 (0.270) | 0.512 | 0.232 | 0.358 | 114 |
| 60 | cc-snr | template | 0.316 (0.010) | 0.091 (0.142) | 0.168 | 0.232 | 0.107 | 22 |
| 60 | cc-snr | union | 0.316 (0.010) | 0.325 (0.069) | 0.296 | 0.232 | 0.041 | 43 |
| 60 | cc-div | template | 0.316 (0.010) | 0.107 (0.127) | 0.184 | 0.232 | 0.111 | 40 |
| 60 | cc-div | union | 0.316 (0.010) | 0.329 (0.069) | 0.288 | 0.232 | 0.049 | 51 |
| 120 | amp-snr | template | 0.395 (0.088) | 0.585 (0.338) | 0.592 | 0.312 | 0.395 | 118 |
| 120 | amp-snr | union | 0.395 (0.088) | 0.560 (0.265) | 0.528 | 0.312 | 0.314 | 127 |
| 120 | cc-snr | template | 0.395 (0.088) | 0.203 (0.279) | 0.296 | 0.312 | 0.214 | 55 |
| 120 | cc-snr | union | 0.395 (0.088) | 0.389 (0.152) | 0.368 | 0.312 | 0.113 | 70 |
| 120 | cc-div | template | 0.395 (0.088) | 0.107 (0.127) | 0.184 | 0.312 | 0.104 | 40 |
| 120 | cc-div | union | 0.395 (0.088) | 0.392 (0.137) | 0.384 | 0.312 | 0.108 | 89 |
| 240 | amp-snr | template | 0.443 (0.137) | 0.743 (0.534) | 0.704 | 0.368 | 0.608 | 233 |
| 240 | amp-snr | union | 0.443 (0.137) | 0.630 (0.368) | 0.648 | 0.368 | 0.373 | 216 |
| 240 | cc-snr | template | 0.443 (0.137) | 0.327 (0.392) | 0.488 | 0.368 | 0.325 | 127 |
| 240 | cc-snr | union | 0.443 (0.137) | 0.524 (0.348) | 0.504 | 0.368 | 0.214 | 173 |
| 240 | cc-div | template | 0.443 (0.137) | 0.231 (0.289) | 0.368 | 0.368 | 0.240 | 98 |
| 240 | cc-div | union | 0.443 (0.137) | 0.458 (0.206) | 0.440 | 0.368 | 0.113 | 159 |


## Development notes (dev set = X13 data; not a test)

- Normalized cross-correlation with a per-page MAD threshold (cc-snr, cc-div) did NOT help: on 16 samples at 20 Hz the CC series is noisy, and both variants under-detect (recall 0.04-0.49). Hypothesis F2 (amplitude-driven false detections) is rejected as the main failure; dropped.
- Diverse template selection did not help either (cc-div <= cc-snr); dropped.
- Telemetry-budget operating point works as intended (no degenerate knobs); keep.
- The amplitude template detector (X13 design, amp-snr) beats STA/LTA at the same budget only at the far, low-SNR station TEH (30 picks/h: recall 0.30 -> 0.52, small events 0.01 -> 0.27, before probe 0.21 -> 0.49). Near the source (CLC, JRC2) it is no better than STA/LTA.
- Conclusion for the design: keep the X13 detector + budget operating point; the claim must be limited to low-SNR nodes watching a repeating source region.
