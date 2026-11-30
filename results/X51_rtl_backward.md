# X51a: RUNNING backward-pass start (02-algorithm 3.6.3, RM_CTL.REV) in full-SoC RTL simulation (evaluation trials, 2026-11-30)

Path: every page runs the statistics passes, a backward REPLAY_DETECT with RM_CTL.REV and a forward REPLAY_DETECT with RM_CTL.KEEP (`hw_detect_page` with `rev`); tau field = rm_tau_field(Tb, Ts) | RM_TAU_REV.

One trial per (signal, group); first min(63, pages) pages; knobs cycle over Tb 32/128/512, Ts 512/2048/8192, k 2.5/4/5.5 (02-algorithm 3.6).

- trials: 74, PASS 74
- whole request bit-exact with the reference model: **74 / 74** trials (23,427 events)
- pages where the one-page request (history read) equals the whole request: **4,606 / 4,606**

| signal | trials | pages | events | bit-exact trials | pages agree |
|---|---|---|---|---|---|
| ECG | 41 | 2583 | 20703 | 41 | 2583 |
| NSTDB-ECG | 2 | 126 | 943 | 2 | 126 |
| Noise+inj | 3 | 189 | 124 | 3 | 189 |
| EEG+inj | 2 | 126 | 137 | 2 | 126 |
| Seismic+inj | 6 | 322 | 54 | 6 | 322 |
| Audio+inj | 16 | 1008 | 1392 | 16 | 1008 |
| Vib+inj | 4 | 252 | 74 | 4 | 252 |
