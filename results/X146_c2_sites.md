# X146: C2 lookups on six BirdVox-full-night recorders (registered)

Host reference model (fixed point). J = one-to-one pairs (0.1 s) / union vs the streaming run, pooled over a recorder's lookups, Ts and k. D1 = share of lookups whose overlapping requests (start s, s+1) answer a shared page differently (continuous warm-up; the schedule is 0 by construction). Checkpoint grid: J = 1 and q + 1 reads by construction (not run).

| recorder | eps | lookups x settings | J schedule | J continuous | D1 continuous (k 3) | median reads cont. / sched. | max sched. - cont. - (s-1) |
|---|---|---|---|---|---|---|---|
| 01 | 0.005 | 120 | 0.9988 | 0.9983 | 0.017 | 16 / 17 | 0 |
| 01 | 0.05 | 120 | 0.9905 | 0.9975 | 0.117 | 13 / 14 | 0 |
| 02 | 0.005 | 120 | 1.0000 | 0.9987 | 0.033 | 17 / 18 | 0 |
| 02 | 0.05 | 120 | 0.9893 | 0.9944 | 0.083 | 14 / 14 | 0 |
| 03 | 0.005 | 120 | 0.9989 | 0.9997 | 0.000 | 16 / 18 | 0 |
| 03 | 0.05 | 120 | 0.9918 | 0.9915 | 0.167 | 13 / 14 | 0 |
| 05 | 0.005 | 120 | 0.9994 | 0.9988 | 0.017 | 16 / 17 | 0 |
| 05 | 0.05 | 120 | 0.9813 | 0.9941 | 0.133 | 13 / 14 | 0 |
| 07 | 0.005 | 120 | 0.9993 | 0.9993 | 0.000 | 16 / 17 | 0 |
| 07 | 0.05 | 120 | 0.9878 | 0.9928 | 0.117 | 13 / 14 | 0 |
| 10 | 0.005 | 120 | 1.0000 | 0.9997 | 0.017 | 16 / 18 | 0 |
| 10 | 0.05 | 120 | 0.9886 | 0.9962 | 0.133 | 13 / 14 | 0 |

## Decisions (fixed before computing)

- S3 gate (schedule reads - continuous reads <= s - 1 on every lookup): met
- S1 (eps 0.005: schedule J >= 0.99 on >= 5 of 6 recorders): 6 / 6 -> **supported**
- S2 (eps 0.05, k 3: continuous D1 > 0 on >= 4 of 6 recorders): 6 / 6 -> **supported**
