# host/realdata: 실제 data 검증 (S1, Q10)

- 11/13에 `tmp/realdata/` (repo 밖)에서 한 실제 data 검증을 Q10 결정대로 옮겼다. script, 결과 (`*.csv`, `*.json`), 그림 (`figs/`), 원 data가 모두 git에 있다
- 원 data (공개 data set, 약 390 MB, 475 파일)도 이 폴더에 있다. 파일 목록과 크기: `DATA_FILES.txt`. 출처:
  - `mitdb/`, `nstdb/`: PhysioNet MIT-BIH Arrhythmia, Noise Stress Test DB
  - `chbmit/`: PhysioNet CHB-MIT Scalp EEG
  - `kepler/`: MAST Kepler long-cadence light curve (`targets.json` = NASA Exoplanet Archive에서 고른 target)
  - `gw/`: GWOSC strain (`urls.txt`), `esc50/`: ESC-50 (`list.txt`, `esc50.csv`), `cwru/`: CWRU bearing (normal 97–100), `seis/`: IRIS BHZ miniSEED
- 실행: `cd host && python realdata/<script>.py`. 아래 기록의 경로도 이 위치로 바꿨다
- **S1 (repo `exp S1`, board):** `python realdata/write_vectors.py`가 bench10의 trial 259개를 그대로 `vectors/R<nn>_<CODE>_<ii>/` (I8 3a절)에 쓴다. 그 다음 `python -m isp.run exp S1 [--port COMx]` (Q14)

---

# S1 빠른 확인: 실제 ECG (MIT-BIH)에서 golden model (2026-11-13, HJJ)

```
cd host && python realdata/run_ecg.py      # -> host/realdata/ecg_results.csv (3초)
```

- data: PhysioNet MIT-BIH Arrhythmia (`mitdb/`), record 12개 (100 101 103 105 106 108 113 119 200 203 208 228)
- 각 record의 MLII lead 앞 64 page (131072 sample, 360 Hz로 364 s). ADC (11 bit, 기준 1024)를 ×16 해서 int16
- detection: repo의 bit-exact golden model `golden.detect` (ADAPTIVE) 그대로. repo 파일은 바꾸지 않음
- 정답: 의사 beat annotation. event가 R + 7 sample의 ±150 ms 안이면 TP (ANSI/AAMI EC57 기준. 우리 합성 data의 MATCH_TOL = 8보다 넓음)
- filter 3종 (모두 16 tap, `02` 9절과 같은 양자화)
  - `hw_sine`: 지금 계수 그대로 (half-sine, DC gain 1)
  - `sine_zm`: 같은 half-sine에서 평균을 뺀 것 (DC gain 0, 기저선 흔들림 제거)
  - `ecg_tmpl`: 다른 11개 record의 R 중심 평균 모양, 평균 뺌 (평가 record는 빼고 만듦)

## 결과 (record 12개 평균 F1 / 최저)

| filter | k = 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|
| hw_sine | 0.54 / 0.01 | 0.26 / 0.00 | 0.07 / 0.00 | 0.01 | 0.00 |
| sine_zm | 0.88 / 0.42 | 0.93 / 0.57 | **0.95 / 0.69** | 0.94 / 0.72 | 0.93 / 0.67 |
| ecg_tmpl | 0.88 / 0.44 | 0.93 / 0.61 | 0.94 / 0.70 | 0.93 / 0.68 | 0.91 / 0.64 |

- 최저는 record 108 (큰 P파, 잡음이 많아 알려진 어려운 record)
- `sine_zm`, k = 4: M_out ≈ 474 (실제 beat ≈ 460, FP ≈ 33), α_payload ≈ 0.0145, 예측 speedup (115200 baud, c_fw = 260) ≈ 60
- FIFO drop 0 (page당 event ≈ 7)

## 알게 된 것

1. **지금 계수 (`hw_sine`)는 ECG에서 안 된다.** DC gain이 1이라 호흡 때문에 느리게 움직이는 기저선이 y에 그대로 들어간다 (배경 평균이 σ의 최대 4.6배). mean|y|가 기저선에 끌려가 τ가 엉뚱해진다
2. **계수 16개만 바꾸면 된다 (zero-mean).** 하드웨어 변경 없이 SETCOEF로 바꿀 수 있는 값이다. F1 ≈ 0.95. 일반 half-sine을 평균만 뺀 것과 실제 ECG 모양 template의 차이가 거의 없다
3. **CFAR 보장 (τ ≈ k·σ)은 ECG에서 깨진다.** k = 4에서 실제 τ/σ_배경은 평균 14.6 (5.7–24). 심박이 page당 약 7개이고 A/σ가 13–100이라 mean|y|가 거의 심박 energy로 정해진다 (가정 A2 드묾, 오염 g 작음이 깨짐). τ가 "noise의 k배"가 아니라 "심박 크기에 비례"가 된다. detection에는 오히려 좋게 작동하지만, k의 의미가 바뀐다
4. **그래서 예측 model은 ECG에서 맞지 않는다.** k = 4에서 FP 예측 1.3 vs 실제 34, P_D 예측 1.00 vs 실제 0.96. FP의 정체는 Gaussian noise 넘음이 아니라 T파, 큰 P파, 움직임 잡음 같은 구조가 있는 신호다
5. **이득 (data movement 감소)은 남는다.** event가 많아져 α가 합성 data의 약 10배지만, 여전히 raw의 1.5%만 보낸다 (UART에서 약 60배 예측)

