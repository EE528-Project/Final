# X117b: pick answers on SM16 OBS data - page-local vs fixed-start warm-up vs stream (2026-12-03, confirmatory)

X117b data (2015-01-27T00:00:00 + 7 days; G10D, G02D, FS13D, FS09D). Query: ComCat M >= Mq within 200 km, window tp +- 60 s, answer = first trigger in the window (one entry). Mq = 1.0 (smallest 0.1 step with <= 9 queried events/day at every station, from the catalog only).

Pre-deployment daily list theta0: stream D2p D2p(Tb=512,Ts=512), k = 26.5, chosen on SM16 (all SM16 stations <= 9/day; SM16 mean recall 0.344, max 8.6/day).

| station | queried truth events | theta0 daily list recall | theta0 candidates/day on X116b | targeted R2w | targeted GLs | targeted D2p | R2w entries/day |
|---|---|---|---|---|---|---|---|
| G10D | 16 | 0.12 | 4.6 | 0.81 | 0.81 | 0.81 | 3.4 |
| G02D | 5 | 0.60 | 0.6 | 1.00 | 0.80 | 1.00 | 1.6 |
| FS13D | 30 | 0.40 | 7.4 | 0.83 | 0.90 | 0.90 | 5.9 |
| FS09D | 32 | 0.25 | 8.6 | 0.81 | 0.84 | 0.84 | 6.3 |
| mean | 83 | 0.344 | 5.3 | 0.865 | 0.839 | 0.889 | 4.3 |

Held-out choices (R2w): G10D: R2w(Tb=128,Ts=2048) k=4.75; G02D: R2w(Tb=128,Ts=2048) k=4.75; FS13D: R2w(Tb=128,Ts=2048) k=3.75; FS09D: R2w(Tb=32,Ts=2048) k=4.0
Held-out choices (GLs): G10D: GLs(Tb=512,Ts=2048) k=6.5; G02D: GLs(Tb=128,Ts=2048) k=7.0; FS13D: GLs(Tb=512,Ts=2048) k=6.5; FS09D: GLs(Tb=128,Ts=2048) k=5.0
Pages read per query: R2w 4 (window pages only); GLs 4 + L* (L* = 3, 3, 3, 3); D2p: whole log from the start.

theta0 here was chosen on these SM16 stations (in-sample): report only.

Event-weighted recall: D2p 0.867, R2w 0.831, GLs 0.855; page-local misses: 14 (answered but wrong 14, no answer 0)

## Decisions (fixed before computing)

- feasible: queried truth 83, stations with >= 3: 4
- U1 (GLs - D2p >= -0.02): -0.050 -> **not supported**
- U2 (R2w - D2p <= -0.03): -0.024 -> **not supported**
- U3 (GLs event-weighted >= 0.90): 0.855 -> **not supported**
- **Overall: not supported**
