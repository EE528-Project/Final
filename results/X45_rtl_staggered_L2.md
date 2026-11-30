# X45a: RUNNING lookback L = 2 on the three-slot path (02-algorithm 3.6.2) in full-SoC RTL simulation (evaluation trials, 2026-11-30)

Path: the whole request runs `hw_detect_range_staggered` (three state slots; the check program prints "RMCHECK staggered = 0x1", confirmed in a one-trial rerun for L = 1 and 2); each one-page request runs the keep-bit path (`hw_detect_page_lookback`), so "pages agree" compares the two paths. The answers equal the keep-bit results of X38a, hence identical tables.

One trial per (signal, group); first min(63, pages) pages; knobs cycle over Tb 32/128/512, Ts 512/2048/8192, k 2.5/4/5.5 (02-algorithm 3.6).

- trials: 74, PASS 74
- whole request bit-exact with the reference model: **74 / 74** trials (23,826 events)
- pages where the one-page request (history read) equals the whole request: **4,606 / 4,606**

| signal | trials | pages | events | bit-exact trials | pages agree |
|---|---|---|---|---|---|
| ECG | 41 | 2583 | 20906 | 41 | 2583 |
| NSTDB-ECG | 2 | 126 | 943 | 2 | 126 |
| Noise+inj | 3 | 189 | 148 | 3 | 189 |
| EEG+inj | 2 | 126 | 146 | 2 | 126 |
| Seismic+inj | 6 | 322 | 62 | 6 | 322 |
| Audio+inj | 16 | 1008 | 1540 | 16 | 1008 |
| Vib+inj | 4 | 252 | 81 | 4 | 252 |
