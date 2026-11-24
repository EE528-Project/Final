# Experiments (v2, 2026-11-24)

> **v2 제안 (HJJ, LJH 합의 전, Q20).** 논문 v2 (`paper/esl_paper_overleaf/paper.tex`)의 그림 / 표를 채우는 실험. v1 실험 (E1–E10, S1, S1P)은 `archive/v1-1110/experiments.md`이고 결과는 `results/`에 그대로 있다 (아래 0절에서 재사용).
> **규칙:** 아래 parameter, data split, 운영점 규칙은 **결과를 보기 전에 고정**한다. 바꾸려면 이 문서를 먼저 고치고 `CHANGELOG.md`에 남긴다 (결과를 보고 고른 것처럼 보이지 않게).
> 공통 상수 (`defs.py`, `PAGE_SAMPLES` 등)와 RTL은 바꾸지 않는다. 창 크기가 다른 실험은 Python 실험 code에서만 한다.

## 0. 재사용하는 v1 결과 (다시 돌리지 않음)

| v1 실험 | 쓰는 곳 | 논문 위치 |
|---|---|---|
| E3, S1 board (600개 이상 run, 모두 bit-exact) | C8 | Table II 아래 문장 |
| E10 (core 일 firmware 361,203 vs HW 3,040 cycle/page, 깨어 있는 시간 8,612) | C9, X4의 PACT 값 | Table II, 본문 |
| E7 + 시간 model (link 약 5 Mbit/s에서 역전) | A1 | 본문 한 문장 |
| E9 (pass 수에 따른 cycle 3,708 / 4,805 / 8,612) | X3 energy model의 계산 cycle | Fig. 4 |
| Vivado (15,412 LUT 등, accelerator 2,432 LUT) | C7 | Table II (X7에서 분리 확인) |

## 1. 공통 정의

### 1.1 data (X1)

- **sensor node 신호 7종**, bench10 trial 그대로 (`host/realdata/bench10.py`, `write_vectors.py`): ECG MIT-BIH (43), NSTDB ECG + 전극 잡음 (36), NSTDB 잡음 + 주입 (24), scalp EEG + 주입 (84), 지진 + 주입 (6), 환경 음향 + 주입 (20), 베어링 진동 + 주입 (10). 합계 223 trial
- 뺀 것: Kepler PDCSAP / SAP, 중력파 (sensor node 신호 아님)
- 통제용 합성: NONSTAT (잡음 ×1, ×2, ×0.5, ×1, 16 page마다), STAT
- **split (미리 고정):** trial index 짝수 = 고르기용 (A), 홀수 = 보고용 (B). 운영점과 k는 A에서 고르고 B에서 보고한다
- 선택 (결과를 보고 정하지 않는다, 11/26까지 LJH와 결정): 실제 event가 있는 sensor data 1종 추가 (CWRU 고장 베어링 충격 또는 지진 catalog P파)

### 1.2 검출기 (모두 같은 16-tap filter 출력 y를 입력으로)

| ID | 검출기 | 정의 (parameter는 고정) | knob |
|---|---|---|---|
| D0 | 고정 τ, 정답으로 고름 (상한, 참고용) | trial마다 truth로 F1 최대인 τ | – |
| D1 | 고정 τ, 설치 때 보정 | τ = k · σ, σ = 그 trial 첫 page (2,048 sample)의 √(π/2)·mean\|y − mean y\| | k |
| D2 | running mean / deviation | 지수 평균, 시간 상수 (기저선, 잡음) = (128, 2,048), 보조로 (32, 512) | k |
| D3 | STA/LTA | 입력 \|y − 기저선(D2의 128)\|, STA 16 sample (template 길이), LTA 1,024 sample, ratio > knob | ratio |
| D4 | median (MAD) threshold | 직전 2,048 sample 창에서 기저선 = median(y), σ = median\|y − 기저선\| / 0.6745, 128 sample마다 갱신, τ = k · σ | k |
| D5 | CA-CFAR | 양쪽 reference 64 sample, guard 16 sample, 잡음 = reference의 mean\|y − mean\|, τ = k · √(π/2) · 잡음 | k |
| D6 | OS-CFAR | D5와 같은 cell, 잡음 = \|y − median\|의 3/4 순위값 (Gaussian 보정 상수 포함) | k |
| P | **PACT (ROBUST)** | golden (`02` 3.5), page = 창 | k |