## 한계

- record 12개 × 앞 6분만, lead MLII 하나
- ±150 ms 허용은 합성 data 평가 (±8 sample)보다 느슨하다
- `y > τ` 한쪽 비교라 QRS가 아래로 향하는 beat는 불리하다
- template filter의 평균 모양은 같은 database의 다른 record에서 만들었다 (환자는 다르지만 같은 장비, 같은 lead)

---

# 근본 원인 분석 (11/13 2차): 가정을 하나씩 깨는 합성 실험

```
cd host && python realdata/stress.py      # 5초
```

합성 data는 잡음 부분만 따로 filter할 수 있어서 k_eff = τ / σ_잡음을 정확히 잰다. CFAR 보장은 k_eff ≈ k일 때 성립한다.
비교: filter (sine = 지금, zm = 평균 뺌) × σ 추정 (mean = 지금, bmed = 64 sample block 32개 평균의 중앙값, OS-CFAR 계열). k = 4.

| 깬 가정 | 지금 (sine + mean) | zm + mean | sine + bmed | 결론 |
|---|---|---|---|---|
| 없음 (STAT과 같음) | k_eff 4.08, F1 0.88 | 4.07, 0.89 | 3.94, 0.89 | 셋 다 같다. 대안의 비용이 없다 |
| 기저선 흔들림 1σ (offset, nuisance) | **12.1, F1 0.01** | 4.07, 0.89 (전혀 영향 없음) | 12.6, 0.01 | filter 문제. 추정기로는 못 고친다 |
| event 밀도 7/page, A/σ = 20 (A2) | 8.0, F1 1.00 | 7.9, 1.00 | **4.31**, 1.00 | 추정기 문제. 평균은 영향 한계가 없다 |
| event 밀도 7/page, A/σ = 5 | 4.81, F1 0.75 | 4.72, 0.82 | 4.30, **0.87** | 오염이 detection까지 해친다 |
| event 밀도 15/page | 5.8–12.9 | | 5.5–6.0 | block 절반 넘게 오염되면 중앙값도 깨진다 (breakdown 50%) |
| 두꺼운 꼬리 잡음 (Student-t 3) | 3.90, FP 38 (Gaussian 2) | FP 144 | FP 53 | σ는 맞게 추정해도 FP가 폭증. 모양 가정 (A4) 문제 |
| 색 잡음 (AR(1) 0.9) | 4.11, 0.87 | 4.06, 0.90 | 3.90, 0.89 | 문제 없음 (y의 σ를 직접 재므로) |

ECG (zm filter), k = 4:

| 추정 | k_eff (τ/σ_배경) | F1 | FP |
|---|---|---|---|
| mean | 14.6 | 0.95 | 33 |
| bmed | **4.3** | **0.69** | 438 |

bmed는 k의 의미를 되살리지만 F1이 떨어진다. ECG의 "배경"에는 T파, P파 같은 목표가 아닌 신호가 있어서, τ를 잡음 기준으로 낮추면 그것들이 넘는다.
mean의 오염이 τ를 심박 크기에 묶어서 우연히 그것들을 막고 있었다.

## 일반화: false alarm 원인 4가지, 각각 다른 부품의 책임

| 원인 | 깨지는 가정 | 책임 부품 | 원리적 해법 | 우리 상태 |
|---|---|---|---|---|
| 1. nuisance (offset, 기저선) | 잡음 평균 0 (명시 안 됨) | filter | filter를 nuisance 방향에 직교 (Σh = 0). 비용 없음 (SETCOEF) | 합성 data엔 offset이 없어 드러나지 않았다 |
| 2. 목표 오염 | A2 (드묾) | σ 추정기 | 영향이 제한된 추정기 (OS-CFAR, block 중앙값). 오염 정도 g ≈ ε·(신호 \|y\| 초과분) / E\|n\| 는 밀도와 A/σ로 미리 계산 가능 | 모델에 g가 이미 있다 (0.023). 유효 범위를 g로 표시 가능 |
| 3. 잡음 모양 | A4 (Gaussian) | k → P_exc 대응 (Q 함수) | Q 대신 잡음의 실제 꼬리 함수를 잡음 구간에서 잰다 | Q 고정 |
| 4. 간섭 (목표 아닌 구조 신호) | (명시 안 됨) | 판별 (filter 선택도, 특징) | CFAR로는 원리적으로 못 막는다. 범위 밖으로 선언 | ECG의 FP 대부분 |

핵심: 우리 시스템이 보장하는 것은 "**잡음이 만드는** false alarm의 비율"이다. 1–3은 그 보장의 전제, 4는 보장 바깥이다.
ECG는 1 (기저선), 2 (밀도 7/page, A/σ 13–100), 4 (T파)가 동시에 깨진 경우다. 그래서 ECG 하나에 맞춘 수정 (계수 교체)은 1만 고치고 나머지를 가린다.

---

# Smoke test (11/13 3차): 실제 하드웨어 경로 + 1차 분석 정정

vector: `host/realdata/smoke_vectors.py <dir>` (ZMSTAT, ZMDRIFT, SINEDRIFT, ECG100, ECG203; I8과 같은 형식, golden expected 포함)

