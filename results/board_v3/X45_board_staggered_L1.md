# X45b: board RUNNING lookback L = 1 on the three-slot path (one trial per group, 2026-11-30)

Path: whole requests carry the history flag with npages > 1 and L <= 2, which the firmware (`run_hw`, commit f05d33a) sends to the three-slot path; one-page requests take the keep-bit path, so "pages agree" compares the two paths. The same branch produced the three-slot rows of X45c (6,314 / 6,502 cycles per page at q = 32, against 7,358 / 13,477 on the keep-bit path).

Arty A7-100T, page-local datapath with the RUNNING mode (02-algorithm 3.6); knobs cycle over Tb 32/128/512, Ts 512/2048/8192, k 2.5/4/5.5.

- trials: 74; whole request bit-exact with the reference model: 74 / 74 (24,110 events)
- pages where the one-page request (history read) equals the whole request: **4,678 / 4,678**

| signal | trials | pages | events | bit-exact trials | pages agree |
|---|---|---|---|---|---|
| ECG | 41 | 2624 | 21202 | 41 | 2624 |
| NSTDB-ECG | 2 | 128 | 957 | 2 | 128 |
| Noise+inj | 3 | 192 | 142 | 3 | 192 |
| EEG+inj | 2 | 128 | 150 | 2 | 128 |
| Seismic+inj | 6 | 326 | 62 | 6 | 326 |
| Audio+inj | 16 | 1024 | 1511 | 16 | 1024 |
| Vib+inj | 4 | 256 | 86 | 4 | 256 |
