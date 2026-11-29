# X21: pre-registered analyses not reported in the letter (2026-11-29)

Source files: X2_logo_*_R95.csv / X2_loso_*_R95.csv (held-out, written by x2_report.py), X6b_consistency.csv.
Differences are baseline - PACT. Page-scoped events (paged) unless the variant says otherwise.

## 1. bytes at recall >= 0.95 (pre-registered primary metric), geometric mean over signals, % of raw

| detector | per-signal knob (signals feasible) | folds missing R | shared knob (all 7 feasible) |
|---|---|---|---|
| fixed | 16.21 (7/7) | 1 | 41.32 |
| running mean | 11.93 (7/7) | 0 | 15.68 |
| STA/LTA | 18.11 (7/7) | 0 | 25.08 |
| centred MAD | 15.51 (7/7) | 0 | 27.01 |
| CA-CFAR | 14.43 (7/7) | 0 | 29.12 |
| OS-CFAR | 14.98 (7/7) | 0 | 25.90 |
| PACT | 14.22 (7/7) | 0 | 17.91 |
| page MAD | 20.90 (7/7) | 0 | infeasible |
| sliding PACT | 13.86 (7/7) | 0 | 17.46 |

## 2. Signal-equal-weight recall difference (per-signal knob, rho <= 2), cluster bootstrap over groups

2000 resamples, groups resampled within signal (post hoc analysis choice; no equivalence margin is used).

| detector | 7 signals: diff [95 % CI] | 5 non-ECG: diff [95 % CI] | Wilcoxon over groups (pooled) p, nonzero pairs |
|---|---|---|---|
| running mean | +0.014 [+0.008, +0.020] | +0.019 [+0.011, +0.027] | 0.011, 34/74 |
| STA/LTA | -0.051 [-0.076, -0.025] | -0.071 [-0.108, -0.035] | 0.007, 42/74 |
| centred MAD | -0.007 [-0.016, +0.001] | -0.010 [-0.023, +0.001] | 0.033, 38/73 |
| CA-CFAR | -0.006 [-0.022, +0.011] | -0.009 [-0.031, +0.014] | 0.16, 35/74 |
| OS-CFAR | -0.004 [-0.012, +0.005] | -0.006 [-0.017, +0.005] | 0.057, 37/74 |
| page MAD | -0.025 [-0.040, -0.012] | -0.035 [-0.056, -0.016] | 0.0024, 36/73 |
| sliding PACT | -0.000 [-0.002, +0.002] | -0.000 [-0.003, +0.003] | 0.74, 20/74 |

## 3. Sensitivity runs (pre-registered; v2.1 event rule): running mean - PACT

| run | per-signal knob: equal-weight diff [95 % CI] | non-ECG groups: Wilcoxon p | shared knob mean recall: running mean / PACT |
|---|---|---|---|
| main (7 signals) | +0.014 [+0.008, +0.020] | 0.014 | 0.873 / 0.874 |
| snr3 (5 signals) | +0.071 [+0.038, +0.104] | 0.00046 | 0.530 / 0.426 |
| snr4 (5 signals) | +0.055 [+0.035, +0.073] | 0.00027 | 0.710 / 0.620 |
| snr6 (5 signals) | +0.010 [+0.003, +0.016] | 0.002 | 0.944 / 0.907 |
| snr8 (5 signals) | +0.004 [-0.001, +0.008] | 0.68 | 0.993 / 0.986 |
| rep1 (5 signals) | +0.005 [-0.013, +0.018] | 0.071 | 0.834 / 0.828 |
| rep2 (5 signals) | +0.021 [+0.013, +0.028] | 0.0013 | 0.840 / 0.778 |
| L32 (5 signals) | -0.003 [-0.022, +0.014] | 0.11 | 0.719 / 0.810 |

## 4. Realized held-out rho (selection constraint rho <= 2)

| detector | per-signal knob: mean rho, max signal | shared knob: max signal |
|---|---|---|
| PACT | 1.63, 2.02 (Noise+inj) | 2.97 (EEG+inj) |
| running mean | 1.62, 1.94 (Audio+inj) | 3.48 (EEG+inj) |
| STA/LTA | 1.69, 2.08 (Noise+inj) | 3.47 (EEG+inj) |
| centred MAD | 1.84, 3.17 (EEG+inj) | 4.39 (EEG+inj) |
| CA-CFAR | 1.87, 3.04 (Noise+inj) | 3.28 (EEG+inj) |
| OS-CFAR | 1.85, 2.78 (Noise+inj) | 3.92 (EEG+inj) |
| page MAD | 1.85, 3.05 (EEG+inj) | 3.95 (EEG+inj) |