| 경로 | 결과 |
|---|---|
| P3 accelerator RTL (iverilog, `tb_isp_accel.v` 그대로, `+VDIR`) | 5 set × 7 설정 = 35 run 전부 PASS (음수 계수, 기저선 흔들림, ECG 포함) |
| firmware SW_ISP (`isp_sw.c`, host gcc, `test_isp_sw.c` 그대로) | 3 × 68 run, 실패 0 |
| firmware build + Q7 검사 (`make CROSS=riscv64-unknown-elf-`) | `check_image OK` |
| firmware `SETCOEF` (code 확인) | int16 부호 그대로, L1은 절댓값 합으로 검사. host `struct.pack("<16h")` |
| 전체 SoC (Verilator, 실제 core netlist + `isp_fw`, I1 `SETCOEF` → `DETECT`) | 원래 STAT 402 check PASS, smoke 5 set quick 전부 PASS, ECG203 `+FULL` 4,512 check PASS |

SoC build 메모: repo 경로의 공백 때문에 `build.sh`가 그대로는 안 된다 (yosys script, verilator Makefile 둘 다). 공백 없는 symlink 경로에서 yosys 단계를 돌리고, verilator `-Mdir`를 공백 없는 폴더로 주면 된다. firmware는 `make -C fw/isp_fw CROSS=riscv64-unknown-elf-`

## 1차 분석 정정: 계수 합 0의 비용은 0이 아니다

- `stress.py`는 filter마다 A/σ를 다시 맞춰 넣어서 비용이 가려졌다. 같은 입력 pulse로 보면 STAT, k = 4에서 F1 0.92 → 0.15
- 이유: filter가 nuisance (DC) 방향을 지우면 pulse의 그 방향 성분도 같이 지운다. 남는 SNR 비율 ρ = ‖s − mean(s)‖ / ‖s‖
  - half-sine (STAT pulse): ρ = 0.43
  - ECG QRS 평균 모양 (16 tap = 44 ms): ρ = 0.47 (16 tap 안에서는 QRS도 거의 한쪽으로 솟은 모양)
- 그래서 ECG에서 계수 합 0이 잘 된 것은 ρ가 커서가 아니라 A/σ가 커서 (13–100) 절반을 잃어도 충분했기 때문이다

## 일반해 (whitened matched filter, h ∝ R⁻¹ s)도 확인

| data | 지금 (sine) | 합 0 | WMF (R은 data 자체에서) |
|---|---|---|---|
| STAT (흰 잡음) | F1 0.92 | 0.15 | **0.92 (sine과 같음)** |
| STAT + 기저선 흔들림 5σ | 0.00 | 0.15 | 0.11 |
| ECG 12개, k = 4 | 0.12 (DC 포함 template) | **0.95** | 0.84 (최저 0.01) |

- 흰 잡음에서는 이론대로 지금 filter로 돌아온다
- 흔들림이 있으면 합 0과 비슷해진다. 둘 다 낮은 것은 16 tap 안에서 half-sine pulse와 offset을 구분할 성분이 43%뿐이라서다 (filter 설계로는 못 넘는 한계, 더 긴 창이 필요)
- ECG에서 WMF가 나쁜 이유: R을 심박이 섞인 data에서 추정했다. σ 추정 (원인 2)과 같은 오염 문제가 filter 설계에서도 나온다

## 정리된 원리

1. **filter 선택 기준 (일반, 계산 가능):** nuisance를 지우면 유효 SNR = ρ · A/σ_흰잡음, 안 지우면 A/σ_전체 (σ_전체는 nuisance 포함). 큰 쪽을 고른다
   - STAT: 5 (안 지움) vs 2.2 (지움) → 지금 계수가 맞다
   - ECG: 매우 작음 (기저선이 σ를 지배) vs 0.47 × (13–100) → 합 0이 맞다
   - 즉 합성 data의 표준 계수는 바꿀 이유가 없다 (golden vector, testbench, 보정값 그대로)
2. **data에서 추정하는 모든 값 (σ, R)은 목표 신호에 오염된다.** 추정기는 목표에 대한 영향이 제한되어야 하고, 아니면 오염 정도 g를 유효 범위로 표시해야 한다
3. **보장 범위:** 잡음이 만드는 false alarm만. 간섭 (T파 등)은 범위 밖

---

# 1층 pilot (11/13 4차): 실제 잡음 (NSTDB) + 위치를 아는 pulse 주입

```
cd host && python realdata/l1_injection.py     # 2초 -> host/realdata/l1_results.csv
```

- 잡음: NSTDB bw (기저선), em (전극 움직임), ma (근육), 각 64 page 창 8개 (4 창 × 2 channel). MIX = ma, em, bw, em 16 page씩
- 주입: STAT pulse 50개, 두 filter에 같은 입력. 크기 = 지금 filter 기준 5 × (page σ의 중앙값)
- FIXED τ = round(k · 창 전체 σ_y) (한 번 보정한 oracle), ADAPTIVE K = k_to_K(k). golden model 그대로

진단 (잡음만): kurtosis bw 8.0, em 0.4, ma 5.0 / page σ 변화폭 (최대/최소) bw 28×, em 3.8×, ma 20×

지금 filter (sine), k = 4, 창 평균:

