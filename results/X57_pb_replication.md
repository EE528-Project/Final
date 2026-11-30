# X57: replication on DCASE 2024 PB/PB24 Baltic flight calls (2026-11-30/12-01, confirmatory)

Nine distinct 30-min recordings (three SM2 recorders, 2016-2018); every 64-page segment used; knob chosen on the other two recorders; recall, bytes, rho and precision pooled over each recording's segments; difference to the stateful running mean per recording (mean, 95 % t over 9).

Calls (POS) scored from page 16 per recording: BUK1_20181011_001004: 23, BUK1_20181013_023504: 27, BUK4_20161011_000804: 36, BUK4_20171022_004304a: 16, BUK5_20161101_002104a: 64, BUK5_20180921_015906a: 20, BUK4_20160925_231604: 35, BUK4_20161031_232104a: 143, BUK5_20181007_011905: 50 (total 414). Call duration (Endtime - Starttime): mean 0.121 s, median 0.129 s, 90 % quantile 0.224 s.

## Primary: 24 kHz (page 85 ms)

### 24 kHz, scored from page 16

| detector | budget-10x recall (mean) | difference to stateful (95 % t) | precision (mean) | bytes at recall 0.5, ratio (95 % t) |
|---|---|---|---|---|
| stateful | 0.148 | +0.000 (+0.000 to +0.000) | 0.094 | 1.000 (1.00-1.00), 2 rec. |
| stateful, page-scoped events (control) | 0.161 | +0.013 (-0.019 to +0.045) | 0.099 | 0.637 (0.05-8.03), 2 rec. |
| page-local (L = 0) | 0.138 | -0.010 (-0.071 to +0.051) | 0.057 | 0.982 (0.54-1.77), 2 rec. |
| backward-pass start | 0.134 | -0.014 (-0.068 to +0.040) | 0.057 | 0.767 (0.13-4.51), 2 rec. |
| lookback L = 1 | 0.159 | +0.011 (-0.007 to +0.029) | 0.105 | 0.573 (0.05-6.68), 2 rec. |
| lookback L = 2 | 0.161 | +0.013 (-0.019 to +0.045) | 0.100 | 0.693 (0.52-0.92), 2 rec. |
| lookback L = 3 | 0.161 | +0.013 (-0.019 to +0.045) | 0.099 | 0.727 (0.61-0.87), 2 rec. |
| page-local, call-masked start (oracle) | 0.193 | +0.044 (-0.003 to +0.092) | 0.083 | 0.623 (0.02-20.70), 2 rec. |
| page-local, previous-page statistics (oracle sketch) | 0.159 | +0.011 (-0.007 to +0.029) | 0.107 | 0.609 (0.04-8.29), 2 rec. |
| page-local, stored 17-value sketch | 0.161 | +0.013 (-0.019 to +0.045) | 0.089 | 0.594 (0.04-9.82), 2 rec. |

### 24 kHz, scored from page 0

| detector | budget-10x recall (mean) | difference to stateful (95 % t) | precision (mean) | bytes at recall 0.5, ratio (95 % t) |
|---|---|---|---|---|
| stateful | 0.144 | +0.000 (+0.000 to +0.000) | 0.089 | 1.000 (1.00-1.00), 3 rec. |
| stateful, page-scoped events (control) | 0.154 | +0.009 (-0.014 to +0.033) | 0.096 | 0.661 (0.04-11.74), 2 rec. |
| page-local (L = 0) | 0.133 | -0.011 (-0.069 to +0.047) | 0.059 | 1.021 (0.24-4.32), 2 rec. |
| backward-pass start | 0.122 | -0.022 (-0.064 to +0.020) | 0.057 | 0.915 (0.14-5.94), 2 rec. |
| lookback L = 1 | 0.153 | +0.009 (-0.005 to +0.023) | 0.104 | 0.637 (0.10-4.21), 2 rec. |
| lookback L = 2 | 0.154 | +0.009 (-0.014 to +0.033) | 0.097 | 0.750 (0.26-2.14), 3 rec. |
| lookback L = 3 | 0.154 | +0.009 (-0.014 to +0.033) | 0.097 | 0.600 (0.03-12.56), 2 rec. |
| page-local, call-masked start (oracle) | 0.180 | +0.036 (-0.004 to +0.076) | 0.084 | 0.683 (0.02-19.70), 2 rec. |
| page-local, previous-page statistics (oracle sketch) | 0.157 | +0.013 (-0.011 to +0.037) | 0.090 | 0.626 (0.03-12.78), 2 rec. |
| page-local, stored 17-value sketch | 0.172 | +0.028 (-0.012 to +0.068) | 0.081 | 0.619 (0.02-18.80), 2 rec. |

## Decisions (criteria fixed before running; 24 kHz, scored from page 16)

- Feasibility (stateful budget-10x recall >= 0.3): **not met** (0.148)
- C2, page-local cost: **not testable**
- C1, two pages of lookback equivalent to the stateful detector (margin 0.05): **not testable**
- C3, backward-pass start: **not testable**
- Control, stateful with page-scoped events: **not testable**
- C1 pooled with X55 (15 units): G2 - D2 +0.026 (-0.002 to +0.054) -> **not testable (feasibility not met; values descriptive only)**
- M1 (amendment), call contamination: masked minus own-page start +0.054 (-0.022 to +0.130) -> **not testable (feasibility not met; values descriptive only)**
- M3 (amendment), exact previous-page statistics +0.011 (-0.007 to +0.029): **not testable (feasibility not met; values descriptive only)**
- M4 (amendment), stored 17-value sketch +0.013 (-0.019 to +0.045): **not testable (feasibility not met; values descriptive only)**
- M3/M4 pooled with X60 (6 units already seen + 9 recordings): Sk +0.017 (-0.020 to +0.054) -> **not testable (feasibility not met; values descriptive only)**; Sa +0.019 (-0.022 to +0.060) -> **not testable (feasibility not met; values descriptive only)**
- Design-rule prediction (report only): lookback L = 1 +0.011 (-0.007 to +0.029), L = 2 +0.013, L = 3 +0.013 (-0.019 to +0.045)

## Secondary: native 44.1 kHz

Not run.

