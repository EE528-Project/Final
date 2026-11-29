# X23 unseen data: page-local detectors at operating points chosen on the design signals (page-scoped events)

Group mean recall (group bootstrap 95 % CI) / bytes % of raw. SVDB: 78 records; spikes: 4 difficulty families.

## operating point (ii): design rho <= 2, max mean recall

| detector | structure, knob | SVDB-ECG | Spike-pos | Spike-neg |
|---|---|---|---|---|
| PACT | P, 4.0 | 0.640 (0.559-0.718) / 69.6 | 0.261 (0.078-0.461) / 10.3 | 0.022 (0.003-0.040) / 4.6 |
| PACT, one candidate | C1, 4.0 | 0.639 (0.558-0.717) / 69.5 | 0.256 (0.078-0.453) / 10.1 | 0.022 (0.003-0.040) / 4.6 |
| page-reset running mean | R2(Tb=128,Ts=512), 4.0 | 0.646 (0.570-0.719) / 70.2 | 0.257 (0.095-0.431) / 10.1 | 0.027 (0.008-0.046) / 4.9 |
| page-reset STA/LTA | infeasible on design | - | - | - |
| page-reset MAD | R4(Wm=512), 5.25 | 0.895 (0.841-0.941) / 94.7 | 0.202 (0.062-0.352) / 8.0 | 0.018 (0.004-0.033) / 3.7 |
| page-reset CA-CFAR | R5(R=256,G=16), 3.75 | 0.278 (0.211-0.346) / 30.6 | 0.246 (0.073-0.440) / 10.4 | 0.021 (0.002-0.040) / 4.8 |
| page-reset OS-CFAR | R6(R=64,G=16), 5.25 | 0.804 (0.743-0.855) / 87.8 | 0.222 (0.070-0.382) / 10.2 | 0.017 (0.003-0.037) / 5.2 |
| page-reset running mean, page-stat init | R2w(Tb=32,Ts=512), 3.75 | 0.712 (0.639-0.781) / 77.0 | 0.291 (0.103-0.479) / 10.7 | 0.038 (0.018-0.059) / 7.0 |

## operating point (i): design recall >= 0.95 on every signal, min bytes

| detector | structure, knob | SVDB-ECG | Spike-pos | Spike-neg |
|---|---|---|---|---|
| PACT | P, 2.5 | 0.947 (0.913-0.975) / 99.5 | 0.477 (0.285-0.728) / 22.2 | 0.082 (0.046-0.117) / 14.3 |
| PACT, one candidate | C1, 1.5 | 0.983 (0.971-0.992) / 103.2 | 0.694 (0.568-0.866) / 57.1 | 0.340 (0.299-0.380) / 53.3 |
| page-reset running mean | R2(Tb=32,Ts=512), 2.25 | 0.961 (0.932-0.982) / 100.8 | 0.584 (0.412-0.788) / 32.3 | 0.165 (0.128-0.201) / 26.4 |
| page-reset STA/LTA | R3(sta=8,lta=4096), 2.25 | 0.937 (0.917-0.953) / 98.9 | 0.792 (0.669-0.914) / 68.4 | 0.522 (0.432-0.642) / 68.5 |
| page-reset MAD | R4(Wm=512), 2.0 | 0.975 (0.958-0.989) / 104.6 | 0.606 (0.466-0.830) / 44.2 | 0.208 (0.173-0.244) / 35.8 |
| page-reset CA-CFAR | R5(R=256,G=32), 1.75 | 0.962 (0.940-0.980) / 100.9 | 0.624 (0.497-0.838) / 48.3 | 0.209 (0.169-0.254) / 41.8 |
| page-reset OS-CFAR | R6(R=256,G=16), 2.25 | 0.969 (0.943-0.988) / 102.2 | 0.556 (0.406-0.791) / 36.3 | 0.153 (0.114-0.193) / 27.5 |
| page-reset running mean, page-stat init | R2w(Tb=32,Ts=512), 2.25 | 0.961 (0.933-0.983) / 100.9 | 0.562 (0.376-0.774) / 27.5 | 0.134 (0.098-0.171) / 21.9 |