## 5. Mean held-out recall at rho <= 2: 7 signals vs 5 non-ECG signals

| detector | per-signal knob 7 / 5 | shared knob 7 / 5 |
|---|---|---|
| PACT | 0.944 / 0.922 | 0.874 / 0.829 |
| running mean | 0.957 / 0.942 | 0.873 / 0.831 |
| STA/LTA | 0.893 / 0.851 | 0.640 / 0.633 |
| centred MAD | 0.961 / 0.947 | 0.740 / 0.638 |
| CA-CFAR | 0.938 / 0.914 | 0.812 / 0.768 |
| OS-CFAR | 0.940 / 0.917 | 0.814 / 0.746 |
| page MAD | 0.943 / 0.922 | 0.612 / 0.460 |

## 6. Pages that differ from the whole-log answer (%), pooled vs trial -> group -> signal mean

| detector | warm-up pages | pooled | group mean |
|---|---|---|---|
| page MAD | 0 | 0.0 | 0.0 |
| page MAD | 1 | 0.0 | 0.0 |
| page MAD | 2 | 0.0 | 0.0 |
| sliding PACT | 0 | 13.4 | 9.3 |
| sliding PACT | 1 | 7.1 | 4.8 |
| sliding PACT | 2 | 7.1 | 4.8 |
| fixed | 0 | 38.3 | 30.2 |
| fixed | 1 | 38.4 | 30.3 |
| fixed | 2 | 39.1 | 31.1 |
| running mean | 0 | 19.9 | 15.3 |
| running mean | 1 | 0.6 | 0.4 |
| running mean | 2 | 0.0 | 0.0 |
| STA/LTA | 0 | 80.4 | 71.8 |
| STA/LTA | 1 | 49.2 | 39.5 |
| STA/LTA | 2 | 0.8 | 0.7 |
| centred MAD | 0 | 7.4 | 5.8 |
| centred MAD | 1 | 3.8 | 2.9 |
| centred MAD | 2 | 3.8 | 2.9 |
| CA-CFAR | 0 | 17.0 | 11.7 |
| CA-CFAR | 1 | 9.6 | 6.8 |
| CA-CFAR | 2 | 9.6 | 6.8 |
| OS-CFAR | 0 | 7.7 | 6.2 |
| OS-CFAR | 1 | 4.1 | 3.1 |
| OS-CFAR | 2 | 4.1 | 3.1 |
| PACT | 0 | 0.0 | 0.0 |
| PACT | 1 | 0.0 | 0.0 |
| PACT | 2 | 0.0 | 0.0 |

## 7. X18 page-reset baselines vs PACT (same run, page-scoped events)

| detector | bytes@R95 geo. mean, per-signal (shared) | per-signal knob rho <= 2: equal-weight diff [95 % CI] | shared knob rho <= 2: mean recall 7 / 5 non-ECG |
|---|---|---|---|
| PACT | 14.22 (17.91) | reference | 0.874 / 0.829 |
| page MAD | 20.90 (nan) | -0.025 [-0.040, -0.012] | 0.612 / 0.460 |
| page-reset running mean | 15.97 (25.96) | -0.010 [-0.021, +0.001] | 0.811 / 0.746 |
| page-reset STA/LTA | 31.12 (49.80) | -0.089 [-0.098, -0.079] | infeasible on some signals |
| page-reset MAD | 17.08 (27.61) | -0.010 [-0.016, -0.004] | 0.712 / 0.599 |
| page-reset CA-CFAR | 15.82 (33.01) | -0.007 [-0.019, +0.005] | 0.826 / 0.787 |
| page-reset OS-CFAR | 15.31 (25.38) | -0.009 [-0.018, +0.000] | 0.804 / 0.734 |

## 8. X23: one-candidate PACT and two-pass page-reset running mean vs PACT (same run)

| detector | bytes@R95 geo. mean, per-signal (shared) | per-signal knob rho <= 2: equal-weight diff [95 % CI]; 5 non-ECG | shared knob rho <= 2: mean recall 7 / 5 non-ECG |
|---|---|---|---|
| PACT | 14.22 (17.91) | reference | 0.874 / 0.829 |
| PACT, one candidate | 18.75 (36.86) | -0.024 [-0.038, -0.011]; -0.033 [-0.052, -0.017] | 0.820 / 0.755 |
| page-reset running mean, page-stat init | 13.61 (19.52) | +0.007 [-0.006, +0.020]; +0.010 [-0.009, +0.028] | 0.826 / 0.763 |