- 사건 정의는 모두 같다: 연속해서 넘은 sample 묶음 = event 1개, 위치 = 그 안의 최대
- D1–D4는 쓸 때 (data가 들어오는 순서대로, causal) 도는 방식이다. 읽을 때 쓰면 query 시작에서 상태를 0으로 둔다 (X6)
- D5, D6은 앞뒤 80 sample을 보는 고정 창 (지연 80 sample)
- knob grid (고정): k = 1.5 … 6.0, 0.25 간격. STA/LTA ratio = 1.5 … 8.0, 0.25 간격

### 1.3 지표

| 지표 | 정의 |
|---|---|
| recall | TP / 진짜 event 수. 맞춤 규칙은 `02` 6절 (허용 ±8 sample, ECG 박동 ±54) |
| precision, F1 | `02` 6절 |
| bytes | 보낸 payload = 8 · M + 2 · (event 주변 raw 창 W2 = 128 sample의 합집합 sample 수) (M = event 수, 창이 겹치면 합친 구간만 센다, Q21). 2단이 파형을 봐야 하므로 창을 기본으로 센다. event 목록만 (8 · M)은 보조 열로 함께 적는다. 백분율은 raw byte (2 B × sample 수) 대비. protocol overhead (I1)는 따로 적는다. host의 2단 계산은 node energy에 넣지 않는다 |
| **bytes@R95** | **운영점:** 검출기마다 7종 평균 recall ≥ 0.95를 만족하는 knob 중 평균 bytes가 가장 작은 하나 (모든 종에 같은 knob, split A에서 고름). split B에서 bytes, recall (종별 최소 포함), precision, F1을 보고 |
| bytes@R99 | 같은 규칙, 0.99 |
| step FA | NONSTAT에서 잡음이 2배가 된 직후 page의 거짓 event 수 (100 log 평균) |
| 일관성 | one-page query와 whole-log query의 event가 같은 page 비율 (X6) |
| query energy | 1.4절 식 |

### 1.4 energy model (datasheet 추정, 모든 방식에 같은 식)

```
 E_query = E_read + E_buf + E_cpu + E_radio
 E_read  = N_tR * E_tR + B_out * e_o
 E_cpu   = C * e_c
 E_radio = 8 * bytes * e_b
```

| 기호 | 뜻 | 값 (기본, X0a로 칩마다 바꿈) |
|---|---|---|
| N_tR | array 읽기 횟수 (X3에서 page register 상태를 흉내 내어 셈) | – |
| E_tR | array 읽기 한 번 energy = I_read · V · tR | 25 mA · 3.3 V · 50 µs = 4.1 µJ (논문 NAND) |
| B_out | page register에서 내보낸 byte 수 (pass 수 × 읽은 byte) | – |
| e_o | 출력 byte당 energy | (24 mA · 3.3 V + 16 mA · 1.8 V) / 200 MB/s = 0.54 nJ/B |
| E_buf | 어긋난 창이 쓰는 SRAM buffer의 접근 energy | 접근 byte × e_sram, e_sram은 문헌값 (X0a에서 출처 확인) |
| C, e_c | core cycle 수, cycle당 energy | e_c = 156 pJ (nRF52840) |
| bytes, e_b | 보낸 byte, bit당 radio energy | e_b = 14.4 nJ/bit (BLE, protocol overhead 없는 하한) |

- 쓰기 energy는 모든 방식에 같아서 뺀다 (A6)
- 모든 숫자에 "datasheet 추정"을 붙인다

## 2. 실험

### X0a. NAND 동작 확인 (datasheet 조사)

- **질문:** page register를 tR 1번 뒤 여러 번 출력할 수 있나 (A8)? page 크기, plane 수, multi-plane read, cache read, tR, 읽기 / 출력 전류는?
- **방법:** SPI NAND 3종 이상 (Micron, Winbond, Kioxia, GigaDevice 중) + parallel SLC 1종의 datasheet. 명령 단위로 확인: "page read to cache" 뒤 "read from cache"를 column 주소를 바꿔 반복할 수 있는지
- **출력:** 표 `results/X0a_nand.csv` (칩, page B, plane, tR, I_read, 출력 속도, I_out, 반복 출력 가능, multi-plane, cache read, 출처 URL / 쪽). X3 energy의 칩 설정 D1–D4로 쓴다
- **완료:** 3종 이상에서 반복 출력 가능 여부가 출처와 함께 확인됨. 안 되는 칩이 있으면 그 칩은 pass마다 tR로 센다
- 담당 HJJ, 11/26

