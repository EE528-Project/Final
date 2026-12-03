# X117: catalog-targeted re-query vs a pre-deployment daily list at the SBD share (2026-12-03, confirmatory)

X116b data (2013-05-03T00:00:00 + 21 days; G10B, FS20B, FS01B, FS05B). Query: ComCat M >= Mq within 200 km, window tp +- 60 s, answer = first trigger in the window (one entry). Mq = 1.0 (smallest 0.1 step with <= 9 queried events/day at every station, from the catalog only).

Pre-deployment daily list theta0: stream D2p D2p(Tb=512,Ts=512), k = 26.5, chosen on SM16 (all SM16 stations <= 9/day; SM16 mean recall 0.344, max 8.6/day).

| station | queried truth events | theta0 daily list recall | theta0 candidates/day on X116b | targeted R2w | targeted GLs | targeted D2p | R2w entries/day |
|---|---|---|---|---|---|---|---|
| G10B | 15 | 0.20 | 1.5 | 0.80 | 0.87 | 0.87 | 1.4 |
| FS20B | 3 | 0.33 | 0.4 | 0.00 | 1.00 | 1.00 | 2.6 |
| FS01B | 7 | 0.71 | 0.4 | 1.00 | 1.00 | 1.00 | 1.2 |
| FS05B | 20 | 0.20 | 1.7 | 0.95 | 0.95 | 0.95 | 1.2 |
| mean | 45 | 0.362 | 1.0 | 0.688 | 0.954 | 0.954 | 1.6 |

Held-out choices (R2w): G10B: R2w(Tb=128,Ts=2048) k=3.5; FS20B: R2w(Tb=128,Ts=512) k=3.0; FS01B: R2w(Tb=32,Ts=2048) k=4.0; FS05B: R2w(Tb=32,Ts=2048) k=4.0
Held-out choices (GLs): G10B: GLs(Tb=512,Ts=2048) k=3.5; FS20B: GLs(Tb=128,Ts=8192) k=5.5; FS01B: GLs(Tb=128,Ts=8192) k=5.5; FS05B: GLs(Tb=128,Ts=8192) k=5.5
Pages read per query: R2w 4 (window pages only); GLs 4 + L* (L* = 3, 12, 12, 12); D2p: whole log from the start.

## Decisions (fixed before computing)

- feasible: queried truth 45, stations with >= 3: 4
- T1a (targeted R2w recall >= 0.90): 0.688 -> **not supported**
- T1b (targeted R2w - theta0 daily >= +0.10): +0.326 -> **supported**
- T2 (targeted R2w - targeted D2p >= -0.05): -0.267 -> **not supported**
- report: GLs - D2p +0.000
- **Overall: not supported**

## Reading (added after the result)

- Event-weighted (45 queried truth events): theta0 daily list 13/45 = 0.29 (station mean 0.36 of 0.20, 0.33, 0.71, 0.20), targeted R2w 38/45 = 0.84, GLs 42/45 = 0.93, D2p 42/45 = 0.93.
- Page-local misses (7): 6 are answered but wrong - the first trigger in the window falls before the event window, while a trigger
  inside the event window also exists. Four are noise triggers 35-48 s before the predicted P, two are ~4 s before it (possibly true
  onsets earlier than the 6 km/s prediction; the truth window was fixed, so they count as misses). None sit at page starts
  (share of R2w triggers in the first 5 % of a page: 0.046-0.06).
- So the loss comes from the answer type (first trigger in a short window, a pick), not from missing the event; the fixed-start
  warm-up gives the stream's answer on every queried event (GLs = D2p, 0.954).