## 9. Paired cost of page-locality: stateful - page-local (knob per signal, rho <= 2)

Signal-equal-weight mean of per-group differences; 95 % cluster bootstrap (groups within signal). Signals where the page-local version is infeasible are left out (listed).

| pair | diff [95 % CI] | signals | left out |
|---|---|---|---|
| running mean - page-restarted (whole-page statistics) | +0.007 [-0.004, +0.017] | 7 | - |
| running mean - page-reset (first samples) | +0.024 [+0.017, +0.033] | 7 | - |
| STA/LTA - page-reset | +0.076 [+0.066, +0.085] | 6 | EEG+inj |
| centred MAD - page-reset | +0.003 [-0.004, +0.009] | 7 | - |
| CA-CFAR - page-reset | +0.001 [-0.003, +0.006] | 7 | - |
| OS-CFAR - page-reset | +0.005 [+0.001, +0.009] | 7 | - |
| sliding PACT - PACT | -0.000 [-0.002, +0.002] | 7 | - |

## 10. Paired cost of page-locality on natural seismic events (Ridgecrest 1-9 Hz, per station, leave one station out)

| pair | budget | mean diff | per station | bootstrap over stations 95 % |
|---|---|---|---|---|
| running mean - page-restarted | rho <= 2 | -0.005 | -0.01 / -0.00 / +0.01 / -0.01 / +0.00 / -0.02 | [-0.013, +0.005] |
| running mean - page-restarted | rho <= 3 | -0.010 | -0.01 / -0.00 / +0.01 / +0.00 / -0.00 / -0.06 | [-0.029, +0.002] |
| STA/LTA - page-reset | rho <= 2 | -0.008 | -0.00 / +0.00 / -0.07 / +0.01 / +0.01 / +0.01 | [-0.033, +0.008] |
| STA/LTA - page-reset | rho <= 3 | +0.012 | +0.00 / +0.01 / +0.02 / +0.01 / +0.01 / +0.02 | [+0.008, +0.017] |
| STA/LTA - page-restarted | rho <= 2 | +0.010 | +0.00 / +0.01 / +0.01 / +0.01 / +0.01 / +0.02 | [+0.006, +0.014] |
| STA/LTA - page-restarted | rho <= 3 | +0.018 | +0.01 / +0.03 / +0.02 / +0.02 / +0.02 / +0.02 | [+0.014, +0.022] |

## 11. Injection seeds (X27): mean held-out recall at rho <= 2 over the 5 non-ECG signals

| detector | seed 0 shared / per-signal | seed 1 shared / per-signal | seed 2 shared / per-signal |
|---|---|---|---|
| PACT | 0.829 / 0.922 | 0.828 / 0.927 | 0.778 / 0.924 |
| running mean | 0.831 / 0.942 | 0.834 / 0.931 | 0.840 / 0.944 |
| page-reset running mean | 0.746 / 0.908 | 0.747 / 0.904 | 0.742 / 0.910 |
| page-reset running mean, page-stat init | 0.763 / 0.932 | 0.774 / 0.936 | 0.786 / 0.938 |
| PACT, one candidate | 0.755 / 0.889 | 0.750 / 0.904 | 0.745 / 0.900 |

## 12. Pre-registered test: group-level Wilcoxon on log(bytes baseline / bytes PACT) at recall >= 0.95, per-signal knob, Holm

| detector | groups | median log ratio | geometric mean ratio | p | p (Holm) |
|---|---|---|---|---|---|
| fixed | 73 | -0.000 | 1.057 | 0.95 | 0.95 |
| running mean | 74 | -0.002 | 0.855 | 1.4e-05 | 5.5e-05 |
| STA/LTA | 74 | -0.000 | 1.123 | 0.073 | 0.22 |
| centred MAD | 74 | +0.035 | 1.104 | 7e-07 | 4.2e-06 |
| CA-CFAR | 74 | -0.001 | 1.006 | 0.25 | 0.5 |
| OS-CFAR | 74 | +0.015 | 1.063 | 1e-06 | 5.1e-06 |

## 13. Signal-level intervals: mean over signals of the per-signal difference, bootstrap over the 7 signals

