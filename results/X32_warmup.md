# X32: warm-up pages L for the running-mean configurations of the accuracy comparison (2026-11-30)

Page-scoped events, 15-sample FIR history; reference = answer over the first min(64, pages) pages; one trial per group (74); knob 2.25 (most chosen in the per-signal rho <= 2 selection). Folds = how often the structure was chosen there (of 74).

| structure | folds | w=2 | w=4 | w=8 | w=16 | w=32 | L for 99 % | L for 100 % |
|---|---|---|---|---|---|---|---|---|
| D2(Tb=32,Ts=512) | 40 | 100.0 % | 100.0 % | 100.0 % | 100.0 % | 100.0 % | 2 | 4 |
| D2(Tb=32,Ts=2048) | 9 | 85.2 % | 96.9 % | 99.9 % | 100.0 % | 100.0 % | 8 | 16 |
| D2(Tb=32,Ts=8192) | 3 | 51.0 % | 62.3 % | 80.4 % | 95.5 % | 99.8 % | 32 | >32 |
| D2(Tb=128,Ts=512) | 0 | 100.0 % | 100.0 % | 100.0 % | 100.0 % | 100.0 % | 2 | 4 |
| D2(Tb=128,Ts=2048) | 0 | 84.7 % | 97.1 % | 99.9 % | 100.0 % | 100.0 % | 8 | 16 |
| D2(Tb=128,Ts=8192) | 12 | 49.9 % | 61.8 % | 80.3 % | 97.4 % | 100.0 % | 32 | >32 |
| D2(Tb=512,Ts=512) | 3 | 100.0 % | 100.0 % | 100.0 % | 100.0 % | 100.0 % | 2 | 2 |
| D2(Tb=512,Ts=2048) | 1 | 84.6 % | 97.9 % | 100.0 % | 100.0 % | 100.0 % | 8 | 16 |
| D2(Tb=512,Ts=8192) | 6 | 49.8 % | 60.8 % | 79.6 % | 96.8 % | 100.0 % | 32 | >32 |
