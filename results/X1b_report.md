# X1b held-out validation (operating points from the 7 design signals; nothing chosen on X1b)

Values: group mean (SVDB: 78 records; spikes: 4 difficulty families x noise levels). Group bootstrap 95 % CI in brackets.

## operating point (ii): design rho <= 2, max mean recall

| detector | structure, knob | SVDB-ECG recall (CI) / prec / bytes % / rho | Spike-pos recall (CI) / prec / bytes % / rho | Spike-neg recall (CI) / prec / bytes % / rho |
|---|---|---|---|---|
| fixed (query-start cal.) | D1, 4.5 | 0.058 (0.032-0.088) / 0.995 / 6.4 / 0.06 | 0.176 (0.037-0.316) / 0.780 / 7.0 / 0.25 | 0.013 (0.002-0.025) / 0.291 / 3.2 / 0.11 |
| running mean/dev | D2(Tb=32,Ts=512), 4.0 | 0.638 (0.558-0.717) / 0.999 / 69.3 / 0.68 | 0.281 (0.098-0.463) / 0.812 / 10.3 / 0.37 | 0.036 (0.017-0.056) / 0.145 / 6.7 / 0.24 |
| STA/LTA | D3(sta=32,lta=4096), 7.5 | 0.013 (0.009-0.018) / 0.997 / 1.8 / 0.02 | 0.218 (0.171-0.295) / 0.785 / 8.3 / 0.30 | 0.059 (0.026-0.113) / 0.218 / 8.2 / 0.29 |
| MAD (centred) | D4(Wm=512), 5.0 | 0.906 (0.855-0.949) / 0.959 / 95.8 / 0.94 | 0.219 (0.071-0.378) / 0.762 / 8.7 / 0.31 | 0.020 (0.004-0.037) / 0.177 / 4.1 / 0.15 |
| CA-CFAR | D5(R=1024,G=16), 3.5 | 0.331 (0.257-0.407) / 0.998 / 36.2 / 0.36 | 0.289 (0.091-0.519) / 0.734 / 11.5 / 0.41 | 0.021 (0.002-0.041) / 0.135 / 4.9 / 0.17 |
| OS-CFAR | D6(R=64,G=16), 5.25 | 0.834 (0.771-0.885) / 0.976 / 90.4 / 0.88 | 0.228 (0.073-0.392) / 0.573 / 10.5 / 0.37 | 0.018 (0.003-0.038) / 0.082 / 5.4 / 0.19 |
| PACT | P, 4.0 | 0.640 (0.559-0.718) / 0.995 / 69.6 / 0.68 | 0.261 (0.078-0.461) / 0.773 / 10.3 / 0.37 | 0.022 (0.003-0.040) / 0.190 / 4.6 / 0.17 |
| PACT-1P pooled | P1m(K=4,scale=mean), 3.5 | 0.299 (0.228-0.372) / 0.998 / 32.7 / 0.33 | 0.273 (0.078-0.497) / 0.759 / 10.8 / 0.39 | 0.020 (0.001-0.038) / 0.126 / 4.4 / 0.16 |
| PACT-1P median | P1(K=4), 5.0 | 0.015 (0.010-0.021) / 0.997 / 2.0 / 0.02 | 0.200 (0.071-0.346) / 0.769 / 7.9 / 0.28 | 0.021 (0.006-0.035) / 0.239 / 4.1 / 0.15 |

## operating point (i): design recall >= 0.95 on every signal, min bytes