| pair | diff | 95 % bootstrap (signals as unit) | 95 % t interval (6 df) | Wilcoxon p (signals) |
|---|---|---|---|---|
| running mean - PACT | +0.014 | [+0.002, +0.028] | [-0.004, +0.032] | 0.078 |
| running mean - page-restarted running mean | +0.007 | [-0.007, +0.023] | [-0.014, +0.028] | 0.58 |
| sliding PACT - PACT | -0.000 | [-0.003, +0.002] | [-0.003, +0.003] | 1 |

## 14. Held-out recall difference across budgets (X22; knob per signal)

| budget rho <= B | running mean - page-restarted | running mean - PACT |
|---|---|---|
| 1 | +0.049 | +0.024 |
| 1.25 | +0.049 | +0.023 |
| 1.5 | +0.010 | +0.016 |
| 2 | +0.007 | +0.014 |
| 3 | +0.006 | +0.012 |
| 4 | +0.005 | +0.005 |
| 6 | +0.001 | +0.004 |
| 8 | -0.000 | +0.001 |

## 15. Held-out recall difference at matched realized bytes (other detector's curve interpolated at the running mean's realized bytes; mean of seven signals)

| budget rho <= B | running mean bytes % | vs page-restarted: reported / matched | vs PACT: reported / matched |
|---|---|---|---|
| 1 | 10.4 | +0.049 / +0.024 | +0.024 / +0.015 |
| 1.25 | 11.9 | +0.049 / +0.036 | +0.023 / +0.027 |
| 1.5 | 12.8 | +0.010 / +0.008 | +0.016 / +0.010 |
| 2 | 14.7 | +0.007 / +0.012 | +0.014 / +0.014 |
| 3 | 18.2 | +0.006 / +0.019 | +0.012 / +0.018 |
| 4 | 21.0 | +0.005 / +0.011 | +0.005 / +0.011 |
| 6 | 23.9 | +0.001 / +0.008 | +0.004 / +0.007 |
| 8 | 26.2 | -0.000 / +0.005 | +0.001 / +0.007 |

## 16. Bytes % of raw at recall >= 0.95: page-restarted (R2w) over stateful (D2) running mean, per signal (X28 run)

| knob | ECG | NSTDB-ECG | Noise+inj | EEG+inj | Seismic+inj | Audio+inj | Vib+inj | geometric mean | 95 % t interval (signals) | without Noise+inj |
|---|---|---|---|---|---|---|---|---|---|---|
| per signal | 1.00 | 1.01 | 1.74 | 1.09 | 1.10 | 1.28 | 0.93 | 1.141 | [0.94, 1.39] | 1.063 |
| shared | 1.01 | 1.03 | 0.49 | 1.09 | 1.50 | 1.52 | 3.65 | 1.245 | [0.71, 2.18] | 1.454 |

## 17. Paired cost of page-locality on the seismic data at a gain for ~64 counts (X29a): stateful - page-local, per station

| pair | budget | mean diff | per station (CLC / JRC2 / TEH / SRT / MPM / WAS2) |
|---|---|---|---|
| running mean - page-restarted | rho <= 2 | -0.008 | -0.02 / +0.01 / -0.01 / -0.00 / -0.01 / -0.02 |
| running mean - page-restarted | rho <= 3 | -0.011 | -0.01 / -0.01 / +0.01 / -0.01 / -0.01 / -0.05 |
| running mean - page-restarted | rho <= 4 | -0.012 | -0.01 / -0.00 / +0.02 / -0.02 / +0.01 / -0.06 |
| STA/LTA - page-reset | rho <= 2 | +0.005 | -0.00 / +0.00 / +0.01 / +0.01 / +0.00 / +0.01 |
| STA/LTA - page-reset | rho <= 3 | -0.018 | -0.05 / -0.11 / +0.01 / +0.02 / +0.01 / +0.02 |
| STA/LTA - page-reset | rho <= 4 | +0.010 | +0.00 / +0.01 / +0.01 / +0.02 / +0.00 / +0.02 |
| STA/LTA - page-restarted | rho <= 2 | +0.014 | +0.00 / +0.01 / +0.01 / +0.01 / +0.02 / +0.02 |
| STA/LTA - page-restarted | rho <= 3 | -0.002 | +0.01 / -0.09 / +0.02 / +0.02 / +0.02 / +0.01 |
| STA/LTA - page-restarted | rho <= 4 | +0.015 | +0.01 / +0.03 / +0.01 / +0.02 / +0.02 / +0.00 |
