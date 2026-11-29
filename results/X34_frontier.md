# X34: accuracy versus warm-up frontier (X28 run; 2026-11-30)

Stateful running mean restricted by its scale time constant Ts; same LOGO / leave-one-signal-out selection as X2. Bytes = % of raw at recall >= 0.95 (geometric mean over the seven signals); ratio = page-restarted / stateful, per-signal geometric mean with a 95 % t interval over signals; recall = held-out recall at rho <= 2.

| stateful restricted to | exact warm-up L | stateful bytes | page-restarted bytes | ratio (t interval) | shared-knob ratio | recall stateful | recall page-restarted |
|---|---|---|---|---|---|---|---|
| Ts <= 512 | 2 (99 %), 4 (100 %) | 13.03 | 13.61 | 1.045 (0.83-1.31) | 1.028 | 0.954 | 0.950 |
| Ts <= 2,048 | 8 (99 %), 16 (100 %) | 12.06 | 13.61 | 1.129 (0.93-1.37) | 1.256 | 0.959 | 0.950 |
| all | 32 (99 %), > 32 (100 %) | 11.93 | 13.61 | 1.141 (0.94-1.39) | 1.245 | 0.957 | 0.950 |

## Selection counts of the stateful running mean by time constant (X2 per-signal LOGO, 74 folds)

| mode | Ts = 512 | Ts = 2,048 | Ts = 8,192 |
|---|---|---|---|
| byte budget rho <= 2 | 43 | 10 | 21 |
| recall >= 0.95 | 9 | 55 | 10 |