| detector | structure, knob | SVDB-ECG recall (CI) / prec / bytes % / rho | Spike-pos recall (CI) / prec / bytes % / rho | Spike-neg recall (CI) / prec / bytes % / rho |
|---|---|---|---|---|
| fixed (query-start cal.) | D1, 1.25 | 0.975 (0.957-0.989) / 0.962 / 101.9 / 0.99 | 0.754 (0.629-0.893) / 0.288 / 67.1 / 2.39 | 0.438 (0.418-0.469) / 0.174 / 63.9 / 2.27 |
| running mean/dev | D2(Tb=32,Ts=2048), 2.75 | 0.925 (0.882-0.958) / 0.992 / 97.5 / 0.95 | 0.488 (0.278-0.701) / 0.654 / 19.8 / 0.70 | 0.090 (0.061-0.119) / 0.169 / 15.7 / 0.56 |
| STA/LTA | D3(sta=8,lta=4096), 4.75 | 0.745 (0.683-0.805) / 0.993 / 81.7 / 0.80 | 0.624 (0.459-0.789) / 0.579 / 30.7 / 1.09 | 0.302 (0.179-0.487) / 0.281 / 30.5 / 1.09 |
| MAD (centred) | D4(Wm=512), 2.0 | 0.975 (0.957-0.989) / 0.772 / 104.5 / 1.02 | 0.606 (0.465-0.829) / 0.359 / 44.3 / 1.58 | 0.208 (0.172-0.245) / 0.159 / 36.0 / 1.28 |
| CA-CFAR | D5(R=1024,G=16), 1.75 | 0.963 (0.940-0.981) / 0.988 / 101.0 / 0.98 | 0.611 (0.467-0.839) / 0.433 / 40.6 / 1.44 | 0.193 (0.156-0.238) / 0.167 / 33.7 / 1.20 |
| OS-CFAR | D6(R=256,G=16), 2.25 | 0.969 (0.945-0.989) / 0.937 / 102.2 / 1.00 | 0.561 (0.416-0.795) / 0.402 / 37.7 / 1.34 | 0.160 (0.122-0.198) / 0.159 / 28.8 / 1.03 |
| PACT | P, 2.5 | 0.947 (0.913-0.975) / 0.990 / 99.4 / 0.97 | 0.477 (0.285-0.727) / 0.591 / 22.2 / 0.79 | 0.081 (0.046-0.117) / 0.171 / 14.3 / 0.51 |
| PACT-1P pooled | P1m(K=4,scale=mean), 2.0 | 0.940 (0.906-0.967) / 0.992 / 98.9 / 0.96 | 0.545 (0.385-0.794) / 0.509 / 30.9 / 1.10 | 0.126 (0.085-0.166) / 0.164 / 22.8 / 0.81 |
| PACT-1P median | P1(K=4), 2.75 | 0.756 (0.687-0.818) / 0.994 / 81.7 / 0.80 | 0.470 (0.297-0.707) / 0.594 / 21.4 / 0.76 | 0.090 (0.064-0.122) / 0.188 / 14.1 / 0.50 |


## Verdict against the rule fixed in c92aa18

- Criterion: P1m recall at operating point (ii) >= best baseline - 0.01 on both data sets.
- SVDB-ECG: P1m 0.299 vs best (MAD) 0.906 -> **fails**. Spike-pos: P1m 0.273 vs best (CA-CFAR) 0.289 -> **fails** (by 0.006). PACT as built also fails (0.640, 0.261).
- No detector transfers well: the shared operating points chosen on the 7 design signals give recall 0.01-0.91 on the held-out sets, with rho < 1 (too conservative). One knob does not carry across signal classes for any detector.

## Diagnostics (after the result; not used to change the rule)

- Spike truth marks the waveform onset; the filter peak lies about 29 samples later (5-95 %: -115 to +117 around the nearest event), so +-36 is tight. The pre-registered auxiliary tolerance +-72 gives (operating point (ii)) P 0.345, P1m 0.358, CA-CFAR 0.376, running 0.341; (operating point (i)) fixed 0.905 at rho 2.39, STA/LTA 0.767, P1m 0.686, P 0.603.
- Auxiliary, knob and structure tuned ON the held-out set (oracle, not a valid test): best recall at rho <= 2, spikes (+-72): STA/LTA 0.906 (neg) / 0.906 (pos), running 0.840 / 0.847, PACT 0.781 / 0.789, P1m 0.732 / 0.829. SVDB: all 0.977-0.988 (dense beats; at 128 Hz a 128-sample window is 1 s, so windows cover most of the record).