| 잡음 | FIXED F1 | ADAPTIVE F1 | FIXED k_eff (p10–p50–p90) | ADAPTIVE k_eff | ADAPTIVE FP (Gaussian 예상 2.0) |
|---|---|---|---|---|---|
| bw | 0.34 | **0.71** | 3.2–6.6–14.9 | 4.2–4.7–5.8 | 0.0 |
| em | 0.74 | 0.75 | 3.0–4.5–7.0 | 4.0–4.3–4.7 | 3.5 |
| ma | 0.29 | **0.66** | 2.9–6.2–12.8 | 3.9–4.6–6.2 | 4.1 |
| MIX | 0.40 (FP 27) | **0.69** (FP 7) | 2.8–5.1–16.9 | 3.9–4.3–5.8 | 7.0 |

1. **핵심 기여가 실제 잡음에서 성립한다.** 같은 page 2-pass threshold가 k_eff를 k 근처로 묶는다 (p10–p90 약 4–6, 고정은 3–17). 잡음 크기가 변하는 bw, ma, MIX에서 F1이 약 2배. 크기가 거의 일정한 em에서는 차이 없음 (대조군 역할)
2. **예측은 Gaussian보다 FP가 1.75–3.5배 많다** (em 1.75, ma 2.0, MIX 3.5). 꼬리가 두꺼울수록 커진다 (원인 3). 10% 안으로 맞던 합성 data와 다르다. 해법 후보: Q 대신 잡음 구간에서 잰 꼬리로 보정
3. P_D 0.55–0.65는 검출기 문제가 아니다: pulse 크기를 고정했고 page σ가 20배 넘게 변해서 시끄러운 page에서는 A/σ가 작다
4. **내가 제안한 filter 선택 규칙 (G_h / σ_h, 즉 유효 SNR 최대)은 틀렸다.** 8개 중 대부분 합 0 filter를 골랐지만 em, ma, MIX에서 FP 185–328로 무너졌다 (F1 0.23–0.38, 지금 filter는 0.66–0.75). 합 0 filter는 고주파를 통과시켜 잡음의 두꺼운 꼬리와 burst가 그대로 남는다. SNR은 detection 쪽만 보고 false alarm 쪽 (꼬리)을 안 본다. 올바른 기준은 "같은 false alarm에서의 detection"이고, 그러려면 꼬리를 알아야 한다 (C3)
   - 결론: 실제 잡음에서도 지금 filter가 낫다. page마다 filter 바꾸기, SNR 규칙은 버린다. ECG에서 합 0이 좋았던 것은 ECG의 A/σ가 13–100으로 매우 컸기 때문이다

## 정정 (4차 추가): FP 예측 실패의 원인은 꼬리보다 page 안 변화

- 위 2번 ("Gaussian보다 1.75–3.5배")은 k = 4의 작은 수만 본 잘못된 요약이다
- 창 하나 빼고 같은 종류 나머지로 보정해 예측 (leave-one-window-out), 지금 filter ADAPTIVE:

| 잡음 | k | 실제 FP 평균 (범위) | Gaussian 예측 | 보정 예측 오차 / Gaussian 오차 |
|---|---|---|---|---|
| bw | 3 | 0.2 (0–1) | 39.7 | 0.4 / 39.4 |
| em | 3 | 26.0 (2–75) | 39.7 | 27.4 / 27.8 |
| em | 4 | 3.5 (0–12) | 2.0 | 5.0 / 4.0 |
| ma | 3 | 23.5 (5–40) | 39.7 | 11.1 / 16.2 |
| ma | 4 | 4.1 (0–10) | 2.0 | 3.3 / 3.1 |

- 같은 잡음 종류 안에서도 창마다 크게 다르고, 보정해도 오차가 그대로다 → 꼬리 모양 (고정된 성질)이 원인이면 보정으로 줄어야 한다. 줄지 않으니 원인은 page 안에서 잡음이 변하는 것 (A3)
- bw: 기저선이 mean|y|를 키워 τ가 높아짐 (C1) → FP ≈ 0, 대신 P_D 0.55
- 전송량: k ≥ 4에서 FP (0–12)가 event 수 (50)보다 작아 M_out, speedup 예측 오차는 작다

---

# 5차: 근본 원리 → 개선안 (V6) 시험

```
cd host && python realdata/local_cfar.py      # V0 지금 / V4 국소 크기 / V5 국소 위치+크기 / V6 국소 위치 + page 크기
```

## 시도와 실패에서 나온 원리
1. 국소 σ (block 128, 자기 block 포함, V1/V2): STAT F1 0.92 → 0.28. **자기 가림**: pulse가 자기 block σ를 약 75% 키운다 → 판정 sample은 자기 추정에 들어가면 안 된다 (radar CFAR의 guard cell)
2. guard를 둔 국소 σ (V4): 합성은 비슷, 실제 잡음은 FP 증가 (ma 4 → 15–36). **목표에 강건한 추정기는 잡음 burst에도 똑같이 강건하다** → burst에서 τ가 낮아진다. σ만으로는 짧은 burst와 목표를 구분할 수 없다. 구분 단서는 시간 척도뿐
3. 그래서: **위치 (기저선)는 짧은 창, 크기 (σ)는 긴 창 (page)**. 기저선은 빨리 움직이고 (국소가 이득, V5의 bw / ECG), 크기는 page 전체가 가장 안정적이었다 (V0)

