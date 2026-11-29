# X28 (b): board RUNNING mode on evaluation trials (one per group, 2026-11-30)

Arty A7-100T, page-local datapath with the RUNNING mode (02-algorithm 3.6); knobs cycle over Tb 32/128/512, Ts 512/2048/8192, k 2.5/4/5.5.

- trials: 74; whole request bit-exact with the reference model: 74 / 74 (23,624 events)
- pages where the one-page request (history read) equals the whole request: **4,678 / 4,678**

| signal | trials | pages | events | bit-exact trials | pages agree |
|---|---|---|---|---|---|
| ECG | 41 | 2624 | 21024 | 41 | 2624 |
| NSTDB-ECG | 2 | 128 | 957 | 2 | 128 |
| Noise+inj | 3 | 192 | 93 | 3 | 192 |
| EEG+inj | 2 | 128 | 137 | 2 | 128 |
| Seismic+inj | 6 | 326 | 48 | 6 | 326 |
| Audio+inj | 16 | 1024 | 1287 | 16 | 1024 |
| Vib+inj | 4 | 256 | 78 | 4 | 256 |
