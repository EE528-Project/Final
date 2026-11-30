# X51b: board RUNNING backward-pass start (02-algorithm 3.6.3, RM_CTL.REV), one trial per group (2026-11-30)

Bitstream without incremental synthesis (commit ecb13f1 RTL; `hw/vivado/reports_rev/`), firmware `fw/isp_fw` from the same commit. Every page: statistics passes, backward REPLAY_DETECT (REV), forward REPLAY_DETECT (KEEP).

Arty A7-100T, page-local datapath with the RUNNING mode (02-algorithm 3.6); knobs cycle over Tb 32/128/512, Ts 512/2048/8192, k 2.5/4/5.5.

- trials: 74; whole request bit-exact with the reference model: 74 / 74 (23,800 events)
- pages where the one-page request (history read) equals the whole request: **4,678 / 4,678**

| signal | trials | pages | events | bit-exact trials | pages agree |
|---|---|---|---|---|---|
| ECG | 41 | 2624 | 21028 | 41 | 2624 |
| NSTDB-ECG | 2 | 128 | 957 | 2 | 128 |
| Noise+inj | 3 | 192 | 127 | 3 | 192 |
| EEG+inj | 2 | 128 | 139 | 2 | 128 |
| Seismic+inj | 6 | 326 | 55 | 6 | 326 |
| Audio+inj | 16 | 1024 | 1416 | 16 | 1024 |
| Vib+inj | 4 | 256 | 78 | 4 | 256 |
