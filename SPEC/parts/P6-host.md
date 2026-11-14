# P6. Host (PC Python)

**Owner:** HJJ (T6.0과 `host/baseline/`은 LJH)  **Block:** B5  **Interfaces:** I1 (host 쪽), I8 (사용)

## 목표

I1 client, data 적재, 세 mode 실행과 시간 측정, bit-exact 비교, 실험 자동화, 그래프.

## 소유 파일

```
 host/isp/proto.py     I1 frames, serial (pyserial)
 host/isp/run.py       CLI: load, detect, experiments E1-E10
 host/isp/plots.py     figures (matplotlib)
 host/baseline/        MS1 quick scripts (T6.0)
 host/tests/test_proto.py
 results/              CSV, figures
```

## CLI (이름 고정)

```
 python -m isp.run load    --port COMx --set STAT
 python -m isp.run detect  --port COMx --set STAT --exec HW --mode ADAPTIVE --k 4 [--start 0 --npages 64]
 python -m isp.run exp E5  --port COMx            # writes results/E5_*.csv
 python -m isp.plots MS5                           # writes results/fig_MS5.png
 python -m isp.run exp E1  --port COMx --no-load --stopbits 2   # unchanged P03 board only (Q9)
 python -m isp.plots MS1 --no-tr                   # P03-board data: no flash, no tR
 python -m isp.run detect  --port COMx --set STAT --exec HW --mode ROBUST --k 4
 python -m isp.run exp E5  --port COMx --mode ROBUST              # results/E5_k_sweep_ROBUST.csv
 python -m isp.run exp S1  [--port COMx] [--sets A,B]             # real data in vectors/<name>/
 python -m isp.plots S1                                           # results/fig_S1.png
```

## Task

| ID | 내용 | MS | 의존 |
|---|---|---|---|
| T6.0 | **MS1 baseline script:** `python -m isp.run exp E1 --no-load --stopbits 2` (T5.0이 I1을 말하므로 P6 code 그대로, Q2. P03 receiver 때문에 stop bit 2개, Q9). T5.0 firmware와 통신해 B_L (raw 32 KB 수신 시간), device cycle, PC detection 시간 (R_H) 측정, 3회 평균, CSV | MS1 (11/13) | T5.0 |
| T6.1 | `proto.py`: encode / decode, SYNC 찾기, timeout | MS3 | I1 |
| T6.2 | `load`: WRITE 4 KB씩 + READ로 확인, SETCOEF | MS3 | T6.1, T5.1 |
| T6.3 | `detect`: 세 mode, T_e2e (I1 6절), HOST mode는 PC에서 golden 계산 시간 포함, expected와 비교 | MS3, MS4 | T6.2, T1.3 |
| T6.4 | `exp`: E1–E10 실행 (반복, sweep, CSV 형식 고정) | MS4–MS6 | T6.3 |
| T6.5 | `plots`: MS1, MS2, MS4, MS5, MS5b, MS6 그림 (예측 곡선은 P1 `model.py`) | MS2, MS4–MS6 | T6.4, T1.5 |
| T6.6 | ROBUST (V9): `--mode ROBUST`, E3 / E4 / E5 / E9 / E10에 ROBUST, S1 (실제 data, board 없이 Golden 또는 board HW_ISP), `fig_S1`. **Q13: LJH가 구현, HJJ가 review** | MS3–MS5 | T6.4, T1.8 |

## CSV 형식 (모든 실험 공통 열)

```
 exp, set, exec, mode, k, K, tau, start, npages, baud, rep,
 t_e2e_s, t_dev_cycles, t_tx_cycles, t_pc_s, bytes_rx, n_events, drop,
 tp, p_d, precision, f1, p_fa_ev, alpha, bitexact
```

## Done when

- `pytest host/tests/test_proto.py` 통과 (frame round-trip, 잘못된 SYNC 건너뛰기, fake device에서 ROBUST 세 exec bit-exact, S1 Golden 실행)
- board에서 `load` 후 `detect`가 세 mode 모두 `bitexact = 1`
- E1–E10 CSV와 그림이 `results/`에 생성
