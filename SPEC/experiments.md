# Experiments

모든 실험은 `python -m isp.run exp <ID>`로 실행하고 `results/<ID>_*.csv` (P6 공통 열)를 만든다. **기준은 실제 data다 (`00` 0.0, `milestones.md`):** 모든 milestone의 주 증거는 S1 (실제 data 10종). E1–E10은 합성 data (STAT, NONSTAT)의 통제 실험이다. 반복은 따로 적지 않으면 **3회**, 표에는 평균을 쓴다. drop > 0인 행은 무효.

| ID | 질문 | 설정 | 출력 | Milestone |
|---|---|---|---|---|
| **E1** | SW baseline: B_L, R_D,SW, R_H는 얼마인가 | P03 board + T5.0 / T6.0. STAT 8 page, ADAPTIVE k = 4 | 표: B_L, R_D,SW, R_H, T_host, T_SW-ISP | MS1 |
| **E2** | 시간 model이 SW 측정을 예측하는가 | E1 값으로 `model.py` 예측 vs 측정 (HOST, SW_ISP), k = 2 … 5 | 그림: 예측 곡선 + 측정점 | MS2 |
| **E3** | 세 구현이 bit-exact인가 | STAT, NONSTAT × 표준 설정 (I8 2절: FIXED, ADAPTIVE, ROBUST) + drop vector × {SW_ISP, HW_ISP}, sim (P3, P4 tb) + board | 표: 설정별 pass / fail | MS3 |
| **E4** | 세 mode 중 무엇이 빠른가 | STAT, 64 page, ADAPTIVE k = 4, FIXED τ = `tau_fixed`, ROBUST k = 4, HOST / SW_ISP / HW_ISP, 5회 | 막대그래프: T_e2e, speedup | MS4 |
| **E5** | k가 accuracy와 speedup을 어떻게 함께 정하는가 | STAT, 64 page, ADAPTIVE, k = 2.0 … 5.0 (0.5), SW_ISP / HW_ISP. 같은 sweep을 ROBUST로 (`--mode ROBUST` → `E5_k_sweep_ROBUST.csv`) | 그림: x = F1, y = speedup, 예측 곡선 + 측정점, Pareto front. 보조: k별 P_D, P_FA,ev | MS5 |
| **E6** | noise가 바뀌면 FIXED와 ADAPTIVE는 어떻게 다른가 | NONSTAT, HW_ISP, FIXED τ = `tau_fixed` (`meta.json`) vs ADAPTIVE k = 4 | 그림: 구간 (×1, ×2, ×0.5, ×1)별 P_FA,ev와 P_D, 예측 기준선 Q(k_eff) / c_cl | MS5b |
| **E7** | link가 빨라지면 ISP 이득은 어떻게 되나 | baud ∈ {115200, 230400, 460800, 921600} (동작하는 것만, T4.8), STAT, k = 4, 세 mode | 그림: x = B_L, y = speedup, speedup = 1 선, 예측 곡선 (100 MB/s까지 연장) | MS6 |
| **E8** | 예측 model의 보정값 | Golden Model만 (board 불필요). STAT 여러 seed | N_eff, c_cl, g 값 → `model.py`에 고정 | MS2 |
| **E9** | adaptivity의 비용 | E4의 FIXED vs ADAPTIVE vs ROBUST, HW_ISP | 표: page당 T_dev 차이 (FIXED 기준), T_e2e 대비 비율 | MS4 (보조) |
| **E10** | device 시간은 어디에 쓰이나 | HW_ISP, SW_ISP, 세 mode (ROBUST는 pass 3개). firmware가 단계별 cycle을 기록하는 debug build | 표: tR, DMA, 계산, FW, UART 전송 | MS2, MS4 (보조) |
| **S1** | **실제 data 10종 (주 실험, 모든 milestone의 주 증거. ID는 code와 맞춰 S1)** | Q10의 10종 (9개 출처) bench10 trial 259개. data: `python realdata/write_vectors.py` (→ `vectors/R<nn>_*`, I8 3a절). `python -m isp.run exp S1`: Golden으로 전부 (FIXED 상한, ADAPTIVE, ROBUST × k sweep) → `S1_realdata.csv`, `S1_summary.csv`. `--port`면 종마다 trial 0을 HW_ISP로 → `S1_board.csv` | (1) MS7: 종별 F1 dumbbell, 요약은 **모든 종에 같은 k 하나 (주장)** 와 종마다 best k (참고). (2) MS5: 종별 F1 vs α (k sweep). (3) MS1, MS4: 종별 전송량, board T_e2e, HOST 대비 speedup. (4) MS2: board T_e2e vs 시간 model 예측, FP 수의 1회 보정 예측 (앞 절반 → 뒤 절반). (5) MS6: 10종 α 범위의 B_L vs speedup 예측 곡선 + 115200 측정점. (6) MS3: board bit-exact | MS1–MS7 |

## Stretch

| ID | 내용 |
|---|---|
| S1 | 실제 data (Q10의 10종: ECG, 지진파, LIGO 등)에서 ADAPTIVE vs ROBUST (V9). **이번 project에서 한다 (Q10, Q13).** data: `python realdata/write_vectors.py` (bench10 trial 259개 → `vectors/R<nn>_*`, I8 3a절). `python -m isp.run exp S1`: 항상 Golden으로 전부 → `S1_realdata.csv`, `S1_summary.csv` (종, mode별 best k의 trial 평균 F1). `--port`면 종마다 trial 0을 HW_ISP로 → `S1_board.csv` (bit-exact). `python -m isp.plots S1` (Q14) |
| S1P | 실제 data에서의 성능 (Q14 7): 종마다 board trial 1개, HOST / SW_ISP (P03 RISC-V core의 software) / HW_ISP × ADAPTIVE / ROBUST, mode마다 S1의 best k, 3회. `python -m isp.run exp S1P --port COMx` (먼저 `exp S1`) → `S1_perf.csv`, `S1_perf_summary.csv`, `python -m isp.plots S1P` → `fig_S1P.png` (speedup, F1 vs speedup) |
| S2 | Top-k: P03 bitonic sorter로 page당 상위 k event만 → α 추가 감소 |
| S3 | Pipelined: 전송과 다음 page 처리 overlap, model `max(...)` 형태 검증 |
| S4 | Dynamic offload: 요청마다 model로 ISP / raw 선택 |
