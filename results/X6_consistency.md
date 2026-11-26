# X6 one-page vs whole-log consistency (fraction of pages with identical events; trial -> group -> signal mean)

fir_hist = 1: the query also reads the 15 samples before it so the shared 16-tap filter starts warm (30 bytes);
w = detector warm-up pages read before the queried page.

| detector | structure, knob | w=0 | w=1 | w=2 | w=0 + FIR hist | w=1 + FIR hist | w=2 + FIR hist |
|---|---|---|---|---|---|---|---|
| D1 | D1, 4.5 | 61.8 % | 71.4 % | 70.7 % | 69.7 % | 69.7 % | 68.8 % |
| D2 | D2(Tb=32,Ts=512), 4.0 | 65.4 % | 98.7 % | 99.3 % | 83.6 % | 98.9 % | 99.3 % |
| D3 | D3(sta=32,lta=4096), 7.5 | 43.3 % | 73.9 % | 98.9 % | 46.5 % | 81.5 % | 99.1 % |
| D4 | D4(Wm=512), 5.0 | 71.8 % | 96.1 % | 96.1 % | 92.1 % | 96.1 % | 96.1 % |
| D5 | D5(R=1024,G=16), 3.5 | 74.0 % | 92.8 % | 92.9 % | 87.7 % | 92.8 % | 92.9 % |
| D6 | D6(R=64,G=16), 5.25 | 73.8 % | 96.4 % | 96.4 % | 92.8 % | 96.4 % | 96.4 % |
| P | P, 4.0 | 80.7 % | 99.3 % | 99.3 % | 98.8 % | 99.3 % | 99.3 % |
| A1 | A1, 5.5 | 77.0 % | 99.0 % | 99.0 % | 97.8 % | 99.0 % | 99.0 % |
| A2 | A2, 4.0 | 72.9 % | 94.5 % | 94.5 % | 89.6 % | 94.5 % | 94.5 % |