## V6 정의
- block L = 128 = pulse 길이의 8배 (자기 오염 ≤ 1/8; 결과를 보고 고른 값 아님)
- loc_b = 이웃 block (b±1, b±2, page 안, b 제외) 평균의 중앙값
- τ_j = k · √(π/2) · mean_page |y − loc|, 판정 y − loc_b > τ_j
- filter는 지금 계수 그대로 (SNR 손해 없음)

## 결과: 각 방식의 가장 좋은 k (3, 4, 5 중) F1

| data | V0 (지금) | V6 | 차이 |
|---|---|---|---|
| STAT | 0.92 | 0.89 | −0.03 |
| NONSTAT | 0.83 | 0.83 | 0 |
| dense 7/page | 0.94 | 0.91 | −0.03 |
| bw (실제 잡음) | 0.84 | **0.98** | +0.14 |
| em | 0.76 | **0.91** | +0.15 |
| ma | 0.68 | **0.78** | +0.10 |
| MIX | 0.70 | 0.74 | +0.04 |
| ECG, 지금 계수 | 0.26 | **0.81** | +0.55 |
| ECG, 합 0 계수 | 0.95 | 0.95 | 0 |

- 같은 k에서 비교하면 안 된다: V0는 기저선이 τ를 부풀려 실제 잡음에서 사실상 더 높은 k로 동작한다. V6은 k가 빠른 잡음 기준으로 제 뜻을 갖게 한다
- 합성 data 비용은 최대 0.03, 실제 잡음 이득은 0.04–0.15, ECG를 표준 계수로 처리 가능 (0.81)
- **남는 한계**: 창마다 FP 수가 흔들리는 문제 (A3, page 안 σ 변화)는 V6도 그대로다. 원리 2의 모호성 (짧은 burst vs 목표)은 크기 기반 검출기로는 못 푼다. 모양 정보 (판별)가 필요하다

## 하드웨어로 옮기면
- pass 1: block별 Σy (page당 16개, block 평균 = Σ >> 7, 나눗셈 없음)
- firmware: block마다 이웃 ≤ 4개의 중앙값 (정렬 4개), loc 16개를 accelerator에 씀
- pass 2: Σ|y − loc_b| → τ (지금 tau_from_sum 그대로)
- pass 3: y − loc_b > τ로 detect
- 비용: page당 pass 1개 추가 (+1,024 cycle, link 시간에 비해 작음). P3 accelerator, I2 CSR, P5 firmware, P1 golden, `02` 알고리즘이 바뀐다
- 지금 ADAPTIVE는 그대로 두고 새 mode로 추가하면 MS1–MS6에 위험이 없다

---

# 6차: 선행연구 조사 → 우리 실패 원인과 대응

| 우리 원인 | 같은 문제를 다룬 분야 | 그 분야의 해법 | 우리 구조 (같은 page 여러 번 읽기)에 옮기면 |
|---|---|---|---|
| C1 기저선 (위치) | SAR two-parameter CFAR, ECG baseline 제거 | 판정 칸 둘레의 background ring에서 평균 μ와 σ를 따로 추정, guard 폭 ≥ 가장 큰 목표. ECG는 median 200 ms → 600 ms 직렬로 QRS / P / T를 지우고 기저선만 남김 (창 > event 길이) | V6 (이웃 block 중앙값으로 위치, guard = 자기 block). 이미 시험: 실제 잡음 +0.04–0.15 |
| C2 목표 오염 (크기) | radar OS / TM / censored mean level (CMLD), automatic censoring (ACMLD, Himonas & Barkat 1992), excision CFAR, CLEAN. 신경 spike: σ = median\|x\| / 0.6745 (Quiroga 2004) | 의심 칸을 지우고 (censor) 다시 추정한 뒤 detect하는 2단계 | pass 하나 더: 예비 τ0로 큰 값을 잘라 (winsorize: min(\|y−loc\|, c·τ0)) 합을 다시 잼. 개수로 나눌 필요 없어 나눗셈 불필요. Gaussian에서 기댓값이 계산되어 예측 model 유지 |
| A3 burst vs 목표 모호성 | VI-CFAR (Smith & Varshney 2000), STA/LTA (지진) | 2차 통계 (variability index)와 앞/뒤 창 평균비로 "균일 / 여러 목표 / clutter 경계"를 판정하고 추정기를 고름. 목표는 좁고 clutter는 넓다는 공간 (시간) 범위가 구분 단서. 판정이 틀리면 성능 저하 (알려진 한계) | V6가 이미 내는 block별 합으로 page 안 균일성 (block 크기의 흩어짐)을 재고, 불균일하면 국소 크기 (guard 포함), 균일하면 page 크기 |
| 4 간섭 / 모양 | NEO (Teager), Pan-Tompkins | NEO는 짧고 고주파인 transient를 강조 (하드웨어 저렴) 하지만 한 비교에서 \|x\|와 비슷. Pan-Tompkins는 검출 결과로 신호 / 잡음 수준을 따로 갱신 (decision feedback) + T파 구분 + 불응기 | 우선순위 낮음. decision feedback은 page 간 기억이 필요해 같은 page 원칙과 충돌 |

