# X6b one-page vs whole-log consistency, page-scoped events (trial -> group -> signal mean)

Events are extracted within each page on both sides (as the hardware does). Same front-end for all detectors.
w = detector warm-up pages read before the queried page; FIR hist = 15 samples before the query.

| detector | structure, knob | w=0 | w=1 | w=2 | w=0 + FIR hist | w=1 + FIR hist | w=2 + FIR hist | worst trial (w=0 + FIR) |
|---|---|---|---|---|---|---|---|---|
| D1 | D1, 4.5 | 61.6 % | 71.5 % | 70.8 % | 69.8 % | 69.7 % | 68.9 % | 1.6 % |
| D2 | D2(Tb=32,Ts=512), 4.0 | 65.6 % | 99.4 % | 100.0 % | 84.7 % | 99.6 % | 100.0 % | 43.8 % |
| D3 | D3(sta=32,lta=4096), 7.5 | 30.3 % | 55.0 % | 97.8 % | 28.2 % | 60.5 % | 99.3 % | 1.6 % |
| D4 | D4(Wm=512), 5.0 | 72.1 % | 97.1 % | 97.1 % | 94.2 % | 97.1 % | 97.1 % | 68.8 % |
| D5 | D5(R=1024,G=16), 3.5 | 74.0 % | 93.2 % | 93.2 % | 88.3 % | 93.2 % | 93.2 % | 54.7 % |
| D6 | D6(R=64,G=16), 5.25 | 73.8 % | 96.9 % | 96.9 % | 93.8 % | 96.9 % | 96.9 % | 68.8 % |
| P | P, 4.0 | 81.0 % | 100.0 % | 100.0 % | 100.0 % | 100.0 % | 100.0 % | 100.0 % |
| A1 | A1, 5.5 | 77.5 % | 100.0 % | 100.0 % | 100.0 % | 100.0 % | 100.0 % | 100.0 % |
| A2 | A2, 4.0 | 73.2 % | 95.2 % | 95.2 % | 90.7 % | 95.2 % | 95.2 % | 54.7 % |
