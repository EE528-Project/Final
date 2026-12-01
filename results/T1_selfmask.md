# T1: numerical checks of the start-state propositions (synthetic, 2026-12-01, revised after J7)

## (a) Self-masking share: first share (0.01 grid) at which no sample of a burst 10^4 x noise exceeds the threshold
Tone with 8 samples per cycle (kappa = 0.604); predicted sufficient share rho*(n) = 1 / (k C kappa (1 - 1/Ts)^n) at the event's first sample n_on (lower value) and last sample n_e (upper value, sufficient for every sample); Tb = 128.

| k | Ts | onset | predicted rho* at n_on (sufficient at n_e) | PL | BW | L1 | L2 | SF |
|---|---|---|---|---|---|---|---|---|
| 2 | 8192 | 100 | 0.669 (0.83) | 0.67 | 0.66 | - | - | - |
| 2 | 2048 | 100 | 0.694 (none <= 1) | 0.69 | 0.64 | - | - | - |
| 2 | 2048 | 600 | 0.886 (none <= 1) | - | - | - | - | - |
| 2 | 512 | 100 | 0.804 (none <= 1) | 0.80 | 0.72 | - | - | - |
| 2 | 512 | 600 | 2.136 (none <= 1) | - | - | - | - | - |
| 3 | 8192 | 100 | 0.446 (0.51) | 0.44 | 0.44 | - | - | - |
| 3 | 2048 | 100 | 0.463 (none <= 1) | 0.46 | 0.40 | - | - | - |
| 3 | 2048 | 600 | 0.591 (none <= 1) | 0.59 | 0.64 | - | - | - |
| 3 | 512 | 100 | 0.536 (none <= 1) | 0.53 | 0.25 | - | - | - |
| 3 | 512 | 600 | 1.424 (none <= 1) | - | - | - | - | - |
| 4 | 8192 | 100 | 0.335 (0.37) | 0.33 | 0.33 | - | - | - |
| 4 | 2048 | 100 | 0.347 (0.7) | 0.35 | 0.29 | - | - | - |
| 4 | 2048 | 600 | 0.443 (none <= 1) | 0.44 | 0.45 | - | - | - |
| 4 | 512 | 100 | 0.402 (none <= 1) | 0.40 | 0.16 | - | - | - |
| 4 | 512 | 600 | 1.068 (none <= 1) | - | - | - | - | - |

Other shapes (k = 3, Ts = 8192, onset 100): first page-local miss vs rho*(n_on) with the shape's own kappa (mean |g| over the event)
- slow tone (32 samples per cycle): kappa 0.634, rho*(n_on) 0.424, first miss 0.41
- chirp (4 to 32 samples per cycle): kappa 0.637, rho*(n_on) 0.423, first miss 0.42
- Hann-windowed tone (window over the event): first miss 0.88 (kappa there 0.302, rho*(n_on) 0.893)

Unipolar event (|tone|, same kappa), Ts = 8192, onset 100: first miss k = 2: PL 0.43, SF None; k = 3: PL 0.26, SF None; k = 4: PL 0.19, SF None.

## (b) Where lookback and the stateful detector are not safe (k = 3, Tb = 128, Ts = 8192; mean over 20 draws)
Fraction of the test burst's samples above threshold.

| case | SF | PL | BW | L1 | L2 |
|---|---|---|---|---|---|
| test burst only (share 0.05, 128 x) in page j | 0.38 | 0.38 | 0.38 | 0.38 | 0.38 |
| + masker in page j-1 (share 0.45, 300 x) | 0.38 | 0.38 | 0.38 | 0.00 | 0.38 |
| + masker in page j-2 (share 0.45, 300 x) | 0.38 | 0.38 | 0.38 | 0.38 | 0.00 |
| weaker test burst (16 x) + masker in page j-1 (30 x) | 0.38 | 0.38 | 0.38 | 0.00 | 0.38 |
| event 10^4 x spanning pages j-1 and j (page-j part) | 0.38 | 0.00 | 0.00 | 0.00 | 0.38 |

## (c) Contraction of the scale error after L pages vs the bound (median and maximum of measured / bound over 200 draws)

| Tb | Ts | L | median ratio | max ratio (must be <= 1) |
|---|---|---|---|---|
| 128 | 2048 | 1 | 0.725 | 0.999 |
| 128 | 2048 | 2 | 0.754 | 0.992 |
| 1024 | 2048 | 1 | 0.433 | 0.914 |
| 1024 | 2048 | 2 | 0.383 | 0.962 |
| 4096 | 8192 | 1 | 0.387 | 0.986 |
| 4096 | 8192 | 2 | 0.320 | 0.989 |
