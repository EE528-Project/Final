# X25: board page agreement and bit-exactness on evaluation trials (one per group, 2026-11-30)

Arty A7-100T, page-local datapath, HW_ISP ROBUST k = 4.0 (K = 1283).

- trials: 74; whole request bit-exact with the reference model: 74 / 74
- pages where the one-page request (history read) equals the whole request: **4,678 / 4,678**

| signal | trials | pages | bit-exact trials | pages agree |
|---|---|---|---|---|
| ECG | 41 | 2624 | 41 | 2624 |
| NSTDB-ECG | 2 | 128 | 2 | 128 |
| Noise+inj | 3 | 192 | 3 | 192 |
| EEG+inj | 2 | 128 | 2 | 128 |
| Seismic+inj | 6 | 326 | 6 | 326 |
| Audio+inj | 16 | 1024 | 16 | 1024 |
| Vib+inj | 4 | 256 | 4 | 256 |
