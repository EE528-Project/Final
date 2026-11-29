# X28 (b): accelerator RUNNING mode in full-SoC RTL simulation (evaluation trials, 2026-11-30)

One trial per (signal, group); first min(63, pages) pages; knobs cycle over Tb 32/128/512, Ts 512/2048/8192, k 2.5/4/5.5 (02-algorithm 3.6).

- trials: 74, PASS 74
- whole request bit-exact with the reference model: **74 / 74** trials (23,251 events)
- pages where the one-page request (history read) equals the whole request: **4,606 / 4,606**

| signal | trials | pages | events | bit-exact trials | pages agree |
|---|---|---|---|---|---|
| ECG | 41 | 2583 | 20699 | 41 | 2583 |
| NSTDB-ECG | 2 | 126 | 943 | 2 | 126 |
| Noise+inj | 3 | 189 | 90 | 3 | 189 |
| EEG+inj | 2 | 126 | 134 | 2 | 126 |
| Seismic+inj | 6 | 322 | 47 | 6 | 322 |
| Audio+inj | 16 | 1008 | 1264 | 16 | 1008 |
| Vib+inj | 4 | 252 | 74 | 4 | 252 |
