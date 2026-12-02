# X96: board recursive STA/LTA (02-algorithm 3.7, sa = 5, K = k in Q8.8), L = 2, history, three-slot path, v4 bitstream (2026-12-02)

(The lines below were written by x28_board.py, whose title and knob text are X28's; the knob cycle is the same, the mode is STA/LTA.)

# X38b: board RUNNING lookback L = 2 (RM_CTL.KEEP) on evaluation trials (one per group, 2026-11-30)

Arty A7-100T, page-local datapath with the RUNNING mode (02-algorithm 3.6); knobs cycle over Tb 32/128/512, Ts 512/2048/8192, k 2.5/4/5.5.

- trials: 74; whole request bit-exact with the reference model: 74 / 74 (13,216 events)
- pages where the one-page request (history read) equals the whole request: **4,678 / 4,678**

| signal | trials | pages | events | bit-exact trials | pages agree |
|---|---|---|---|---|---|
| ECG | 41 | 2624 | 12477 | 41 | 2624 |
| NSTDB-ECG | 2 | 128 | 374 | 2 | 128 |
| Noise+inj | 3 | 192 | 22 | 3 | 192 |
| EEG+inj | 2 | 128 | 7 | 2 | 128 |
| Seismic+inj | 6 | 326 | 0 | 6 | 326 |
| Audio+inj | 16 | 1024 | 336 | 16 | 1024 |
| Vib+inj | 4 | 256 | 0 | 4 | 256 |
