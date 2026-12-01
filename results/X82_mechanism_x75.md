# X82: mechanism outside BirdVox, call-located vs random masking on the X75 loss units (2026-12-01, confirmatory, conditional)

Units: CINMS-B_18, DCPP-A_01, MB01_02; D2p-found calls: 673 (of 1211 labelled). Configurations (Tb, Ts, k): CINMS-B_18 (32, 8192, 4.75); DCPP-A_01 (32, 8192, 4.5); MB01_02 (128, 8192, 3.25)

| unit | calls | PL | M (call mask) | Mr (random mask) | L2 |
|---|---|---|---|---|---|
| CINMS-B_18 | 398 | 0.676 | 0.186 | 0.611 | 0.166 |
| DCPP-A_01 | 178 | 0.803 | 0.433 | 0.697 | 0.292 |
| MB01_02 | 97 | 0.206 | 0.010 | 0.113 | 0.000 |

**K1′:** miss(Mr) − miss(M) pooled = +0.336 (segment bootstrap 95 % +0.295 to +0.376); M < Mr in all units: True -> **supported: the loss on these battery-recorder units is caused by the events in the page statistics**
K2′ (report): miss(Mr) − miss(PL) = -0.080 -> not within 0.05