정리: 우리가 찾은 원리 (guard, 위치 / 크기의 시간 척도 분리, 강건성과 burst 모호성)는 radar CFAR에서 이미 정립된 틀과 같다. 새로움은 CFAR 변형 자체가 아니라, (1) 그 다단계 추정을 SSD의 "열린 page 다시 읽기가 거의 공짜"인 구조에 bit-exact로 옮긴 것, (2) 예측 가능성을 유지하는 형태 (winsorize처럼 기댓값이 닫힌 식인 추정기)를 고른 것, (3) 실제 잡음에서 검증한 것

다음 시험 (golden prototype): V0 → V6 → V6 + winsorized 크기 → + 균일성 판정 (VI) ablation, 합성 / 실제 잡음 / ECG

---

# 7차: 단계별 비교 (ablation)

```
cd host && python realdata/ablation.py      # 4초
```

상수는 실제 data를 보지 않고 정함: winsor a = 3 (관례), w(a) = 0.797 (Gaussian 기댓값), γ = 1.475 (균일한 Gaussian page의 1%만 불균일로 판정되게 모의실험)

각 방식의 가장 좋은 k (3–5) F1 / FP 평균 [창 사이 범위]:

| data | V0 지금 | V6 + 위치 (C1) | V7 + winsor (C2) | V8 + 균일성 판정 (A3) |
|---|---|---|---|---|
| STAT | 0.92 / 2 | 0.89 / 2 | 0.89 / 2 | 0.89 / 2 |
| NONSTAT | 0.83 / 0 | 0.84 / 2 | 0.84 / 2 | 0.83 / 3 |
| dense7 | 0.94 / 9 | 0.91 / 2 | 0.92 / 6 | 0.91 / 6 |
| bw | 0.84 / 0.2 [0–1] | **0.98** / 1.5 [0–6] | 0.98 / 2.1 | 0.93 / 5.5 |
| em | 0.80 / 10.4 **[0–34]** | **0.91** / 2.4 **[0–6]** | 0.92 / 2.5 [0–7] | 0.87 / 6.6 [1–18] |
| ma | 0.71 / 7.9 [1–13] | **0.78** / 18.9 [9–28] | 0.77 / 15.5 | 0.78 / 14.8 |
| MIX | 0.70 / 0 | 0.74 / 5 | 0.72 / 7 | 0.72 / 3 |
| ECG (지금 계수) | 0.26 | **0.81** | 0.82 | 0.82 |

1. **V6 (위치)만 효과가 크다.** 실제 잡음 +0.04–0.14, ECG +0.55. 합성 data 비용 0.03 (위치 추정의 분산: 이웃 4 block 중앙값, 약 0.15σ)
2. **창마다 FP가 흔들리던 문제의 상당 부분은 사실 C1이었다.** em에서 FP 범위 0–34 → 0–6. 저주파 성분이 page마다 다르게 σ̂를 키우던 것이 원인
3. **V7 (winsor)은 F1 변화 없음 (±0.01).** 우리 data에서는 목표 오염이 작다. 촘촘하고 큰 event에서 τ가 k를 지키는지 (예측) 쪽 효과는 F1로 안 보이므로 따로 재야 함. 지금 근거로는 채택하지 않는다
4. **V8 (균일성 판정)은 오히려 나빠짐** (bw 0.98 → 0.93, em FP 범위 0–7 → 1–18). VI-CFAR 문헌이 말하는 "판정이 틀리면 성능 저하" 그대로. 짧은 burst와 목표의 모호성은 크기 통계로 풀리지 않는다 (5차 원리 2 재확인)
5. Gaussian에서 V6의 FP는 V0와 같다 (STAT k = 3에서 45 vs 45) → 예측 model은 작은 재보정으로 옮겨진다

결론: 최소한의 원리적 설계 = **V6 (guard를 둔 국소 위치 + page 크기, two-parameter CFAR의 시간축 판)**. V7, V8은 측정된 이득이 없어 넣지 않는다 (더 복잡해질 근거 없음)
남는 한계: ma처럼 page 안에 짧은 burst가 많은 잡음 (FP 9–28). 모양 정보 없이는 원리적으로 못 줄인다

---

# 8차: 설계에 쓰지 않은 실제 data로 검증 (held-out)

```
cd host && python realdata/validate.py      # 8초
```

미리 고정: V0 vs V6, L = 128, k ∈ {3, 3.5, 4, 4.5, 5}, 각자 가장 좋은 k의 F1. data 변환 규칙: WFDB 기준값 (`200(1024)` 형식 포함), 잘리지 않는 가장 큰 2의 거듭제곱 배율 (NSTDB 저 SNR에서 13–20% clipping이 나서 규칙으로 고정; 처음엔 loader가 기준값을 잘못 읽는 버그도 있었음)

| data | 지금 계수 V0 | 지금 계수 V6 | 합 0 계수 V0 | 합 0 계수 V6 |
|---|---|---|---|---|
| (a) MIT-BIH 미사용 31 record | 0.19 | **0.88** (31개 중 30개 개선, 악화 0) | 0.974 | 0.974 |
| (b) NSTDB SNR 24 / 18 / 12 / 6 dB | 0.00 | **0.92 / 0.84 / 0.75 / 0.67** | 0.96 / 0.96 / 0.95 / 0.90 | 같음 |
| (b) NSTDB SNR 0 / −6 dB | 0.00 | 0.05 | 0.05 / 0.10 | 같음 (물리적 한계) |
| (c) EEG 배경 + 주입 (chb01 / chb02) | 0.50 / 0.65 | 0.49 / 0.63 | — | — |