### X0b. 2단 구조 문헌 (C1)

- **질문:** 범용 1단 → 특화 2단 구조의 예가 실제로 있나, 출처는?
- **방법:** 지진 (STA/LTA trigger → picker), neural (threshold → spike sorting), radar (CFAR → 분류), MEMS (wake-up interrupt → MCU), 진동 (RMS threshold → 진단) 각각 1개 이상의 원문 (논문, datasheet)
- **출력:** 출처 목록 (서지 확인), 논문 Introduction 2문단의 인용
- **완료:** 4개 분야 이상에서 원문 확인. 확인 못 한 예는 논문에서 뺀다
- 담당 HJJ, 11/26

### X1. data 준비

- 1.1절 7종을 `vectors/`에서 고르는 목록과 split (A / B) 파일. 추가 data를 넣기로 하면 그 변환 script (label 규칙은 넣기 전에 고정)
- **완료:** 7종 223 trial의 목록과 split이 고정되어 commit됨
- 담당 HJJ, 11/25

### X2. 1단 비교: recall vs 보낸 byte (C4, 논문 Fig. 3, Table I)

- **질문:** 같은 recall에서 PACT는 범용 trigger보다 적게 보내는가?
- **data:** X1 7종 (split A로 고르고 B로 보고). 보조: NONSTAT (step FA)
- **방법:** 1.2절 D0–D6, P를 knob grid 전체로 실행 (Python. PACT는 golden, 나머지는 새 실험 code)
- **출력:**
  - Fig. 3: 가로 = bytes (raw 대비 %, log), 세로 = 7종 평균 recall, 검출기마다 knob으로 그린 곡선 하나, 운영점 표시
  - Table I 열: bytes@R95, recall (종별 최소), precision, step FA, 일관성 (X6), energy (X4)
  - `results/X2_curves.csv` (검출기, knob, 종, trial, recall, precision, bytes), `results/X2_summary.csv`
- **완료:** 모든 검출기의 곡선과 운영점이 split B 기준으로 나옴. 운영점 규칙을 바꾸지 않음
- 담당 HJJ (검출기 Python, 채점), 12/3

### X3. 창 크기와 align (C6, 논문 Fig. 4)

- **질문:** (A) align한 창의 크기 W는 얼마가 좋은가 (B) 같은 W에서 page에 맞춘 창과 어긋난 창은 무엇이 다른가 (C) 그 답이 칩의 page 크기와 plane 수에 따라 어떻게 바뀌나
- **설정:**
  - 축 A: W = 512, 1,024, 2,048, 4,096, 8,192 sample (1–16 KB), offset 0. block 128 sample 고정. 기저선 후보는 W 안에 4개 이상 묶음이 생기는 크기만 쓴다 (W = 512면 128 묶음만)
  - 축 B: 같은 W에서 offset o = W/2 (page 경계와 어긋남), 그리고 running (D2)
  - 칩 설정: X0a의 D1–D4 (예: SPI NAND 2 KB / 4 KB, parallel SLC, page가 큰 칩)
- **방법:**
  1. 정확도: PACT 규칙을 창 크기 W와 offset o를 받도록 일반화한 Python (float). **검증:** W = 2,048, o = 0에서 golden과 7종 F1 차이 ≤ 0.005
  2. N_tR, B_out, buffer byte: page register (plane 수만큼, cache register 있으면 포함) 상태를 흉내 내는 계산으로, 3 pass의 읽기 순서를 그대로 따라 센다. buffer를 쓰는 경우와 다시 읽는 경우를 둘 다 센다
  3. energy: 1.4절 식, 칩 설정마다
