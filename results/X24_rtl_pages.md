# X24: one-page vs whole-request answers in full-SoC RTL simulation (evaluation trials, 2026-11-30)

PACT ROBUST, k = 4.0 (K = 1283); first min(63, pages) pages of each trial; one-page request = page + history read.

- trials: 209, PASS 209
- pages that agree: **13,111 / 13,111**
- control (no history), pages that differ: 3,506 / 12,902

| signal | trials | pages | agree | differ without history |
|---|---|---|---|---|
| ECG | 41 | 2583 | 2583 | 1103 |
| NSTDB-ECG | 24 | 1512 | 1512 | 1488 |
| Noise+inj | 24 | 1512 | 1512 | 185 |
| EEG+inj | 84 | 5292 | 5292 | 544 |
| Seismic+inj | 6 | 322 | 322 | 22 |
| Audio+inj | 20 | 1260 | 1260 | 82 |
| Vib+inj | 10 | 630 | 630 | 82 |