1. **설계 때 결과가 처음 보는 data에서 재현된다.** MIT-BIH 미사용 31개에서 0.19 → 0.88 (설계 12개: 0.26 → 0.81)
2. **V6는 느린 nuisance가 있을 때 크게 이기고 (0.0–0.19 → 0.67–0.92), 없을 때는 조금 진다 (EEG −0.01 ~ −0.02, 합성 −0.03).** filter가 이미 DC를 지우면 (합 0 계수) 영향이 없다
3. **ECG만 놓고 보면 합 0 계수가 여전히 가장 좋다** (ECG의 A/σ가 커서. 2차의 filter 원리와 일치)
4. EEG는 두 방식 모두 FP가 많다 (21–78): EEG 배경의 짧은 transient = 원인 4 (간섭), 범위 밖
5. **SSD 입장의 원리 (minimax):** 저장장치는 어떤 data가 올지 모른다. V6는 최악의 경우 손해를 0.03 이하로 묶고, nuisance가 있는 data에서의 붕괴 (F1 ≈ 0)를 막는다. 모르는 data에 쓸 기본 설정으로 적합하다

---

# 9차: 조건을 만족할 것으로 본 다른 분야 실제 data — Kepler 행성 transit

```
cd host && python realdata/kepler_run.py     # 5초 (data: host/realdata/kepler/, MAST + NASA Exoplanet Archive)
```

미리 고정한 규칙: 대상 15 별 (확인된 행성, P 1–30 d, 지속 2–7.5 h, transit 하나의 카탈로그 SNR 5–25, 오탐 KOI 없는 별, kepid 순), 정답 = 조건 만족 행성의 transit (in-transit 80% 이상 유효), 다른 KOI transit 근처는 "무시", box filter (D = 지속 / 29.4 min), V0 vs V6, k 3–5
변환 버그 1건 수정: 원시 SAP가 44% clipping → "잡음 σ 1000 LSB, 단 clipping 없음" 규칙 (ECG와 같은 원칙)

| | 정답 보고 고른 최적 고정 τ (상한) | 고정 τ = k·σ (현실적 기준) | V0 (지금) | V6 |
|---|---|---|---|---|
| PDCSAP (파이프라인 보정) | 0.47 | 0.34 | **0.46** | 0.43 |
| SAP (원시) | 0.04 | 0.00 | 0.00 | 0.06 |

1. **핵심 기여가 다른 분야에서도 성립**: adaptive (V0)가 정답을 보지 않고도 상한 (0.47)에 0.01 차이, 현실적 고정 τ보다 +0.12
2. 절대 F1이 낮은 이유는 물리: Kepler 잡음은 상관된 red noise라 16 tap 평균으로 SNR이 안 오른다 (가장 좋은 별도 filter 출력에서 5σ, 카탈로그 SNR 20은 파이프라인 백색화 후 값)
3. SAP 원시는 어떤 threshold 검출기로도 안 된다 (상한 0.04): 망원경 계통 흔들림이 block보다 빠르다. V6 (0.06)가 상한보다 약간 낫지만 의미 없는 수준
4. **예측**: Gaussian 예측 (흰 / 같은 스펙트럼 대리 신호 모두)은 FP를 크게 적게 본다 (k = 4: 실제 24, 흰 28, 스펙트럼 2) → 꼬리가 두꺼움 (kurtosis(y) ≈ 3). 그러나 **같은 별의 앞 절반으로 꼬리를 한 번 보정하면 뒤 절반 FP를 맞힌다** (V0, k = 3 / 3.5 / 4: 비율 0.77 / 0.93 / 0.96; k ≥ 4.5는 FP 2–8개라 의미 없음)
5. **V6는 여기서 손해** (F1 −0.03, 보정 예측 비율 1.6–2.1): 기저선이 이미 지워진 data에서는 위치 추정의 흔들림만 남는다

## 결론 갱신
- V6는 "항상 기본값"이 아니라 **보정 시 nuisance 진단으로 켜는 mode**: 느린 nuisance가 있으면 (ECG, NSTDB) 붕괴를 막고, 없으면 (Kepler PDCSAP, EEG, 합성) 끈다. page마다 바꾸는 것이 아니라 센서 / data 종류마다 한 번 정한다
- 예측 주장: "Gaussian이면 식으로, 아니면 **센서별 1회 꼬리 보정**으로 예측한다" (Kepler PDCSAP에서 4–23% 이내). 보정은 page 안 잡음이 일정해야 (A3) 통한다 — NSTDB em / ma처럼 창마다 변하면 안 통한다 (4차)
- 조건을 완전히 만족하는 실제 data (Gaussian 흰 잡음 + 드문 event + 정답)는 아직 못 찾았다. 물리적으로 가장 유력한 후보는 radiometer 잡음이 지배하는 전파 pulsar single pulse (주기로 정답 계산 가능, dedispersion 필요)

---

# 10차: 근본 원인 재검토 + 실제 data 10종 (한 프로토콜, 미리 고정)