- **지표:** k = 3.5와 bytes@R95 운영점 각각에서 recall, precision, bytes, step FA (NONSTAT, 잡음 step은 page 경계에 있음), query energy (항목별)
- **출력:** Fig. 4 (가로 = W, align / 어긋남 marker, 세로 = query energy (쌓은 막대: array 읽기, 출력, radio), 보조 축 = recall, 칩의 page register 크기를 세로선), `results/X3_window.csv`
- **완료:** 5개 W × 2 offset × 칩 설정의 표가 나오고, 검증 조건을 만족함
- 담당 HJJ, 11/30

### X4. 같은 platform energy (C9, Table I energy 열)

- **질문:** 각 검출기를 같은 RISC-V core에서 돌리면 query energy는 얼마인가?
- **방법:** D1–D6과 Pan-Tompkins를 firmware C로 구현해 page당 core cycle을 잰다 (RTL simulation의 real core 또는 board). PACT HW는 E10 값을 쓴다. cycle과 읽기 횟수를 1.4절 식에 넣는다
- **대안 (시간이 없을 때):** 연산 수 × 연산당 cycle 모델, 기존 firmware ROBUST 측정 (361,203 cycle/page)으로 보정. 이 경우 표에 "model"이라고 적는다
- **출력:** `results/X4_cycles.csv`, Table I energy 열
- **완료:** 모든 검출기의 cycle/page가 측정 (또는 표시된 model)으로 나옴
- 담당 LJH (firmware, P5), 12/3

### X5. ECG 2단까지 (C5, Table I 아래 두 행)

- **질문:** PACT를 1단으로 쓰고 host에서 특화 2단을 돌리면, node에서 특화 검출기를 항상 돌리는 것과 비교해 최종 정확도, byte, energy, 다시 묻기는 어떤가?
- **data:** ECG MIT-BIH, NSTDB ECG (split A / B)
- **pipeline:**
  - B (기준): node에서 Pan-Tompkins를 쓸 때 항상 실행, 박동 목록만 전송 (8 B / 박동). 다시 묻기 불가
  - A1 (우리, event만): PACT (k는 split A에서 1단 recall ≥ 0.99를 만족하는 가장 큰 k) → event 목록 전송 → host에서 Pan-Tompkins의 판정 규칙 (peak 적응 threshold, 200 ms refractory, searchback)을 event 목록에 적용. 기울기 검사 (T파 구분)는 raw가 없어 뺀다
  - A2 (우리, event + raw 창): A1과 같고, event마다 주변 raw 창 W2 = 128 sample (256 B)을 함께 받아 host에서 Pan-Tompkins 전체를 그 창에 적용
- **지표:** 최종 Se (recall), +P (precision), F1, 보낸 byte, query energy (X4), 다른 k로 다시 묻기 가능
- **주의 (미리 적음):** ECG는 page당 박동이 약 7.3개라 A2의 byte가 크다 (7.3 × 128 sample / 2,048 ≈ raw의 약 46 % 예상, Q21). 결과가 그렇게 나오면 그대로 쓰고, A1과 A2를 "byte vs 정확도" 선택지로 보인다
- **완료:** B, A1, A2의 split B 결과
- 담당 HJJ (pipeline, 채점) + LJH (Pan-Tompkins C, X4와 같이), 12/6

### X6. query 일관성 (C3, Table I 열)

- **질문:** one-page query가 whole-log query와 같은 답을 주는 page 비율은?
- **방법:** 기존 측정 (PACT 98.6 %, running 58 %)과 같은 방식으로 X2의 모든 검출기에 적용 (각 page를 한 page query로, 상태는 0에서 시작). 7종으로 다시 계산
- **출력:** Table I 일관성 열, `results/X6_consistency.csv`
- 담당 HJJ, X2와 같이 (12/3)

### X7. HW 비용 분리 (C7, Table II)

- **질문:** detector를 뺀 SoC와 detector의 LUT / FF / DSP / BRAM은 정확히 얼마인가?
- **방법:** Vivado hierarchical utilization report에서 accelerator instance를 분리
- **완료:** Table II의 "SoC without detector"가 계산값 (전체 − accelerator)이 아니라 report 값으로 바뀜
- 담당 LJH, 11/28

## 3. 일정 요약

```
 11/25 X1 -- 11/26 X0a, X0b -- 11/28 X7 -- 11/30 X3 -- 12/3 X2, X4, X6 -- 12/6 X5 -- 12/10 원고
```