```
cd host && python realdata/bench10.py      # 80초. 새 data: gw/ cwru/ esc50/ seis/ (+ mseed.py: Steim2 decoder)
```

## 재검토
- 지금까지의 실패 (기저선, page 안 크기 변화, 꼬리, 상관, 오염)는 모두 한 가정의 조각: "잡음만의 y 분포는 Gaussian, 평균 0, 흰 잡음, page마다 크기 하나만 다르다". 조각마다 따로 고친 것 (V6, 진단으로 mode 켜기, 센서 보정)이 땜질이었다
- 일반 원리 (검출 이론의 불변성): 통계량을 성가신 위치 / 크기에 불변으로 만들고 (그 시간 척도에서), 남는 모양 (꼬리)은 한 번 보정한다. "얼마나 국소적으로 위치를 추정하나"는 mode가 아니라 편향-분산 균형 → 측정 가능한 기준 (잔차 크기 최소)으로 page마다 고른다 = **V9** (V0와 V6를 특수한 경우로 포함)
- 평가: data마다 F1 차이는 물리 (SNR) 차이가 크다 → 상한과 비교. ORACLE_G = 정답 보고 고른 최적 고정 τ, ORACLE_L = 주입 data에서 진짜 국소 잡음 평균 / σ를 아는 검출기

## 결과 (각 검출기의 가장 좋은 k, 평균 F1)

| data | 수 | ORACLE_G | ORACLE_L | FIXED | V0 (지금) | V6 | **V9** |
|---|---|---|---|---|---|---|---|
| 1 ECG MIT-BIH (실제 event) | 43 | 0.90 | — | 0.39 | 0.21 | 0.86 | **0.87** |
| 2 NSTDB ECG + 전극 잡음 | 36 | 0.57 | — | 0.00 | 0.00 | 0.55 | **0.56** |
| 3 Kepler PDCSAP transit | 15 | 0.47 | — | 0.34 | 0.43 | 0.41 | **0.43** |
| 4 Kepler SAP (원시) | 15 | 0.05 | — | 0.00 | 0.00 | 0.06 | **0.06** |
| 5 NSTDB 잡음 + 주입 | 24 | 0.80 | 0.98 | 0.64 | 0.75 | 0.88 | **0.89** |
| 6 EEG + 주입 | 84 | 0.61 | 0.87 | 0.55 | 0.58 | 0.56 | **0.58** |
| 7 지진 (IRIS) + 주입 | 6 | 0.93 | 0.92 | 0.84 | 0.59 | 0.86 | **0.90** |
| 8 음향 (ESC-50) + 주입 | 20 | 0.84 | 0.95 | 0.79 | 0.83 | 0.85 | **0.87** |
| 9 진동 (CWRU) + 주입 | 10 | 0.89 | 0.93 | 0.92 | 0.90 | 0.90 | **0.91** |
| 10 중력파 (LIGO) + 주입 | 6 | 0.93 | 0.99 | 0.69 | 0.61 | 0.72 | **0.90** |

1. **V9 하나의 규칙이 10종 모두에서 V0, V6 이상** (같거나 나음, 손해 없음). mode 스위치가 필요 없다
2. **V9와 ORACLE_G의 차이는 10종 모두 0.04 이내** (잡음이 변하는 5, 8에서는 오히려 넘음). data마다 F1이 다른 것은 대부분 물리 (상한 자체가 0.05–0.93)
3. **남는 여유 = ORACLE_L과의 차이** (EEG 0.58 vs 0.87, NSTDB 잡음 0.89 vs 0.98, 음향 0.87 vs 0.95, 중력파 0.90 vs 0.99): page 안의 국소 크기 변화. 진짜 잡음을 모르면 짧은 burst와 목표를 구분할 수 없어 (5차 원리 2) 추정기로는 못 따라간다
4. **예측**: 흰 Gaussian 식은 실제 data 대부분에서 크게 틀린다 (비율 0.0–35). 앞 절반 보정은 V9 k = 3.5에서 0.76–1.63 (대부분 0.9–1.1). FP가 거의 없는 set (지진, 중력파)은 판단 불가
5. 하드웨어: V9 후보 위치 (0, page, 512 / 256 / 128 block)는 128-block 합에서 모두 계산 가능. 후보별 Σ|y − loc|를 같은 pass에서 병렬 누적 (accumulator 5개) → 최소 선택 → pass 3 detect. pass 수는 V6와 같다 (3)

## 10차 정정: ORACLE_G 탐색 간격
- 처음 ORACLE_G는 50단계 탐색이라 성겼다 (진동에서 FIXED 0.92 > ORACLE_G 0.89로 보인 착시). 500단계로 다시: 5 → 0.81, 6 → 0.62, 7 → 0.94, 8 → 0.86, 9 → 0.93, 10 → 0.94, 4 → 0.06 (나머지 같음)
- ORACLE_G는 "모든 방식의 상한"이 아니라 **고정 threshold 방식의 상한**. adaptive는 잡음이 시간에 따라 변하면 넘을 수 있다 (진짜: 5 NSTDB 잡음 V9 0.89 > 0.81, 8 음향 0.87 > 0.86)
- V9 − ORACLE_G: −0.03, −0.01, −0.04, 0.00, +0.08, −0.04, −0.04, +0.01, −0.02, −0.04 → **10종 모두 0.04 이내, 2종은 넘음**
