# Experiments (v2.1, 2026-11-26)

> **v2.1 (HJJ, 방향은 LJH 동의 11/24 카톡, 세부는 Q22).** v2 (11/24)를 외부 관점 review 2건 (`tmp/me/paper/review-methodology.md`, `review-systems.md`)에 맞춰 **결과를 보기 전에** 고쳤다. 바뀐 것은 `CHANGELOG.md` v2.1.
> 논문 v2 (`paper/esl_paper_overleaf/paper.tex`)의 그림 / 표를 채우는 실험. v1 실험 (E1–E10, S1, S1P)은 `archive/v1-1110/experiments.md`이고 결과는 `results/`에 그대로 있다 (0절에서 재사용).
> **규칙:** 아래 parameter, data split, 운영점 규칙은 **결과를 보기 전에 고정**한다. 바꾸려면 이 문서를 먼저 고치고 `CHANGELOG.md`에 남긴다.
> 공통 상수 (`defs.py`, `PAGE_SAMPLES` 등)와 RTL은 바꾸지 않는다. 창 크기가 다른 실험은 Python 실험 code (`host/exp2/`)에서만 한다.

## 0. 재사용하는 v1 결과 (다시 돌리지 않음)

| v1 실험 | 쓰는 곳 | 논문 위치 |
|---|---|---|
| E3, S1 board (600개 이상 run, 모두 bit-exact) | C8 | Table II 아래 문장 |
| E10 (core 일 firmware 361,203 vs HW 3,040 cycle/page, 깨어 있는 시간 8,612) | C9, X4의 PACT HW 행과 **PACT firmware 행** | Table I, II, 본문 |
| E7 + 시간 model (link 약 5 Mbit/s에서 역전) | A1 | 본문 한 문장 |
| E9 (pass 수에 따른 cycle 3,708 / 4,805 / 8,612) | X3 energy model의 계산 cycle | Fig. 4 |
| Vivado (15,412 LUT 등, accelerator 2,432 LUT) | C7 | Table II (X7에서 분리 확인) |

## 1. 공통 정의

### 1.1 data (X1)

- **설계에 쓴 data임을 밝힌다:** PACT의 기저선 후보 규칙 (V9)과 k 범위는 bench10 (아래 7종 포함)을 보며 정했다. 그래서 7종 결과는 "설계 data 위의 비교"이고, 설계에 쓰지 않은 data는 X1b (필수)다
- **배경 5 + ECG 2 = 7종** (v2의 "신호 7종"이라는 표현을 쓰지 않는다):

| 종 | 내용 | trial | group (독립 단위) | filter |
|---|---|---|---|---|
| ECG | MIT-BIH 41 record (bench10 43에서 **118, 119 제외**: NSTDB와 같은 박동), 앞 64 page | 41 | record (41) | 합 0 half-sine (`sine_zm`) |
| NSTDB-ECG | NSTDB 118 / 119 + 전극 잡음, SNR 24, 18, 12, 6 dB (운영점용), **0, −6 dB는 SNR 곡선만** | 24 (+12) | 원 record (2) | `sine_zm` |
| 잡음+주입 | NSTDB 잡음 bw / em / ma, 2 channel | 24 | 잡음 종류 (3) | half-sine (현재 계수) |
| EEG+주입 | CHB-MIT chb01_01, chb02_01, 6 channel | 84 | 환자 (2) | half-sine |
| 지진+주입 | IRIS BHZ 6 station | 6 | station (6) | half-sine |
| 음향+주입 | ESC-50 20 clip | 20 | src_file (16) | half-sine |
| 진동+주입 | CWRU 정상 97–100 | 10 | file (4) | half-sine |

- 주입 규칙은 bench10 그대로 (half-sine 16 sample, page당 0.78개, 간격 ≥ 64, peak = 5 × filter 잡음의 page std 중앙값, 정답 = t + 15). **"per-signal SOTA"라는 말은 7종 비교에 쓰지 않는다:** 이것은 "공통 front-end 위의 threshold 규칙 비교, 실제 배경 잡음 + 합성 target"이다
- ECG 계열은 실제 event (의사 annotation). 박동이 page당 약 7.3개라 A2 (드묾)를 어기는 **dense 경우**로 따로 설명한다
- 뺀 것: Kepler PDCSAP / SAP, 중력파. 기준은 v2 (11/24)에 결과 전에 정한 "sensor node 신호가 아님"이다
- 통제용 합성: STAT, NONSTAT (page 경계에 맞춘 step, best case), **NONSTAT-R (주 지표):** 같은 생성 규칙에서 잡음 배율 (×1, ×2, ×0.5, ×1)이 바뀌는 위치를 16 page마다 + page 안 균일 무작위 offset으로 둔다. seed 1–100
- **X1b (필수, 설계에 쓰지 않은 실제 event data 1종):** 1순위 지진 P파 pick이 있는 공개 data (SeisBench 계열, 100 Hz), 2순위 CWRU 고장 베어링 (충격 시각을 BPFI / BPFO 주기로 근사, 근사라고 명시). label 규칙과 허용 오차는 data를 받기 전에 이 절에 추가하고 commit한다. 11/30까지 받을 수 없으면 "한계"로 논문에 적는다

### 1.1b X1b 검증 규칙 (2026-11-26, data를 받기 전에 고정)

- **data 조건 (11/26 사용자):** 모든 data는 저전력 sensor node가 실제로 모으는 신호여야 한다. 설계 7종: ECG patch / Holter (ECG, NSTDB), 전극 잡음 (착용형 전극), 두피 EEG (착용형 EEG headset), 지진 (무선 field 관측 node), 환경 음향 (acoustic monitoring node), 베어링 진동 (무선 진동 sensor). X1b: SVDB 128 Hz = ambulatory ECG (Holter / patch 급 sampling), simulated spike 24 kHz = 이식형 신경 기록 implant (예: Rizk 2007의 96-channel implant). 관측소, 천문, 실험실 전용 신호는 넣지 않는다

- **목적:** 설계 (PACT, PACT-1P)와 baseline 구조 / knob을 7종 설계 data에서만 정하고, 설계에 쓰지 않은 data에서 그대로 보고한다. X1b data로는 아무것도 고르지 않는다
- **data 1 (실제 event, ECG):** PhysioNet MIT-BIH Supraventricular Arrhythmia DB (svdb), 78 record 전부, channel 0, 128 Hz, record 앞 64 page. int16 변환은 S1과 같은 규칙 (clip 없는 가장 큰 2의 거듭제곱 배). 정답 = beat annotation (`run_ecg.BEATS`), 위치 = annotation + 7 (filter 지연, sample 단위로 같음). 허용 ±19 sample (150 ms), D_merge 26 sample (200 ms). filter는 설계 ECG와 같은 `sine_zm` (128 Hz에 맞춰 다시 만들지 않음). group = record
- **data 2 (실제 spike 모양 기반 simulation, 정답 있음):** Leicester simulated extracellular recordings (Quiroga 2004 / Martinez 2009, `Simulator.zip`), C_Easy1, C_Easy2, C_Difficult1, C_Difficult2의 모든 noise level 파일. 24 kHz, 파일마다 전체 full page. int16 변환은 같은 규칙. 정답 = 파일의 spike time (sample), 허용 ±36 sample (1.5 ms), 보조 ±72. D_merge 16 sample. filter는 half-sine (현재 계수). spike 극성: 문서에 적힌 극성을 쓰고, 문서에 없으면 원 신호와 부호를 뒤집은 신호를 **둘 다** 보고한다. group = 난이도 묶음 (Easy1, Easy2, Difficult1, Difficult2)
- **simulation임을 밝힌다:** data 2는 실제 기록이 아니라 실제 spike 모양과 배경으로 만든 simulation이다
- **검출기와 운영점:** D1–D6, P (지금 PACT), P1m (PACT-1P pooled, K = 4, `host/exp2/dets.py` 이 commit의 정의 그대로), 보조 P1 (median). 운영점은 7종 설계 data 전체에서 고른 공통 (구조, knob): (i) 7종 각각 recall ≥ 0.95인 것 중 bytes 기하평균 최소, (ii) 7종 각각 ρ ≤ 2인 것 중 평균 recall 최대. X1b에서는 그대로 적용만 한다. 보조로 knob 곡선 전체 (recall vs ρ)도 그린다
- **판정 (미리 적음):** P1m의 (ii) 운영점 recall이 두 data 모두에서 가장 좋은 baseline − 0.01 이상이면 "같은 수준", group bootstrap CI가 겹치지 않게 높으면 "낫다", 아니면 "못 미침"으로 그대로 보고한다. P (지금 PACT)도 같은 기준으로 보고
- 결과가 나쁘게 나와도 규칙을 바꾸지 않는다

### 1.2 고르기와 보고 (split, 운영점, 통계)

- **group split:** 짝/홀 split을 버린다. 종 안에서 **leave-one-group-out (LOGO):** group 하나를 보고용으로 두고 나머지 group으로 knob과 구조 parameter를 고른다. 모든 group이 한 번씩 보고에 쓰인다
- **집계 순서:** trial → group 평균 → 종 평균. pooled 값 (TP 합 / 정답 합)은 부록
- **운영점 두 표:**
  1. **종별 knob (주 표):** 종 s 안 LOGO. 고르기 group에서 recall_s ≥ R (R = 0.95)을 만족하는 (구조, knob) 중 bytes가 가장 작은 것. 만족하는 것이 없으면 그 검출기는 그 종에서 "R 미달"로 표시
  2. **공통 knob (generality):** **leave-one-signal-out:** 6종 각각에서 recall ≥ R (종별 제약, 평균 제약 아님)을 만족하는 (구조, knob) 중 bytes 기하평균이 가장 작은 것을 골라 7번째 종에 보고
- **byte 예산 운영점 (infeasible 없음, 두 표에 함께):** 이상 bytes B_ideal = 정답 event만 보냈을 때의 bytes (같은 창 규칙). 초과비 ρ = bytes / B_ideal. 고르기 group에서 평균 ρ ≤ 2를 만족하는 것 중 recall이 가장 큰 것을 골라 보고. ρ ≤ 1.5도 함께
- **R99:** 같은 규칙, R = 0.99 (보조)
- **통계:** group 단위 cluster bootstrap 95 % CI (2,000회). group이 6개 이하인 종은 CI 대신 group별 값을 모두 보인다. 검출기 비교는 같은 trial 위의 paired 차이 (운영점에서 log byte 비)에 group 단위 Wilcoxon signed-rank, 6개 baseline 대 PACT에 Holm 보정

### 1.3 검출기 (모두 같은 16-tap filter 출력 y, **읽을 때 같은 query 조건**)

공통 규칙 (모든 검출기):
- **한쪽 비교:** event 후보 = (y − b[n]) > τ[n], b는 각 검출기의 기저선. 양쪽 비교 (|y − b|)는 보조 결과로만
- **event:** 넘은 sample의 연속 묶음 1개 = event 1개. **위치 = 묶음 안 argmax (y − b)** (trigger와 위치를 분리)
- **합치기:** 같은 검출기의 event가 D_merge 안이면 하나로 (큰 쪽 유지). D_merge = 16 sample (template 길이), ECG 계열 72 sample (200 ms, 360 Hz). 합치기 전 / 후 bytes 둘 다 적는다
- **query 조건:** 모든 검출기는 저장된 page를 읽을 때 돈다. causal 상태를 쓰는 검출기 (D2, D3)는 query 앞 **warm-up w page**를 더 읽어 상태를 채운다 (w ∈ {0, 1}, 비용은 X3 / X6 energy에 넣음). 고정 창 검출기 (D4–D6, P-slide)는 query 범위 밖 sample을 쓰지 않는다 (경계에서는 창을 안쪽으로 접음)
- **FIFO cap 없음:** Python 곡선은 page당 64개 제한을 두지 않는다 (golden과 다른 점, PACT float 검증은 cap이 안 걸리는 k에서)

| ID | 검출기 | 정의 | 구조 grid (LOGO 고르기에서 함께 고름) | knob |
|---|---|---|---|---|
| D0 | 고정 τ, trial마다 정답으로 고름 | trial마다 recall ≥ R인 τ 중 bytes 최소 (**고정 τ의 상한일 뿐**, upper bound라고 부르지 않음) | – | – |
| D1 | 고정 τ, query 시작 때 보정 | b, σ = query 첫 page의 mean, std. τ = k · σ | – | k |
| D2 | running mean / deviation | 지수 평균 기저선 (시간 상수 T_b), 잡음 = 지수 평균 \|y − b\| · √(π/2) (T_s), τ = k · 잡음. w = 0이면 상태를 query 첫 128 sample로 초기화 | T_b ∈ {32, 128, 512} × T_s ∈ {512, 2,048, 8,192} | k |
| D3 | STA/LTA | 특성 함수 c = (y − b)², b = EMA(128). STA = 평균 c (STA 창), LTA = STA 창 **앞**의 평균 c (lagged). trigger: ratio > knob, detrigger: ratio < 1 + (knob − 1) / 2. 위치는 [trigger 시작 − STA, 끝) 안 argmax (trigger 지연 보정) | STA ∈ {8, 16, 32} × LTA ∈ {256, 1,024, 4,096} | ratio |
| D4 | MAD threshold (Quiroga 형) | centered 창 W_m, 128 sample마다 갱신, b = median(y), σ = median\|y − b\| / 0.6745, τ = k · σ | W_m ∈ {512, 2,048, 8,192} | k |
| D5 | CA-CFAR | 양쪽 reference R_c, guard G_c, 16 sample마다 갱신. b = reference 평균, σ = reference 표준편차 | R_c ∈ {64, 256, 1,024} × G_c ∈ {16, 32} | k |
| D6 | OS-CFAR | D5와 같은 cell, 16 sample마다 갱신. b = reference median, σ = \|y − b\|의 75 % 순위값 / 1.1503 | D5와 같음 | k |
| P | **PACT** | `02` 3.5의 float 판 (후보 1 = block 평균 16개의 median), page = 창. X3 검증 조건을 만족해야 함 | – (구조는 설계 때 고정) | k |
| A1 | ablation: page-aligned MAD | D4를 창 = page로 (page 안 median / MAD) | – | k |
| A2 | ablation: sliding PACT | PACT 추정기를 centered 2,048 창으로, 128 sample마다 | – | k |

- **해석:** A1 − P = 추정기 기여, A2 − P = page align 기여 (정확도 쪽). align의 system 비용 쪽은 X3
- **knob grid:** k = 1.0 … 6.0, 0.25 간격 (21개). ratio = 1.1, 1.25 … 8.0 (0.25 간격, 1.1 포함)
- 구조 grid 크기 (2–9개)는 PACT 설계 때 본 변형 수 (V0, V6, V9, 후보 5개)와 비슷하게 맞췄다. 논문에 이 사실을 적는다

### 1.4 지표

| 지표 | 정의 |
|---|---|
| recall | TP / 정답 수. 허용: 주입 ±8 sample, ECG ±54 (150 ms, `host/realdata/run_ecg.py` `TOL`). 보조로 모든 종 ±64 (= W2/2, 2단이 받는 창) |
| precision, F1 | bench10 `make_scorer`와 같은 1:1 맞춤 |
| **bytes (주)** | 8 · M + 2 · (event마다 W2 = 128 sample 창의 합집합 sample 수), M = 합친 뒤 event 수 (Q21). 백분율은 raw byte (2 B × sample 수) 대비 |
| bytes (보조) | event 목록만 8 · M |
| ρ | bytes / B_ideal (1.2절) |
| step FA | NONSTAT-R에서 잡음이 2배가 된 위치 뒤 2,048 sample 안 거짓 event 수 (seed 100개 평균). NONSTAT (정렬)는 best case로 함께 |
| 일관성 | one-page query와 whole-log query의 event가 같은 page 비율 (X6, warm-up w마다) |
| query energy | 1.5절 식 |

### 1.5 energy model (datasheet 추정, 모든 방식에 같은 식)

```
 E_query = E_read + E_buf + E_cpu + E_radio
 E_read  = N_tR * E_tR + B_out * e_o
 E_buf   = B_buf * e_sram
 E_cpu   = C * e_c
 E_radio = 8 * bytes * e_b
```

| 기호 | 뜻 | 값 (기본, X0a로 칩마다 바꿈) |
|---|---|---|
| N_tR | array 읽기 횟수 (warm-up page 포함) | X3 page register 흉내로 셈 |
| E_tR | array 읽기 한 번 energy = I_read · V · tR | X0a 칩 값 (v2 기본 25 mA · 3.3 V · 50 µs = 4.1 µJ는 parallel 칩 값이라 SPI NAND 값으로 바꿈) |
| B_out, e_o | page register에서 내보낸 byte 수 (pass 수 × 읽은 byte), 출력 byte당 energy | e_o는 **bus에 따라 둘:** 외부 bus (SPI / ONFI, X0a 값), 내부 bus (controller / package 안, 보조) |
| B_buf, e_sram | buffer SRAM 접근 byte, byte당 energy | X0a 문헌값 |
| C, e_c | core cycle 수, cycle당 energy | e_c = 156 pJ (nRF52840, Cortex-M4 기준이라 RISC-V core와 다름을 명시) |
| bytes, e_b | 보낸 byte, bit당 radio energy | 14.4 nJ/bit (BLE, protocol overhead 없는 하한) |
| E_idle | query 동안 MCU / flash 대기 전력 × 시간 | 보조 항 (P_idle · t_query) |

- **A6 전제:** raw 보관이 system 요구다 (의료 기록 감사, 사후 재분석). 그래서 비교하는 모든 방식이 raw를 쓰고, 쓰기 energy는 빼도 된다. 이 전제 없이 "쓸 때 검출하고 raw를 버림"과 비교하려면 program / erase energy를 넣어야 한다 (X5 B에서 따로 보임)
- 모든 숫자에 "datasheet 추정"을 붙인다

## 2. 실험

### X0a. NAND 동작 확인 (datasheet 조사)

- **질문:** page register를 tR 1번 뒤 여러 번 출력할 수 있나 (A8)? page 크기, plane 수, multi-plane read (같은 page 주소 조건), cache read, tR, 읽기 / 출력 전류, standby 전류는?
- **방법:** SPI NAND 4종 이상 + parallel SLC 1종의 datasheet. "page read to cache" 뒤 "read from cache"를 column 주소를 바꿔 반복할 수 있는지를 문장과 쪽수로
- **출력:** `results/X0a_nand.csv`, `tmp/me/paper/X0a-nand-notes.md`. X3의 칩 설정과 1.5절 기본값
- **완료:** 3종 이상에서 반복 출력 가능 여부가 출처와 함께 확인됨
- 담당 HJJ, 11/26

### X0b. 2단 구조 문헌 (C1)

- **질문:** 범용 1단 → 특화 2단 구조와 "저장된 raw를 나중에 다른 기준으로 다시 본다"의 예와 출처
- **방법:** 지진, neural, radar, MEMS wake-up, 진동, ECG 각 1개 이상 원문. 재분석 사례 1개 이상
- **출력:** `tmp/me/paper/X0b-literature.md`, 논문 bibitem. 확인 못 한 예는 논문에서 뺀다
- 담당 HJJ, 11/26

### X1. data 준비

- 1.1절 표의 trial 목록과 group을 `results/X1_trials.csv` (종, trial id, group, 파일, 창, filter, 정답 수)로 고정해 commit. X1b 규칙도 이 문서에 먼저 적는다
- 담당 HJJ, 11/26

### X2. 1단 비교: recall vs 보낸 byte (C4, 논문 Fig. 3, Table I)

- **질문:** 같은 query 조건 (읽을 때)에서 PACT는 범용 threshold 규칙보다 같은 recall에서 적게 보내는가? 추정기와 page align 중 어디서 차이가 오는가?
- **data:** 1.1절 7종. 보조: NONSTAT-R / NONSTAT (step FA), **주입 SNR sweep** (peak / σ = 3, 4, 5, 6, 8)과 **pulse 길이 2개** (16 = template과 같음, 32 = 2배, mismatch), 주입 seed 3개
- **방법:** 1.3절 D0–D6, P, A1, A2를 구조 × knob grid 전체로 실행 (`host/exp2/`). 운영점은 1.2절
- **출력:**
  - Fig. 3: 가로 = ρ (log), 세로 = 종 평균 recall, 검출기마다 knob 곡선 (구조는 공통 knob 표에서 고른 것), 운영점 표시. 종별 곡선은 부록 / 보조 그림
  - Table I: 종별 knob 표 (bytes@R95 또는 R 미달, recall@ρ ≤ 2), 공통 knob 표, step FA, 일관성 (X6), energy (X4)
  - `results/X2_curves.csv` (검출기, 구조, knob, 종, trial, group, recall, precision, M, bytes, bytes_list), `results/X2_summary.csv`
- **완료:** 모든 검출기의 두 운영점 표와 곡선이 LOGO 기준으로 나옴
- 담당 HJJ, 12/3

### X3. 창 크기, align, warm-up의 system 비용 (C6, 논문 Fig. 4)

- **질문:** (A) align한 창 크기 W는 얼마가 좋은가 (B) 같은 W에서 page에 맞춘 창과 어긋난 창의 비용 차이 (C) **history가 필요한 검출기의 warm-up 비용 vs page-local** (D) 그 답이 칩의 page 크기, plane 수, query 길이에 따라 어떻게 바뀌나
- **설정:**
  - 축 A: W = 512, 1,024, 2,048, 4,096, 8,192 sample. block 128 고정. 기저선 후보는 W 안에 4개 이상 묶음이 생기는 크기만
  - 축 B: offset o ∈ {0, W/2}
  - **읽기 방식 4칸:** {aligned, misaligned} × {page register 다시 읽기 (3 pass), 1 pass + SRAM buffer}
  - 축 C: running (D2) + warm-up w ∈ {0, 1, 2} page vs PACT (w = 0)
  - query 길이: 1, 4, 16, 64 page
  - 칩 설정: X0a에서 3개 이상 (예: SPI NAND 2 KB / 4 KB page, parallel SLC)
- **방법:**
  1. 정확도: PACT 규칙을 W와 o를 받도록 일반화한 Python (float). **검증:** W = 2,048, o = 0에서 golden (`golden.detect`, ROBUST)과 7종 F1 차이 ≤ 0.005 (cap이 걸리지 않는 k = 3.5)
  2. N_tR, B_out, B_buf: page register (plane 수, cache register 포함) 상태를 흉내 내는 계산으로 읽기 순서를 그대로 따라 센다
  3. energy: 1.5절 식, 칩 설정과 e_o 두 값 (외부 / 내부 bus)마다
- **주장할 수 있는 범위 (미리 적음):** 외부 bus에서는 1 pass + buffer가 3 pass보다 energy가 작을 수 있다. 그러면 "buffer 없음"의 이득은 **면적 (SRAM 0)**으로만 말하고, energy 이득은 내부 bus 설정에서만 말한다
- **출력:** Fig. 4 (가로 = W 또는 query 길이, 쌓은 막대 = array 읽기 / 출력 / buffer / radio, 보조 축 = recall, page register 크기 세로선), `results/X3_window.csv`
- **완료:** 5 W × 2 offset × 4 읽기 방식 × 칩 설정 × query 길이의 표, warm-up 비교, 검증 조건 만족
- 담당 HJJ, 11/30

### X4. 같은 platform energy (C9, Table I energy 열)

- **질문:** 각 검출기를 같은 RISC-V core에서 돌리면 page당 core cycle과 query energy는?
- **방법:** D1–D6, Pan-Tompkins를 firmware C로 구현해 page당 cycle (RTL simulation 또는 board). **PACT는 HW (E10 3,040)와 firmware (E10 361,203) 두 행**을 함께 둔다 (HW vs SW 차이를 알고리즘 차이처럼 보이지 않게)
- **대안 (시간이 없을 때):** 연산 수 × 연산당 cycle model, PACT firmware 측정으로 보정. 표에 "model"
- **출력:** `results/X4_cycles.csv`, Table I energy 열
- 담당 LJH (firmware, P5), 12/3

### X5. ECG 2단까지 (C5, Table I 아래 행)

- **질문:** 같은 저장된 ECG log에 질문을 여러 번 할 때, PACT (node) + 특화 2단 (host)는 다른 방식과 비교해 최종 정확도, byte, **누적 energy**가 어떤가?
- **먼저 (재현):** Pan-Tompkins (PT) Python 구현을 360 Hz에 맞춰 (계수 재설계 또는 resampling, 방법 고정) MIT-BIH 표준 조건 (paced 4개 제외 44 record, 30분 전체, 시작 5분 뒤부터 채점 (bxb 관례), ±150 ms)에서 Se / +P를 잰다. 목표 ≥ 99.5 % / 99.5 %. 못 미치면 그 값을 그대로 쓰고 적는다
- **방식:**
  - B: 쓸 때 PT (node, 항상), 박동 목록 전송. raw도 쓴다 (A6 전제). 다른 질문은 할 수 없음
  - B': 읽을 때 PT firmware (node), 질문마다 다시 실행
  - C: 압축 raw 전송 (lossless, 2차 차분 + Rice code, bit 수를 계산)
  - A1': PACT event → host에서 적응 threshold + 200 ms refractory (PT라고 부르지 않는다: τ 아래 후보가 없어 NPKI 학습과 searchback이 동작하지 않음)
  - A2': PACT event + 창 W2 = 128 → host PT. **규칙:** 연속 timeline에 받은 창만 채우고 나머지는 0, PT 상태는 창 사이에서 유지
- **지표:** k grid 전체로 **최종 Se vs bytes 곡선** (infeasible 없음), +P, F1. energy는 query한 log 비율 f ∈ {1, 10, 100 %}와 질문 수 q ∈ {1, 3, 10}의 함수
- **C5를 미리 고친 문장:** 이기는 축은 "한 번 묻는 byte나 정확도"가 아니라 "같은 log에 다른 질문을 여러 번 할 때의 누적 node energy"다. ECG A2'의 byte는 raw의 약 46 % 이상 (page당 7.3박동 × 128 / 2,048)이라 C (압축)에 질 수 있다. 결과가 그렇게 나오면 그대로 쓴다
- **완료:** PT 재현 수치, B / B' / C / A1' / A2'의 곡선과 energy 표 (LOGO는 쓰지 않음: k는 곡선 전체를 보임)
- 담당 HJJ (pipeline, 채점, PT Python) + LJH (PT C cycle, X4와 같이), 12/6

### X6. query 일관성과 warm-up (C3, Table I 열)

- **질문:** one-page query가 whole-log query와 같은 답을 주는 page 비율은? stateful 검출기가 warm-up으로 같은 일관성을 얻으려면 얼마가 드는가?
- **방법:** X2의 모든 검출기 (공통 knob 운영점)에 대해, 각 page를 한 page query로 (warm-up w ∈ {0, 1, 2}) 실행해 whole-log 결과와 비교. 추가 tR과 energy는 X3 식
- **출력:** Table I 일관성 열 (warm-up 0과, 99 %에 필요한 w), `results/X6_consistency.csv`
- 담당 HJJ, X2와 같이 (12/3)

### X7. HW 비용 분리 (C7, Table II)

- **질문:** detector를 뺀 SoC와 detector의 LUT / FF / DSP / BRAM은 정확히 얼마인가? (DSP 36개 등 전체 숫자도 함께 보고)
- **방법:** Vivado hierarchical utilization report에서 accelerator instance를 분리
- **완료:** Table II의 "SoC without detector"가 report 값으로 바뀜
- 담당 LJH, 11/28

### X8. 닫힌 고리: host 2단이 probe로 1단을 맞추고 과거 log를 다시 묻기 (2026-11-27, 결과 전에 고정)

> 배경: X1b에서 1단의 기준 (template, knob)은 신호 종류 사이에서 옮겨 가지 않았고, 같은 종류 안에서는 옮겨 갔다 (LOGO). 선행연구: DIVA (USENIX ATC 2021)가 video camera에서 같은 구조 (저장된 과거 영상에 cloud가 학습한 operator 적용)를 했다. 1-D 저전력 node, 수십 byte 1단, open loop가 놓친 event 회복은 비어 있다 (`tmp/me/paper/1127-g1-prior-work.md`). 실행은 2 process (`host/exp2/_jobs.py`)

- **질문:** (층 1) 같은 node energy에서 고리가 open loop보다 recall이 얼마나 높은가 (층 2) 고리 안에서 어떤 1단이 가장 잘 맞춰지는가 (층 3) 2단 오류에 얼마나 강한가
- **data:** X1b의 SVDB ECG (78 record, 앞 64 page)와 simulated spike (pos / neg, 파일마다 앞 128 page). 설계 7종은 쓰지 않는다
- **probe와 평가:** record마다 probe = 앞 p page, p ∈ {1, 2, 4, 8}. 보조: p = 2를 무작위 위치 (seed = record 순번)로. 평가 = probe가 아닌 나머지 page 중 **p = 8 probe 뒤 구간** (모든 p에서 같은 평가 구간). 평가 query는 앞 15 sample filter history 포함 (Q23)
- **2단 (probe label):** (a) 정답 그대로 (b) 정답 + 오류: (놓침 m, 거짓 확정 f) ∈ {(10 %, 5 %), (20 %, 10 %)}, 거짓 확정 위치는 probe 안 균일 무작위, seed 고정 (c) ECG만 실제 2단: `pt.py` Pan-Tompkins를 probe raw에 fs = 128로 실행
- **고리가 맞추는 것 (모든 1단 같은 규칙):**
  1. template: 확정 event t마다 [t − 72, t + 72] 안에서 |x − 그 구간 median|이 최대인 c를 찾고, 구간 x[c − 8 : c + 8]를 median을 빼고 모아 평균 → 평균 빼기 (zero-sum) → 시간 반전 → Σ|h| = 32767로 정규화하고 정수로 반올림 (Σ|h| ≤ 32767 유지). 확정 event가 4개 미만이면 기본 template (그 data의 X1b filter)
  2. 1단 (구조, knob): 새 template의 filter 출력에서, probe 위 recall ≥ 0.95인 것 중 probe bytes 최소, 없으면 probe recall 최대 (같으면 bytes 최소). probe 채점은 2단 label 기준
  3. 1단: P (지금 PACT), D2, D3, D4, D5, D6. 구조 grid와 knob grid는 1.3절
- **open loop 기준:** O1 = 설계 7종 공통 운영점 (ii) (X1b와 같음), 기본 template. O2 = 같은 data set의 **다른 record**에서 고른 (구조, knob) (LOGO, 규칙 2와 같은 기준을 다른 record의 정답으로), 기본 template. R = raw 전부, L = 무손실 압축
- **채점:** 평가 구간, ECG ±19 sample, spike **±72** (X1b에서 spike 정답이 파형 시작 시각임을 확인해 X8의 주 허용으로 정함, ±36은 보조)
- **node energy:** probe raw 전송 (8 · 2 · p · 2,048 · e_b) + probe 읽기 + 평가 질의 (읽기: PACT 3 pass, 나머지 1 pass, + radio + 계산: PACT HW만 E10 값, 나머지는 미포함으로 표시) + 내려보내는 parameter (template 32 B + knob 2 B, host → node라 node 수신 energy는 BLE 수신 e_b와 같다고 둠). raw 대비 %
- **판정 (미리 적음):**
  - 층 1: 고리 (p = 2, 2단 (a))의 recall이 O1보다 0.20 이상 높고, energy가 raw의 50 % 이하이면 "고리가 open loop를 압도". O2와의 차이도 그대로 보고
  - 층 2: 같은 조건에서 P의 recall이 고리 안 최고 baseline − 0.01 이상이면 "같은 수준", group bootstrap CI가 겹치지 않게 높으면 "PACT가 가장 적합", 아니면 그대로
  - 층 3: (10 %, 5 %) 오류에서 recall 하락이 0.05 이하이면 "오류에 강함"
- **출력:** `results/X8_rows.csv.gz`, `results/X8_report.md`, `results/fig_X8.png` (가로 node energy % raw, 세로 recall, 방식별 점)
- 담당 HJJ. 결과가 나쁘게 나와도 규칙을 바꾸지 않는다

### X11. ECG patch: 새 박동 모양을 strip 하나로 배운 뒤 저장 log 전체를 다시 훑기 (2026-11-27, 결과 전에 고정)

> 배경: `tmp/me/paper/1127-code-prior-work.md`, `1127-drift-prior-work.md`. host가 template을 배워 내려보내고 node가 code를 보내는 것은 있다 (Navajas 2014, Luan 2018, Toumaz 특허). **저장된 과거 raw를 새 template로 node가 다시 처리하는 것은 1-D node에서 비어 있다.** ECG patch (Zio 계열)는 며칠치 raw를 저장하고 착용 중 strip을 무선으로 보내며 사후 구간 요청이 있다 (FDA K163512). 실행 2 process

- **질문:** (1) host가 처음 V를 담은 strip 하나로 V template을 배운 뒤, patch가 저장 log 전체를 다시 훑으면 strip 이전의 V 박동을 얼마나 되찾나 (앞으로만 적용 대비) (2) 박동마다 code (4 B)만으로 V / 비-V 판정과 PVC 부담률이 맞나 (3) radio byte는 raw upload, 앞으로만 + 안 맞는 박동 창 전송 (Toumaz 형), code 대비 얼마인가 (4) bank를 그 환자 strip으로 배워야 하나, 다른 기록의 평균 bank로 충분한가
- **data:** MIT-BIH 43 record (`pt.records()`, 360 Hz, 30분 전체), SVDB 78 record (128 Hz, 30분 전체). 정답: AAMI 묶음 V = {5, 10}, 비-V = {1, 2, 3, 4, 6, 7, 8, 9, 11, 34}, 그 밖의 annotation은 채점에서 뺀다. V 분석은 V 박동이 10개 이상인 record만, N 분석은 모두
- **시간 흐름:** strip = 90 s. 보정 strip = 첫 90 s (N template). **V probe strip = 90 s 격자에서 두 번째 strip 이후 처음으로 V가 3개 이상 든 strip** (없으면 그 record는 V 분석에서 뺌). t_p = 그 strip의 끝
- **검출:** PACT (`dets.pact`) + 보정 strip으로 배운 검출 template (X8 규칙, 길이 16), knob은 보정 strip 위에서 recall ≥ 0.95 중 bytes 최소 (X8 규칙 2). R 위치 추정 = 검출 위치 ±50 ms 안 |x − median| 최대 (bank의 정답 R도 같은 규칙으로 정렬, smoke test 뒤 수정 — CHANGELOG)
- **bank (host):** probe와 보정 strip의 정답 박동을 R에 맞춰 class별 평균, 평균 빼기. 길이 L ∈ {16 (주, 지금 HW 계수 형식과 같음), 32, 64 (보조)} sample, R 중심
- **code (node, firmware):** 검출된 박동마다 같은 길이 raw 창 (평균 뺌)과 bank template의 정규화 상관 → 최대인 class. 최대 상관 < 0.7이면 "안 맞음". code = 4 B (class 2 bit, 크기 8 bit, 시각 차 22 bit)
- **방식:**
  - F (앞으로만): t_p 전에는 N bank만 (V는 "안 맞음" 또는 N), t_p 뒤에는 N + V bank
  - T (Toumaz 형): F와 같고 "안 맞음" 박동은 128 sample 창을 보내며 host가 그 박동을 맞게 분류한다고 둔다 (상한)
  - R (우리, 과거까지): t_p 뒤 N + V bank로 저장 log 전체 [0, 끝)를 다시 훑음
  - Rp (평균 bank): R과 같고 bank는 같은 data set의 다른 record로 만든 평균 (LOGO)
  - U (raw upload): log 전체를 보내 host가 다 처리 (정확도 상한, byte 기준)
- **지표:** record 전체에서 V Se / +P, **t_p 이전 V의 Se (회복률)**, PVC 부담률 오차 (|검출 V 수 − 정답 V 수| / 정답 박동 수, %p), 비-V 정확도. byte: code, 창, strip (보정 + probe raw), bank 다운로드 (2 · L · 2 B), raw, 무손실. node energy (1.5절, 저장 log 재검색 읽기 포함)
- **판정 (미리 적음):**
  - 회복: L = 16에서 R의 t_p 이전 V Se ≥ 0.80이고 F보다 0.30 이상 높으면 "과거 회복 성립" (MIT-BIH와 SVDB 각각)
  - code 정확도: R의 V Se, +P ≥ 0.80 (L = 16). 못 미치면 L = 32 / 64 결과를 보고 "16 tap 부족"으로 기록
  - byte: R의 radio byte가 raw의 2 % 이하이고 T보다 작으면 "radio 주 항목 제거"
  - 자기 bank: R이 Rp보다 V Se 또는 +P에서 group (record) bootstrap CI가 겹치지 않게 좋으면 "환자 자기 strip이 필요"
- **출력:** `results/X11_rows.csv.gz`, `results/X11_report.md`
- 결과가 나쁘게 나와도 규칙을 바꾸지 않는다

### X12. ECG patch: 저장 log에서 정상과 다른 박동을 과거까지 다시 골라 host가 판정 (2026-11-27, 결과 전에 고정)

> 배경: X11 (node가 code로 판정)은 node 분류기가 병목이라 실패했다. X12는 node를 범용 1단으로 되돌린다: node는 "환자의 정상 박동과 다른 것"을 놓치지 않고 골라 창을 보내고, V 판정은 host 2단이 한다. 새로움 = 새 template / 기준으로 **저장된 과거 log까지** 다시 고르기 (Toumaz 형은 앞으로만). 실행 2 process

- **data와 시간 흐름:** X11과 같다 (MIT-BIH 43, SVDB 78, 보정 strip = 첫 90 s, probe = 두 번째 strip 이후 처음 V ≥ 3인 90 s strip, t_p = 그 끝, V 분석은 V ≥ 10이고 probe가 있는 record). 검출과 R 정렬도 X11과 같다
- **N bank (host):** 정상 (비-V) 박동 창 (길이 L, R 중심, 평균 빼고 단위 크기)을 k-means로 최대 4개 (k = min(4, 박동 수 // 5), 초기값 = 시간 순 균등 간격 박동, 20회 반복). L ∈ {32 (주), 16, 64}
- **후보 규칙 (node):** 박동이 후보 = (N bank 최대 상관 < θ) 또는 (RR_앞 / 직전 8박동 평균 RR < 0.85, 조기성). θ는 host가 정한다:
  - 학습 전 (보정 strip만 앎): θ0 = 0.80 (고정)
  - 학습 뒤: θ = min(0.98, 보정 + probe strip의 V 박동들의 N bank 최대 상관의 최댓값 + 0.02), N bank는 보정 + probe strip의 비-V로 다시 만든다
- **2단 (host):** 후보 창을 받아 V를 맞게 판정한다고 둔다 (정답 label, 1단 평가 관례: 놓친 것은 2단이 되살릴 수 없다). 후보가 아닌 박동은 비-V로 둔다
- **방식:**
  - O (open loop 앞으로만): 기록 전체에 보정 strip의 N bank와 θ0
  - F (앞으로만 갱신, Toumaz 형): t_p 전 O, t_p 뒤 학습된 bank와 θ
  - R (우리, 과거까지): F와 같이 착용 중에 보내고, t_p 뒤 학습된 bank와 θ로 **저장 log 전체 [0, t_p)를 다시 훑어** 새 후보 창을 추가로 보냄
  - U (raw upload), Lz (무손실)
- **byte:** 모든 박동 시각 3 B (착용 중 한 번), 후보 창 = 8 + 2 · round(0.36 · fs) B (360 Hz 128 sample, 128 Hz 46 sample), R의 재검색은 새 후보 창만, strip raw (보정 + probe), bank 다운로드 (K · L · 2 + 2 B). **strip 제외 %와 포함 %를 둘 다** 보고 (30분 기록에서는 strip이 크고, 며칠 착용에서는 무시할 만하다)
- **지표:** V recall (전체, t_p 이전), 후보 precision (후보 중 V 비율), byte % raw, node energy % of U (재검색 읽기 포함)
- **판정 (미리 적음, L = 32):**
  - R 전체 V recall ≥ 0.95
  - R의 t_p 이전 V recall ≥ 0.90이고 F보다 0.10 이상 높음
  - R의 byte (strip 제외) ≤ raw의 5 % (raw upload 대비 20배 이상 감소)
  - 세 가지 모두 MIT-BIH와 SVDB 각각에서 만족하면 "과거 재선별 성립"
- **출력:** `results/X12_rows.csv.gz`, `results/X12_report.md`. 결과가 나쁘게 나와도 규칙을 바꾸지 않는다

### X13. 통신이 좁은 지진 node: template bank로 저장 archive를 다시 훑어 pick만 보내기 (2026-11-27, 결과 전에 고정)

> 배경: X8 (spike)에서 학습 template의 회복 효과가 컸고 X12 (ECG V)에서는 범용 1단으로 이미 쉬워 작았다. 가치는 "범용 1단에게 잘 안 보이는 작은 event"에서 크다. 지진학에서 template matching이 작은 지진을 크게 더 찾는다는 것은 확립됨 (Ross 2019). 통신 제약 node (MERMAID: 1년 raw buffer, Iridium 약 250 B/s)가 자기 archive를 template으로 다시 훑은 사례는 못 찾았다 (`tmp/me/paper/1127-gb-usecases.md`, `1127-seismic-feasibility.md`). data는 육상 관측소를 **대리**로 쓴다 (명시). 실행 2 process

- **data:** SCEDC, 2019-07-10 00:00 – 2019-07-12 00:00 UTC (48 h, Ridgecrest 여진). 주 관측소 CI.CLC 수직 성분 (HHZ). 보조 관측소 2곳: 이 48 h의 정답 P pick 수가 가장 많은 CI 관측소를 M7.1 진앙 (35.770, −117.599) 거리 30–80 km와 80–150 km 구간에서 하나씩 (pick 수로만 고름, 검출 결과는 보지 않음)
- **node 신호:** 100 Hz → 20 Hz (`scipy.signal.resample_poly(x, 1, 5)`), 비는 구간은 0. int16 변환은 clip 없는 2의 거듭제곱 scale (관측소마다 48 h 전체에 한 번). page = 2,048 sample (102.4 s)
- **정답:** SCEDC 목록 지진 중 그 관측소 수직 채널에 분석가 P pick이 있는 것. 검출이 pick ±1 s (±20 sample) 안이면 맞음. 규모는 목록 값
- **probe:** 처음 6 h (t_p = 06:00). template 후보 = probe 안의 정답 지진. SNR = RMS[pick, pick + 0.8 s] / RMS[pick − 5 s, pick − 0.5 s] 상위 K = 8개
- **template bank:** 각 지진의 20 Hz raw [pick − 0.2 s, pick + 0.6 s) = 16 sample, 평균 빼기, 시간 반전, Σ|h| = 32767 정규화 정수 (X8 규칙) → 8 × 32 B = 256 B
- **방식:**
  - S (open loop): STA/LTA (`dets.d3_stalta`, STA 20 sample = 1 s, LTA 600 = 30 s), 입력은 20 Hz raw. 비율 knob은 probe에서 정답 recall ≥ 0.95 중 검출 수 최소 (없으면 recall 최대)
  - S= (같은 검출 수): 평가 구간에서 R과 검출 수가 가장 가까운 비율 knob (검출률을 맞춘 공정 비교)
  - F (앞으로만): t_p 전 S, t_p 뒤 template 검출
  - R (우리, 과거까지): F + t_p 뒤 template bank로 [0, t_p)를 다시 훑어 새 검출 추가
  - W (지금 관행): 정답 지진마다 240 s 창 요청 (20 Hz × 3 B × 240 = 14.4 kB)
  - U: 48 h raw (20 Hz × 3 B)
- **template 검출 (node):** template마다 PACT (`dets.pact`, 1.3절 규칙) 한 pass, 검출 = 어느 template에서든 넘음, ±1 s 안 검출은 하나로. 공통 knob k는 probe에서 정답 recall ≥ 0.95 중 검출 수 최소 (없으면 recall 최대)
- **byte:** pick 8 B / 검출, bank 다운로드 258 B, W 14.4 kB / 지진, U 전체. Iridium 250 B/s airtime 환산
- **지표:** recall (전체, M < 1.5, 1.5–2.5, ≥ 2.5, t_p 이전), 검출 수 / 시간 (목록 밖 검출 포함), byte, airtime
- **판정 (미리 적음, 주 관측소):**
  - M < 1.5 recall: R − S= ≥ 0.30
  - t_p 이전 recall: R − F ≥ 0.30
  - byte: R ≤ W / 10이고 R ≤ U / 100
  - 셋 다 만족하면 "성립". 보조 관측소는 그대로 보고
- **출력:** `results/X13_rows.csv.gz`, `results/X13_report.md`. data 받기는 `host/realdata/fetch_x13.py` (원 data는 git에 넣지 않음). 결과가 나쁘게 나와도 규칙을 바꾸지 않는다

### X15. front-end를 바꾼 뒤 random-range query의 node energy: 추가 읽기 L + M + H (2026-11-29, 결과 전에 고정)

> 배경: X6b (page 단위 event 정의)에서 PACT와 page median + MAD는 page 하나만 읽어도 전체 log와 13,318 / 13,318 page 일치, running mean (D2)은 warm-up 2 page에서 0 불일치, STA/LTA (D3)는 w = 2에서도 100 불일치. host가 front-end (16-tap filter / template)를 바꾸면 기록 때 저장한 검출기 상태는 무효다. 이 실험은 정확한 답을 얻는 비용이 node 전체 energy에서 얼마인지, page-local 설계의 이득이 어디서 생기고 어디서 사라지는지를 잰다. datasheet 값과 X2 / X6b 결과로 계산한다 (board 측정 아님). 실행 1 process

- **추가 읽기 model:** 정확한 답에 필요한 읽기 = q + L + M + H (page 단위)
  - q: query 길이 (logical page = 4 KB = 2,048 sample)
  - L: stateful 검출기의 상태를 다시 만드는 warm-up page 수 (X6b: D2 = 2)
  - M: 검출 창이 flash page와 어긋날 때 추가 page (정렬 0, 반 page 어긋남 1)
  - H: 16-tap filter history (앞 page 마지막 15 sample = 30 B)를 위한 앞 chip page의 tR 1번 (query가 page 0에서 시작하면 0)
- **방식 (모두 같은 front-end, 같은 event 출력):**
  - PL0: page-local, 정렬, 자기완결 page (앞 page의 raw 15 sample을 page 안에 함께 기록, 계산만, HW 미구현): q page
  - PL1: page-local, 정렬, 지금 HW: q page + H
  - PLm: page-local, 반 page 어긋남: X3 `simulate` (offset = 창의 1/2, 1-pass + buffer)
  - D2w: running mean (D2), warm-up w = 2 (X6b에서 정확): q + 2 page
  - D3w: STA/LTA (D3), warm-up w = 2 (X6b 일치 99.2 %, 근사로 표시): q + 2 page
  - SC: D2 + re-task 직후 archive N page를 새 front-end로 한 번 훑고 page마다 상태 16 B를 별도 page에 모아 기록 (128 개 / 2 KB chip page). 이후 query는 q page + 상태 page tR 1번 + 16 B 출력
  - SR: D2를 page 0부터 query 끝까지 replay
- **고정 값:**
  - flash (SPI-2KB, X3 / X0a와 같음): E_tR = 3.7 µJ, e_o = 0.95 nJ/B, chip page 2 KB, logical page 1개 = tR 2번 + 4,096 B 출력
  - program (W25N01GV Rev R, DC / AC characteristics): ICC3 = 25 mA typ, tPP = 250 µs typ, V = 3.3 V → E_prog = 20.6 µJ / chip page. data 입력은 e_o와 같은 값으로 가정 (0.95 nJ/B). NoP = 4 (같은 page 부분 program 최대 4회: spare 영역에 상태를 쓰는 방식은 기록 1회 + re-task 3회까지만 가능함을 보고에 적음)
  - radio: X2 energy의 BLE e_b = 14.4 nJ/bit, event byte는 X2 energy의 PACT 운영점 (7 신호 평균, logical page당). 모든 방식에 같은 byte. local 열: radio 0 (node 자신의 재검토, 유선 회수)
  - compute: 모든 방식에 PACT HW 값 (X2 energy E10 기반, 읽은 logical page당 같은 값)
  - 격자: archive N ∈ {256, 4,096} logical page, q ∈ {1, 4, 16, 64}, re-task 1회당 query 수 Q ∈ {1, 4, 16, 64, 256, 1,024}, query 시작 위치는 [0, N − q] 균등 무작위 (seed 0, query 1,024개 표본으로 SR 평균)
- **지표:** query 1개당 node energy (epoch 비용 / Q), flash 몫, PL0 / PL1의 이득 g = 1 − E(PL) / E(정확한 경쟁 방식 중 최소: D2w, SC, SR). D3w는 근사라 g 계산에서 빼고 따로 표시
- **판정 (미리 적음):**
  - 격자 전부를 그대로 보고한다. g < 5 %인 칸은 "이득 없음"으로 표시
  - ESL 중단 기준 (11/29 합의): BLE 열, N = 4,096, q = 1, Q ≤ 64에서 **PL1 (지금 HW)의 g가 모든 Q에서 5 % 미만이면** ESL은 접는다. PL0만 5 % 이상이면 "자기완결 page가 필요"로 보고한다
- **출력:** `host/exp2/x15.py`, `results/X15_energy.csv`, `results/X15_report.md`. X3 표는 그대로 두고, X3 `simulate()`가 H를 세지 않았음을 X15 보고에 적는다. 결과가 나쁘게 나와도 규칙을 바꾸지 않는다

### X16. signal별 domain 검출기 baseline (교수님 F2, 2026-11-29, 결과 전에 고정)

> 배경: 교수님 11/24 F2 "signal마다 SOTA와 비교". X2는 범용 1단 6종만, ECG는 X5에서 Pan-Tompkins. EEG / 음향 / 진동의 sensor node 표준 검출기가 빠져 있다 (`tmp/me/paper/1129-requirements-review.md`). 실행 2 process

- **검출기 (X2와 같은 16-tap front-end y 위에서, `host/exp2/dets.py`):**
  - D7 line-length (EEG): LL[n] = 창 W의 평균 |y[n] − y[n−1]|, 배경 = LL의 EMA (시간 상수 Tb), z = LL / 배경. W ∈ {16, 64, 256}, Tb ∈ {512, 4,096}
  - D8 short-time energy + noise-floor tracker (음향 VAD): E[n] = 창 W의 평균 y², floor는 E가 floor보다 작으면 즉시 따라 내려가고 크면 1/Tb로 천천히 오름, z = E / floor. W ∈ {16, 64, 256}, Tb ∈ {512, 4,096}
  - D9 sliding kurtosis (진동 impact): 창 W의 kurtosis / 3, W ∈ {64, 256, 1,024}
  - knob: ratio 형 (X2의 RGRID, off = 1 + (knob − 1) / 2)
- **data / 채점:** X2 main과 같다 (7 signal, held-out LOGO per-signal knob, byte 예산 ρ ≤ 2, ±tol). 출력 `results/X2_curves_domain.csv.gz`, `X2_report_domain.md`
- **보고 (미리 적음):** 각 domain 검출기의 home signal (D7 = EEG+inj, D8 = Audio+inj, D9 = Vib+inj)에서 held-out recall을 PACT, 최고 범용 검출기와 나란히 보고. domain 검출기가 PACT보다 0.05 이상 높으면 논문과 slide에 그대로 쓴다. 통과 / 실패 기준은 두지 않는다 (서술 실험)

### X17. page 단위 event 규칙으로 정확도 재측정 (D2 리뷰, 2026-11-29, 결과 전에 고정)

> 배경: X2 / X5는 v2.1 event 규칙 (page 경계를 넘어 이어붙임)으로 계산되었고, v3 (`PAGE_SCOPED_EVENTS` = 1)은 page 끝에서 event를 닫는다. 발표하는 검출기의 정확도를 같은 규칙으로 잰다

- **방법:** X2 main을 그대로 다시 돌리되 page-local 검출기 (P, A1)만 event를 page마다 추출 (run과 merge는 page 안에서만). 나머지 검출기는 그대로. X5의 "PACT only" 행도 page 단위 추출. 출력 `X2_curves_paged.csv.gz`, `X2_report_paged.md`, `X5_report_paged.md`
- **판정 (미리 적음):** PACT shared-knob recall (ρ ≤ 2) 차이 |Δ| ≤ 0.01이면 "규칙 변경의 영향 없음"으로 논문에 한 줄. 넘으면 논문 / slide의 정확도 숫자를 X17 값으로 바꾼다

### X18. page마다 상태를 초기화한 baseline (수정 round 1, R-meth W3, 2026-11-29, 결과 전에 고정)

> 배경: 상태를 page 시작마다 초기화하거나 창을 page 안으로 접는 검출기도 page-local이다. "왜 PACT인가"는 이런 변형과 비교해야 답할 수 있다

- **검출기:** D2 (running mean, page 첫 128 sample로 초기화), D3 (STA/LTA), D4 (centred MAD, 창을 page 안으로 접음), D5 (CA-CFAR), D6 (OS-CFAR)를 page마다 따로 계산 (`dets.per_page`), 이름 R2–R6. 구조 grid는 X2와 같다 (D4 Wm = 8,192는 page 안에서 2,048과 같으므로 뺀다). 앞 15 sample의 filter history는 PACT와 같이 쓴다. event는 page 단위 추출 (X17 규칙). 같은 run에 P, A1을 같이 계산
- **평가:** X2와 같은 trial, 같은 선택 규칙 (LOGO / LOSO, ρ ≤ 2, bytes@R95). 출력 `X2_curves_pagereset.csv.gz`, `X2_report_pagereset.md`
- **판정 (미리 적음, shared knob ρ ≤ 2의 7 signal 평균 held-out recall):**
  - 가장 좋은 R 검출기 ≥ PACT − 0.01: 논문에 "exactness는 page-locality에서 나오고, 이 정확도의 page-reset 검출기면 누구나 된다. PACT는 그중 작은 datapath의 한 설계"로 쓰고, 기여를 system characterization (read model, page-locality의 정확도 비용, energy 이득의 경계)으로 다시 잡는다
  - PACT ≥ 가장 좋은 R 검출기 + 0.02: "기저선 후보가 page 안의 수준 변화를 warm-up 없이 따라간다"를 PACT 추정기의 근거로 쓴다
  - 그 사이: "비슷하다"로 쓴다
  - per-signal knob 평균과 bytes@R95 기하평균도 같이 보고한다

### X19. bit-exact 기준 model로 page 일치 재확인 (R-meth W4 [now], 2026-11-29)

- X6b의 13,318 page를 `host/isp/golden.py` (bit-exact, `PAGE_SCOPED_EVENTS` = 1, FIFO cap 포함)로 다시 계산: page 하나만 요청한 답 (앞 15 sample 포함) = 전체 log 답. 판정: 불일치 0이면 논문의 Fig. 2 설명을 "bit-exact 기준 model"로 바꾼다. 하나라도 있으면 원인을 보고한다

### X20. MIT-BIH 44 record (R-meth W8, 2026-11-29, 결과 전에 고정)

- 사전 규칙의 44 record (paced 102, 104, 107, 217 제외)로 다시: record 114는 MLII가 channel 1이므로 channel 1을 쓴다. 미리 정한 k = 4를 주 결과로, k = 2.5는 "같은 record에서 고른 값"으로 같이. 출력 bytes (% of raw)도 같이 보고 (R-emb W8). 출력 `X5_report_paged44.md`
- post hoc (표시함): page 경계에서 나뉜 박동을 host가 합치면 양성 예측도가 얼마나 돌아오는지 (merge는 query 범위 안에서만 가능함을 같이 적는다)

### X21. 미리 정했지만 보고하지 않은 분석 (R-meth W1, W6, W7, 2026-11-29)

기존 결과 파일만 쓰고 새 run은 없다. 출력 `results/X21_reanalysis.md`
- bytes@R95 (사전 규칙의 주 지표): 검출기별 7 signal 기하평균 (per-signal knob, shared knob)
- 감도 run (SNR 3 / 4 / 6 / 8, seed 1 / 2, 32-sample pulse; v2.1 event 규칙): PACT vs running mean 차이와 Holm p 요약
- signal을 같은 무게로: 7 signal 평균의 차이 (baseline − PACT), group을 signal 안에서 다시 뽑는 cluster bootstrap 2,000번 95 % CI, 동등성 검정 (TOST, 여유 ±0.02: 90 % CI가 ±0.02 안이면 "동등")
- held-out에서 실제 ρ (선택 제약 ρ ≤ 2가 held-out에서 얼마나 넘는지)
- ECG 2개를 뺀 5 signal 평균
- page 일치를 group 평균으로 (trial → group → signal), pooled와 같이

### X23. 기저선 후보 ablation, 2-pass page reset, unseen data의 page-local 검출기 (2차 리뷰 R-meth N2 / N3, 2026-11-30, 결과 전에 고정)

- **검출기 (새로):** C1 = PACT에서 기저선 후보를 page median of block means 하나로 (scale은 같은 평균 절대 잔차); R2w = page-reset running mean을 page 전체 통계로 초기화 (기저선 초기값 = page 평균, scale 초기값 = page 평균 절대 편차, 2-pass), grid는 R2와 같다. 기준으로 P를 같은 run에 넣는다. page 단위 event
- **설계 data:** X2와 같은 trial과 선택 규칙 (LOGO / LOSO, ρ ≤ 2, bytes@R95). 출력 `X2_report_x23.md`
- **unseen data (X1b와 같은 trial: SVDB 78 record, simulated spike):** P, C1, R2–R6, R2w를 page 단위 event로. 운영점은 설계 data에서 고른 것 그대로 ((i) 7종 모두 recall ≥ 0.95 중 bytes 최소, (ii) 7종 모두 ρ ≤ 2 중 평균 recall 최대; R2–R6는 X18 curve, P / C1 / R2w는 이 run의 curve). 출력 `X23_unseen.md`
- **판정 (미리 적음):**
  - C1 shared-knob 평균 recall (ρ ≤ 2) ≥ PACT − 0.01: "shared knob 결과는 후보가 아니라 scale에서 온다"로 고쳐 쓴다. 아니면 후보의 기여로 쓴다
  - R2w shared-knob 평균 recall ≥ PACT − 0.01: "PACT만 한 knob으로 유지한다"를 지우고 "page 전체 통계로 초기화한 page-local 검출기도 유지한다"로 쓴다
  - unseen data의 운영점 (ii)에서 PACT가 가장 좋은 page-local 검출기보다 0.01 넘게 낮으면 논문에 그대로 적는다 (어떤 검출기가 더 좋은지)

### X24. RTL에서 평가 trial의 page 일치 (3차 리뷰 R-emb N3 / R-meth N12, 2026-11-30, 결과 전에 고정)

- 평가 trial (X6b / X19와 같은 209개)의 앞 min(63, page 수) page를 flash에 넣고 full-SoC RTL simulation (`hw/sw/page_agree_flash.c`)으로 page마다 "한 page 요청 + history read" = "전체 요청의 그 page" (accelerator, ROBUST, k = 4)를 비교. 대조: history 없는 한 page 요청
- 판정: 불일치 0이면 논문의 RTL 문장을 "평가 trial의 N page 전부"로 바꾼다. 하나라도 있으면 원인을 찾기 전에는 RTL exactness를 주장하지 않는다

### X25. board에서 평가 trial의 page 일치와 bit-exact (2026-11-30, board 측정, 결과 전에 고정)

- group마다 첫 trial 1개 (74 trial)를 board flash에 UART로 쓰고 (앞 min(64, page 수) page, trial의 filter), HW_ISP ROBUST k = 4로 (1) 전체 요청의 event가 기준 model (`golden.detect_fast`)과 같은지, (2) page마다 한 page 요청 + history = 전체 요청의 그 page인지 본다
- 판정: 불일치 0이면 논문에 "board에서 평가 signal의 N page"로 쓴다. 하나라도 있으면 원인을 찾기 전에는 board exactness를 주장하지 않는다

### X26. 자연 event: 지진 P파 (사용자 요청 "실제 data", 2026-11-30, 결과 전에 고정)

> 배경: 정확도 근거의 비ECG signal은 모두 주입 pulse였다. 무선 지진 관측 node가 기록하는 자연 event (분석가 P pick)로 같은 비교를 한다
- **data:** SCEDC Ridgecrest 2019-07-10 00:00부터 48 h, 관측소 CLC (5 km), JRC2 (30 km), TEH (92 km), HHZ를 20 Hz로 (X13 loader 그대로: median 제거, 2의 거듭제곱 배 int16, data가 있는 pick만). 정답 = event마다 그 관측소의 첫 P pick (catalog). 허용 ±20 sample (1 s), merge 20 sample. 이 data는 X13 / X14 (template 재검색, 기각된 방향)에서 본 적이 있고 PACT 설계에는 쓰지 않았다
- **공통 front-end:** 16-tap FIR band-pass (firwin, Q1.15, sum|h| = 32767), 대역 1–9, 2–9, 3–9 Hz 셋 모두 보고 (결과를 보고 대역을 고르지 않는다)
- **검출기:** X2 grid의 running mean, STA/LTA, centred MAD, CA-CFAR, OS-CFAR (stateful), PACT, page-restarted running mean (R2w), PACT one candidate (C1). page-local 검출기는 page 단위 event
- **선택:** 관측소 = group. 대역마다 leave-one-station-out으로 구조와 knob를 고르고 남긴 관측소에서 보고 (byte 예산 ρ ≤ 2, 그리고 예산을 바꾼 held-out recall–bytes 곡선). group이 3개라 CI 대신 관측소별 값을 보인다
- **판정 (미리 적음):** 대역마다 PACT의 held-out recall (ρ ≤ 2, 관측소 평균)이 가장 좋은 다른 검출기 − 0.01 이상이면 "자연 지진 event에서 같은 수준", 아니면 "그 대역에서 X만큼 낮다"로 쓰고 어떤 검출기가 좋은지 적는다. 세 대역 결과가 다르면 모두 적는다. 논문 초록의 정확도 문장에 이 결과를 넣는다

### X26b. 자연 지진 event: 관측소 3곳 추가 (2026-11-30, X26 결과를 보기 전에 고정)

- group 3개로는 통계가 약하므로 관측소를 3곳 더 받는다. 기준 (결과 전): 진앙 거리 구간 [0, 30), [30, 80), [80, 150) km마다 CI network 관측소 중 X13 catalog P pick이 가장 많은 곳 (CLC, JRC2, TEH 제외), HHZ (없으면 EHZ), 같은 48 h. `host/realdata/fetch_x26b.py`
- X26을 6 관측소 (group 6개)로 돌리고, 원래 규칙의 3 관측소 결과도 같이 보고한다. 판정 규칙은 X26과 같다 (6 관측소 결과를 주 결과로)
- 받을 수 없는 관측소는 그 구간의 다음 순위로 바꾸고 그 사실을 적는다

### X26c. 자연 지진 event에서 page-local STA/LTA (2026-11-30, X26 결과를 본 뒤 추가, 결과 전에 고정)

> X26에서 STA/LTA가 가장 좋았다 (ρ ≤ 3에서 0.46–0.50, PACT 0.33). STA/LTA는 긴 LTA 이력이 필요하다. page-local로 만들 때의 비용을 잰다. X26 결과를 본 뒤 추가한 분석임을 논문에 밝힌다
- **검출기:** R3 = page마다 따로 STA/LTA (page 시작에서 LTA 없음, X18과 같음), R3w = page마다 따로 하되 LTA가 아직 없는 구간은 그 page의 평균 특성값으로 시작 (2-pass). grid는 STA/LTA와 같다. page 단위 event
- **평가:** X26과 같은 6 관측소, 3 대역, leave-one-station-out, 예산 ρ ≤ 1–4
- **판정 (미리 적음, 1–9 Hz, ρ ≤ 3):** 가장 좋은 page-local STA/LTA ≥ STA/LTA − 0.02이면 "page 통계로 다시 시작하면 STA/LTA도 page-local 비용이 작다", 아니면 "STA/LTA처럼 긴 이력이 필요한 검출기는 page-local 비용이 X"로 논문에 쓴다

### X27. 새 리뷰어 지적 (2026-11-30, 결과 전에 고정)

- **seed 반복:** X2의 seed 1, 2 주입 (rep1, rep2: 5 non-ECG signal)에서 PACT, running mean (stateful), page-reset running mean (R2), page-restarted running mean (R2w), one-candidate PACT (C1)를 같은 run에서 (page-local은 page 단위 event). 출력 `X2_report_x27rep1.md`, `X2_report_x27rep2.md`. 보고: seed마다 shared-knob ρ ≤ 2 평균, per-signal knob 평균, 짝 차이
- **미리 정한 검정 (원래 1.2절, 보고 안 했던 것):** per-signal knob의 recall ≥ 0.95 운영점에서 group 단위 log byte 비 (baseline / PACT) Wilcoxon, 6 baseline에 Holm. 함께: signal을 단위로 한 구간 (7 signal의 signal 평균 차이를 signal 단위로 bootstrap), 예산별 (ρ ≤ 1 … 4) page-locality 비용 (X22 곡선)
- **판정:** 없음 (보고만). 논문의 정확도 문장은 이 값들을 조건과 함께 쓴다

### X28. 하드웨어 RUNNING mode (2026-11-30, 결과 전에 고정)

- **배경:** 새 리뷰어 2명: datapath가 구현한 PACT는 평가가 추천하는 estimator가 아니다 (page-restarted running mean이 같거나 낫다). 사용자 결정: HW에 page-restarted running mean mode (`02` 3.6)를 넣는다
- **(a) 정확도:** `02` 3.6의 정수 판 (R2h, K = round(k·√(π/2)·256))을 X2 주 seed (variant `x28`, 7 signal, PACT / R2w와 같은 run)와 X26 Ridgecrest 1–9 Hz (6 station)에서 평가. 보고: held-out recall at ρ ≤ 2 (knob per signal / shared), R2w와의 짝 차이. **판정:** 7-signal 평균 |R2h − R2w| ≤ 0.01이면 "HW mode가 평가한 검출기를 구현한다"고 쓴다. 아니면 R2h 값을 그대로 쓰고 차이를 적는다
- **(b) bit-exact:** golden `detect_slow` = `detect_fast` (host test); accel tb (RUNNING 항목); SoC sim에서 HW RUNNING 요청 = golden (평가 trial 일부); board에서 HW RUNNING 요청 = golden, 한 page + history = 전체 요청 (X25와 같은 trial). **판정:** 모두 100 %
- **(c) 비용:** Vivado post-route LUT / FF / DSP / BRAM, 50 MHz timing, 추가분을 따로 보고
- 일정이 모자라면 (b)의 board를 빼고 sim까지로 쓰고, 그렇게 적는다

### X28b. RUNNING threshold 정밀도 수정 (2026-11-30, X26 R2h 결과 뒤, 재검증 전에 고정)

- **배경:** X28 (a)의 자연 지진 평가에서 R2h (scale을 정수로 내린 첫 정의)가 ρ ≤ 1 … 4 어느 예산도 못 맞춤. 원인: 20 Hz 지진 기록의 잡음이 약 1 count (page 평균 절대 편차 중앙값 1.05, 5 % 지점 0.44). 설계 signal은 80–3,000 count라 영향 없음
- **바꾸는 것:** `02` 3.6의 tau[n] = (K · (Sd >> 8)) >> 16 (scale 소수 8 bit). 다른 정의와 CSR은 그대로
- **다시 하는 것 (판정은 X28과 같음):** (a) X2 주 seed와 X26 1–9 Hz에서 R2h vs R2w (7-signal 평균 \|차이\| ≤ 0.01이면 "평가한 검출기를 구현"); 지진에서는 R2h와 R2w의 station 평균 차이를 보고. (b) golden test, accel tb, SoC 74 trial, board E3 + 74 trial 모두 100 %. (c) Vivado
- **공개:** CHANGELOG와 supplement Table S1에 "결과를 본 뒤의 설계 수정"으로 적는다. PACT의 HW threshold (`tau_from_sum`, P03 ADAPTIVE와 공유)도 평균을 정수 count로 내리므로 잡음이 약 1 count인 data에서 거칠다는 점을 논문 한계에 적는다 (평가의 PACT는 floating point)

### X29. 지진 평가의 진폭 해상도와 HW 추정기 (2026-11-30, 새 리뷰어 G-meth W1 / G-emb W2 뒤, 결과 전에 고정)

- **배경:** X13 / X26은 station마다 48 h 최대값을 int16에 맞춘다 → 1–9 Hz filter 출력의 page 잡음 중앙값이 4 / 6 station에서 0.76–0.94 count (리뷰어 측정, 내 측정 1.05). 모든 검출기가 정수 y에서 돌아 양자화가 결과를 제한할 수 있다. 또 HW PACT (정수 threshold)는 평가된 적이 없다
- **X29a (재척도):** 같은 6 station, 1–9 Hz만. station마다 원래 척도에서 잰 page 잡음 중앙값 n0로 gain = 2^round(log2(64 / n0)) (잡음 약 64 count), int16로 clip, clip된 sample 비율을 보고. 검출기: X26 전부 (running mean, STA/LTA, centred MAD, CA/OS-CFAR, PACT, page-restarted running mean, one-candidate PACT) + page-reset / page-restarted STA/LTA (X26c) + HW 판 PACT (PH: golden ROBUST, threshold (K · ⌊S/2048⌋) >> 8) + R2h (X28b). selection과 지표는 X26과 같음 (station 하나 빼기, ρ ≤ 1 … 4)
- **X29b (원래 척도의 HW PACT):** 원래 척도에서 PH만 추가 실행, X26과 합쳐 보고
- **보고:** station별 held-out recall (ρ ≤ 2, 3), page-locality 짝 차이 (running mean − page-restarted, STA/LTA − page-restarted STA/LTA), 추정기 순위, 원래 척도와의 차이, PH − PACT, R2h − R2w
- **판정:** 없음 (보고). 논문의 자연 event 문장은 두 척도의 결과를 함께 쓴다

### X30. 실제 pick 시각으로 만든 batch query workload (2026-11-30, 사용자 질문 "host request가 batch로 오면?", 계산 전에 고정)

- **workload:** Ridgecrest 6 station (X26)의 analyst P pick마다 host가 그 pick이 든 page의 event를 묻는다. batch = station의 48 h 전체, 그리고 1시간 단위 batch (1시간 안의 pick을 한 번에). device는 요청 page를 정렬해 연속 run으로 묶는다
- **read 수 (02 read model, run마다 L + M + H):** stateful (running mean, L = 2): run마다 앞 2 page까지 읽음, run 사이 간격 ≤ 2면 이어 읽음 (읽은 page는 다시 안 읽음, 구간 합집합). page-local + history read: 요청 page + run마다 history array read 1회 (앞 page가 요청에 없을 때). page-local H = 0: 요청 page만
- **에너지 (X15 datasheet model):** 4 KB page read 11.35 µJ (array 2 × 3.7 + output 3.9), history read 3.7 µJ, accelerator core 0.47 µJ / 처리한 page. radio와 연결 비용은 따로 (batch당 100 µJ)
- **보고:** station별, 전체: 요청 page, run 수, read 수 (세 방식), flash + 처리 에너지, page-local이 아끼는 비율. 판정 없음 (보고)

### X31. HW 정수 PACT의 held-out 평가와 최종 bitstream 재확인 (2026-11-30, 리뷰 H 뒤, 결과 전에 고정)

- **X31a:** X2 주 seed의 7 signal에서 HW 정수 PACT (PH, golden ROBUST: threshold (K · ⌊S/2048⌋) >> 8)를 float PACT와 같은 run으로 (variant `x31`, held-out protocol 그대로). 보고: per-signal / shared knob held-out recall, bytes at recall 0.95, PH − P. 판정 없음
- **X31b:** 최종 bitstream (X28b, RUNNING 포함)에서 X25 (PACT, 평가 trial 한 group에 하나, one-page + history = whole, whole = 기준 model)를 다시 돌린다. 판정: 100 %

### X32. 정확도 비교에 쓰인 running mean 설정의 warm-up L (2026-11-30, 리뷰 I-emb W5 뒤, 결과 전에 고정)

- **배경:** 논문의 "running mean은 L = 2면 정확"은 X6b의 설정 하나 (shared-knob 최빈 설정)에서만 보였다. per-signal 정확도 비교 (ρ ≤ 2)에서 고른 설정은 74 fold 중 65개가 Ts ≥ 2,048이라 warm-up이 더 필요할 수 있다
- **방법:** X6b와 같은 비교 (page 단위 event, 15-sample FIR history, 기준 = trial의 앞 64 page 전체에 대한 답). trial은 (signal, group)마다 하나 (74개), 앞 min(64, page) page. running mean grid 9개 구조 (Tb 32/128/512 × Ts 512/2048/8192), knob은 per-signal ρ ≤ 2 선택에서 가장 많이 고른 값. warm-up w = 2, 4, 8, 16, 32 page
- **보고:** 구조마다 page 일치 비율 (trial → group → signal 평균), 99 % / 100 %에 필요한 최소 w, 그 구조가 per-signal 선택에서 고른 fold 수. 이 L로 one-page query의 read와 에너지를 다시 계산 (X15d 8절). 판정 없음

### X33. 지진 채점 민감도 (2026-11-30, 리뷰 I-meth W1 뒤, 결과 전에 고정)

- **배경:** X26의 채점은 pick ±1 s (±20 sample) 안의 검출만 맞음으로 센다 (X13 규칙). 1.2절의 보조 허용 "모든 종 ±64 (= W2/2)"는 지진에서 계산한 적이 없다. 또 pick이 없는 6-h 구간 (CLC 3개)이 recall 0으로 평균에 들어간다 (`tp / max(n_truth, 1)`)
- **X33a:** 1–9 Hz, 6 station, X26 / X26c의 모든 검출기 (원래 척도), 허용 ±64 sample, pick 없는 구간 제외. selection과 지표는 X26과 같음
- **X33b:** X26 / X26c의 저장된 곡선 (±20)에서 pick 없는 구간만 제외해 다시 보고
- **보고:** 검출기별 held-out recall (ρ ≤ 2, 3), page-locality 짝 차이 (running mean − page-restarted, STA/LTA − page-reset / page-restarted), 원래 X26과의 차이. 판정 없음. 논문은 원래 (±1 s)를 주로 쓰고 민감도를 함께 적는다

### X34. 정확도와 warm-up의 frontier (2026-11-30, 리뷰 J-meth W1 / J-emb W1 뒤, 결과 전에 고정)

- **배경:** byte +14 % (recall 0.95)는 시간 상수가 긴 (warm-up 8–32+ page) stateful 설정과 비교한 값이고, read 절감 (56 %)은 L = 2 기준이다. 같은 기준으로 맞춘다
- **방법:** X28 run의 곡선에서 stateful running mean의 구조를 Ts ≤ 512 (정확한 warm-up L ≤ 4, X32), Ts ≤ 2,048 (L ≤ 16), 전부 (L > 32)로 제한하고 X2와 같은 per-signal / shared selection (recall 0.95의 byte, ρ ≤ 2의 recall)을 다시 한다. page-restarted running mean (L = 0 + history read)과 비교
- **보고:** 제한마다 byte (7 signal 기하평균), page-restarted / stateful byte 비 (signal 단위 t 구간), recall 차이, 한 page 질의의 read 수 (1 + L). 판정 없음

### X35. 고정 warm-up stateful 비교 (2026-11-30, 리뷰 J-emb W1 / K-emb W3 / K-meth, 결과 전에 고정; 탐색용, 논문에는 아직 넣지 않음)

- **검출기:** running mean (stateful과 같은 9 구조)을 page마다 앞 L page (L = 1, 2, 4)부터 새로 시작해 그 page의 답만 쓴다 (`dets.lookback`). 같은 query에 늘 같은 답 (결정적)이지만 전체 log 답과 같지는 않다. page 단위 event
- **평가:** X2 주 seed 7 signal, held-out protocol 그대로 (variant `x35`, PACT, stateful running mean, page-restarted running mean과 같은 run). 보고: recall 0.95의 byte (per-signal, 7 signal 기하평균, signal 단위 t 구간), ρ ≤ 2 recall, 한 page 질의의 read 수 (L + 1)
- **판정 없음.** X34 frontier에 점을 더해 re-framing 재료로 쓴다

### X37. page-local 비용의 원인 분해와 datapath와 같은 lookback family (2026-11-30, 리뷰 K "비용의 원인" 뒤, 결과 전에 고정; 탐색용)

- **배경:** page-restarted running mean (R2w)과 stateful running mean (D2)은 세 가지가 다르다: (1) baseline을 page마다 다시 시작, (2) scale을 page마다 다시 시작, (3) event를 page 단위로 끊음. 어느 것이 byte 비용을 만드는지 나눈다. 또 datapath에 넣을 lookback (R3, keep bit)과 같은 정의의 검출기를 평가한다 (X35의 F_L은 첫 block으로 시작해 datapath와 다르다)
- **검출기 (float, 9 구조 Tb 32 / 128 / 512 × Ts 512 / 2,048 / 8,192, X2와 같은 knob grid):**
  - D2: stateful, event가 page를 넘을 수 있음 (X2 그대로)
  - D2p: D2와 같고 event만 page 단위
  - HB: baseline은 stateful (trial 처음부터), scale은 page마다 그 page의 mean |y − b|에서 다시 시작; page 단위 event
  - HS: baseline은 page마다 page 평균에서 다시 시작, scale은 stateful (|y − b|의 EMA를 page를 넘어 이어 감, trial 첫 block으로 시작); page 단위 event
  - R2w: 둘 다 page마다 다시 시작 (X27 / X28 그대로)
  - G1, G2, G4: page j의 답을, page j − L에서 그 page의 통계 (평균 m, mean |y − m|)로 시작해 page j까지 이어 간 running mean에서 얻는다 (G0 = R2w). datapath의 keep bit (R3)와 같은 정의. page 단위 event
  - GH1, GH2: G1, G2의 Q.16 정수 model (X28b 식; page j − L에서 RM_B0 / RM_S0 = page 통계, 다음 page는 state 유지)
  - P: PACT (기준)
- **평가:** X2 주 seed 7 signal, held-out protocol 그대로 (variant `x37`)
- **보고 (판정 없음):**
  - 분해: recall 0.95의 byte (7 signal 기하평균)와 signal 단위 log 비 (t 구간). event 효과 = D2p / D2. baseline 효과 = ½ [log(R2w / HB) + log(HS / D2p)], scale 효과 = ½ [log(R2w / HS) + log(HB / D2p)] (두 순서 평균). signal별 표
  - G_L: byte, ρ ≤ 2 recall, R2w / G_L 비 (t 구간). X35의 F_L과 나란히 (시작 방식 민감도)
  - GH_L와 G_L의 차이 (정수와 float)

### X36. 에너지가 가장 작은 lookback (2026-11-30, 사용자 결정 "re-framing", X37 run 전에 고정; 탐색용)

- **질문:** 질의 형태와 무관한 답을 내는 세 family 중 요청 page당 에너지가 가장 작은 것은 무엇이고, 무선 비용에 따라 어떻게 바뀌나
  - page-local (L = 0, R2w): 요청 page만 처리
  - 고정 lookback G_L (L = 1, 2, 4; X37): 요청 page마다 앞 L page부터 처리 (L + 1 page). 지금 HW (4 KB page buffer 하나)는 처리하는 page마다 read; (L + 1)-page buffer면 batch 안의 page를 한 번만 read
  - stateful exact (D2; X34의 세 제한: Ts ≤ 512 → L = 4, Ts ≤ 2,048 → 16, 전부 → 33): 연속 run마다 앞 L page부터 read·처리, 간격 ≤ L인 run은 이어 읽음 (구간 합집합)
  - 모든 family는 처리를 시작하는 page마다 15-sample history read (H) 1회, 또는 history를 page와 저장 (H = 0)
- **query 형태:** (a) 한 page, (b) X30 workload (Ridgecrest 6 station analyst P pick, 1시간 batch, 요청 page 정렬), (c) 연속 64 page scan
- **에너지 (X15 / X30 model 그대로):** page read 11.35 µJ, history read 3.7 µJ, 처리한 page마다 core 0.94 µJ (RUNNING mode, polling 포함, Table II), batch마다 연결 100 µJ (모든 family 같음). 무선: 요청 page마다 bytes % × 4,096 B (byte = X34 / X37의 recall 0.95, 7 signal 기하평균). 무선 비용 e를 0 (local)부터 10⁻⁴ J/bit까지 바꾸고, 기준점은 BLE 14.4 nJ/bit (X15), IEEE 802.15.4 (CC2420, 17.4 mA, 3.0 V, 250 kbit/s) 209 nJ/bit, LoRa (SX1276, +13 dBm 29 mA, 3.0 V, SF7 / BW125 / CR4/5 5,469 bit/s) 15.9 µJ/bit
- **보고 (판정 없음):** query 형태와 기준 무선마다 family별 요청 page당 에너지와 최소인 family; page-local보다 G_L / stateful이 나아지는 무선 비용 e* = Δ(read + 처리) / Δbit; signal별 byte로 계산한 e*의 범위. v4 그림: 한 page 질의 에너지 vs e (log 축), family별 선

### X38. lookback (RM_CTL.KEEP)의 RTL / board 검증 (2026-11-30, Q29 구현 뒤, 결과 전에 고정)

- **대상:** `02` 3.6.1 lookback L = 1, 2 (firmware `hw_detect_page_lookback`, history flag 있음)
- **X38a (full-SoC RTL, Verilator):** X28과 같은 trial (group마다 하나, 74개)과 knob 순환, L = 1과 L = 2 각각. (1) 전체 요청의 event가 golden (history = True)과 같다, (2) page마다 그 page 하나만 요청한 답 = 전체 요청의 그 page
- **X38b (board):** 같은 trial, L = 2 (시간이 되면 L = 1도). 같은 두 판정. 그리고 E3 (lookback 5 설정 × STAT / NONSTAT, HW)
- **X38c (board cycle):** 한 page 질의 (history flag)의 device cycle (DONE의 t_dev)을 L = 0, 1, 2, 4로. 보고만
- **판정:** (1), (2), E3 모두 100 %. 하나라도 틀리면 원인을 고치기 전까지 v4에 HW lookback을 쓰지 않는다

### X39. 주기적 재시작 (keyframe) family (2026-11-30, v4 초안 뒤 예상 질문 "page마다 앞 L page 대신 K page마다 다시 시작하면?", 결과 전에 고정; 탐색용)

- **검출기:** running mean (같은 9 구조)을 page 번호가 K의 배수인 page에서 그 page의 통계로 다시 시작하고 (K⌊j/K⌋), 다음 page부터는 state를 이어 간다 (`dets.periodic(d2_running_pagestart, K)`, K = 2, 3, 5). page j의 답은 page K⌊j/K⌋ … j에만 의존 (요청 형태와 무관). page 단위 event. datapath는 keep bit 그대로 (firmware만 다름)
- **평가:** X2 주 seed 7 signal, held-out protocol 그대로 (variant `x39`; 같은 run에 R2w, G2를 기준으로)
- **에너지 (X36 model 그대로):** 한 page 질의는 평균 (K + 1) / 2 page read와 처리 (page j mod K가 고르게 분포), batch는 block마다 시작 page부터 그 block의 마지막 요청 page까지 한 번 (구간 합집합), scan은 시작 block 앞부분만 추가. history read는 run마다 1회
- **보고 (판정 없음):** recall 0.95의 byte (7 signal 기하평균, stateful 대비 비와 t 구간), ρ ≤ 2 recall, 세 query 형태 × 네 무선의 요청 page당 에너지를 X36 표에 추가

### X40. lookback family의 injection seed 반복 (2026-11-30, v4 주장 "L = 2 = stateful"의 견고성, 결과 전에 고정; 탐색용)

- **검출기:** stateful running mean (D2), page-local (R2w), lookback G1 / G2 / G4 (page 통계 시작), 주기적 재시작 K3. 9 구조, X2 knob grid
- **데이터:** X27의 seed 반복과 같게 injection seed 1, 2 (variant `x40rep1`, `x40rep2`; 주 seed는 X37 / X39)
- **보고 (판정 없음):** seed 반복은 injection이 있는 5 signal만 (ECG 두 set은 seed와 무관, X27과 같음). seed마다 recall 0.95의 byte (5 signal 기하평균)와 G_L / D2, R2w / D2, K3 / D2 비 (signal 단위 t 구간); 주 seed (X37 / X39)를 더한 세 seed 합 (signal × seed 15개)의 비와 t 구간

### X41. 같은 held-out recall에서의 byte (2026-11-30, 리뷰 L-emb W2 "recall이 다른 칸끼리 비교" 뒤, 결과 전에 고정; 기존 곡선의 재분석)

- **방법:** X37 곡선 (stateful D2, page-local R2w, lookback G1 / G2 / G4)과 X39 곡선 (K3)에서 recall 목표 R = 0.90 … 0.99 (0.01 간격)마다 X2와 같은 per-signal LOGO 선택을 하고, signal마다 held-out recall과 byte (group 평균)를 얻는다. held-out recall 0.95에서의 byte를 log byte의 선형 보간으로 구한다 (byte를 held-out recall 순으로 누적 최대로 단조화; 0.95가 범위 밖이면 표시)
- **보고 (판정 없음):** signal별 보간 byte, 7 signal 기하평균, stateful 대비 비 (t 구간); 원래 표 (선택 R = 0.95)의 실현 recall 범위

### X42. 같은 시작의 stateful 기준 (2026-11-30, 리뷰 L-meth W2 "기준은 첫 128 sample로 차갑게 시작" 뒤, 결과 전에 고정)

- **검출기:** stateful running mean을 trial 첫 page의 page 통계로 시작 (D2s = `d2_running_pagestart`를 trial 전체에), 원래 D2 (첫 block 시작), G2, R2w. 9 구조, X2 주 seed, held-out protocol (variant `x42`)
- **보고 (판정 없음):** recall 0.95의 byte (X2 선택)와 X41 방식의 같은 held-out recall 0.95 byte; G2 / D2s, R2w / D2s 비 (t 구간)

### X43. 자연 지진 event에서의 lookback (2026-11-30, 리뷰 L-emb W1 / L-meth W4 "page-local 비용은 주입 신호에서만", 결과 전에 고정; 탐색용)

- **데이터와 채점:** Ridgecrest 6 station × 48 h, 1–9 Hz, X29a gain (잡음 약 64 count), 계획된 ±20 sample (빈 구간 포함, X26)과 보조 ±64 sample (빈 구간 제외, X33) 둘 다
- **검출기 (각 9 구조):** STA/LTA stateful (D3), page-local (R3w, LTA를 page 평균으로 채움), lookback L = 1, 2 (R3L1, R3L2: page j − L에서 그 page의 평균 특성값으로 LTA를 채우고 page j까지 이어 감, page 단위 event); running mean stateful (D2), page-local (R2w), lookback L = 2 (G2)
- **선택:** station 하나 빼기, byte 예산 ρ ≤ 2, 3 (X26과 같음)
- **보고 (판정 없음):** 검출기별 held-out recall (station 평균), 짝 차이 (R3L1 / R3L2 / R3w − D3, G2 / R2w − D2)

### X44. 쓰기 때 저장한 filter 무관 page sketch로 시작 (2026-11-30, 리뷰 L-emb W8 뒤, 결과 전에 고정; 탐색용)

- **sketch (쓰기 때, page k마다):** raw 평균 m_k와 page 안 autocovariance R_k[l] = mean_n (x[n] − m_k)(x[n − l] − m_k), l = 0 … 15 (17개 값, page 안 sample만)
- **질의 때 시작값 (임의의 16-tap h):** b0 = (Σ h) m / 2^15, s0 = √(2/π) √(Σ_i Σ_k h_i h_k R[|i − k|]) / 2^15 (Gaussian 가정의 평균 절대 편차)
- **검출기 (running mean, 9 구조, page 단위 event):** S0 = page j 자신의 sketch로 시작 (통계 pass 없이, page j만 read), S1 = page j − 1의 sketch로 시작 (page j의 spare 영역에 저장했다고 보면 추가 read 없음). 기준: R2w (L = 0), G1, G2, D2 (같은 run)
- **평가:** X2 주 seed 7 signal, held-out protocol (variant `x44`); X41 방식의 같은 held-out recall 0.95 byte도
- **보고 (판정 없음):** byte와 stateful 대비 비 (t 구간). S1이 R2w와 G1 사이 어디인지

### X45. staggered lookback (state 3 slot, `02` 3.6.2)의 검증과 read / cycle (2026-11-30, Q30 구현 뒤, 결과 전에 고정)

- **X45a (full-SoC RTL):** X28 trial (74개), L = 1, 2. 전체 요청은 3 slot 경로 (history flag)로, golden (lookback, history = True)과 bit 단위 비교; page마다 KEEP 경로의 한 page 요청 = 전체 요청의 그 page (두 HW 경로의 교차 확인)
- **X45b (board):** 같은 trial, L = 2 (시간이 되면 L = 1). 같은 두 판정. E3 전체 (기존 mode 회귀)
- **X45c (board cycle):** 연속 q page 질의 (q = 1, 8, 64)의 t_dev, L = 0 / 1 / 2, 3 slot 경로와 KEEP 경로 (KEEP: q 번 run). 보고만
- **판정:** X45a, X45b, E3 모두 100 %. 하나라도 틀리면 v4에 3 slot 결과를 쓰지 않는다

### X46. 읽기 없는 page-local 기준 (역방향 pass로 시작)과 SNR 민감도 (2026-11-30, 리뷰 M-meth W8 / M-emb 5 뒤, 결과 전에 고정; 탐색용)

- **X46a 검출기:** RB = page j 하나만으로, 같은 recursion을 page 끝에서 처음으로 거꾸로 돌려 (시작은 page 통계) page 시작의 baseline과 scale을 얻은 뒤 앞으로 돌린다 (page buffer replay, 추가 flash read 없음). 기준: D2, R2w, G1, G2 (같은 run). 9 구조, X2 주 seed, held-out protocol (variant `x46`)
- **X46b:** D2, R2w, G1, G2를 injection SNR 3, 8 (variant `x46snr3`, `x46snr8`; injection 5 signal, ECG 제외 — X2의 SNR 민감도와 같게)
- **보고 (판정 없음):** X41 방식의 같은 held-out recall 0.95 byte와 stateful 대비 비 (t 구간); X2 shared knob (signal 하나 빼기) 결과도 lookback family에 대해 표로

### X47. 수렴한 기준으로 채점 (warm-up 뒤 page만, 2026-11-30, 리뷰 N-meth W1 "기준이 trial 처음에서 차갑게 시작" 뒤, 결과 전에 고정; 탐색용)

- **방법:** 모든 검출기 (D2, R2w, G1, G2, RB)를 trial 전체에서 계산하고, event · 정답 · byte는 page W 이후만 센다 (W = 4, 16; variant `x47w4`, `x47w16`). stateful 기준은 W page warm-up을 받는다
- **보고 (판정 없음):** 같은 held-out recall 0.95의 byte (X41 방식)와 선택 knob의 byte, stateful 대비 비 (t 구간), 7 signal과 injection 5 signal 각각; page당 false alarm (M − tp) 비
- **에너지 bootstrap 공개:** X36의 bootstrap 구간 (리뷰 L 뒤 추가)은 규칙 없이 계산했다. 이 절에 소급해 적고 supplement deviation에 공개한다

### X48. 그림 2–3의 검출기 묶음을 수렴한 기준으로 (2026-11-30, X47 결과 뒤, 이 실행의 결과 전에 고정; 탐색용)

- **방법:** X47과 같은 채점 구간 (page 16부터). 검출기: stateful D2 (T_s ≤ 512 / ≤ 2,048 / 전체로 제한한 SE4 / SE16 / SE33), page-local R2w, page 통계 시작 lookback G1 / G2 / G4, 첫 block 시작 F1 / F2 / F4, K page마다 재시작 K2 / K3 / K5, 거꾸로 시작 RB (variant `x48`)
- **보고 (판정 없음):** 같은 held-out recall 0.95의 byte (X41 방식)를 SE33 대비 비 (t 구간)로; 원고의 그림 2 (정확도 대 read 수)와 그림 3 (에너지)이 이 byte를 쓴다

### X49. 설계에 쓰지 않은 data에서 lookback 주장 확인 (2026-11-30, 리뷰 N-meth W5 "unseen data를 lookback에 쓰지 않음" 뒤, 결과 전에 고정; **확인용 (판정 있음)**)

- **data:** X23과 같은 unseen set: SVDB-ECG (78 record, record = group), Spike-pos / Spike-neg (simulated spike, 난이도 family 4개 = group). 설계 7 signal의 결과는 쓰지 않는다
- **절차 (원고와 같고, 바꾸지 않음):** 검출기 D2 (stateful), R2w (L = 0), G1, G2 (page 통계 시작 lookback), RB (거꾸로 시작); 9개 (T_b, T_s) 구조, 같은 knob grid; trial 전체에서 돌리고 page 16부터 채점; signal 안에서 group 하나씩 빼고 선택; 1차 지표 = 같은 held-out recall 0.95의 byte (X41 방식), 2차 = byte 예산 2배 (ρ ≤ 2)의 held-out recall
- **판정 (미리 적음, 점 추정):**
  - **C1 "L = 2는 stateful과 같다":** 둘 다 recall 0.95에 닿는 모든 unseen signal에서 G2 / D2 byte 비가 0.95–1.05 안이고, ρ ≤ 2 recall이 D2보다 0.02 넘게 낮지 않으면 확인. 아니면 "확인 안 됨"으로 원고에 적는다
  - **C2 "page-local은 byte가 더 든다":** R2w / D2 비가 적어도 한 signal에서 1.05 초과이고 어느 signal에서도 0.95 미만이 아니면 지지; 모든 signal에서 1.00 이하면 반박; 그 밖은 결론 없음
  - SVDB는 beat 창이 byte를 정하므로 byte로는 구분이 어렵다고 예상한다 (그래도 판정에 넣는다)
- **보고:** 결과와 판정을 원고에 그대로 적는다 (확인이든 아니든). 출력 `results/X49_unseen_lookback.md`

### X50. HW 거꾸로 시작 정의의 정확도 (2026-11-30, Q31 구현과 함께, 결과 전에 고정; 탐색용)

- **검출기:** RBh = datapath 정의 (`02` 3.6.3: page의 raw를 거꾸로 놓고 filter history 0으로 filter, Q.16 정수 recursion, threshold는 Sd >> 8), RB = float 정의 (앞으로 filter한 y를 거꾸로, X46a). 같은 run에 D2, R2w, G2
- **절차:** X47과 같다 (9 구조, 같은 knob grid, trial 전체 실행). page 16부터 채점 (variant `x50`)과 page 0부터 (`x50w0`)
- **보고 (판정 없음):** 같은 held-out recall 0.95의 byte와 선택 knob의 byte, stateful 대비 비 (t 구간), RBh / RB 비. journal 원고는 RBh의 수를 쓴다

### X52. 자연 비정상 배경의 실제 event: BirdVox-full-night 야간 철새 call (2026-11-30, 리뷰 N / O 공통 지적 "page-local 비용이 주입 신호에서만 보인다" 뒤, 음성 data를 받기 전에 고정; **확인용 (판정 있음)**)

- **data:** BirdVox-full-night (Zenodo 1205569, CC BY 4.0). ROBIN 자율 녹음 장치 (sensor node) 6대 (unit 01, 02, 03, 05, 07, 10)의 같은 밤 약 10시간, 24 kHz mono 16 bit, 사람이 표시한 flight call 35,402개 (시각, 주파수). 바람 · 곤충 등 비정상 배경. 설계에 쓰지 않은 data
- **trial:** unit마다 겹치지 않는 64 page 구간 (131,072 sample, 5.46 s) 중 60개를 `numpy.random.default_rng(5200 + unit 번호)`로 비복원 추출 (모두 360 trial). FLAC의 16 bit sample을 그대로 쓴다 (scaling 없음, `ffmpeg`로 구간만 decode). 정답 = 구간 안 annotation 시각에서 구간 시작을 뺀 값 × 24,000 (반올림)
- **front-end (미리 고정):** 16-tap band-pass `scipy.signal.firwin(16, [2000, 9000], pass_zero=False, fs=24000)`를 `realdata/stress.quantize`로 Q1.15 (sum |h| <= 32767)
- **match / merge:** 허용 오차 +-1,200 sample (50 ms), event 병합 거리 1,200 sample
- **검출기:** D2 (stateful), R2w (L = 0), G1, G2 (page 통계 시작 lookback), RB (float 거꾸로 시작), RBh (datapath 정의, Q31); 9개 (T_b, T_s) 구조, 같은 knob grid. trial 전체 실행, page 16부터 채점 (보조: page 0부터)
- **선택과 지표:** unit 하나씩 빼고 선택 (group = unit). 1차: 같은 held-out recall 0.95의 byte (도달 못 하면 "-"), 2차: byte 예산 2배 (rho <= 2)의 held-out recall. 통계: held-out unit별 값의 stateful 대비 차 (recall) 또는 비 (byte), 6 unit 평균과 95 % t 구간
- **판정 (미리 적음):**
  - **C2' 자연 비정상 배경의 page-local 비용:** R2w의 budget recall 차 (R2w − D2)의 구간 상한 < 0이면 "비용 있음"; 구간이 −0.01 … +0.01 안이면 "비용 없음"; 그 밖은 "결론 없음". 둘 다 recall 0.95에 닿으면 byte 비 구간 하한 > 1도 "비용 있음"
  - **C1 L = 2와 stateful:** G2의 budget recall 차 구간이 −0.02 … +0.02 안이면 "확인", 아니면 "확인 안 됨"
  - **C3 거꾸로 시작:** C2'가 "비용 있음"일 때만, RBh 차 평균의 크기가 R2w 차 평균 크기의 절반보다 작으면 "지지"
  - 결과와 판정을 journal 원고에 그대로 적는다
- **출력:** `results/X52_birdvox.md`

### X53. 계층 bootstrap으로 본 주 비교의 불확실성 (2026-11-30, 리뷰 N-meth / O-meth "signal 7개의 t 구간, group 2–4개" 뒤, 결과 전에 고정; 탐색용)

- **대상:** X48 (page 16부터 채점)의 PL (R2w), G1, G2, RB / stateful (D2 전체 T_s). 같은 held-out recall 0.95의 byte와 선택 knob의 byte
- **방법:** held-out group 단위의 결과 (signal 안 LOGO 선택은 X48 그대로; 같은 recall은 group마다 recall 목표 0.90–0.99 곡선에서 보간)를 두 단계로 다시 뽑는다: signal 7개를 복원 추출하고, 뽑힌 signal 안에서 group을 복원 추출. 10,000회, `numpy.random.default_rng(53)`. 비 = signal별 group 평균 byte의 비, signal에 대한 기하평균. 95 % percentile 구간
- **보고 (판정 없음):** t 구간 (X48)과 나란히. journal 원고는 두 구간을 모두 쓴다
- **출력:** `results/X53_bootstrap.md`

### X54. board 전력 실측: on-board 전류 sensor (2026-11-30, R4를 USB 전류계 없이, 측정 전에 고정; 측정)

- **sensor:** Arty A7의 FPGA core (VCCINT) 전류 (10 mOhm + INA199A1, 500 mV/A, XADC VAUX10), 5 V 입력 전류 (5 mOhm, 250 mV/A, VAUX9)와 전압 (1 / 5.99, VAUX1); on-chip VCCINT 전압. XADC를 FPGA_TOP에 넣고 (SoC와 무관, sequencer는 INIT 속성) JTAG로 약 20 Hz 읽음 (`host/tools/xadc_log.tcl`)
- **phase:** `hw/sw/power_loop.c` 7개 (idle, accelerator PACT, RUNNING L = 0, L = 2 keep, firmware PACT, 거꾸로 시작, L = 2 3 slot), 각 30 s, 3회 반복. phase 앞뒤 2 s는 버림
- **보고:** phase별 core 전력과 board 전력, 같은 반복의 idle 대비 증가, page당 에너지 = 증가 × phase 시간 / 답한 page 수 (반복의 평균과 범위). FPGA 시제품의 수이고 ASIC 추정이 아님을 적는다. 판정 없음
- **출력:** `results/board_v3/X54_power_xadc.md`

### X55. BirdVox 확인 실험, 닿을 수 있는 운영점, 새로 뽑은 구간 (2026-11-30, J1-meth 리뷰가 X52 curve를 다시 분석해 예산 5–20배에서 page-local 손실을 보인 뒤; 새 구간을 뽑기 전에 고정; **확인용 (판정 있음)**)

- **배경:** X52의 미리 정한 운영점 (예산 2배)에서는 모든 검출기가 바닥이었다. 리뷰어의 탐색 분석 (같은 X52 구간): 예산 5–20배에서 page-local recall −0.10 … −0.16 (구간이 0 밖), recall 약 0.5에서 page-local byte 1.53배, 거꾸로 시작 1.65배, L = 2 0.99배. 가설: page (85 ms)가 call만큼 길어 page 통계에 call이 섞인다. 이 실험은 그 탐색 결과를 새 data에서 확인한다
- **data:** BirdVox-full-night 6 unit. unit마다 겹치지 않는 64 page 구간 중 **X52 구간을 뺀** 나머지에서 60개를 `numpy.random.default_rng(5500 + unit 번호)`로 비복원 추출 (360 trial). 같은 녹음 · 같은 밤의 다른 구간이므로 새 모집단이 아니라 같은 data 안의 반복이다 (원고에 그렇게 적는다)
- **front-end, match, merge:** X52와 같다 (16-tap 2–9 kHz band-pass, +-1,200 sample, 병합 1,200 sample). recall, byte, rho는 unit의 trial을 모아 계산 (X52 deviation을 규칙으로)
- **검출기:** D2 (stateful), **D2p (stateful, page 단위 event: 대조군 — page 끝에서 event를 닫는 것만의 효과)**, R2w (L = 0), G1, G2, RB (float 거꾸로 시작), RBh (datapath 거꾸로 시작). 9개 구조, 같은 knob grid. page 16부터 채점 (보조: page 0부터)
- **1차 지표:** byte 예산 10배 (rho <= 10)의 held-out recall (unit 하나씩 빼고 선택). unit별 stateful 대비 차, 6 unit 평균과 95 % t 구간. **2차:** 같은 held-out recall 0.5의 byte (선택 목표 0.40–0.60, X41 방식), unit별 비의 기하평균과 t 구간
- **실행 가능성 기준 (먼저 봄):** stateful의 1차 지표 평균 recall이 0.3 이상이어야 한다. 아니면 "시험 불가"로 적고 판정하지 않는다
- **판정 (미리 적음, page 16부터):**
  - **C2'' page-local 비용:** R2w − D2의 구간 상한 < 0이면 "비용 확인", 하한 > −0.03이면 "비용 없음 (0.03 안)", 그 밖은 "결론 없음"
  - **C1' L = 2:** G2 − D2의 구간이 −0.05 … +0.05 안이면 "동등 (여유 0.05)", 아니면 "동등 안 보임"
  - **C3' 거꾸로 시작:** RBh − D2의 구간 상한 < 0이면 "거꾸로 시작은 비용을 지우지 못함", 구간이 −0.05 … +0.05 안이면 "동등"
  - **대조:** D2p − D2의 구간이 −0.03 … +0.03 안이면 "page 끝 event 닫기는 원인이 아님"
  - 결과와 판정을 journal 원고에 그대로 적는다
- **출력:** `results/X55_birdvox_confirm.md`

### X56. 기전 시험: page 크기를 바꾸면 page-local 손실이 줄어드는가 (2026-11-30, X55 뒤, 실행 전에 고정; **확인용 (예측 있음)**)

- **가설 (X55의 설명):** call 길이 (약 50–150 ms)가 page (2,048 sample = 85 ms)와 비슷해서, call이 든 page의 통계가 call로 부풀어 page-local 시작이 틀린다. 그러면 page가 길수록 (call의 비중이 작아져) page-local 손실이 줄고, 짧을수록 커져야 한다
- **절차:** X55와 같은 구간 360개 (새로 뽑지 않음; 같은 front-end, match, merge, unit별 모음), page 크기 P = 1,024 / 2,048 / 4,096 / 8,192 sample을 software model에서만 바꾼다 (datapath는 2,048 고정). 검출기: D2 (stateful, P와 무관), D2p (page 단위 event), R2w (page-local), RB (거꾸로 시작), G1, G2 (L page = L × P sample). 채점은 sample 32,768 (= 2,048 × 16)부터로 모든 P에서 같게
- **지표:** byte 예산 10배의 held-out recall (unit 하나씩 빼고 선택), unit별 stateful 대비 차
- **예측과 판정 (미리 적음):**
  - **M1:** page-local 차 (R2w − D2)가 P = 1,024 → 8,192로 갈수록 0에 가까워진다: 네 P의 평균 차가 단조 증가하고, P = 8,192와 1,024의 page-local 차의 unit별 차이 (8,192 − 1,024)의 95 % t 구간 하한 > 0이면 "기전 지지", 상한 < 0이면 "기전 반박", 그 밖은 "결론 없음"
  - **M2:** 거꾸로 시작도 같은 방향 (참고, 판정 없음); lookback G2는 모든 P에서 stateful의 0.05 안 (참고)
- **출력:** `results/X56_page_size.md`

### X57. 다른 녹음에서 재현: DCASE 2024 Task 5 PB / PB24 Baltic 철새 flight call (2026-11-30 밤, J2 리뷰 뒤; data 구조만 보고 실행 전에 고정; **확인용 (판정 있음)**)

- **배경:** X55는 BirdVox 한 밤, 같은 녹음기 6대에서만 page-local 손실을 확인했다. J2 두 리뷰어는 독립 data에서의 재현을 요구했다. PB / PB24는 녹음 장소 (폴란드 Baltic 해안 Bukowo), 녹음기 (Wildlife Acoustics SM2 3대, BUK1 / BUK4 / BUK5, battery 기종), 해 (2016–2018), 종 (song thrush, blackbird)이 모두 다르다
- **data:** Zenodo 10829604 `Development_set.zip`의 `Validation_Set/PB` (6 file)와 `PB24` (4 file), CC BY 4.0. PB24의 `BUK5_20180921_015906a`는 PB와 같은 file이므로 PB 것만 쓴다 → 서로 다른 recording 9개 (각 약 30분, 44.1 kHz). truth = `Q == POS`인 줄의 `Starttime`. UNK 줄은 truth에도 제외 구간에도 넣지 않는다 (UNK 근처 검출은 다른 false alarm처럼 byte로 센다)
- **1차 분석 (X55와 같은 pipeline):** ffmpeg로 24 kHz mono로 바꾼다 (BirdVox와 같은 f_s, page 2,048 sample = 85 ms). front-end, match, 병합은 X52 / X55와 같다 (16-tap 2–9 kHz band-pass, ±1,200 sample = 50 ms, 병합 1,200 sample). trial = 각 file 처음부터 겹치지 않는 64 page 구간 **전부** (표본 추출 없음, 끝의 모자란 부분은 버림)
- **검출기:** D2 (stateful), D2p (대조: stateful, page 단위 event), R2w (page-local, L = 0), RB (float 거꾸로 시작; X50에서 datapath 정의와 같음을 보였고 오래 걸려 RBh는 뺀다), G1, G2, **G3** (lookback L = 1, 2, 3). 각 9개 구조 (Tb ∈ {32, 128, 512}, Ts ∈ {512, 2,048, 8,192}), 같은 knob grid. page 16부터 채점 (보조: page 0부터)
- **unit과 선택:** recall, byte, rho, precision은 recording의 trial을 모아 계산한다 (X52 deviation과 같음). knob은 **녹음기 하나씩 빼고** 고른다 (BUK1, BUK4, BUK5; 같은 녹음기의 다른 밤이 선택에 섞이지 않게). 차는 recording별 (9개)로 계산한다
- **1차 지표:** byte 예산 10배 (rho ≤ 10)의 held-out recall, recording별 stateful 대비 차, 9개 평균과 95 % t 구간. **2차:** held-out recall 0.5의 byte 비 (X55 방식). **추가 보고 (J2-meth):** 선택된 knob의 precision
- **실행 가능성 기준 (먼저 봄):** stateful 1차 지표의 평균 recall ≥ 0.3. 아니면 "시험 불가"로 적고 판정하지 않는다
- **판정 (X55와 같은 기준, page 16부터):**
  - **C2 page-local 비용:** R2w − D2의 구간 상한 < 0이면 "비용 재현", 하한 > −0.03이면 "비용 없음 (0.03 안)", 그 밖은 "결론 없음"
  - **C1 L = 2:** G2 − D2의 구간이 −0.05 … +0.05 안이면 "동등 (여유 0.05)", 아니면 "동등 안 보임"
  - **C3 거꾸로 시작:** RB − D2의 구간 상한 < 0이면 "비용을 지우지 못함", −0.05 … +0.05 안이면 "동등", 그 밖은 "결론 없음"
  - **대조:** D2p − D2의 구간이 −0.03 … +0.03 안이면 "page 끝 event 닫기는 원인이 아님", 아니면 "대조 기준 못 맞춤" (차의 방향과 함께 적는다)
  - **C1 합침 (2차, 검정력 보강):** X55의 6 unit과 X57의 9 recording의 G2 − D2를 합친 15개로 같은 ±0.05 동등 시험
  - **설계 규칙 예측 (보고만):** PB call 길이 (Endtime − Starttime)는 평균 0.115 s, 90 % 분위 0.216 s다 (eligibility 확인 note). lookback 길이 L × 85 ms가 평균 call보다 짧은 G1은 손해, G2와 G3은 stateful 근처로 예측한다
- **보조 분석 (원래 44.1 kHz, 시간이 남으면 실행; 규칙은 지금 고정):** page 2,048 sample = 46 ms. front-end는 같은 방법으로 44.1 kHz에서 다시 설계한다 (`firwin(16, [2000, 9000], fs=44100)`, 같은 양자화). match와 병합은 ±2,205 sample (50 ms). 검출기 D2, R2w, G1, G2, G3. 같은 선택과 지표. 예측: page-local 손실이 24 kHz보다 크거나 같고, G1은 손해 (구간 상한 < 0), G3은 stateful 근처 (보고만; X56의 43 ms 조건과 비교)
- **추가 (2026-11-30 21:00, X60 결과를 본 뒤, X57 실행 전, PB 결과 없음):** X60에서 앞 page 요약값 시작 (Sk, Sa)이 평균으로는 lookback만큼 회복했다. 하지만 6 unit 구간이 넓어 판정은 "결론 없음"이었다. 그래서 같은 검출기를 X57에 넣어 독립 data에서 판정한다
  - 검출기 추가 (24 kHz와 44.1 kHz 모두, X60 정의): **M** (call을 가린 시작; 가리는 구간은 annotation의 [Starttime − 10 ms, Endtime + 10 ms], POS와 UNK 모두), **Sk** (앞 page 통계, oracle 상한), **Sa** (쓸 때 저장하는 17값 sketch: raw 평균과 16-lag autocovariance)
  - 판정 (X57 단독, 24 kHz, page 16부터, X60과 같은 기준): **M1** M − R2w의 구간 하한 > 0이면 "오염 지지". **M3** Sk − D2와 **M4** Sa − D2: 상한 < 0이면 "정확한 앞 page 통계로도 회복 안 됨 → lookback 필요", −0.05 … +0.05 안이면 "앞 page 요약값이면 충분", 그 밖은 "결론 없음"
  - 2차: Sk − D2와 Sa − D2를 X60의 6 unit과 합친 15개로 같은 ±0.05 동등 시험 (X60 부분은 이미 본 값임을 원고에 적는다)
- **출력:** `results/X57_pb_replication.md`

### X60. 기전 직접 시험: call을 가린 시작, 읽기 없는 robust 시작, 앞 page 요약값 (sketch) 시작 (2026-11-30 밤, J2 리뷰 뒤; 실행 전에 고정; **확인용 (예측 있음)**)

- **배경:** J2 두 리뷰어는 (1) call 오염과 page 재시작 효과를 가르는 직접 시험, (2) 추가 읽기 없는 대안 (PACT 같은 robust 시작, 쓸 때 저장한 앞 page 요약값)과의 비교를 요구했다. 앞 page 요약값으로 lookback만큼 된다면 lookback (3 slot)은 필요 없다
- **data:** X55의 360 구간 (BirdVox 6 unit, 새로 뽑지 않음; X55 · X56과 같은 data라 원고에 그렇게 적는다). front-end, match, 병합, unit별 모음, page 16 (sample 32,768)부터 채점, 예산 10배의 held-out recall (unit 하나씩 빼고 선택), unit별 stateful 대비 차와 95 % t 구간은 X55 / X56과 같다
- **검출기:** 모두 page-local running mean이고 page 시작 상태 (기준선 m, 척도 s0)만 다르다. 기호: y = filter 출력, 한 page = 2,048 sample, C = sqrt(pi / 2)
  - **R2w** (지금 page-local): m = page 평균, s0 = page의 |y − m| 평균
  - **Rm** (robust, 읽기 없음): m = page 중앙값, s0 = 1.1829 × page의 |y − m| 중앙값 (정규 분포에서 평균 절대편차 / 중앙 절대편차 = sqrt(2 / pi) / 0.6745)
  - **P** (PACT, 읽기 없음): 기존 robust page 검출기 (02 §3.5)
  - **M** (call을 가린 시작, oracle): R2w와 같되 page 안의 call 구간을 빼고 계산한다. call 구간 = annotation 시각 t의 ±75 ms 안에서 5 ms RMS envelope의 최댓값을 찾고, 그 둘레에서 envelope > max(최댓값 / 10, 1.413 × 바닥)인 연속 구간에 앞뒤 10 ms를 더한 것 (바닥 = trial의 envelope 중앙값; 최댓값 −20 dB, 바닥 +3 dB). 남은 sample이 256개 미만이면 앞 page의 가리지 않은 sample을 더한다
  - **Sk** (앞 page 요약값, oracle 상한): m, s0 = 앞 page의 filter 출력 평균과 |y − m| 평균 (요약값을 공짜로 정확히 안다고 가정)
  - **Sa** (쓸 때 저장 가능한 요약값): 앞 page의 raw 평균과 16-lag autocovariance c[j]만 저장한다고 하고, 질의 filter h에 대해 m = Σh · raw 평균 / 2^15, s0 = sqrt(2 / pi) × sqrt(Σ_i Σ_j h_i h_j c[|i − j|]) / 2^15 (질의 filter와 무관한 17개 값)
  - 참고: D2 (stateful), G1, G2 (lookback). 각 running-mean 계열은 9개 구조 (Tb ∈ {32, 128, 512}, Ts ∈ {512, 2,048, 8,192}), 같은 knob grid
- **판정 (미리 적음):**
  - **M1 오염:** M − R2w의 구간 하한 > 0이면 "call을 가리면 손실 일부가 회복됨 (오염 지지)". 추가로 M − D2가 −0.05 … +0.05 안이면 "가리면 손실이 사라짐"
  - **M2 읽기 없는 robust 시작 (Rm, P 각각):** X − D2의 구간 상한 < 0이면 "비용을 지우지 못함", −0.05 … +0.05 안이면 "동등", 그 밖은 "결론 없음"
  - **M3 앞 page 요약값 상한 (Sk):** 상한 < 0이면 "정확한 앞 page 요약값으로도 회복 안 됨 → lookback 필요", −0.05 … +0.05 안이면 "앞 page 요약값이면 충분 (상한)", 그 밖은 "결론 없음"
  - **M4 저장 가능한 요약값 (Sa):** M3과 같은 기준
  - **예측:** M1 지지, M2는 손실을 줄이지만 지우지 못함 (call이 page를 절반 넘게 채우면 중앙값도 오염), M3과 M4는 lookback L = 1 근처 (앞 page에 call이 드묾)
  - **보고:** 위 정의로 잰 BirdVox call 길이 (중앙값, IQR)와 r = 길이 / 85 ms, M에서 앞 page sample을 더한 page 비율
- **출력:** `results/X60_mechanism_starts.md`

### X61. 원리를 일반화한 개선: 읽기 없는 block-trimmed 시작 (2026-11-30 밤, X60 뒤; 실행 전에 고정; **확인용 (판정 있음)**)

- **배경 (근본 원인 분석):** X60에서 call 구간을 가린 시작 (oracle)은 page-local 손실을 없앴다. 반면 중앙값 시작과 PACT는 손실을 없애지 못했다. 가설은 두 가지다
  - (1) 손실의 원인은 page 재시작 자체가 아니라, 시작 통계에 들어간 event 에너지다
  - (2) 시작 통계는 검출기의 running 상태와 같은 통계량 (평균 절대편차)이어야 한다. 배경의 꼬리가 정규 분포보다 두꺼우면, 중앙값 기반 척도는 낮게 잡혀 false alarm을 늘린다
  - event는 시간적으로 몰려 있고 배경 변화는 page 전체에 퍼진다. 그래서 에너지가 가장 큰 block 몇 개만 빼면, label 없이 "가린 시작"을 근사하면서 배경 급변에도 그대로 따라갈 수 있다
- **검출기:** 모두 page-local running mean이고 시작 상태만 다르다 (y = filter 출력, page = 128 sample block 16개)
  - **Bk (block-trimmed, k = 1, 2, 4):** page 평균 m0으로 block별 |y − m0| 평균을 구한다. 가장 큰 k개 block을 뺀 나머지 sample로 m = 평균, s0 = |y − m| 평균. **1차는 B2**
  - **Rt (sample-trimmed, 비교):** |y − m0|가 큰 10 % sample을 뺀 나머지로 m, s0. 분포의 꼬리를 잘라 통계량이 바뀐다
  - 참고: D2 (stateful), R2w (자기 page), G2 (lookback L = 2). BirdVox에서는 X60의 M, Sk, Sa와 같은 표에 놓는다 (같은 구간, 같은 채점, 검출기별로 따로 선택)
  - 각 9개 구조 (Tb ∈ {32, 128, 512}, Ts ∈ {512, 2,048, 8,192}), 같은 knob grid
- **data와 지표:**
  - **A. BirdVox (오염 사례):** X55의 360 구간, page 16부터, 예산 10배의 held-out recall, unit별 D2 대비 차 (6 unit, 95 % t)
  - **B. 설계 signal 7개 (배경 급변 포함):** X47 / X48 pipeline (`run_x2.py --variant x61`), page 16부터, held-out recall 0.95의 byte, D2 (모든 Ts) 대비 비의 기하평균 (7 signal, 95 % t)
- **판정 (미리 적음):**
  - **T1 (A):** B2 − D2의 구간이 −0.05 … +0.05 안이면 "block trimming이 손실을 없앰", B2 − R2w의 하한 > 0이면 "손실 일부 회복"
  - **T2 (B):** B2 / R2w 비의 구간 상한 < 1.05이면 "배경 급변에서 자기 page 시작보다 나쁘지 않음 (여유 5 %)", B2 / D2의 상한 ≤ 1.05이면 "stateful과 같은 수준"
  - **T3 (통계량 원리, A):** Rt − D2의 상한 < 0이면 "꼬리를 자르는 trimming은 실패 (통계량 불일치)". 예측대로면 원리 (2)를 지지한다
  - **진단 (A, 보고만):** event 없는 page (그 page와 앞뒤 page에 annotation이 없음)에서 평균 절대편차 / (1.1829 × 중앙 절대편차)의 중앙값. 1보다 크면 정규 분포보다 꼬리가 두껍다
- **예측:** T1에서 B2 ≈ D2 (손실 회복), T2에서 B2 ≤ R2w (배경 급변 처리 유지), T3에서 Rt 실패, 진단 비 > 1
- **출력:** `results/X61_trimmed_start.md`

### Smoke 규칙 (2026-11-30 밤, 사용자 제안: 작게 돌려 go/no-go를 빨리 판단)

- smoke는 **탐색용**이다. 이미 쓴 data나 따로 떼어 둔 작은 subset에서 몇 분 안에 끝낸다
- 돌리기 전에 subset, 검출기, **go/no-go 기준**을 여기에 적고 commit한다
- go이면 smoke와 **겹치지 않는 data**에서 규칙을 고정한 확인 실험을 한다. no-go이면 이유를 `SPEC/CHANGELOG.md`에 적고 멈춘다
- smoke 결과는 원고에 "탐색 (smoke)"으로만 쓴다. 결과는 `results/smoke/`에 둔다

### SM1. smoke: 읽기 없는 인과적 시작 = page 첫 block 시작 (2026-11-30 밤, X61 뒤)

- **가설 (X61 뒤의 원리):** page 전체 통계는 page의 미래를 본다. page의 **첫 부분만** 쓰는 시작은 거의 인과적이고, 추가 읽기도 저장도 없다
- **subset:** X55의 360 구간 (X56, X60, X61에서 이미 탐색에 썼다), page 16부터, 예산 10배의 held-out recall, unit별 D2 대비 차
- **검출기:** F0-128 (page 첫 128 sample의 평균과 |y − m| 평균으로 시작), F0-512 (첫 512 sample), 참고: D2, R2w, G1, Sa (X60 정의). 각 9개 구조
- **go/no-go (미리 적음):** F0-128 또는 F0-512 중 하나라도 D2 대비 차의 점추정 ≥ −0.05이고, 자기 page 시작 (R2w)보다 0.10 이상 좋으면 **go**다. go이면 확인 실험 X62 (BirdVox 새 구간 + 설계 signal 7개)에 넣는다. 아니면 **no-go**이고, X62에서는 Sa만 시험한다
- **출력:** `results/smoke/SM1_first_block.md`

### X62. 확인 실험: 쓸 때 저장하는 17값 sketch로 시작 (읽기 없는 개선) (2026-11-30 밤, X60 · X61 · SM1 뒤; 실행 전에 고정; **확인용 (판정 있음)**)

- **배경:** 시작 상태 오차는 미래를 보는 편향, 추정 분산, page 사이 시간 차의 합이다 (X61, SM1). 셋을 모두 작게 하는 것은 앞 page의 전체 통계다. 탐색 (X60, X55 구간)에서 저장 sketch 시작은 +0.027이었다 (go)
- **검출기:**
  - **Sa (저장 sketch 시작):** 각 page를 쓸 때 raw 평균과 16-lag autocovariance c[j] (17값)를 저장한다고 한다. 질의 때 page k의 시작은 page k − 1의 sketch와 질의 filter h (Q15)로 계산한다: m = Σh · 평균 / 2^15, s0 = sqrt(2 / pi) · sqrt(Σ_i Σ_j h_i h_j c[|i − j|]) / 2^15. trial의 첫 page는 자기 page 통계로 시작한다 (채점은 page 16부터라 영향 없음)
  - 참고: Sk (앞 page의 filter 출력 통계, oracle), D2 (stateful), R2w (자기 page), G1, G2 (lookback). 각 9개 구조, 같은 knob grid
- **data와 지표:**
  - **A. BirdVox 새 구간:** unit마다 X52와 X55 구간을 뺀 나머지 64 page 구간에서 `numpy.random.default_rng(6200 + unit 번호)`로 300개를 비복원 추출한다 (1,800 trial; 검정력을 위해 X55의 5배). 같은 pipeline: front-end, match, 병합, page 16부터, 예산 10배의 held-out recall (unit 하나씩 빼고 선택), unit별 D2 대비 차 (6 unit, 95 % t)
  - **B. 설계 signal 7개:** `run_x2.py --variant x62`, page 16부터, held-out recall 0.95의 byte, stateful (모든 Ts) 대비 비의 기하평균 (95 % t)
- **판정 (미리 적음):**
  - 실행 가능성 (A): stateful 평균 recall ≥ 0.3. 아니면 A의 판정은 하지 않는다
  - **E1 (A):** R2w − D2의 구간 상한 < 0이면 "새 구간에서 page-local 비용 재현"
  - **E2 (A):** Sa − D2의 구간이 −0.05 … +0.05 안이면 "저장 sketch가 stateful 수준", 상한 < 0이면 "저장 sketch로는 회복 안 됨", 그 밖은 "결론 없음"
  - **E3 (B):** Sa / stateful의 구간 상한 ≤ 1.05이면 "설계 signal에서 stateful 수준", Sa / R2w의 상한 < 1.00이면 "자기 page 시작보다 좋음"
  - **예측:** E1 재현, E2 동등, E3 stateful 수준
- **출력:** `results/X62_sketch_start.md`

### SM2. smoke: sketch가 필요할 때만 읽는 적응형 lookback (2026-11-30 밤, X62 뒤)

- **가설 (X62 뒤의 원리):** 앞 page의 평균 통계가 맞는 것은 그 page 안에서 배경이 거의 안 바뀌고 event가 없을 때다. 쓸 때 page마다 반 page sketch 2개 (각각 raw 평균과 16-lag autocovariance)를 저장하고, 앞 page의 두 반쪽의 filter 출력 분산 (h' C h)이 τ배 넘게 다르면 앞 page를 읽고 (lookback L = 1), 아니면 저장 sketch로 시작한다 (읽기 없음)
- **subset (탐색용, 이미 쓴 data):** X55의 360 구간 (BirdVox, 예산 10배 recall, unit별 D2 대비 차)과 설계 signal 7개 (`run_x2.py --variant sm2`, held-out recall 0.95의 byte, stateful 대비 비). 모두 page 16부터
- **검출기:** Aτ (τ = 1.2, 1.5, 2.0), 참고: D2, G1 (L = 1), Sa (저장 sketch). 각 9개 구조
- **go/no-go (미리 적음):** 어떤 τ에서 (1) BirdVox에서 Aτ − G1 ≥ −0.03 (점추정), (2) 설계 signal에서 Aτ / stateful ≤ 1.05 (점추정), (3) BirdVox에서 읽는 page 비율 ≤ 0.5이면 **go**. go이면 독립 data에서 확인 실험을 한다. 아니면 **no-go**
- **출력:** `results/smoke/SM2_adaptive.md`

### SM3. smoke: 숲 총성에서 원리의 예측 (2026-11-30 밤, X62 뒤)

- **예측 (원리에서):** 총성은 page (8 kHz에서 256 ms) 안의 강한 event이고 숲 배경은 천천히 바뀐다. 그래서 page-local은 손해, 거꾸로 시작도 손해, 앞 page sketch와 lookback은 stateful 근처일 것이다
- **subset (탐색용):** 사전 확인에서 이미 받은 Belize gunshot clip 40개 (scratchpad, 층별 무작위). clip마다 처음 15 page (30,720 sample)만 쓴다. onset이 그 뒤에 있는 clip은 뺀다
- **label (실행 전에 고정):** raw clip의 DC를 빼고 10 ms RMS를 구한다. 최댓값 둘레에서 RMS > max(최댓값 / 10, 1.413 × 중앙값)인 연속 구간의 시작이 onset이다. clip마다 총성 1개로 본다
- **pipeline:** front-end `firwin(16, [300, 3000], fs=8000)` (같은 양자화), match와 병합 ±400 sample (50 ms), page 2 (4,096 sample)부터 채점. 검출기: D2, R2w, RB, Sa, G1, G2, 각 9개 구조. **smoke라 held-out 선택 없이** 40 clip 전체에서 각 검출기가 예산 10배 안에서 낼 수 있는 최고 recall을 본다
- **go/no-go (미리 적음):** stateful 최고 recall ≥ 0.3 (실행 가능)이고 page-local이 stateful보다 0.05 이상 낮으면 **go**다. go이면 나머지 clip (총성 707개와 배경 clip)으로 확인 실험 규칙을 따로 고정한다. 실행 가능하지만 차이가 0.05보다 작으면 "예측과 다름"으로 적는다. 실행 불가면 no-go다
- **출력:** `results/smoke/SM3_gunshot.md`

### SM4. smoke (기전): page-local이 놓치는 call은 threshold 근처의 약한 call이고 page를 많이 채우는가 (2026-11-30 밤, SM3 뒤)

- **가설 (SM3 뒤의 원리):** 오염은 threshold를 call이 page 절대편차에서 차지하는 몫만큼 올린다. 그래서 page-local이 stateful보다 더 놓치는 call은 (1) 봉우리가 threshold 근처인 약한 call이고, (2) 자기 page의 절대편차에서 큰 몫을 차지하는 call이다
- **subset (탐색용):** X55의 360 구간, page 16부터 채점되는 call. 각 unit의 held-out 선택 설정 (예산 10배, X55 방식)으로 D2와 R2w를 다시 돌린다
- **call별 양 (실행 전에 고정):** SNR = annotation ±75 ms 안의 5 ms RMS 최댓값 / trial의 5 ms RMS 중앙값. page 몫 = 1 − (X60 call 구간을 가린 page 절대편차 / 가리지 않은 page 절대편차). "page-local 손실 call" = D2는 잡고 R2w는 놓친 call
- **go/no-go (미리 적음):** 손실 call의 비율이 SNR 하위 1/3에서 상위 1/3보다 2배 이상 높고, page 몫 상위 1/3에서 하위 1/3보다 높으면 **go**다. go이면 X62의 새 구간 1,800개에서 같은 정의로 확인한다 (X63). 아니면 no-go다
- **출력:** `results/smoke/SM4_missed_calls.md`

### X64. node 수준 에너지와 수명 model (2026-11-30 밤, J2 · J3 시스템 리뷰 뒤; parameter와 식을 계산 전에 고정; **분석 (판정 없음)**)

- **질문:** radio를 protocol overhead를 넣은 실효 비용으로 계산하면 option 순위가 바뀌는가 (J2 시스템 리뷰: "BLE와 802.15.4 순위가 뒤집힌다"). datapath 없는 node (MCU software, raw 전송)와 비교하면 어떤가. 하루 질의 수에 따른 수명은 어떤가
- **식 (X36 비용 model 그대로):** 질의 하나의 에너지 = page 읽기 수 × E_PAGE + history 읽기 수 × E_HIST + 처리 page 수 × E_PROC + 반환 byte × 8 × e_bit + batch당 radio 비용. 반환 byte = 요청 page 수 × 4,096 B × (X48의 recall 0.95 byte 비율, signal별). 거꾸로 시작은 요청 page마다 처리 page 하나를 더한다. 수명 = 전지 에너지 / (sleep 전력 + 하루 질의 수 × 질의 에너지). 센싱과 flash 쓰기는 모든 option에 공통이라 뺀다
- **parameter (`host/exp2/x64_params.json`, 출처 `tmp/me/paper/1201-energy-sources.md`):**
  - E_PAGE 11.35 µJ (W25N01GV 4 KB, 104 MHz quad SPI: 9.7–16.4), 민감도 27 µJ (nRF52840 32 MHz QSPI: 23–31). E_HIST 3.7 µJ (X36)
  - E_PROC (datapath) 1.19 µJ = MCU가 datapath를 기다리는 동안 0.94 µJ (6,054 cycle × 154.7 pJ) + datapath 0.25 µJ (Horowitz 45 nm 추정: 3 pass × 2,048 sample × (16-bit 곱 16개 × 0.8 pJ + 덧셈 16개 × 0.1 pJ) + EMA + 4 KB buffer 읽기 (64-bit당 10 pJ), 제어 몫으로 2배; leakage는 power gating을 가정해 뺀다)
  - E_MCU (datapath 없이 Cortex-M4 firmware) 27.5 µJ / page (156–199 k cycle × 154.7 pJ의 중앙)
  - radio 실효 e_bit: BLE (DLE) 21.4 nJ/bit (18.3–24.5), BLE (DLE 없음) 73 nJ/bit (62–84), IEEE 802.15.4 + ACK 345 nJ/bit (293–398), LoRa SF7 17.5 µJ/bit (17.0–18.1). batch 비용 100 µJ (BLE, 802.15.4; X36), LoRa 0 (preamble과 header는 e_bit에 포함). 비교용으로 X36의 PHY 값 (14.4 nJ, 209 nJ, 15.9 µJ)도 같은 표로
  - 전지 27 kJ (2,500 mAh × 3 V), sleep 39.5 µW (nRF52840 RAM 유지 3.16 µA + W25N01GV standby 10 µA, × 3 V)
- **workload:** 한 page 질의 60개, 연속 8 page 질의, 64 page scan
- **출력:** option × radio × workload의 요청 page당 에너지 (7 signal 기하평균과 범위), 최저 에너지 option, PHY 값과의 순위 비교, 하루 10–10,000 질의의 수명. `results/X64_node_energy.md`

### SM5. smoke: 최근 가중 write-time sketch (2026-12-01 새벽, J3-meth M6 "가장 강한 읽기 없는 기준이 빠졌다" 뒤)

- **가설 (원리에서):** stateful 상태는 과거만 보고 최근 sample에 무게를 둔 추정이다. 앞 page 평균 sketch (Sa)는 평균 반 page 묵은 값이라 틀렸다 (X62). filter (FIR)와 EMA는 모두 선형 시불변이라 b = EMA_Tb(h ∗ x) = h ∗ EMA_Tb(x)다. 그래서 쓸 때 raw signal의 EMA를 후보 시간 상수마다 page 끝에 저장하면, 질의 filter가 무엇이든 시작 기준선은 stateful 기준선과 같다 (고정소수점 반올림만 다름). 척도도 EMA 가중 autocovariance로 근사할 수 있다. 그러면 읽기 없이 lookback 수준이 될 것이다. 반대로 lookback이 여전히 이기면 3 slot의 근거가 강해진다
- **기호:** x = raw sample, h = 질의 filter (16-tap, Q1.15), y = (h ∗ x) >> 15 = filter 출력, t0 = page k의 첫 sample 위치, EMA_T = 시간 상수 T인 지수 이동 평균 (dets.ema와 같은 식), C = sqrt(pi / 2)
- **검출기 (모두 page-local running mean이고 page 시작 상태 (기준선 m0, 척도 s0)만 다르다):**
  - **Sr (54값, 리뷰 M6 그대로):** 쓸 때 Tb ∈ {32, 128, 512}마다 mu_Tb = EMA_Tb(x), Ts ∈ {512, 2,048, 8,192}마다 nu_Ts = EMA_Ts(x)와, e = x − nu_Ts의 EMA_Ts 가중 16-lag autocovariance R_Ts[j] = EMA_Ts(e[t] · e[t − j]) (j = 0 … 15)를 계산한다. page 끝에서 3 + 3 × 17 = 54값을 저장한다. 질의 때 page k의 시작은 page k − 1 끝의 저장값으로: m0 = Σ_i h_i · mu_Tb[t0 − 1 − i] / 2^15 (mu_Tb의 마지막 16값은 page 끝 값과 이미 읽는 15-sample history로 정확히 거꾸로 계산된다), s0 = sqrt(2 / pi) · sqrt(Σ_i Σ_l h_i h_l R_Ts[|i − l|]) / 2^15
  - **Sp (147값, 짝마다 정확):** 척도의 중심을 검출기와 같은 mu_Tb로 둔다. d = x − mu_Tb, R_Tb,Ts[j] = EMA_Ts(d[t] · d[t − j]) (9 짝 × 16 + 3 = 147값). y − b = h ∗ d / 2^15이므로, 남는 근사는 정규 분포 가정 (평균 절대편차 = sqrt(2 / pi) × RMS)과 최대 15 sample의 lag 이동뿐이다
  - EMA는 trial 처음에서 첫 128 sample 통계로 시작한다 (D2와 같은 조건). page 0은 자기 page 통계로 시작한다 (채점은 page 16부터라 영향 없음). 계산은 float (smoke)
  - 참고: D2 (stateful), **D2p** (stateful, page 단위 event = 쓸 때 정확한 상태를 안다고 할 때의 상한), G1, G2 (lookback), Sa (X62 17값 sketch), R2w (자기 page). 각 9개 구조 (Tb, Ts), 같은 knob grid
- **subset (탐색용, 이미 쓴 data):** X55의 360 구간 (BirdVox, 예산 10배의 held-out recall, unit 하나씩 빼고 선택, unit별 차; D2, R2w, G1, G2, Sa는 X60 curve를 그대로 쓴다)과 설계 signal 7개 (`run_x2.py --variant sm5`, held-out recall 0.95의 byte, stateful 대비 비와 G1 대비 비의 기하평균). 모두 page 16부터 채점
- **go/no-go (미리 적음):** Sr 또는 Sp 중 하나라도 (1) BirdVox에서 X − G1 ≥ −0.03 (6 unit 평균, 점추정)이고 (2) 설계 signal에서 X / G1 ≤ 1.03 (7 signal 기하평균, 점추정)이면 **go**다. 실행 가능성: BirdVox stateful recall ≥ 0.3 (X55 구간은 0.41로 이미 만족)
  - go이면 겹치지 않는 data (BirdVox X62 새 구간 1,800개, 설계 signal의 새 injection seed)에서 확인 실험 규칙을 따로 고정한다. 원고의 설계 지침과 HW 기여 (3 slot)의 근거를 그 결과에 맞춰 고친다
  - no-go이면 이유를 CHANGELOG에 적고 멈춘다. 원고에는 "최근 가중 write-time sketch도 lookback에 못 미쳤다 (탐색, smoke)"로 쓴다
- **보고 (판정 없음):** 저장 값 수 (Sr 54, Sp 147, Sa 17), 쓸 때 sample당 곱셈 수 (Sr: lag 곱 3 × 16 = 48, Sp: 9 × 16 = 144; EMA 갱신은 2의 거듭제곱 시간 상수라 shift와 덧셈), D2p와의 차 (상한까지 남은 몫)
- **코드 확인 (실행 전, recall · byte는 보지 않음):** 설계 signal 7개의 첫 trial에서 page 시작의 m0와 stateful 기준선의 차는 stateful 척도의 0.7 % 안이다 (식대로 같음; 차이는 >> 15 내림뿐). s0 / stateful 척도 (중앙값)는 정규에 가까운 signal (Seismic, Audio, Vib)에서 Sp 0.99–1.03이고, 꼬리가 두꺼운 signal에서는 크다 (ECG 2.5, NSTDB-ECG 1.7, EEG+inj 1.4–1.5). Sr은 Noise+inj (Tb 32, Ts 512)에서 5.9로 중심 불일치가 크다 (Sp 1.27). 평균 절대편차는 2차 moment로 정해지지 않으므로, filter와 무관한 2차 moment sketch는 꼬리가 두꺼운 signal에서 척도를 정확히 만들 수 없다. 규칙은 바꾸지 않는다
- **출력:** `results/smoke/SM5_recency_sketch.md`

### R1. 재분석: 예산 recall의 보간과 page 단위 stateful 기준 (2026-12-01 새벽, J3-meth M3 뒤; 계산 전에 고정; **탐색 (판정 없음, 해석 기준만 미리 적음)**)

- **배경 (J3-meth M3):** 등록한 1차 지표 (예산 10배 안에서 고른 knob의 held-out recall)는 knob grid (0.25 간격)에 따라 뛴다. rho가 몇 % 바뀌면 선택이 한 칸 움직이고 recall이 0.1–0.25 바뀐다. 또 stateful D2는 page를 넘는 event run을 하나로 합쳐, page 단위 event인 검출기와 datapath가 쓸 수 없는 낮은 knob 영역 (k ≤ 2.5)을 쓴다. 그래서 Ts = 512로 묶으면 거의 같은 검출기 (G2와 D2p)가 0.18, D2가 0.39로 갈린다
- **지표 (정의):**
  - curve: unit u, 검출기 d, 구조 s (Tb, Ts)마다 knob grid의 점 (rho(k), recall(k)). recall과 rho는 unit의 trial을 모아 계산한다 (X52 deviation과 같음)
  - envelope: 점에 (0, 0)을 더하고 rho 순으로 놓은 뒤 recall의 누적 최댓값을 쓴다 (rho 이하에서 닿을 수 있는 최고 recall). 두 knob을 page마다 섞어 쓰면 byte와 recall이 선형으로 섞이므로, 이웃한 envelope 점 사이의 선형 보간은 실제로 닿을 수 있는 값이다
  - 보간 recall R_d,s,u(ρ) = envelope를 rho에 대해 선형 보간한 값. ρ가 가장 큰 rho보다 크면 envelope의 마지막 값
  - 구조 선택 (held-out): unit u를 뺀 unit들에서 R_d,s(ρ)의 평균이 가장 큰 구조 s*를 고르고, unit u의 R_d,s*,u(ρ)를 쓴다
  - 1차 ρ = 10, 민감도 ρ = 3, 5, 20
- **기준:** **D2p (stateful, page 단위 event)를 1차 기준으로** 한다 (datapath가 만들 수 있는 stateful). D2 (page를 넘는 run)는 2차
- **data:** 모두 page 16부터 채점
  - X55 구간 360개: X55 curve의 D2, D2p, R2w, G1, G2, RB, RBh, X60 curve의 M, Rm, P, Sk, Sa, SM5 curve의 Sr, Sp
  - X62 새 구간 1,800개: X62 curve의 D2, R2w, G1, G2, Sk, Sa. X62 curve에 D2p가 없으므로 **D2와 D2p를 X62 구간에서 새로 돌린다** (D2가 X62 curve와 같은지 확인한다)
- **보고:** 검출기별 6 unit 평균, D2p 대비 차와 D2 대비 차 (95 % t), ρ = 3, 5, 20의 D2p 대비 차. 등록 지표로 고른 설정의 실현 rho와 precision (J3 요구)
- **해석 기준 (미리 적음; 탐색이라 판정이 아니라 원고 문장의 기준):**
  - R2w − D2p의 구간 상한 < 0이 X55와 X62 모두에서 성립하면 "page-local 비용은 보간 지표와 page 단위 기준에서도 남는다"
  - G1 − D2p, G2 − D2p의 구간이 −0.05 … +0.05 안이면 "lookback은 page 단위 stateful과 동등 (여유 0.05)"
  - 등록 지표와 보간 지표의 결론이 다르면 원고에 둘 다 적는다. 보간 지표는 "grid 양자화를 없앤 재분석 (탐색)"으로 쓴다
- **출력:** `results/R1_interpolated_budget.md`

### X65. 확인 실험: 짝마다 정확한 최근 가중 write-time sketch (Sp) (2026-12-01 새벽, SM5 GO 뒤; 실행 전에 고정; **확인용 (판정 있음)**)

- **배경:** SM5 smoke (탐색: X55 구간과 설계 signal 7개)에서 Sp가 go였다. BirdVox Sp − D2 −0.001 (−0.029 … +0.026), 설계 Sp / stateful 0.996 (0.95–1.04), L = 1 대비 0.989. 54값 Sr은 설계 signal에서 L = 1 대비 1.082로 기준을 못 맞췄다 (척도 중심 불일치)
- **검출기:** Sp (SM5 정의 그대로, 바꾸지 않음). 참고: D2, D2p, R2w, G1, G2, Sr. 각 9개 구조, 같은 knob grid
- **data와 지표 (smoke와 겹치지 않음):**
  - **A. BirdVox X62 새 구간 1,800개** (X55 구간과 겹치지 않음; Sp, Sr을 여기서 돌린 적 없음). D2, R2w, G1, G2는 X62 curve, D2p는 R1 run을 쓰고 Sp, Sr만 새로 돌린다. 1차: 예산 10배의 held-out recall (unit 하나씩 빼고 선택), unit별 D2 대비 차 (6 unit, 95 % t). 보조: R1 방식의 보간 recall (rho = 10)의 D2p 대비 차
  - **B. 설계 signal 중 injection이 있는 5개 (Noise, EEG, Seismic, Audio, Vib)를 새 injection seed (rep = 3)로 다시 만든 trial.** 배경은 smoke와 같고 target의 위치 · 진폭이 새롭다. ECG 두 set은 injection이 없어 smoke와 같으므로 뺀다. `run_x2.py --variant x65`, page 16부터, held-out recall 0.95의 byte, stateful (SE33 Ts 범위, X62와 같음) 대비 비의 기하평균 (5 signal, 95 % t)
  - **C. (보고만) X49 unseen set** (SVDB-ECG 78 record, Spike-pos, Spike-neg; 설계에 쓰지 않은 data). X49 절차 그대로 (group 하나씩 빼고 선택, recall 0.95의 byte와 예산 2배의 held-out recall). D2, R2w, G1, Sr, Sp. 꼬리가 두꺼운 signal (spike, ECG)에서 정규 가정의 척도 과대가 해가 되는지 본다
- **판정 (미리 적음):**
  - 실행 가능성 (A): stateful recall ≥ 0.3
  - **F1 (A):** Sp − D2의 구간이 −0.05 … +0.05 안이면 "새 구간에서 stateful 수준 (여유 0.05)", 상한 < 0이면 "회복 안 됨", 그 밖은 "결론 없음"
  - **F2 (B):** Sp / stateful의 구간 상한 ≤ 1.05이면 "새 seed에서 stateful 수준 (여유 5 %)", 아니면 "보이지 않음". R2w / stateful도 함께 적어 새 seed에서 page-local 비용이 있는지 보인다
  - 결과와 판정을 원고에 그대로 적는다. F1과 F2가 모두 성립하면 설계 지침을 "읽을 때 (lookback) 또는 쓸 때 (최근 가중 sketch) 같은 상태를 만든다"로 고치고, 쓰기 쪽 비용 (page당 147값 저장, sample당 곱셈 144)을 node model에 넣는 분석 규칙을 따로 고정한다
- **출력:** `results/X65_recency_sketch_confirm.md`

### X64b. 쓸 때 만드는 상태 (최근 가중 sketch) 대 읽을 때 만드는 상태 (lookback)의 node 에너지 (2026-12-01 새벽, SM5 뒤; parameter와 식을 계산 전에 고정; **분석 (판정 없음)**)

- **질문:** Sp (page당 147값)는 읽기 없이 stateful 수준이지만 (SM5; 확인은 X65), 모든 page를 쓸 때 계산하고 저장한다. lookback은 질의한 page에서만 L page를 더 읽는다. 하루 쓰는 page 수 N_w와 하루 질의 수 N_q에 따라 어느 쪽이 싼가
- **식 (X64와 같은 단위, µJ):**
  - lookback의 질의당 추가 에너지: E_LB(L) = L × (E_PAGE + E_PROC) (X36 cost model: 3 slot에서 한 page 질의는 읽기 L개와 처리 L page가 늘고 history 읽기는 같다)
  - sketch의 쓰기 에너지 (page당): E_SKW = E_SKC + E_SKS
    - E_SKC (계산): ASIC = 2,048 × (144 × (E_MUL16 + 2 × E_ADD32) + 12 × E_ADD32) × 2 (제어와 register 몫, X64와 같은 2배). MCU firmware = 2,048 × n_cyc × E_CYC, n_cyc = 144 × 7 + 30 cycle/sample (추정: lag 곱 갱신마다 MUL 1, SUB 1, ASR 1, ADD 1, LDR 2, STR 1 cycle, Cortex-M4 명령 cycle 표; 30은 EMA 3개와 d 9개)
    - E_SKS (저장): 147값 × 2 B (16-bit 부동소수점) = 294 B를 4 KB page 쓰기 에너지의 294 / 4,096만큼. E_WRITE_4KB = 2 × (I_CC3 × V × t_PP + E_XFER_2KB) + 2 × I_CC4 × V × t_BE / 64 (2 KB page 2장; block 지우기는 64 page로 나눔)
  - sketch의 질의당 에너지: E_SKQ = E_HIST + 294 × e_o (sketch 하나를 읽는 array 읽기 1번과 294 B 전송; e_o = 0.95 nJ/B, X36)
  - 하루 에너지 차: ΔE_day = N_w × E_SKW + N_q × E_SKQ − N_q × E_LB(L). 손익분기 질의 비율 q* = N_q / N_w = E_SKW / (E_LB(L) − E_SKQ)
- **parameter (`host/exp2/x64_params.json`의 `x64b`, 출처):**
  - W25N01GV: I_CC3 (page program) 25 mA typ / 35 max (datasheet PDF p.59, §9.4), t_PP 250 µs typ / 700 max (PDF p.62, §9.6), I_CC4 (block erase) 25 / 35 mA, t_BE 2 / 10 ms (같은 쪽), spare 64 B / 2 KB page (PDF p.12, 147값은 들어가지 않음). E_XFER_2KB = 2.95 µJ (quad 104 MHz, 3.0 V; `tmp/me/paper/1201-energy-sources.md` §3). V = 3.0 V
  - E_MUL16 0.8 pJ, E_ADD32 0.1 pJ (Horowitz 45 nm; 16-bit 곱은 X64와 같은 추정), E_CYC 154.7 pJ, E_PAGE 11.35 µJ, E_PROC 1.19 µJ, E_HIST 3.7 µJ (X64와 같음)
  - node 종류 (N_w = f_s × 86,400 / 2,048): 24 kHz 음향 (BirdVox), 1 kHz 진동 · 가속도, 250 Hz ECG patch
  - 민감도: datasheet max 값 (I 35 mA, t_PP 700 µs, t_BE 10 ms), 32-bit 저장 (588 B)
- **출력:** E_LB(1), E_LB(2), E_SKW (ASIC, MCU), E_SKQ, 손익분기 q* (L = 1, 2; ASIC, MCU), node 종류별 손익분기 N_q (하루 질의 수), N_q = 10 … 10,000에서 하루 에너지와 수명 (전지 27 kJ, sleep 39.5 µW, raw page 쓰기 N_w × E_WRITE_4KB를 포함; 센싱은 공통이라 뺀다). 저장 용량 증가 (7.2 %, 32-bit면 14.4 %)와 시간 상수 menu 크기의 제약 (9 짝 × 16값; 모든 2의 거듭제곱 짝이면 page를 넘음)을 글로 적는다. `results/X64b_write_vs_read.md`

### SM6. smoke (기전): 고정 설정에서 시작 상태별 threshold와 false alarm (2026-12-01 새벽, J3-meth M4 "기전을 고정 설정에서 직접 시험하라" 뒤)

- **가설 (원리):** page 통계로 시작하면 event가 있는 page에서만 threshold가 올라간다 (선택적 올림). 그러면 고정 설정에서 (1) call 위치의 threshold가 stateful보다 높고, (2) call이 없는 page에서는 척도와 false alarm이 stateful과 같아야 한다. call을 가린 시작 (M), 최근 가중 sketch (Sp), lookback (G1)은 (1)이 1 근처여야 한다
- **subset (탐색용):** X55의 360 구간 (BirdVox), page 16부터
- **고정 설정:** unit마다 자기 page 시작 (R2w)이 예산 10배에서 고른 held-out 설정 (Tb, Ts, k) (X55 방식, X60 curve). 그 unit의 모든 시작에 같은 설정을 쓴다
- **시작:** D2p (stateful, page 단위 event; 기준), R2w (자기 page), Rm (중앙값 시작, X60), M (call을 가린 시작, X60, oracle), Sp (SM5), G1 (lookback L = 1)
- **양 (미리 정의):**
  - call 위치: annotation ±1,200 sample (match 창) 안에서 y − b_D2p가 가장 큰 sample (b = 기준선, s = 척도, 식 (1))
  - threshold 비 = s_X / s_D2p (같은 k이므로 기준선 위 threshold의 비). 기준선 차 (b_X − b_D2p) / s_D2p도 보고
  - call 없는 page: 그 page와 앞뒤 page에 annotation이 없는 page (page 16부터). page마다 s_X / s_D2p의 sample 중앙값, page당 event 수
  - 고정 설정의 recall (unit의 trial을 모은 match 비율)
- **go/no-go (미리 적음):** R2w에서 (1) call 위치 threshold 비의 중앙값 ≥ 1.10, (2) call 없는 page의 척도 비 중앙값 (page 값들의 중앙값)이 0.95–1.05, (3) call 없는 page의 false alarm 비 (R2w의 event 합 / D2p의 event 합)가 0.8–1.25이면 **go** (선택적 올림 지지). go이면 X62 구간에서 같은 정의로 확인 실험 규칙을 고정한다. no-go이면 CHANGELOG에 적고, 원고의 기전 설명을 가설로 낮춘다
- **보고 (판정 없음):** Rm, M, Sp, G1의 같은 양. 특히 Rm (중앙값 시작이 평균 시작만큼 잃는 M4의 모순)의 call 위치 threshold 비
- **출력:** `results/smoke/SM6_fixed_setting.md`

### R1b. 재분석: knob까지 held-out인 보간 예산 recall (2026-12-01 새벽, J4-meth W3 "R1의 knob은 test unit의 oracle" 뒤; 계산 전에 고정; **탐색 (판정 없음)**)

- **배경:** R1은 구조만 다른 unit에서 고르고, test unit의 자기 curve에서 rho = 10을 보간했다. 그래서 knob이 test unit에 맞춰진다 (oracle). 등록 지표는 knob grid 때문에 뛰고 예산에 비단조다
- **정의:** test unit u마다, 나머지 unit들의 평균 (rho(k), recall(k)) curve를 구조 s마다 만든다 (rho, recall은 unit의 trial을 모아 계산). knob grid에서 평균 rho ≤ 10인 가장 작은 knob k+와 그보다 한 칸 작은 k−를 찾아, 평균 rho가 정확히 10이 되는 knob κ를 k−와 k+ 사이 선형 보간으로 정한다 (평균 rho가 단조가 아니면 k+에서 멈추고 κ = k+). 그 κ에서 나머지 unit 평균 recall이 가장 큰 구조 s*를 고른다. test unit의 recall과 rho는 s*의 자기 curve를 knob에 대해 κ에서 선형 보간한 값이다 (test unit의 정보는 선택에 쓰지 않는다)
- **기준:** D2p (1차), D2 (2차). 예산 10배 (1차), 5배 · 20배 (민감도)
- **data:** R1과 같다 (X55 360 구간: X55 · X60 · SM5 curve; X62 1,800 구간: X62 curve, R1 D2 · D2p, X65 Sp · Sr)
- **보고:** 검출기별 6 unit 평균 recall과 실현 rho, D2p 대비 차와 D2 대비 차 (95 % t), unit 6개 부호 뒤집기 정확 검정 p (양쪽, 2^6 = 64 경우). 원고의 BirdVox 보조 지표를 R1 대신 R1b로 바꾼다
- **출력:** `results/R1b_heldout_interp.md`

### SM7. smoke (기전 대조): 같은 크기를 무작위 위치에서 가린 시작 (2026-12-01 새벽, J4-meth W5 "가린 시작에 짝지은 대조군이 없다" 뒤)

- **질문:** call을 가린 시작 (M, X60)이 손실 대부분을 회복하는 것이 call의 에너지를 뺐기 때문인가, 아니면 label이 가리킨 page에서 무엇이든 가리면 시작이 낮아지기 때문인가
- **대조 Mr:** M과 같은 trial, 같은 page, 같은 길이의 구간을 가리되 위치만 무작위로 옮긴다. call 구간 (X60 정의, 앞뒤 10 ms 포함) 하나마다 같은 page 안에서 원래 가린 구간과 겹치지 않는 위치를 고른다 (`numpy.random.default_rng(7000 + trial 순번)`; 겹치지 않는 자리가 없으면 겹침이 가장 작은 자리). 남은 sample이 256개 미만일 때의 처리는 M과 같다
- **subset (탐색용):** X55 360 구간, page 16부터. M, R2w, D2, G1은 X60 curve, D2p는 SM5 curve를 쓰고 Mr만 새로 돌린다 (9 구조, 같은 knob grid)
- **지표:** R1b (knob까지 held-out 보간, D2p 기준)와 등록 지표 (예산 10배 held-out recall, D2 기준)
- **go/no-go (미리 적음, R1b):** (1) M − Mr ≥ +0.10 (6 unit 평균)이고 (2) Mr − R2w ≤ +0.05이면 **go** (call 에너지 오염 지지; X62 구간에서 확인 규칙을 고정). Mr − R2w ≥ (M − R2w) / 2이면 "가린 양이나 label이 회복을 만든다"로 적고 원고의 오염 설명을 가설로 둔다. 그 밖은 결론 없음
- **출력:** `results/smoke/SM7_random_mask.md`

### X66. 확인 실험: call 위치를 가린 시작 대 같은 크기 무작위 위치를 가린 시작 (2026-12-01 새벽, SM7 GO 뒤; 실행 전에 고정; **확인용 (판정 있음)**)

- **배경:** SM7 (X55 구간, 탐색)에서 M − Mr +0.160 (+0.077 … +0.242), Mr − R2w +0.023
- **data:** X62 새 구간 1,800개 (SM7과 겹치지 않음; M과 Mr은 여기서 돌린 적 없음). page 16부터. R2w는 X62 curve, D2p는 R1 run을 쓰고 M, Mr을 새로 돌린다 (X60 / SM7 정의 그대로, 무작위 seed는 `numpy.random.default_rng(6600 + trial 순번)`)
- **1차 지표:** R1b (knob까지 held-out 보간, 예산 10배, D2p 기준; unit 6개). **2차:** 등록 지표 (예산 10배 held-out recall)
- **판정 (미리 적음, 1차 지표):**
  - **K1:** M − Mr의 95 % t 구간 하한 > 0이고 부호 뒤집기 p ≤ 0.05이면 "call 위치를 가리면 같은 양을 무작위로 가릴 때보다 손실이 더 회복된다 (call 오염 지지)"; 상한 < 0이면 반대; 그 밖은 결론 없음
  - **K2:** Mr − R2w의 구간이 −0.05 … +0.05 안이면 "무작위로 가리는 것은 효과가 없다 (여유 0.05)"
  - 결과와 판정을 원고에 그대로 적는다
- **출력:** `results/X66_mask_control.md`

### SM8. smoke (독립 재현 후보): 북대서양 참고래 upcall, DCLDE 2013 (2026-12-01 새벽, J3 · J4 공통 1순위 "독립 data 재현" 뒤; audio를 받기 전에 고정)

- **data (battery 규칙):** NOAA NCEI `noaa-passive-bioacoustic/dclde/2013/nefsc_sbnms_200903_nopp6_ch10/` (doi:10.25921/zaea-1s39). MARU pop-up 자율 녹음기 (battery 기종, Mellinger et al. 2007), Cape Cod Bay, 2009-03-28 – 04-03, 2 kHz 16-bit mono, 15분 file 672개. label: `detections/..._allbaleen_detection_log_updated-2025-07-02.csv`의 Species = RIWH 행 전부 (Detected와 Possibly_Detected; 사람이 Raven으로 모든 upcall을 기록했다고 문서에 적힘). BirdVox와 종, 장소, 녹음기, 해, label 기관이 모두 다르다
- **원리의 예측 (실행 전):** upcall은 0.3–1.5 s로 2 kHz page (1.024 s)만 하고 (r ≈ 0.3–1.5), page당 0.015개로 드물며 (앞 page 오염 1.4 %), 약한 call이 많고 (33 %가 Possibly_Detected) 같은 band에 humpback song이 있다. → 손실 예측 (page-local < stateful)
- **smoke subset:** 첫 2일 (03-28, 03-29; file 192개, 0.69 GB). file마다 겹치지 않는 64 page (65.5 s) 구간 13개 중 `numpy.random.default_rng(8000)`로 600개 (smoke라 작게)
- **pipeline (native 2 kHz):** front-end `firwin(16, [50, 250], fs=2000)` (같은 양자화), truth = Start 시각 + 0.5 s (label이 정수 초라서), match와 병합 ±2,048 sample (1 page). page 16부터 채점. 검출기 D2, D2p, R2w, G1, G2, RB (float 거꾸로 시작), Sp (SM5), 각 9 구조, 같은 knob grid
- **지표 (smoke라 held-out 없음, SM3과 같음):** 600 구간 전체를 모아 각 검출기가 예산 10배 (rho ≤ 10) 안에서 낼 수 있는 최고 recall과 그때의 precision
- **go/no-go (미리 적음):** D2p 최고 recall ≥ 0.3 (실행 가능)이고 R2w가 D2p보다 0.05 이상 낮으면 **go**: 나머지 5일과 독립 NEFSC 배치로 확인 실험 규칙을 따로 고정한다 (unit, held-out 지표 R1b, 검정력). 실행 가능하지만 차이가 0.05보다 작으면 "예측과 다름"으로 적고 멈춘다. 실행 불가면 no-go (1 kHz 감도 분석은 하지 않는다)
- **download:** 새 빈 directory `host/realdata/narw2013/`, git 밖, 읽는 code는 `host/exp2/`
- **출력:** `results/smoke/SM8_narw.md`

### X67. 확인 실험: 독립 녹음에서 page-local 손실 재현, 참고래 upcall (2026-12-01, SM8 GO 뒤; 나머지 audio를 받기 전에 고정; **확인용 (판정 있음)**)

- **배경:** SM8 (DCLDE 2013 첫 2일, in-sample)에서 page-local −0.125 (D2p 대비), lookback −0.04 … −0.05, Sp −0.02
- **unit (11개, smoke와 겹치지 않음):**
  - DCLDE 2013 MARU의 나머지 5일 (03-30 – 04-03), unit = 하루. 하루마다 64 page 구간 1,248개 중 `numpy.random.default_rng(6700 + 날짜 순번)`로 400개
  - NOAA NEFSC 2024 upcall 배치 6개 (`noaa-passive-bioacoustic/nefsc/products/detections/nefsc_baleen/`), unit = 배치: GA 2016 (MARU), MA-RI 2016 (MARU), NC Hatteras 2018 (MARU), SBNMS 2008 (MARU), Georges Bank 2018 (HARP, 2 kHz FLAC), NE offshore 2014 (AUH, 10 kHz → `scipy.signal.resample_poly(x, 1, 5)`로 2 kHz). 장소, 해, 장비가 서로 다르다 (battery 자율 녹음기). 배치마다 겹치지 않는 64 page 구간 **전부**
  - label: Species = RIWH 행 전부 (Detected, Possibly_Detected). 시각은 ISO8601 (offset 포함)을 UTC로 바꾸고, file 시작 시각은 file 이름과 metadata의 시간대에서 정한다. 모든 label이 어떤 file의 구간 안에 드는지 확인하고, 밖에 있는 label 수를 보고한다
- **pipeline:** SM8과 같다 (2 kHz, `firwin(16, [50, 250], fs=2000)`, truth = Start + 0.5 s, match · 병합 ±2,048, page 16부터). 검출기 D2, D2p, R2w, G1, G2, RB, Sp, 각 9 구조, 같은 knob grid
- **1차 지표:** R1b (knob까지 held-out 보간, 예산 10배, D2p 기준; unit 하나씩 빼고 선택). 채점 call이 20개 미만인 unit은 unit 분석에서 뺀다 (선택에는 쓴다). **2차:** 등록 방식 지표 (예산 10배 held-out recall)
- **실행 가능성:** D2p의 1차 지표 평균 ≥ 0.3. 아니면 시험 불가
- **판정 (미리 적음, 1차 지표, unit별 차의 95 % t와 부호 뒤집기 정확 검정):**
  - **N1 (1차):** R2w − D2p의 상한 < 0이고 부호 뒤집기 p ≤ 0.05이면 "독립 녹음에서 page-local 손실 재현"; 하한 > −0.03이면 "손실 없음"; 그 밖은 결론 없음
  - **N1b (2차):** 같은 시험을 NEFSC 6 unit만으로
  - **N2:** G1 − D2p, G2 − D2p가 −0.05 … +0.05 안이면 "lookback 동등 (여유 0.05)"
  - **N3:** RB − D2p의 상한 < 0이면 "거꾸로 시작은 손실을 지우지 못함"
  - **N4:** Sp − D2p가 −0.05 … +0.05 안이면 "최근 가중 sketch 동등"
  - **예측:** N1 재현, N3 지우지 못함, N2와 N4는 SM8로 보아 불확실
- **download:** DCLDE 나머지 5일 1.73 GB (`host/realdata/narw2013/`), NEFSC 3.71 GB (`host/realdata/narw_nefsc/`), 합계 (smoke 포함) 6.1 GB
- **출력:** `results/X67_narw_confirm.md`

### SM9. smoke (음성 대조군): 같은 MARU 녹음의 fin whale 20 Hz pulse (2026-12-01, X67 실행 중; 실행 전에 고정)

- **원리의 예측 (실행 전):** fin 20 Hz pulse는 약 1 s로, 125 Hz page (16.4 s)보다 훨씬 짧고 (r ≈ 0.06), page당 약 1.4개로 촘촘하다 (앞 page에도 pulse가 있을 확률 0.94). 그래서 stateful 상태도 똑같이 pulse를 포함하고, page-local은 손실이 없어야 한다 (음성 대조군). 같은 녹음기, 장소, 날, label 기관이라 참고래 양성 결과와 짝을 이룬다
- **data:** DCLDE 2013 MARU의 03-28 하루 (이미 받은 file), label = 같은 log의 Species = FIWH이고 Detection_Confidence = Detected인 행. truth = Start + 0.5 s
- **pipeline:** 하루의 15분 file을 이어 붙이고 `scipy.signal.resample_poly(x, 1, 16)`로 125 Hz로 바꾼다. front-end `firwin(16, [15, 30], fs=125)` (같은 양자화). 겹치지 않는 64 page 구간 (17.5분) 전부, match · 병합 ±64 sample (0.5 s). page 16부터. 검출기 D2, D2p, R2w, G1, G2, Sp
- **지표 (smoke, in-sample):** 예산 3배 (rho ≤ 3; pulse가 시간의 약 10 %를 차지해 10배는 포화한다)의 최고 recall
- **go/no-go (미리 적음):** D2p 최고 recall ≥ 0.3 (실행 가능)이면 **go**: 나머지 6일 (unit = 하루)로 확인 실험 규칙을 따로 고정한다. 실행 불가면 no-go. smoke에서 page-local과 D2p의 차는 보고만 한다
- **출력:** `results/smoke/SM9_fin_control.md`

### X67b. X67의 사후 변경: held-out recall 0.5에서의 byte 비 (2026-12-01 03:0x, X67 실행 뒤, 이 지표를 계산하기 전에 고정; **확인용이지만 사후 변경으로 표시**)

- **이유 (X67 결과에서 본 것):** 1차 지표 R1b는 다른 unit들의 평균 rho가 10이 되는 knob을 찾는다. NEFSC 배치 몇 곳은 call이 매우 드물어 (GA2016 24시간 107개) knob 최댓값 6에서도 rho가 17–171이라, 11 unit 중 10 unit에서 지표가 정의되지 않았다 (보고서의 nan). 값이 나온 unit은 GA2016 하나였고, 그 값 (D2p 0.76, R2w 0.81, G2 0.77, Sp 0.66)은 보았다. 다른 unit의 검출기 차는 보지 않았다
- **지표:** X55에 등록했던 2차 지표를 그대로 쓴다. unit u마다, recall 목표 R = 0.40, 0.42, …, 0.60마다 다른 unit들에서 평균 recall ≥ R인 설정 중 평균 byte가 가장 작은 설정 (구조, knob)을 고르고 (`x55.target`), unit u의 (recall, byte)를 기록한다. 그 점들에서 held-out recall 0.5의 byte를 log 보간한다 (`x55.at_r`; 0.5를 둘러싸지 못하면 nan). 검출기별로 D2p 대비 log byte 비를 unit마다 구한다
- **판정 (미리 적음):**
  - **N1':** R2w / D2p byte 비의 기하평균 95 % t 구간 하한 > 1이고 부호 뒤집기 p ≤ 0.05이면 "독립 녹음에서 page-local은 같은 recall에 더 많은 byte가 든다 (손실 재현)"; 상한 < 1이면 반대; 그 밖은 결론 없음. 보고에 unit 수 (nan 제외)를 적는다
  - **N1b':** 같은 시험을 NEFSC unit만으로
  - **N2' · N3' · N4':** G1, G2, Sp는 비가 0.95–1.05 안이면 동등, RB는 하한 > 1이면 "지우지 못함"
- **출력:** `results/X67b_narw_matched.md`

### X68. 확인 실험 (음성 대조군): fin whale 20 Hz pulse, 같은 MARU 주의 나머지 6일 (2026-12-01, SM9 GO 뒤; 실행 전에 고정; **확인용 (판정 있음)**)

- **원리의 예측:** 짧고 촘촘한 event (r ≈ 0.06, page당 약 1.4개)라 page-local 손실이 없다
- **unit:** 03-29 – 04-03 (6일, unit = 하루; SM9의 03-28과 겹치지 않음). 하루의 64 page 구간 (125 Hz, 17.5분) 전부. pipeline은 SM9과 같다 (resample 1/16, `firwin(16, [15, 30], fs=125)`, FIWH Detected, truth = Start + 0.5 s, ±64 sample, page 16부터). 검출기 D2, D2p, R2w, G1, G2, Sp
- **1차 지표:** R1b (knob까지 held-out 보간), 예산 3배, D2p 기준. **R1b가 정의되지 않는 unit이 2개를 넘으면** 1차 판정은 "판정 불가"로 적고, 미리 정한 대체 지표로 unit마다 같은 예산의 in-sample 최고 recall (모든 검출기에 같은 oracle)을 쓰며 이를 "확인용이 아닌 대체 지표"로 표시한다
- **판정 (미리 적음):**
  - **F1 (1차):** R2w − D2p의 95 % t 구간이 −0.03 … +0.03 안이면 "음성 대조군 확인: page-local 손실 없음 (여유 0.03)"; 상한 < 0이면 "예측과 다름: 손실"; 그 밖은 결론 없음
  - **F2:** G1, G2 − D2p가 −0.03 … +0.03 안이면 동등 (보고)
  - 실행 가능성: D2p의 평균 recall ≥ 0.3. 아니면 시험 불가 (SM9은 0.312로 경계)
- **출력:** `results/X68_fin_control.md`

### SM10. smoke (두 번째 독립 후보): 남극 대왕고래 ABZ call, BioDCASE 2025 Task 2 (2026-12-01 03시, X67 판정 불가 뒤; audio를 받기 전에 고정)

- **data (battery 규칙):** Zenodo 15092732 (CC BY 4.0) `biodcase_development_set.zip`에서 HTTP range로 필요한 member만 꺼낸다. 남극 해역의 자율 계류 녹음기 (AAD-MAR 등, battery; Miller et al. 2021), 250 Hz로 resample됨, 무작위로 뽑은 1시간 file. label: annotation이 bma, bmb, bmz (ABZ call 성분)인 행, truth = (start + end) / 2
- **원리의 예측 (실행 전):** ABZ call은 6–15 s로 250 Hz page (8.19 s)만 하고 (r ≈ 0.8–1.8), page당 약 0.01–0.07개로 드물며, 같은 band에 먼 고래들의 chorus가 있어 threshold에 민감하다. → 손실 예측
- **smoke subset:** casey2014 (file 195개, 0.60 GB). file마다 겹치지 않는 64 page 구간 전부 (1시간 file에 6개)
- **pipeline (250 Hz):** front-end `firwin(16, [20, 30], fs=250)` (같은 양자화), match와 병합 ±2,048 sample (1 page). page 16부터. 검출기 D2, D2p, R2w, G1, G2, RB, Sp (SM8과 같음)
- **지표 (smoke, in-sample):** 모든 구간을 모아 예산 10배 안의 최고 recall
- **go/no-go (미리 적음):** D2p ≥ 0.3이고 R2w가 D2p보다 0.05 이상 낮으면 **go**: 다른 site-year 6개로 확인 실험 규칙을 **unit 안 시간 분할 선택**으로 따로 고정한다. 실행 가능하지만 차이 < 0.05면 "예측과 다름", 실행 불가면 no-go
- **download:** 새 빈 directory `host/realdata/abz/`, git 밖
- **출력:** `results/smoke/SM10_abz.md`

### SM11. smoke (가설 시험): 운영점이 가파르면 ABZ에서도 손실이 나는가 (2026-12-01 03:3x, SM10 뒤; 계산 전에 고정)

- **가설 (SM10 뒤 사후 가설):** page 통계 시작은 call이 있는 page의 threshold를 조금 올린다. recall이 포화한 운영점 (ABZ 예산 10배 0.86, 총성 0.94)에서는 이 올림이 call을 잃게 하지 않고, recall이 가파른 운영점 (BirdVox, 참고래 0.1–0.45)에서만 잃게 한다
- **data:** SM10 curve 그대로 (casey2014, 새 run 없음). 예산 B = 0.5, 1, 2, 3, 5배에서 각 검출기의 in-sample 최고 recall (SM10과 같은 방식)
- **예측과 판정 (미리 적음):** D2p 최고 recall이 0.2–0.5인 예산이 하나라도 있으면, 그 예산들에서 R2w − D2p의 평균이 −0.05 이하이면 "가설 지지", −0.02보다 크면 "가설 반박", 그 밖은 결론 없음. 그런 예산이 없으면 "시험 불가"
- **보고:** 예산별 D2p, R2w, G1, G2, RB, Sp
- **출력:** `results/smoke/SM11_abz_budget.md`

### X69. 확인: datapath 정의 (Q.16 정수 model)로 BirdVox 결과 (2026-12-01 04시, J5-sys "flight call 정확도는 float model뿐" 뒤; 실행 전에 고정; **확인용 (판정 있음)**)

- **검출기:** R2h (datapath의 page-local RUNNING mode, X28), GH1, GH2 (datapath의 lookback L = 1, 2, X37), RBh (datapath 거꾸로 시작, 이미 X55 curve에 있음). 기준 D2p (float stateful, page 단위 event). 모두 X28b event 규칙 (threshold 8 fraction bit)
- **data:** X55 구간 360개와 X62 구간 1,800개 (page 16부터). 지표: R1b (knob까지 held-out 보간, 예산 10배, D2p 기준)와 등록 지표 (예산 10배 held-out recall, D2 기준)
- **판정 (미리 적음):**
  - **H1:** R2h − D2p의 상한 < 0이 두 표본 모두에서 성립하면 "datapath의 page-local도 손실" (float 결과와 같은 결론)
  - **H2:** 같은 검출기의 float 대비 차 (R2h − R2w, GH2 − G2)가 두 표본 모두 −0.03 … +0.03 안이면 "정수 datapath와 float model은 같은 결론 (여유 0.03)"
  - **H3 (보고):** GH1, GH2 − D2p
- **출력:** `results/X69_datapath_birdvox.md`

### X67c. 탐색 재분석: 참고래 unit 안 시간 분할 held-out 선택 (2026-12-01 04시, X67 · X67b 판정 불가 뒤; 계산 전에 고정; **탐색 (data를 합계로 이미 봄)**)

- **이유:** X67의 지표는 knob을 다른 배치에서 골라 옮겨 가지 않았다. unit 안에서 시간으로 나누면 call 밀도와 배경이 같은 녹음 안에서 고르고 채점할 수 있다. X67 탐색 기술 (in-sample)은 knob이 oracle이었다
- **절차:** X67과 같은 unit, 구간, pipeline, 검출기 (x67 run을 file별 합계를 남기도록 다시 돌린다). unit마다 file을 시각 순으로 놓고 앞 절반 A, 뒤 절반 B로 나눈다. A에서 예산 10배 (모은 rho ≤ 10) 안의 recall이 가장 큰 설정 (구조, knob)을 골라 B의 recall을 재고, B에서 골라 A를 잰 뒤 둘을 평균한다 (2-fold). 어느 절반에서 예산을 맞추는 설정이 없거나, 어느 절반의 call이 10개 미만인 unit은 뺀다
- **보고 (판정이 아니라 읽기 기준을 미리 적음):** 검출기별 unit 평균과 D2p 대비 차 (95 % t, 부호 뒤집기 p), NEFSC unit만도 따로. page-local − D2p의 상한 < 0이고 p ≤ 0.05이면 "unit 안 held-out에서도 손실 (탐색)"으로 원고에 쓴다
- **출력:** `results/X67c_within_unit.md`

### SM12. smoke: 동물이 아닌 실제 event — 두피 EEG 간질파 (vEpiSet) — **철회 (12/2 17:50, 실행 안 함; 정진님: 신호는 기준 배치 (원격 field node, 느린 radio)의 domain 안에서 골라야 한다. EEG는 다른 domain. ARGUMENT 24)** (2026-12-02 17:45, ARGUMENT 19.11 · 21 P3; audio가 아닌 EEG를 받기 전에 고정, 구조 확인용으로 IED 없는 환자 1명 (DA001003)의 MAT만 열어 봄)

- **data:** vEpiSet (Lin et al., Sci. Data 2025; Figshare 10.6084/m9.figshare.28069568, CC BY 4.0). 환자당 20분 연속 EEG (500 Hz, 29 channel: 10–20 전극 19개 Fp1, F3, C3, P3, O1, F7, T3, T5, Fz, Cz, Pz, Fp2, F4, C4, P4, O2, F8, T4, T6 다음 T1, T2, A1, A2, ECG 2, EMG 4; 논문 순서를 행 순서로 가정). 장치는 병원 EEG라 battery 장치가 아니다 (신호 종류가 착용형 EEG가 기록하는 것과 같다는 뜻으로만 쓴다)
- **환자 나눔 (zip 목록의 4 s epoch 이름으로만 셈, 결과 전에):** IED epoch 비율 0 < f < 0.20인 환자 = 드문 환자 (38명). pid 사전순 앞 5명 = smoke, 나머지 33명 = 확인용. f ≥ 0.20 (14명)은 확인 실험의 음성 대조군 (조밀) 후보
- **stream (환자당 channel 하나):** 19개 두피 channel 가운데 (IED marker 시각 ± 50 ms의 |x| 중앙값) / (전체 |x| 중앙값)이 가장 큰 channel. 정수 변환: clip 없는 가장 큰 2의 거듭제곱 이득으로 int16 (SVDB 규칙)
- **정답:** MAT `events`의 "!" (spike/sharp 위치)와 "! start" (연속 방전 시작). "! end" · 의식 상태 표시는 쓰지 않는다. 일치 창 ±0.1 s (±50 sample)
- **검출기:** front-end = `firwin(16, [10, 50], fs=500)` (16 tap). D2p (stateful, page 단위 event, 기준), R2w (page-local), G1, G2 (lookback L = 1, 2). 구조 (T_b, T_s) ∈ {32, 128, 512} × {512, 2,048, 8,192}. page 16 (65.5 s)부터 채점
- **지표:** (a) recall at 10 × 참 event byte (X100과 같음; 구조는 다른 환자에서 고름), (b) held-out recall 0.95의 byte (닿으면)
- **GO 규칙 (미리 적음):** 실행 가능 (D2p 평균 recall (a) ≥ 0.3) 이고 page-local − D2p 평균 ≤ −0.03이면 **GO** (확인 실험 X110을 33명에 규칙 고정 뒤 실행). 실행 가능하지만 page-local − D2p > −0.03이면 **NO-GO (손실 안 보임)**: 신호 묶음 표에 '손실 없음 (탐색)'으로 싣는다. 실행 불가면 'R*·예산에 닿지 못함'으로 싣는다
- **download:** 5명 MAT 약 0.68 GB (zip member 단위 range request), `host/realdata/vepiset/` (git 밖)
- **출력:** `results/smoke/SM12_eeg_ied.md`

### SM13. smoke (ARGUMENT 28.4 E3): C1 실제 event에서 S1 정확도 — AVO Iliamna 화산 VT (2026-12-02 19:55; data를 받기 전에 고정)

- **data:** AVO network AV (EarthScope FDSN, network DOI 10.7914/SN/AV), Iliamna station ILS, ILW, ILNE의 연직 성분 (ILS · ILNE BHZ, ILW SHZ; 50 Hz), 2026-10-01 00:00 – 10-08 00:00 UTC (7일; 11/8–15의 ak 'other event' 묶음을 피함). station은 태양광 + battery로 도는 산 위 원격 station이다 (C1의 육상 판; 실제로는 telemetry가 있음을 원고에 밝힌다)
- **정답:** USGS ComCat에서 반경 20 km, 위 기간의 AVO (`av`) 지진의 그 station manual P pick. 일치 창 ±1 s (±50 sample)
- **front-end:** `firwin(16, [2, 15], fs=50)`; 정수 변환은 X13과 같은 규칙 (clip 없는 가장 큰 2의 거듭제곱, X29a 이득 방식 없이)
- **검출기 (running mean, 구조 (T_b, T_s) ∈ {32, 128, 512} × {512, 2,048, 8,192}):** D2p (stream, page 단위 event, 기준), R2w (page-local, 참고선), G_L (warm-up L page의 고정 시작 = schedule s = 1의 답; L = 2와 L* = ⌈(T_s / P) ln 20⌉), FW2 (유한 창, X109). page 16 (약 11분)부터 채점
- **지표:** (a) S1 = held-out recall 0.95에서 후보 수 (byte) / D2p (station 하나를 빼고 구조 선택), (b) recall at 10 × 참 event byte (X100과 같음)
- **GO 규칙 (미리 적음):** D2p가 (a)에서 recall 0.95에 닿거나 (b) ≥ 0.3이면 실행 가능. 실행 가능하고 G_{L*}의 (a) 비가 1.05 이하 (S1 만족) 이고 R2w가 (a) 비 ≥ 1.10 또는 (b) 차 ≤ −0.03이면 **GO** (확인 실험을 다른 화산 Katmai · Spurr station에 규칙 고정 뒤). 실행 불가면 'C1 진폭 검출기로 R*에 닿지 못함'으로 기록하고 원인을 해석 (규칙 5단계)
- **download:** station 3개 × 7일 × 50 Hz miniSEED (약 0.1 GB)와 event별 phase-data QuakeML, `host/realdata/avo/` (git 밖)
- **출력:** `results/smoke/SM13_avo.md`

### SM13b. smoke (SM13 실행 불가 뒤, 원인 해석 · 개선; 결과 전에 고정): 단일 station에서 보이는 event만 정답으로, 이득 보정 (2026-12-02 20:45)

- **SM13 결과:** 실행 불가 (D2p recall at 10× 예산 0.077). 진단 (`results/smoke/SM13_avo.md`): (1) AVO VT는 station 하나에서 약하다 (peak envelope / 사전 중앙값 약 3.9, M < 0이 92 %); AVO catalog는 여러 station을 함께 써서 만든 것이라 단일 channel 1단이 못 보는 event를 포함한다. (2) int16 변환 규칙이 큰 순간 신호에 이득을 맞춰 noise가 약 4 count가 됐다
- **일반화한 원리 (ARGUMENT 32):** 1단의 recall은 그 channel에서 검출 가능한 event에 대해 정의해야 한다 (지진학의 station별 검출 한계와 같은 관행). 그리고 1단 앞의 정수화는 noise가 충분한 bit를 차지하도록 이득을 맞춰야 한다
- **바꾸는 것 (나머지는 SM13과 같음):** (1) 이득: X29a와 같은 규칙 (2–15 Hz page noise의 중앙값 평균 절대 편차가 약 64 count가 되는 2의 거듭제곱, 넘치면 clip), (2) **정답 = SM13의 manual P pick 가운데, 그 station의 float data에서 '0.5 s RMS envelope의 P 뒤 5 s 최댓값 / P 앞 25 s 중앙값' ≥ 5인 event** (검출기와 무관하게 data만으로 정함; 기준 5는 결과를 보기 전에 정함). 정답에서 빠진 pick 주변은 false alarm으로도 세지 않도록 ±5 s를 채점에서 제외한다
- **GO 규칙:** SM13과 같음 (실행 가능 → S1 for G_L* ≤ 1.05 그리고 page-local 손실 → GO). 다시 실행 불가면 'C1 단일 channel 1단은 이 화산의 VT에서 R*에 닿지 못함'으로 확정하고, 확인 data를 Mount St. Helens (PNSN, SNR 중앙값 13–22)로 바꾸는 규칙을 따로 세운다
- **출력:** `results/smoke/SM13b_avo.md`

### SM13c. smoke (SM13b 실행 불가 뒤; 결과 전에 고정): 일치 창을 P 뒤로 (2026-12-02 21:00)

- **SM13b 결과:** 실행 불가 (D2p recall at 10× 0.069). 진단: 검출이 P pick보다 0.5–4.5 s 늦게 찍힌다 (ILNE 중앙값 약 1 s, ILW 1–4.5 s; k = 3). ±1 s 창이 event 처음 몇 초에 있는 검출을 놓쳤다. Ridgecrest (X26)는 지연 보정 7 sample과 보조 ±3.2 s 창을 썼는데 SM13 · SM13b 규칙에서 빠뜨렸다 (규칙 작성 실수)
- **바꾸는 것 (SM13b와 나머지 같음):** 일치 창 = [P − 1 s, P + 5 s] (P pick은 event의 가장 이른 도착이고 검출은 event의 처음 몇 초에 온다; 5 s는 event 길이 10–18 s보다 짧음). 정답 · 이득 · 제외 구간 · 지표 · GO 규칙은 SM13b와 같다
- **주의:** 일치 창을 data를 본 뒤 바꾼 사후 변경이다. smoke (탐색)로만 쓰고, GO이면 확인 실험 (Katmai · Spurr)에서 이 창을 미리 고정해 시험한다
- **출력:** `results/smoke/SM13c_avo.md`

### SM15. smoke (X112 실행 가능성): 같은 HARP 청음기 녹음의 지진 (2026-12-03 00:20, ARGUMENT 34.3; detector 결과를 보기 전에 고정)

- **목적:** X112 (같은 해저 청음기에서 지진은 page-local ≈ stream, 고래 call은 page-local 손실 · warm-up 회복)의 지진 쪽이 data로 가능한지 본다. 고래 쪽은 같은 file에서 X75가 이미 쟀다 (HARP blue D call: R2w − D2p = CINMS-B_18 −0.198, DCPP-A_01 −0.112, G2 − D2p = −0.019, −0.007; X75 표). 이 smoke는 그 file에 지진 정답을 붙인다
- **data (추가 download 없음):** X75가 받은 DCLDE 2015 HARP file 6개 (500 Hz s16): CINMS-B_18 (1), CINMS-B_19 (2), DCPP-A_01 (1), DCPP-A_02 (1), DCPP-C_01 (1). 설치 좌표는 각 deployment metadata JSON (CINMS-B 34.28N 120.03W / 34.29N 120.02W, DCPP-A 35.61N 121.24W, DCPP-C 35.40N 121.56W)
- **catalog:** USGS ComCat (`host/realdata/harp_eq/m1_*.csv`, eventtype = earthquake, M ≥ 1.0, 반경 230 km로 받음) 중 site에서 진앙 거리 ≤ 200 km이고 발생 시각이 file 구간 안인 것 (data 구조 확인 때 센 후보 121개, 100 km 안 28개). 거리는 haversine, 진원 거리 = √(진앙 거리² + 깊이²)
- **seismic θ의 신호 경로:** 500 Hz → 50 Hz (`scipy.signal.resample_poly(x, 1, 10)`, float), 대역 [3, 20] Hz (16-tap FIR, SM13과 같은 `x26.q15` · `golden.filter_y` 경로), 정수화 이득은 SM13b (X29a: page noise 약 64 count). page = 2,048 sample (41 s)
- **정답 (station 수준, ARGUMENT 32 원리):** 예상 P 도착 t_P = 발생 + 진원 거리 / 6.0 km/s, S 도착 t_S = 발생 + 진원 거리 / 3.5 km/s. SNR = 1 s RMS envelope ([3, 20] Hz float)의 [t_P − 3 s, t_S + 10 s] 최댓값 / [t_P − 63 s, t_P − 3 s) 중앙값. **SNR ≥ 5인 지진만 정답**, 나머지 catalog 지진의 창은 제외 구간 (그 안의 검출은 세지 않음). 정답 창 = [t_P − 3 s, t_S + 10 s]이고, 창 안에 검출이 하나라도 있으면 그 지진은 검출됨 (지진 사이 간격이 창보다 훨씬 길어 1:1 짝짓기 불필요). 창 밖 검출은 false alarm
- **검출기 · 지표:** SM13과 같다 (D2p, R2w, G2, GLs = L*, FW2; running-mean 구조 9개; page 16부터; group = file 6개; (a) held-out recall 0.95의 byte, (b) held-out 10× 정답 byte에서의 recall). byte의 정답 기준 (`core.ideal_bytes`)은 t_P 위치로 계산
- **GO 규칙 (미리 적음):**
  - 실행 가능: 정답 지진 ≥ 15개이고 정답이 3개 이상인 file이 3개 이상, 그리고 D2p가 (a)에 닿거나 (b) ≥ 0.3
  - 명제 P와 맞음 (보고만, smoke): (a) R2w / D2p ≤ 1.10 (닿을 때) 그리고 (b) R2w − D2p ≥ −0.03
  - **GO (X112 확인 실험을 이 HARP deployment의 나머지 file로 세움):** 실행 가능이면 GO. P와 맞는지는 판정하지 않고 X112에서 미리 고정해 시험한다
  - **NO-GO이면:** 지진이 촘촘한 해저 청음기 data (예: OOI Axial Seamount 저주파 청음기 — 해저 화산 지진과 참고래 20 Hz call이 같은 sensor에 있음)를 다음 후보로 하고, 규칙을 따로 먼저 적는다
- **주의:** 고래 쪽 (X75)은 이미 본 결과다. X112에서 '같은 file에서 두 사용자'를 말할 때 고래 쪽은 X75 결과를 인용하고, 확인은 새 file로 한다
- **출력:** `results/smoke/SM15_harp_eq.md`, `results/smoke/SM15_curves.csv.gz`, `results/smoke/SM15_truth.csv` (지진별 거리, 규모, SNR)

### X112. 확인: 같은 해저 청음기 archive를 두 사용자가 다시 묻는다 — 지진은 page-local로 충분, 고래 call은 warm-up 필요 (2026-12-03 01:00, SM15 GO 뒤; audio를 받기 전, 결과 전에 고정; ARGUMENT 34.3 명제 P · A')

- **data (새 file만, SM15 · X75에 쓰지 않은 것):** DCLDE 2015 HARP 같은 deployment의 나머지 file 8개 (flac 4.66 GB, X75 `fetch`와 같은 변환: soxr로 500 Hz s16): CINMS18B_d06_120626_214731; DCPP01A_d01_121106_083945, 121109_191242, 121115_054102; DCPP02A_d11_130714_035358, 130716_210808; DCPP01C_d01_121106_094430, 121116_093845. data 구조 확인 때 센 수: 지진 후보 (ComCat M ≥ 1, 200 km 안) 152개, Bm label 1,497개 (file별 194, 0, 325, 52, 455, 380, 86, 5)
- **지진 사용자 (seismic θ):** SM15와 모든 것이 같다 (50 Hz, [3, 20] Hz, 정답 = 청음기 SNR ≥ 5, 창 [t_P − 3 s, t_S + 10 s], 검출기 D2p · R2w · G2 · GLs · FW2, group = file, held-out). catalog는 `m1_*.csv` (m1_dcpp_early 포함). 주 지표 = (a) held-out recall 0.95의 byte (SM15에서 (b)는 모든 검출기가 약 0.02로 판별력이 없었으므로 주 지표에서 뺀다; (b)는 보고만)
- **고래 사용자 (whale θ):** X75와 모든 것이 같다 (500 Hz, [20, 100] Hz, 64-page 구간, Bm label 중앙 = 정답, TOL 2,048, unit 안 시간 절반 선택 · 다른 절반 채점, 10× 정답 byte의 recall, 제외 규칙 'D2p held-out < 0.3' · '예산 안 설정 없음'). unit = deployment별 새 file 묶음 4개 (CINMS-B_18n, DCPP-A_01n, DCPP-A_02n, DCPP-C_01n). 검출기 D2p, R2w, G2 (lookback L = 2 = 고정 시작 s = 1과 page 답이 같음)
- **예측과 판정 (미리 적음):**
  - E (명제 P, 지진): 정답 ≥ 3인 file에서 (a) R2w / D2p의 기하평균 ≤ 1.10 → 지지. 그리고 GLs / D2p ≤ 1.05 (S1) 보고
  - W1 (명제 A' 손실, 고래): 포함된 unit 평균 R2w − D2p ≤ −0.03 → 지지
  - W2 (명제 A' 회복, 고래): 포함된 unit 평균 G2 − D2p ≥ −0.02 → 지지
  - **종합 (같은 node에서 P와 A'):** E, W1, W2가 모두 지지이면 '지지'. 하나라도 아니면 그 항목을 그대로 쓰고 규칙 5단계 (근본 원인 · 원리)로 간다
  - 실행 불가: 지진 정답 < 15이거나 정답 ≥ 3인 file < 3 → E 판정 안 함. 고래 포함 unit < 2 → W 판정 안 함. 표본이 작으므로 (unit 4개, file 8개) 유의성 검정은 하지 않고 미리 정한 크기 기준과 unit별 값만 쓴다
- **민감도 (판정 바꾸지 않음):** 지진 SNR 기준 3 · 10, 고래 쪽 (a) 지표, 지진 쪽 (b) 지표, SM15 · X75 file을 합친 값 (in-sample 포함 표시)
- **download:** 4.66 GB (`host/realdata/dec/pcm/<unit>n/`, 변환 뒤 flac 삭제). 누적 약 27 GB
- **출력:** `results/X112_two_users.md`, `results/X112_eq_curves.csv.gz`, `results/X112_whale_sums.csv.gz`, `results/X112_eq_truth.csv`

### X112b. 탐색: X112 고래 쪽을 file 단위 held-out으로 (2026-12-03 01:45, X112 W 실행 불가 뒤; 계산 전에 고정; **탐색** — X112에서 unit 1개의 값을 이미 봤음)

- **바꾸는 것 (ARGUMENT 35 원인 2):** unit = X112의 새 file 하나씩 (label ≥ 10인 file: 6개). 설정 (구조 · knob 곡선)은 다른 file들에서 고르고 그 file에서 채점 (SM13 `held_out`과 같은 방식), 지표 = 10× 정답 byte의 recall (`envelope_at`). 64-page 구간 · 대역 · TOL · label은 X75 / X112 그대로. 시간 절반 분할은 쓰지 않는다
- **예측 (X112 W1 · W2와 같은 크기 기준):** W1 평균 R2w − D2p ≤ −0.03, W2 평균 G2 − D2p ≥ −0.02. D2p held-out recall < 0.3인 file은 빼고 (X75 규칙), 남은 file < 3이면 판정 안 함
- **보고:** file별 값, 6개 중 page-local이 낮은 file 수
- **출력:** `results/X112b_whale_filewise.md`

### X111b. 확인: 연속 warm-up을 L*에서, 그리고 network trigger를 pick 정답으로 채점 (2026-12-03 03:40, A3 리뷰 지적 2 "X111 E2는 L = 2 (L* = 12 아님)라 허수아비, schedule 답이 deep과 얼마나 다른지 없음"; 계산 전에 고정)

- **data · 검출기:** X111과 같다 (Ridgecrest 6 station × 48 h, 20 Hz, RM 9 구조 · SL 구조, `x111.station`). 이번에는 T_s = 8,192 구조 (RM 3개, SL 4개, k는 X111 E2와 같음)에서 L = L* (= 12)를 쓴다
- **답의 세 종류 (page마다):** (S) 고정 시작 schedule, s = 1: 모든 page W = L* (X111의 pa). (D) deep: W = L* + 32 (X111의 pb, 긴 연속 warm-up의 근사). (C) 연속 warm-up CW_{L*}: station마다 무작위 질의 계획 (길이 1–8 page, seed 20개)에서 질의 첫 page는 W = L*, 나머지는 W = L* + 32 (X111 E2와 같은 근사)
- **network 정답:** `events.csv`의 catalog event 중 6 station 가운데 3개 이상에 pick이 있는 것 (그 station들의 data 구간 안). 정답 시각 = 그 station들 pick 중 가장 이른 것. trigger (3-of-6, 10 s 창, X111 E2와 같은 `triggers`)가 [정답 − 2 s, 정답 + 10 s] 안에 있으면 그 event는 검출. 채점은 X111 E2와 같은 page 범위 (page L* + 32부터)
- **예측 (미리 적음):**
  - E2* (L*에서 질의 계획 의존): CW_{L*}의 trigger 변화율 (X111 E2와 같은 대칭차 / 합집합)이 0보다 크고 (> 0.1 %), L = 2의 값 (평균 5.21 %)보다 작다. S는 구성상 0
  - E3 (network 정확도): S의 network recall이 D와 0.01 안 (|S − D| ≤ 0.01, 구조 7개 평균), trigger 수 차이 ≤ 2 %. 즉 정확한 일치의 정확도 비용은 작다
  - E4 (보고만): C의 network recall이 seed에 따라 흩어지는 폭 (최대 − 최소), S · D는 1개 값
- **출력:** `results/X111b_network_truth.md`

### X113. 확인: 배치 전에 고정한 한 θ는 한 archive의 두 사용자를 함께 섬기지 못한다 (2026-12-03 03:45, A3 리뷰 지적 4 "질의 때 θ의 이득을 보인 적 없음"; 계산 전에 고정)

- **질문:** 같은 HARP file에서, 배치 전에 정한 trigger (한 사용자의 θ)를 다른 사용자의 event에 쓰면 얼마나 잃는가. 질의 때 θ (R1)의 직접 근거
- **data:** X112의 새 file 8개 (이미 받음). 두 θ: seismic θ_s (50 Hz, [3, 20] Hz; SM15) · whale θ_w (500 Hz, [20, 100] Hz; X75). 검출기는 stream D2p (running mean 9 구조, k = `D.KGRID`), page 16부터 채점. 시작 정책은 이 실험의 변수가 아니다
- **정답:** 지진 = X112 정답 (청음기 SNR ≥ 5, 창 [t_P − 3 s, t_S + 10 s], 나머지 catalog 지진 창은 제외). 고래 = Bm label (X75와 같은 label 집합), 창 = [중앙 − 4.096 s, 중앙 + 4.096 s] (X75 TOL 2,048 sample at 500 Hz와 같은 시간 폭). 창 안 검출이 하나라도 있으면 검출. group = file, 지진은 정답 ≥ 3인 file, 고래는 label ≥ 10인 file
- **지표:** 2 × 2 (사용자 × θ). 각 칸: (a) held-out recall 0.95의 byte (구조는 다른 file에서), (b) held-out 10× 정답 byte의 recall. 기하평균 (a), 평균 (b)
- **예측 (미리 적음):**
  - Q1 (고래 사용자): θ_s에서의 (b)가 θ_w에서의 (b)의 절반 이하 (blue D call 25–80 Hz는 θ_s의 대역 · Nyquist 25 Hz 밖)
  - Q2 (지진 사용자): θ_w에서의 (a) byte가 θ_s에서의 (a)의 2배 이상이거나 θ_w가 recall 0.95에 닿지 못함 (지진 에너지는 20 Hz 아래)
  - **종합:** Q1과 Q2가 모두 지지이면 '배치 전 한 θ로는 두 사용자 중 적어도 하나를 잃는다' 지지
- **주의:** 대역이 다른 두 사용자를 고른 것이라 결과는 예상 가능한 쪽이다. 이 실험은 '질의 때 θ가 필요한 상황이 같은 장비에서 실제로 생긴다'를 수치로 보이는 것이고, 같은 event 종류 안에서 θ를 바꾸는 이득 (threshold · 시간 상수)은 따로 다룬다
- **출력:** `results/X113_cross_theta.md`

### X114. 확인: S2 (link) — C1 data에서 event list가 link 몫에 들어가는가 (2026-12-03 10:05, A4 리뷰 M1 "S2를 한 번도 평가하지 않음"; 계산 전에 고정)

- **질문:** S1 운영점 (held-out recall 0.95)과 link 몫 운영점에서 node가 보내는 event list가 C1 link의 20 % 몫 (S2)에 들어가는가, 들어가는 운영점에서 recall은 얼마인가
- **data (이미 있는 곡선만, 새 검출 없음):** Iliamna 3 station (`results/smoke/SM13c_curves.csv.gz`, 50 Hz), HARP 지진 4 file (`results/X112_eq_curves.csv.gz`, 50 Hz), HARP 고래 6 file (`results/X113_curves.csv.gz`의 `wh|w`, 500 Hz). Ridgecrest (X43)는 곡선 구조가 달라 뺀다. 검출기: stream D2p, page-local R2w, warm-up GLs (Iliamna · HARP 지진; 고래는 D2p만)
- **link 몫 (S2, 원고 C1 정의):** Iridium SBD 하루 약 360 B의 20 % = 72 B = list 9개/일/stream; Iridium dial-up 하루 20 MB의 20 % = 4 MB = list 50만 개/일. list 1개 = 8 B
- **지표:** (a) held-out recall 0.95 운영점 (구조 · k는 다른 group에서; 못 닿으면 '못 닿음')의 하루 후보 수와 list byte. (b) 하루 후보 ≤ 9인 운영점 가운데 최대 recall (그 group 안에서 고른 값이라 낙관적 상한; group 평균)
- **예측 (미리 적음):**
  - P1: (a)에서 recall 0.95에 닿는 모든 data · 검출기의 list는 dial-up 몫 (4 MB/일) 안에 든다
  - P2: (b) SBD 몫 (9개/일)에서의 recall이 Iliamna는 0.5 이상, HARP 지진 · 고래는 0.5 미만
- **해석 한계:** list만 센다 (raw 창은 따로 가져온다는 원고 가정). (b)는 in-sample 상한이다. 하루 질의 1회 가정
- **출력:** `results/X114_link_share.md`

### X115. 확인 (작음): SBD 몫 운영점 (하루 9개)에서의 정확도와 명제 P — Iliamna (2026-12-03 10:08, X114 P2 판정 불가 · ARGUMENT 40; 계산 전에 고정)

- **질문:** SBD만 있는 node의 서비스 수준 (stream당 하루 후보 ≤ 9)에서 stream trigger는 VT event를 얼마나 잡는가, 그 운영점에서도 page-local · warm-up이 stream과 같은가
- **data · 흐름:** SM13c 그대로 (Iliamna ILS · ILW · ILNE, 7일, 정답 = station SNR ≥ 5 수동 P pick, 창 [P − 1 s, P + 5 s]). k grid만 넓힌다: 1.0–6.0 (0.25 간격) + 6.5–30 (0.5 간격)
- **지표:** held-out SBD recall. 다른 두 station에서 '하루 후보 ≤ 9'를 만족하는 (구조, k) 가운데 평균 recall이 가장 큰 것을 골라 남은 station에 적용한 recall (그 station의 하루 후보 수도 보고; 9를 넘을 수 있음)
- **예측 (미리 적음):**
  - B1: D2p의 held-out SBD recall 평균 ≥ 0.3
  - B2 (명제 P): R2w − D2p 평균 ≥ −0.05, GLs − D2p 평균 ≥ −0.05
- **해석 한계:** station 3개, 탐색 smoke와 같은 data (SM13c의 창은 결과 뒤에 바뀐 것). 그래서 '확인 (작음)'으로 적고 원고에는 탐색과 같은 무게로 쓴다
- **출력:** `results/X115_sbd_operating_point.md`

### SM16. smoke: 자율 해저 지진계 (Cascadia Initiative OBS)의 지진 — C1에서 예산 안에 검출되는 지진이 있는가 (2026-12-03 10:52 commit, A4 리뷰 M1 · ARGUMENT 35 · 40; data를 받기 전, 결과 전에 고정)

- **목적:** C1 (battery로 돌고 telemetry 없이 회수하는 해저 장비)에서 지진이 예산 안에 검출되는 data를 찾는다. 청음기 (HARP)는 지진이 recall 0.95에 raw 5–47 %를 요구했다 (X112). 해저 지진계는 sensor가 지진 대역에 맞다
- **data:** Cascadia Initiative 자율 OBS, FDSN network 7D (EarthScope FDSN dataselect), 연직 성분 (HHZ 또는 BHZ; 둘 다 있으면 HHZ), 50 Hz로 (원 rate가 50 Hz가 아니면 `resample_poly`). **고르는 법 (검출 결과를 보지 않음):** (1) 기준점 Mendocino 근해 (40.5N, 125.5W)에서 150 km 안에 있고 연직 성분이 있는 7D station 전부의 운영 기간을 metadata로 얻는다. (2) 그중 4개 이상이 동시에 운영된 기간에서, ComCat 지진 (M ≥ 2.0, 기준점 150 km 안) 수가 가장 많은 7일 창을 고른다. (3) 그 7일에 data가 있는 station 가운데 기준점에 가까운 4개
- **정답 · 검출기 · 지표:** SM15와 같다 (ComCat M ≥ 1.0, station 200 km 안; t_P = 발생 + 진원 거리 / 6.0, t_S = 발생 + 진원 거리 / 3.5; SNR ≥ 5 in [3, 20] Hz → 정답, 나머지 창 제외; 정답 창 [t_P − 3 s, t_S + 10 s]; D2p, R2w, G2, GLs, FW2, 9 구조; group = station; (a) held-out recall 0.95의 byte, (b) held-out 10× 정답 byte의 recall). 추가로 (c) recall 0.95 운영점의 raw 대비 byte 비 (bytes / 2n)
- **GO 규칙 (미리 적음):**
  - 실행 가능: 정답 ≥ 15개, 정답 ≥ 3인 station ≥ 3개, D2p가 (a)에 닿음
  - **예산 안 검출 가능 (이 smoke의 핵심):** D2p의 (c) 중앙값 ≤ 5 % (X112 청음기는 5–47 %)
  - **GO (확인 실험 X116을 다른 7일 · station으로 세움):** 둘 다 만족
  - 보고만: 명제 P와 맞는지 ((a) R2w / D2p 기하평균, (b) 차)
  - **NO-GO이면:** 원고의 C1 지진 근거는 지금대로 (지진계 탐색 + 청음기 판별력 낮음) 두고 한계로 적는다
- **download 규칙:** 받은 miniSEED는 `host/realdata/obs7d/` (새 디렉터리, git 무시), 크기를 기록. parser는 기존 `host/realdata/mseed.py`를 쓰고 data 디렉터리에서 실행하지 않는다
- **출력:** `results/smoke/SM16_obs_eq.md`, `SM16_curves.csv.gz`, `SM16_truth.csv`

### X116. 확인: 자율 해저 지진계에서 지진은 예산 안에 검출되고 page-local로 충분하다 (2026-12-03 11:05 commit 1d8fc72, SM16 GO 뒤; data를 받기 전, 결과 전에 고정; ARGUMENT 34 명제 P, 40 S2)

- **data (SM16과 겹치지 않음):** Cascadia Initiative 7D, 기준점 (40.5N, 125.5W) 150 km 안, **2012–13 배치** (station 이름 끝이 B; SM16은 2014–15의 D). 고르는 법 (검출 결과를 보지 않음): (1) 2012-09-01 – 2013-06-30에서 연직 성분 station 4개 이상이 동시에 운영된 7일 창 가운데 ComCat M ≥ 2 (기준점 150 km 안) 수가 가장 많은 창. (2) 그 창에서 기준점에 가까운 순서로 station을 받아, 받은 data의 fill (7일 중 sample이 있는 비율)이 0.95 이상인 것 4개 (못 미치면 다음 station). reader는 SM16의 고친 reader
- **정답 · 검출기 · 지표:** SM16과 같다. (a) held-out recall 0.95의 byte, (b) held-out 10× recall, (c) (a) / raw byte, (d) recall 0.95 운영점의 하루 후보 수 (X114 방식, held-out 구조)
- **예측 (미리 적음):**
  - E1 (예산 안 검출): D2p (c) 중앙값 ≤ 1 %
  - E2 (명제 P, bytes): R2w / D2p (a) 기하평균 ≤ 1.10
  - E3 (명제 P, recall): (b) R2w − D2p 평균 ≥ −0.05
  - E4 (S1 for warm-up): GLs / D2p (a) 기하평균 ≤ 1.05
  - S2 (보고 + 판정): recall 0.95의 하루 list (D2p)가 dial-up 몫 (4 MB/일) 안 — 판정 · SBD 몫 (9개/일) 안인지는 보고만
  - **종합:** E1–E4 모두 지지이면 'C1 해저 지진계에서 page-local 재검출이 stream과 같은 정확도로 예산 안에 지진을 찾는다' 지지
- **실행 가능 조건:** 정답 ≥ 15, 정답 ≥ 3인 station ≥ 3, D2p가 (a)에 닿음. 못 미치면 판정하지 않는다
- **출력:** `results/X116_obs_confirm.md`, `X116_curves.csv.gz`, `X116_truth.csv`

### X116b. 확인 (X116 판정 불가 뒤): 같은 station, 겹치지 않는 다음 21일 (2026-12-03 11:17 commit 33aed89, X116 결과 뒤 · X116b data를 받기 전에 고정)

- **원인 해석:** X116은 지진 수 부족으로 판정 불가 (정답 18). 원리: 실행 가능 조건은 event 수에 묶이므로, 확인 data는 기간을 event 수로 정해야 한다
- **data:** X116의 station 4개 (G10B, FS20B, FS01B, FS05B), **2013-05-03 00:00 – 05-24 00:00 UTC (21일; X116의 7일과 겹치지 않음, 본 적 없음)**. fill < 0.95인 station은 X116 순서의 다음 station으로 바꾼다. ComCat M ≥ 1, 200 km
- **정답 · 검출기 · 지표 · 예측 E1–E4 · S2 · 실행 가능 조건:** X116과 글자 그대로 같다
- **출력:** `results/X116b_obs_confirm.md`

### X117. 확인: SBD 몫 안에서 catalog 목표 재질의 대 배치 전 고정 daily list (2026-12-03 11:55, A5 M1 · ARGUMENT 43; 결과 전에 고정)

- **이미 본 것 (공개):** X116b의 recall 0.95 운영점의 하루 후보 수 (12, 15, 1, 40)와 X116b 표. 9개/일에서의 recall과 목표 질의 결과는 보지 않았다
- **data:** X116b (2013-05-03 + 21일, G10B · FS20B · FS01B · FS05B), SM16 (2015-01-27 + 7일, 4 station). 둘 다 이미 받은 data
- **(1) 배치 전 고정 daily list θ0:** SM16 curve (`results/smoke/SM16_curves.csv.gz`)에서 stream D2p의 (구조, k) 가운데 SM16 모든 station에서 하루 후보 ≤ 9인 것 중 SM16 평균 recall이 가장 큰 것 (없으면 평균 ≤ 9). 그대로 X116b에 적용 (`results/X116b_curves.csv.gz`): station별 recall과 하루 후보 수
- **(2) 목표 재질의:** X116b의 ComCat M ≥ 1, 200 km 사건 (SNR을 모르는 사용자가 묻는 목록). 질의 수가 SBD 몫을 넘지 않도록 질의 사건은 M ≥ Mq로 한다. Mq는 0.1 단위로 '모든 station에서 질의 사건 수 / 일 ≤ 9'인 가장 작은 값이다 (catalog만으로 정함). 질의 창 Q = [tp − 60 s, tp + 60 s] (tp = 6 km/s 예측 P 도착). 답 = Q 안 첫 trigger 하나 (entry 1개), 없으면 답 없음. hit = 답이 그 사건의 정답 창 [a, b) 안 (정답 = SNR ≥ 5, SM16과 같은 정의). recall = hit / 질의된 정답 사건. 시작: R2w (page-local, 질의 page만 읽음), GLs (고정 시작 warm-up), D2p (stream, 참조). (구조, k)는 다른 세 station의 hit 비율 평균이 가장 큰 것 (held-out)
- **예측:**
  - T1a: 목표 재질의 R2w의 held-out recall 평균 ≥ 0.90
  - T1b: 목표 재질의 R2w 평균 − θ0 daily list 평균 ≥ +0.10 (같은 정답 사건 집합: 질의된 정답 사건)
  - T2 (명제 P, 짧은 질의): 목표 R2w − 목표 D2p ≥ −0.05
  - 보고: GLs − D2p, 질의당 읽은 page 수 (R2w, GLs), θ0의 X116b 하루 후보 수, 질의 entry / 일
  - **종합:** T1a · T1b · T2 모두 지지이면 'SBD node에서 목표 재질의가 고정 trigger보다 많은 지진을 몫 안에서 pick한다' 지지
- **실행 가능 조건:** 질의된 정답 사건 ≥ 15, 그중 ≥ 3인 station ≥ 3. 못 미치면 판정하지 않는다
- **출력:** `results/X117_targeted_requery.md`

### X117b. 확인 (X117 결과 뒤): pick 답에서 page-local은 잃고 고정 시작 warm-up은 stream과 같다 (2026-12-03 13:24 commit 8d6de89, ARGUMENT 44; 결과 전에 고정)

- **data:** SM16 (2015-01-27 + 7일, G10D · G02D · FS13D · FS09D; X116b와 다른 배치 · station · 해). 목표 재질의 결과는 본 적 없음 (SM16에서 본 것은 집합 지표뿐)
- **방법:** X117 (2)와 글자 그대로 같다 (Mq는 catalog만으로, 창 tp ± 60 s, 답 = 창 안 첫 trigger, 정답 창 그대로, (구조, k)는 다른 세 station에서 held-out). θ0 daily list는 SM16에서 고른 것이라 in-sample → 보고만
- **예측:**
  - U1: 목표 GLs − 목표 D2p (station 평균) ≥ −0.02
  - U2: 목표 R2w − 목표 D2p (station 평균) ≤ −0.03
  - U3: 목표 GLs recall (사건 가중) ≥ 0.90
  - 보고: 사건 가중 값, page-local miss의 종류 (답 없음 / 사건 앞 trigger)
  - **종합:** U1 · U2 · U3 모두 지지이면 'pick 답은 고정 시작 warm-up, 집합 답은 page-local' 지지
- **실행 가능 조건:** 질의된 정답 ≥ 15, 그중 ≥ 3인 station ≥ 3
- **출력:** `results/X117b_targeted_requery.md`

### X118. 확인: SBD 몫 안의 두 번째 사용자 — 15분 고래 존재 여부를 배치 때 θs 기록 대 질의 때 θw로 (2026-12-03 14:05, A6 M1 · ARGUMENT 47; 결과 전에 고정)

- **data:** X112의 HARP file (DCLDE 2015, `x112.eq_files()`, 500 Hz PCM)과 Bm label (`x75.labels`). label이 10개 이상인 file만 쓴다. 이 file에서 본 것은 집합 recall (X112, X113)뿐, period 존재 지표는 보지 않음
- **답:** 15분 period마다 존재 (1 bit). period 정답 = 그 period에 Bm label이 1개 이상. file 시작부터 15분 단위, A0 이전과 끝의 불완전 period는 제외
- **θs (배치 때 기록):** stream D2p, 50 Hz [3, 20] Hz (X113의 θs 경로), (구조, k)와 개수 threshold c ∈ {1, 2, 3, 5, 10, 20}: period의 trigger 수 ≥ c이면 존재. **θw (질의 때):** 500 Hz [20, 100] Hz (X113의 θw 경로), 같은 방식; 시작은 D2p (stream), R2w, GLs
- **선택:** (구조, k, c)는 다른 file들의 J 평균이 가장 큰 것 (held-out, file 단위)
- **예측:**
  - V1: held-out J 평균 θw (D2p) − θs (D2p) ≥ 0.20
  - V2: held-out J 평균 θw (D2p) ≥ 0.30
  - 보고: θw R2w · GLs의 J, period별 TPR · FPR, 하루 답 크기
  - **종합:** V1 · V2 모두 지지이면 'SBD 몫 안에서 두 번째 사용자에게는 질의 때 θ가 필요하다' 지지
- **실행 가능 조건:** 존재 period ≥ 2이고 부재 period ≥ 2인 file ≥ 3. 못 미치면 판정하지 않는다
- **출력:** `results/X118_presence.md`

### X120. 확인: 다른 지역 · 다른 network의 자율 해저 지진계 (AACSE, 알래스카)에서 X116b 재현 (2026-12-03 14:31, major revision 계획 · ARGUMENT 49 전; waveform을 받기 전, 결과 전에 고정)

- **이미 본 것 (공개):** network XO (AACSE 2018–19)의 station 목록 (105개, 수심 100 m 아래 73개)만 봤다. waveform · catalog는 보지 않았다
- **data 고르는 법 (검출 결과와 catalog 수를 보지 않음):** (1) OBS = XO station 중 elevation < −100 m. (2) 기준점 = 반경 150 km 안 다른 OBS가 가장 많은 OBS의 위치 (동률이면 목록 순서 첫째). (3) 창 = **2018-07-01 00:00 UTC부터 21일** (고르지 않음). (4) 기준점에서 가까운 순서로 그 창 전체에 운영된 연직 성분 (HHZ > BHZ > EHZ 우선) station을 받아, fill ≥ 0.95인 것 4개. reader는 SM16의 고친 reader. (5) ComCat M ≥ 1, station 무게중심 230 km
- **정답 · 검출기 · 지표 · 예측 E1–E4 · S2 · 실행 가능 조건:** X116b와 글자 그대로 같다 (E1 D2p (c) 중앙값 ≤ 1 %, E2 R2w / D2p ≤ 1.10, E3 (b) R2w − D2p ≥ −0.05, E4 GLs / D2p ≤ 1.05, S2 dial-up 몫). station별 값도 보고
- **종합:** E1–E4 모두 지지이면 '두 번째 해저 지진계 배치에서 명제 P와 S1 예산 재현' 지지
- **출력:** `results/X120_aacse_confirm.md`

### X119. 확인: event 몫 ρ_E가 page-local 손실을 예측한다 (2026-12-03 14:33, ARGUMENT 49.4 명제 P 정량; ρ_E를 계산하기 전에 고정)

- **이미 본 것 (공개):** 각 unit의 page-local 손실 (아래 출처)은 이미 봤다. ρ_E는 어느 unit에서도 계산한 적 없다. X75의 대리 변수 (label 길이 / page 등) 시험은 불지지였다
- **unit과 손실 (출처 고정):** 손실 = stream (D2p) − page-local (R2w)의 held-out recall at 10× true-event byte.
  - HARP 지진 file (X112 정답 ≥ 3인 file; `x112.eq_side()`의 B)
  - HARP 고래 file (X112b file별 표 `results/X112b_whale_filewise.md`; label ≥ 10인 6개)
  - 자율 해저 지진계 station (X116b 4개, SM16 4개; 각 결과 md의 (b) 열)
- **ρ_E:** unit의 검출기 입력 y (각 pipeline 그대로: 지진은 50 Hz [3, 20] Hz, 고래는 500 Hz [20, 100] Hz), page (2048 sample)마다 b = page 평균, ρ_E(page) = Σ_{정답 창 안 sample} |y − b| / Σ_{page} |y − b|. unit 값 = 정답 창이 걸친 page의 ρ_E 중앙값. 정답 창 = 각 실험의 정답 창 그대로 (지진 [tp − 3 s, ts + 10 s], 고래 label 중심 ± 4.096 s)
- **예측:**
  - R1: unit ρ_E와 손실의 Spearman 상관 ≥ 0.5, p ≤ 0.05 (unit 전부, 약 18개)
  - R2: ρ_E가 가장 작은 1/3의 unit은 손실 평균 ≤ 0.03, 가장 큰 1/3은 ≥ 0.05
  - **종합:** R1 · R2 모두 지지이면 '명제 P의 정량 형태 지지'
- **실행 가능 조건:** unit ≥ 12
- **출력:** `results/X119_rho_e.md`
- **실행 순서:** X120이 끝난 뒤 (worker 2개 한도)

### X119b. 확인 (X120 결과 뒤): 알래스카 station은 ρ_E가 크다 (2026-12-03 14:52, ARGUMENT 50; X120 station의 ρ_E를 계산하기 전에 고정)

- **data:** X120 station 4개 (`host/realdata/obs_aacse`)와 X119의 Cascadia 8 station. ρ_E 정의 · 정답 창은 X119와 같다
- **예측:** Q1: X120 station ρ_E 중앙값 > Cascadia 8 station ρ_E 중앙값. Q2: ρ_E(LA32) > ρ_E(LA33) 그리고 ρ_E(LT13) > ρ_E(LA33)
- **종합:** Q1 · Q2 모두 지지이면 'X120의 page-local 손실은 ρ_E로 설명된다' 지지
- **출력:** `results/X119_rho_e.md`의 X119b 절 (X119 판정과 따로 적음; X120 station은 X119 판정에 넣지 않는다)

### X119c. 재시험 (X119 뒤, 같은 unit): 초과 편차 ρ_E가 page-local 손실을 예측한다 (2026-12-03 14:56, ARGUMENT 51; 초과 편차 ρ_E를 계산하기 전에 고정)

- **이미 본 것 (공개):** unit 손실, 창 몫 ρ_E (X119). 같은 unit이라 독립 확인이 아니다 — 원고에는 '같은 unit의 재시험'으로 적는다
- **ρ_E (초과 편차):** page마다 d_n = |y_n − 평균|; s_B = 그 page에서 정답 창 밖 sample의 d 평균 (창 밖 sample이 256개 미만이면, 정답 창이 없는 가장 가까운 앞 page의 d 평균); ρ_E(page) = Σ_{창 안}(d_n − s_B) / Σ_{page} d_n, 0 아래는 0. unit 값 = 정답 창이 걸친 page의 중앙값
- **예측:** R1 (Spearman ≥ 0.5, p ≤ 0.05), R2 (아래 1/3 손실 ≤ 0.03, 위 1/3 ≥ 0.05) — X119와 같은 기준, 같은 unit 18개. Q1 · Q2 (X119b와 같은 문장)
- **종합:** R1 · R2 지지이면 '초과 편차 ρ_E가 손실 순위를 예측' 지지 (같은 unit 재시험)
- **출력:** `results/X119c_rho_excess.md`

### X123. 확인 (세 번째 OBS 배치): 고정 시작 warm-up이 기본값으로 stream을 따라간다 (2026-12-03 15:30, ARGUMENT 52 · A7 R3-2; data를 받기 전에 고정)

- **배치 선택 (metadata만으로):** EarthScope에서 7D · XO 말고 미국 서해안 앞바다의 2012–2015 OBS 배치 둘 (X9 Blanco, Z5 Gorda) 중 OBS (고도 < −100 m) station이 많은 것 → **Z5** (44 대 30)
- **창:** 2014-02-01부터 21일 (주 배치 2013-10–2014-07의 가운데 달 첫날, 고정). ref = 150 km 안에 다른 OBS가 가장 많은 OBS. 수직 channel (HHZ > BHZ > EHZ)이 창을 덮고 fill ≥ 0.95인 station을 ref에서 가까운 순으로 4개. 정답 · 탐지기 · held-out 방법은 X120과 같다 (ComCat M ≥ 1, 230 km, SNR ≥ 5)
- **예측:** F1: D2p (c) 중앙값 ≤ 1 %. F2: D2p가 recall 0.95에 닿는 모든 station에서 GLs도 닿고, GLs / D2p (a) 기하평균 ≤ 1.05. F3: (b) GLs − D2p 평균 ≥ −0.02. page-local (R2w)은 보고만 (예측 없음, ARGUMENT 52)
- **가능성:** 정답 ≥ 15이고 정답 ≥ 3인 station ≥ 3. 아니면 판정하지 않음
- **종합:** F1 · F2 · F3 모두 지지이면 지지. **출력:** `results/X123_gorda_confirm.md`

### X122. 확인 (end-to-end trace simulation): 저장 기록 + 질의 + raw 창 요청이 dial-up 몫 안에서 지진 raw를 하루 안에 가져온다 (2026-12-03 15:30, A7 R1-3; 계산 전에 고정)

- **data:** X116b (Cascadia 4) · X120 (알래스카 4) station, 21일씩. 정답 = 각 실험의 SNR ≥ 5 지진
- **시스템 S (저장 기록):** 매일 한 번 접속. host가 전날 하루의 질의를 보냄 (θ: GLs, 구조와 k는 같은 배치의 다른 3 station에서 '평균 recall ≥ 0.95인 k 중 가장 큰 k'와 그때 평균 byte가 가장 작은 구조로 고름). node는 목록 (8 B/entry)을 보내고, host는 그 날 남은 몫으로 목록 entry의 ±60 s raw 창 (50 Hz, 16 bit, 12,000 B)을 peak 내림차순으로 요청; 못 받은 entry는 다음 날로 넘김 (backlog, 오래된 날 먼저). 몫: Iridium dial-up 20 %, 4 MB/일 (질의 50 B 상향 포함)
- **기준 F (배치 전 고정 trigger):** node가 stream D2p로 돌고, θ (구조, k)는 **다른 배치** 4 station에서 같은 규칙으로 고름. 검출마다 raw 창을 같은 몫으로 보냄 (목록 없음, 시간 순, 넘치면 backlog)
- **지표:** 정답 지진 중 그 지진을 덮는 raw 창이 발생 후 1일 안 / 7일 안에 육지에 도착한 비율 (station별), 21일 동안 하루 byte 최대 (≤ 몫인지), 마지막 날 backlog
- **예측:** G1: S의 1일 안 도착 비율 station 중앙값 ≥ 0.90 (8 station). G2: S의 7일 안 도착 비율 ≥ F의 것인 station이 8개 중 ≥ 6. G3: 하루 byte가 몫을 넘는 날 0 (S, F 모두; 구성상 참이어야 함 — 구현 확인용)
- **S5 부분 (같은 실행):** 각 날 d를 (A) d에서 시작한 질의와 (B) d−1에서 시작한 질의로 두 번 물어 d의 page 답을 비교. G4: 고정 시작 (GLs)은 다른 page 0개 (모든 station, 모든 날). G5: 연속 warm-up (질의 시작 L* page 앞에서 d2_running_pagestart를 이어 돌림, 같은 θ)은 적어도 한 station에서 다른 page > 0
- **종합:** G1 · G2 · G4 · G5 지지이면 지지 (G3은 구현 확인). **출력:** `results/X122_e2e.md`

### X122b. 재확인 (X122 뒤, 새 data): 순위 요청 정책 S'로 Z5 station에서 1일 안 도착 (2026-12-03 15:40, ARGUMENT 54; Z5 waveform 분석 전에 고정)

- **data:** X123이 고른 Z5 station 4개 (X122에 쓰지 않은 data). X116b · X120 8 station에도 S'를 돌려 보고만 함 (이미 본 data, 판정에 안 넣음)
- **S':** 매일 한 번 접속; 전날 질의 (θ: GLs, 같은 배치 다른 3 station에서 X122와 같은 규칙); 목록을 받은 뒤 그 날 entry를 peak 내림차순으로 (몫 − 질의 − 목록 byte) / 12,000개까지만 창 요청, 나머지는 버림 (backlog 없음)
- **F:** X122와 같음, θ는 X116b + X120 8 station 전체에서 같은 규칙으로 (Z5 배치 전 고정)
- **예측:** H1: S' 1일 안 도착 비율 Z5 4 station 중앙값 ≥ 0.90. H2: S' 7일 안 도착 ≥ F 7일 안 도착인 Z5 station ≥ 3/4. G3 · G4는 구현 확인으로 같이 보고, 연속 warm-up page 차이는 보고만
- **가능성:** X123이 feasible일 때만 판정. **출력:** `results/X122b_e2e_rank.md`

### X124. 판정: 운영점에서 질의 의존이 실제 답을 바꾸는가 (S5가 아픈가) (2026-12-03 16:00, 사용자 지시 '추천대로'; 계산 전에 고정)

- **목적:** 논문 1단계 (문제 정의) 판정. S5 위반이 운영에서 실제로 일어나는지 잰다. 결과에 따른 방향도 여기서 고정한다 (아래 '결정')
- **data:** OBS 12 station (X116b 4, X120 4, X123 4), 21일씩
- **θ:** station마다 X122의 S 규칙 (같은 배치 다른 station에서 GLs 구조와 k). 연속 warm-up (현장 관행)은 같은 (T_b, T_s, k)로, 질의 시작 L* page 앞에서 page 통계로 시작해 질의 끝까지 이어 돌린다
- **두 질의 계획:** D (일일 질의: 매일 0시 시작, 하루). E (조회: catalog의 모든 지진 (ComCat M ≥ 1, 200 km 안, 보이는지와 무관)마다 'P 도착 예상 − 120 s'가 든 page에서 시작해 600 s를 덮는 질의). 감사 = E의 답이 같은 page에 대한 D의 답과 같은가
- **지표:** 조회 중 답 (그 page들의 event 위치 집합)이 D와 다른 조회의 비율 (station별, 전체 합산); 다른 event 수 / 합집합 event 수; 정답 지진 (SNR ≥ 5) 중 D와 E에서 검출 여부가 갈린 수. 고정 시작 (GLs)도 같은 조회로 돌려 다른 조회 0인지 확인 (구현 확인)
- **예측 (아프다는 가설):** P1: 연속 warm-up에서 D와 다른 조회 비율 (전체 합산) ≥ 1 %. P2 (보고): 검출 여부가 갈린 정답 지진 ≥ 1
- **결정 (결과 전 고정):** P1 지지 → S5 중심 (v6)을 유지하고 X124를 S5의 운영 근거로 넣는다. P1 불지지 → S5를 중심 주장에서 내린다: 원고를 '고정 시작 warm-up이 세 OBS 배치에서 stream만큼 정확한 안전한 기본값이고, page-local은 신뢰할 수 없으며, 복제 run의 읽기 하한을 schedule이 닿는다'는 짧은 논문으로 줄이고 S5는 보장 (부수 성질)으로만 적는다
- **출력:** `results/X124_s5_pain.md`

### X154. 확인 (A16 M2, X153 확장): 같은 두 계류 hydrophone의 다음 63일에서 원거리 P pick 판정 (2026-12-05 13:30, 자료 받기 전에 고정)

- **논증:** X153은 J를 지지했지만 보이는 원거리 P가 9개 (관문 20 미만)라 pick (MERMAID의 대상)을 판정하지 못했다. 같은 site의 바로 뒤 기간을 쓰면 site 선택 · 처리 · code가 그대로이고, 첫 창의 비율 (9개 / 42 site-day ≈ 0.21)로 126 site-day면 약 27개가 예상된다. byte 시험 (S1)은 하지 않는다: 두 site는 대양 한가운데라 첫 창에서 200 km 안 M ≥ 1 지진이 0개와 1개였으므로 지역 지진 truth가 없다 (원고에 그대로 적는다)
- **창 (파일 목록만으로, 자료 보기 전):** X153 창 끝에서 바로 이어 21일 블록 3개, site마다. NRS02 2019-09-02, 09-23, 10-14 0시 UTC부터 (끝 11-04), NRS04 2017-09-03, 09-24, 10-15부터 (끝 11-05). 목록상 이 기간에 4.1 h 넘는 빈틈 없음. 블록마다 시작 4 h 전부터 끝까지 시작하는 파일 (약 380 파일 ≈ 33 GB / site)
- **처리 · code:** X153과 같다 (x153.py의 convert · part a · part b를 블록 이름 NRS02b1 … NRS04b3로 호출; 50 Hz, 27 설정, m = 2, s = L, 1:1 1 s; ComCat M ≥ 5.0, 30–95°, iasp91 P, 1–10 Hz, SNR ≥ 3). 시간 때문에 part a는 ε 0.005만 (판정 ε), part b는 X151 code대로 두 ε
- **예측 · 판정 (ε = 0.005):** A1 블록마다 J 중앙값 ≥ 0.99 (6/6); A2 블록마다 J ≥ 0.95 설정 비율 ≥ 0.90 (6/6); B1 같은 sample pick ≥ 0.95; B2 검출 일치 ≥ 0.99; B3 둘 다 / 어느 하나 ≥ 0.95. B는 새 블록 6개를 모은 보이는 P ≥ 20일 때만 판정 (관문). 관문: 블록마다 mask ≤ 10 %. 보고 (판정 아님): X153 창과 합친 값
- **원고 (결과 전 고정):** B 지지 → 'Water-column hydrophones' 문단에 pick 결과 (보이는 P 수, 같은 sample 비율), Table 등록 시험 행을 판정으로 바꿈, 가능하면 초록의 'too few … to test' 구는 byte에만 남김. B 불지지 → 같은 문단에 보고, 한계에 추가, 원인 해석은 ARGUMENT. 관문 미달 → '84일에서도 보이는 P가 N개라 판정 못함'으로 보고. 12/6 freeze까지 끝나지 않으면 원고에 넣지 않는다. 계류 · 표류 없음 한계 문장 유지
- **출력:** `results/X154_nrs_long.md`, `results/x154/`, 자료 `host/realdata/nrs02b1/` … (FLAC은 지우고 npy만)

### X153. 확인 (A15 지적 1, float와 같은 종류의 센서): 대양 물속 계류 hydrophone (NOAA NRS)에서 event 일치 J와 원거리 P 조회 (2026-12-05, 자료 받기 전에 고정)

- **논증:** 정확도 주장 ('고정 시작 warm-up은 streaming trigger와 같은 event')은 지금 해저 압력 channel에만 근거한다. MERMAID는 대양 물속 (1,500 m)에 떠 있는 hydrophone이다. float 자체 연속 기록은 공개되지 않았으므로 (FDSN MH는 trigger 창뿐, P0023 buffer 공개처 없음), 같은 종류의 센서 (대양 물속 hydrophone, 연속)에서 같은 주장을 확인한다. 계류이므로 float의 표류 · 깊이 변화 · 흐름 잡음은 시험하지 않는다 (원고에 '계류'로 명시)
- **site 선택 (자료 보기 전, 파일 목록만으로):** NOAA Ocean Noise Reference Station 12곳 중 수심 2 km 이상 대양에서 hydrophone이 바닥에서 1 km 이상 떠 있는 site 전부 → NRS02 (50.20 N, 145.10 W, 수심 4,223 m, hydrophone 475 m)와 NRS04 (22.33 N, 157.67 W, 4,790 m, 900 m). 각 site의 목록상 첫 deployment
- **창 (파일 목록만으로):** 첫 파일 30일 뒤 0시 UTC부터 21일 (NRS02 2019-08-12 – 09-02, NRS04 2017-08-13 – 09-03; 파일 시작 간격 최대 4.003 h, 각 127 파일 ≈ 11 GB)
- **처리:** FLAC 5 kHz → resample_poly 1/100 → 50 Hz (OBS 처리와 같은 FS; MERMAID는 40 Hz), 파일 시작 시각 (파일 이름) 기준으로 시간 격자에 놓고 빈 곳은 mask. 이후 X151과 같은 code: (a) X131 격자 27 설정, streaming vs 고정 시작 schedule (m = 2, s = L), 1:1 1 s, ε 0.005와 0.05; (b) ComCat M ≥ 5.0, 30–95°, iasp91 P, 1–10 Hz, SNR ≥ 3 visible
- **예측 · 판정 (ε = 0.005):** A1 site마다 J 중앙값 ≥ 0.99; A2 site마다 J ≥ 0.95인 설정 비율 ≥ 0.90; B1 같은 sample pick ≥ 0.95 (streaming pick이 있는 도달 × 설정 중); B2 검출 일치 ≥ 0.99 (전체 조회); B3 (새, A15 지적) streaming 또는 고정 시작이 검출한 도달 × 설정 중 둘 다 검출한 비율 ≥ 0.95. 관문: 창 sample의 mask 비율 ≤ 10 % (site마다), B는 두 site 합쳐 visible P ≥ 20일 때만 판정 (아니면 판정 불가로 보고). 보조 (판정 없음): streaming 검출률
- **원고 (결과 전 고정):** A1 · A2 지지 → Evaluation 지진 절에 'Water-column hydrophones' 문단 (계류, 두 site, 숫자), 기여 2와 초록에 한 구; B 지지 → 같은 문단에 P 결과. 불지지 → 같은 문단에 그대로 보고하고 한계에 추가 (원인 해석은 ARGUMENT에). 어느 경우든 한계 문장 ('float 자체 연속 기록은 시험하지 못함')은 유지. 12/6 동결까지 끝나지 않으면 원고에 넣지 않는다
- **출력:** `results/X153_nrs.md`, `results/x153/`, 자료 `host/realdata/nrs02/`, `host/realdata/nrs04/` (내려받은 FLAC은 지우고 50 Hz npy만 보관)

### X152. 확인 (A15 지적 2, R의 사용자 결과): 조각 합친 목록으로 만든 network coincidence catalog가 바뀌는가, 압력 channel (2026-12-05, 계산 전에 고정)

- **논증:** R의 값은 page 답 하나가 아니라 그것을 합친 사용자 산출물에서 드러나야 한다. 육상(shore)의 2단계는 여러 node의 목록을 coincidence로 묶어 catalog를 만든다 (원고 Detectability 문단, S05 stage 2). 잃은 message 뒤 다시 물어 합친 목록이 station마다 다르면, 그 차이가 여러 station에 걸친 coincidence trigger를 만들거나 지울 수 있다
- **data · θ:** X149와 같음 (20 station 압력 channel, 4 배치, station별 θ = X149의 held-out 선택, 사건화 X127 방식). 자르는 page r도 X149와 같은 code 경로와 seed 149 (station · 날 순서 동일) → X149 B의 n_diff를 재현해야 함 (관문 G1: station-day별 n_diff가 X149와 모두 같음)
- **산출물:** 배치 · 날마다 coincidence catalog = 그 배치 station들의 event 시작 시각을 합쳐, 길이 W = 20 s 창 안에 서로 다른 station M = 3개 이상 → trigger 하나 (시작 시각 순으로 훑고, trigger 뒤 W 동안 새 trigger 없음). 목록 셋: one (하루 한 번 질의), CW 합침 (r부터 L* 앞에서 warm-up), GLs 합침 (고정 시작)
- **지표:** P1 CW 합친 catalog ≠ one catalog (trigger 시각을 1 s 안에서 1:1 짝지어 남는 것이 있음)인 배치-날 비율 (분모 = 4 배치 × 날 수). P2 GLs 합친 catalog ≠ one인 배치-날 수 (관문, 구성상 0). P3 catalog에서 검출 여부가 바뀐 visible 지진 수 (지진의 [a, b] 창 중 어느 station 창이든 trigger가 있으면 검출). 보조 (판정 없음): M = 2
- **예측:** P1 ≥ 5 % (station-day 7.9 %, 배치당 4–8 station이면 하루에 한 station 이상 다를 확률이 28–48 %; 다른 event의 일부는 threshold 근처 후보가 몰리는 시각에 있어 다른 station과 겹침). P2 = 0. P3 ≤ 1 (지진 pick은 X149 A에서 움직이지 않음)
- **원고 (결과 전 고정):** P1 지지 → 일관성 절과 토의에 'catalog가 바뀐 배치-날 비율'을 R의 사용자 결과로 한 문장, 기여 1에 추가. P1 불지지 → R을 '조각 합치기와 감사의 성질'로 낮추고 (리뷰 지적 2의 대안), 'catalog 수준에서는 드물었다'를 같은 절에 보고. 어느 경우든 MERMAID 연속 기록 미공개 (FDSN MH는 trigger 창만)를 한계에 기록
- **출력:** `results/X152_catalog.md`, `results/x152/`

### X151. 확인 (ARGUMENT 85 개선): 압력 channel에서 truth와 무관한 event 일치 J, 그리고 MERMAID 대상 (원거리 지진 P파) 조회 (2026-12-05 00:25, 계산 전에 고정)

- **문제 (85절):** X148은 국지 지진 truth가 압력 channel에서 28개뿐이라 byte-at-recall이 해상도 부족. event 정의도 MERMAID 목적 (원거리 지진 P파)과 달랐다
- **(a) J (X144와 같은 절차, `x131.unit_rows`):** X148의 20 station 압력 channel 21일 전체. 격자 9 구조 × k {3.0, 4.5, 6.0}, streaming vs 고정 시작 schedule (m = 2, s = L), 1:1 짝 1 s, 설정마다 station을 모은 J; ε 0.005 (판정)와 0.05 (보고). deployment 4개 각각
  - 예측 A1: ε 0.005에서 deployment마다 J 중앙값 ≥ 0.99 (4/4). A2: ε 0.005에서 J ≥ 0.95인 설정 비율 ≥ 0.90 (4/4)
- **(b) 원거리 지진 P파:** 같은 압력 data, ComCat M ≥ 5.0, 진앙 거리 30–95° (station마다). P 도달 시각 = iasp91 P 주시 표 (30° 370 s, 40° 460 s, 50° 540 s, 60° 610 s, 70° 675 s, 80° 735 s, 90° 785 s, 95° 805 s; 선형 보간). 창 [P − 20 s, P + 60 s]. front-end 16-tap FIR 1–10 Hz (16 tap이라 저역 차단은 완만). visible = 이 대역 envelope (1-s RMS)가 창 안에서 앞 120 s 중앙값의 3배 이상 (MERMAID 원거리 P는 약하므로 SNR 3)
  - 지표: visible P마다, (a)의 격자 설정 27개에서 streaming pick (창 안 첫 event)과 고정 시작 pick이 같은 sample인 비율 (streaming pick이 있는 경우 중), 그리고 검출 여부 일치
  - 예측 B1: ε 0.005에서 pick 일치 비율 ≥ 0.95. B2: 검출 여부 일치 ≥ 0.99. visible P가 10개 미만이면 판정하지 않고 보고만
- **원고 (결과 전 고정):** A 지지 → 압력 channel의 J를 주 정확도 결과로 (X148 P1 불지지와 해상도 문제를 함께 보고). B 지지 → 'MERMAID 대상 (원거리 P)에서 pick 재현' 문장. 불지지 → 원인 해석, 주장 범위 한정
- **출력:** `results/X151_pressure_j_tele.md`, `results/x151/`

### X150. 확인 (ARGUMENT 83, 구현 증거를 MERMAID 신호로): OBS 압력 channel 지진 조회를 FPGA board에서 (2026-12-04 22:56, 계산 전에 고정)

- **문제:** board의 bit-exact · 읽기 상한 · 에너지 근거 (X136 · X136b · X136c)는 육상 새 녹음 data였다. 구현 증거도 정의한 문제의 신호로 다시 잰다
- **data · 조회:** X148과 같은 20 station 압력 channel (50 Hz, sm16 load). 조회 = station마다 visible 지진 (SNR ≥ 5) 창 [P − 3 s, S + 10 s]의 page들, 무작위 5개 (seed 150 + station 순번; 5개 미만이면 전부). 하루 unit (00:00 시작)
- **설정 (X136c와 같게, 대역만 sm16):** front-end 16-tap FIR 3–20 Hz, RUNNING (D2p) Tb 128, Ts ∈ {512, 2048, 8192}, k ∈ {3.0, 4.5}, ε ∈ {0.05, 0.005}, m = 2 stagger (s = L). L이 board 범위 (15)를 넘으면 기준 model만. 조회마다 host가 64 page를 flash emulator에 쓰고 겹치는 두 요청 (시작 s, s + 1)
- **예측:** P1 board 답 = 기준 model (모든 board 요청, bit 단위). P2 겹치는 두 요청의 공유 page 답 같음 (모든 조회). P3 읽기 ≤ q + L + s (모든 조회). P4 ε 0.005에서 streaming과 1:1 J (deployment마다 모은 값) ≥ 0.99 (4/4). P5 자정 재시작의 읽기 / schedule 읽기 중앙값 ≥ 10
- **원고 (결과 전 고정):** 지지 → board 절을 이 data로 바꾸고, 새 녹음 board 결과 (X136 계열)는 supplement. 불지지 → 실패 항목 원인 (구현이면 고치고 다시, 정확도면 범위 한정)
- **출력:** `results/X150_board_pressure.md`, `results/X150_rows.jsonl`

### X149. 확인 (ARGUMENT 84, MERMAID에서 일관성의 결과): pick 시각 재현과 조각난 답 합치기, 압력 channel (2026-12-04 22:45, 계산 전에 고정)

- **논증 (84절):** MERMAID에서 일관성 R은 빈도가 아니라 정합성 조건이다. (i) 산출물은 도달 시각 (tomography)이므로 같은 지진을 다시 물으면 같은 pick이 나와야 한다. (ii) 답은 여러 접촉의 SBD message로 나뉘어 오고 잃은 message는 그 page만 다시 묻는다 (원고 Protocol). page 답이 요청에 따라 다르면 조각을 합친 목록이 한 번에 받은 목록과 다르다
- **data · θ:** X148과 같은 20 station 압력 channel, X148 curves에서 `x122.choose`로 정한 station별 θ (GLs, X127과 같은 방식). 검출기 float host model (`dets`), X127과 같은 사건화 (`core.events_paged`, MERGE, A0)
- **방식:** streaming (전체 한 run), 고정 시작 GLs (L*, ε 0.05, 전체 run = 어떤 질의의 답과 같음, R), 연속 warm-up CW (요청 시작 page의 L* page 앞에서 page 통계로 시작한 한 run)
- **A (pick 시각):** visible 지진 (SNR ≥ 5) 창 [P − 3 s, S + 10 s]마다 pick = 창 안의 첫 event. 겹치는 두 요청: 창 시작 page s와 s − 1. 지표: A1 GLs pick = streaming pick (같은 sample)인 지진 비율 (둘 다 pick이 있는 지진 중); A2 CW의 두 요청 pick이 다른 지진 비율과 |Δt| (ms); A3 GLs의 두 요청 pick이 다른 비율 (관문, 구성상 0)
- **B (조각 합치기):** station · 날마다 하루 질의 (q = 그날 page). 잃은 message의 첫 page r를 무작위 (seed 149, 하루 page 중 균등) 하나. 합친 목록 = 한 번 받은 목록의 page < r 부분 + page r부터 다시 물은 답. CW의 다시 묻기는 r − L*에서 warm-up 시작. 지표: 합친 목록 ≠ 한 번 받은 목록인 station-day 비율, 다른 event 수
- **예측 (논증에서):** A1 ≥ 0.95. A2 ≤ 0.02 (강한 도달은 L* 뒤 상태 오차 ε로는 거의 안 움직임 — 목록 조회 0.18 %와 같은 방향). B1 CW 합친 목록이 다른 station-day ≥ 5 % (조밀한 하루 목록에서는 자르는 점 뒤 L* page 안에 threshold 근처 event가 흔함). B2 GLs 0 % (관문). A3 0 (관문)
- **원고 (결과 전 고정):** 지지 → '일관성 = 조각 합치기와 재현의 조건' 문단과 숫자 (Evaluation 일관성 절을 Ridgecrest에서 이것으로 교체). B1 불지지 → 합치기 결함은 드물다고 쓰고 일관성의 값을 재현 · 감사로 한정. A1 불지지 → 원인 해석 (L* 잔차와 pick 위치)
- **출력:** `results/X149_consistency.md`, `results/x149/`

### X148. 확인 (ARGUMENT 83, MERMAID 신호): 주 OBS 시험을 같은 20 station의 압력 channel (hydrophone · DPG)로 (2026-12-04 22:31, 계산 전에 고정)

- **문제 (사용자 83절):** PACT의 문제는 MERMAID float (hydrophone 하나, 약 40 Hz)에서 나왔다. 주 증거 (X135: 20 station 수직 지진계)는 MERMAID가 재는 신호가 아니다
- **data:** X135와 같은 deployment · station · 21일 창 · ComCat 목록 (X116b 7D 4, X120 XO 4, X123 Z5 4, X129b W1 XO 8). channel만 압력으로: station마다 HDH (hydrophone)가 있으면 HDH, 없으면 BDH (differential pressure gauge). FDSN station 목록으로 미리 확인: 20 station 모두 있음 (7D: FS01B · G10B BDH 50 Hz, FS05B BDH 40 Hz, FS20B HDH 125 Hz; XO · Z5: HDH 100–125 Hz, WS74만 BDH 40 Hz)
- **처리 (X135와 같게, sm16):** 50 Hz로 resample (40 Hz channel은 올림; 3–20 Hz 대역은 둘 다 안), 같은 front-end · truth 정의 (3–20 Hz envelope, SNR ≥ 5, P − 3 s … S + 10 s; envelope는 압력 신호에서 계산하므로 visible 집합은 수직 성분과 다를 수 있다), 같은 held-out 선택 (`x135.held`, recall 0.95), 같은 검출기 (D2p streaming, GLs 고정 시작 L*, R2w page-local)
- **예측 (X135와 같은 기준):** P1 GLs / D2p byte 비가 5 % 안인 station ≥ 90 % (유한값 station 중; 더 낮은 쪽은 맞는 것으로 셈, X135와 같음). P2 D2p가 recall 0.95에 닿는 station마다 GLs도 닿음
- **원고 (결과 전 고정):** 지지 → 주 결과를 압력 channel로 바꾸고 (초록 · 서론 · Evaluation), 수직 지진계 결과는 '같은 지진의 대리 sensor'로 supplement. 불지지 → 실패 station 원인 해석 (압력 신호의 잡음 · 대역), 주장을 압력 신호에서 확인된 범위로 한정
- **출력:** `results/X148_pressure.md`, `results/x148/`; data `host/realdata/obsP_*` (크기 기록)

### X147. [철회, 계산 안 함 — 12/4 사용자: 문제는 MERMAID float 조건에서 나왔으므로 kHz 녹음기는 그 문제 밖] 확인 (ARGUMENT 82, 해양 domain C2): 읽기가 구속인 해양 kHz hydrophone 8대에서 schedule vs 연속 warm-up (2026-12-04 22:28, 계산 전에 고정)

- **문제:** 사용자 결정 (82절)으로 평가 범위를 해양 domain으로 좁혔다. C2 정확도 · 일관성 근거 (X136c · X142 · X146)는 육상 새 녹음기였다. 해양 kHz 녹음기에서 다시 확인한다
- **data (NOAA SanctSound, SoundTrap, 공개 GCS; 각 deployment의 두 번째 audio 파일, 처음 2 h = 30-min unit 4개; 48 kHz가 아니면 ffmpeg로 48 kHz):** CI01_02 (Channel Islands), MB01_02 (Monterey Bay), GR01_02 (Gray's Reef), FK01_04 (Florida Keys), HI01_02 (Hawaii), OC01_03 (Olympic Coast), SB01_06 · SB01_07 (Stellwagen; X76 파일). 녹음기 8대, site 7개. 이 data로 schedule · 연속 warm-up을 계산한 적 없음
- **조회 (주석이 없으므로 미리 고정):** 녹음기마다 기준 streaming trigger (Tb 128, Ts 2048, k 4.5, 같은 front-end)가 처음 2 h에 낸 event 중 20개를 무작위 (seed 147 + 녹음기 번호) — 다른 node가 알려 준 event를 묻는 경우. 창 = event ± 0.1 s + PAD 0.25 s, q ≤ 32 page
- **설정 (X146과 같게):** front-end 16-tap FIR 640–8,000 Hz (X136과 같은 대역), D2p Tb 128, Ts ∈ {512, 2048, 8192}, k ∈ {3.0, 4.5}, ε ∈ {0.05, 0.005}; schedule (m = 2, s = L), 연속 warm-up, streaming 기준; 1:1 짝 0.1 s
- **예측:** S1 ε 0.005에서 schedule J ≥ 0.99인 녹음기 ≥ 7/8. S2 ε 0.05, k 3에서 연속 warm-up의 겹친 요청 불일치가 있는 녹음기 ≥ 5/8. S3 (관문) schedule 읽기 − 연속 읽기 ≤ s − 1
- **원고 (결과 전 고정):** C2 절의 정확도 · 일관성 근거를 해양 녹음기로 바꾼다 (board의 bit-exact · 읽기 하한은 그대로, data 종류와 무관). 육상 결과 (AudioMoth J, BirdVox X146)는 supplement의 'domain 밖 참고'. S1 불지지 → 실패 녹음기 원인 해석, 해양 C2 정확도 주장 한정. S2 불지지 → 연속 warm-up 일관성 결함을 육상 결과로만 보고하고 본문에서 주장하지 않음
- **출력:** `results/X147_c2_ocean.md`, `results/x147/`

### X146. 확인 (A13 주요 1): C2 조회를 다른 site의 독립 녹음기 6대에서 — schedule vs 연속 warm-up vs checkpoint 격자 (2026-12-04 22:11, 계산 전에 고정)

- **문제 (A13 주요 1):** C2 근거가 AudioMoth 한 site (Powdermill, 녹음 3개, 조회 60)뿐이다. 주 경쟁자는 midnight restart가 아니라 연속 warm-up과 checkpoint다
- **data:** BirdVox-full-night (Ithaca, 녹음기 6대, 24 kHz, 밤 10 h, flight call 시각 주석). C2 schedule · 연속 warm-up 비교에 쓴 적 없음 (page-local 손실 시험에만 씀)
- **설정 (X136 · X142와 같게):** 30-min unit, 녹음기마다 주석 call 20개를 무작위 (seed 146) 조회 (call ± 0.1 s 상자 + PAD 0.25 s, q ≤ 32 page), front-end 16-tap FIR 2–10 kHz, D2p Tb = 128, Ts ∈ {512, 2048, 8192}, k ∈ {3.0, 4.5}, ε ∈ {0.05, 0.005}. 기준 = 같은 unit의 streaming run. schedule = 고정 시작 (m = 2, s = L, page j는 c(j)의 page 통계로 시작한 run의 page j 답). 연속 = page s − L에서 시작한 한 run (X142의 `cont`). 1:1 짝 0.1 s, J = 짝 / 합집합
- **checkpoint 격자 (분석):** 격자 안 설정은 streaming과 같다 (J = 1, 구성상), 읽기 q + 1. 비용은 X143 model (C2 16.4 %)을 그대로 쓴다. 측정하지 않음
- **예측:** S1 ε 0.005에서 schedule의 J (녹음기마다 모든 조회 · 설정을 모은 값) ≥ 0.99인 녹음기 ≥ 5/6. S2 ε 0.05, k 3에서 연속 warm-up이 겹치는 두 요청 (시작 s와 s + 1)의 공유 page 답이 다른 조회가 있는 녹음기 ≥ 4/6 (schedule은 구성상 0). S3 (관문) schedule 읽기 − 연속 읽기 ≤ s − 1 (모든 조회; 아니면 구현 오류)
- **원고 (결과 전 고정):** S1 · S2 지지 → C2 절에 '다른 site의 녹음기 6대에서도' 한 문장 (J, D1). S1 불지지 → 실패 녹음기 · 설정 원인 해석, C2 정확도 주장의 범위 한정. S2 불지지 → 연속 warm-up의 일관성 결함을 AudioMoth 한 site의 결과로 한정
- **출력:** `results/X146_c2_sites.md`, `results/X146_rows.jsonl`

### X145. 기술 통계 (A12 E3): 원고의 event 일치 J에 unit-cluster bootstrap 95 % 구간 (2026-12-04 22:01, 계산 전에 고정; 처음에 22:40으로 잘못 적어 commit 시각으로 고침)

- **문제 (A12 E3):** J를 주 정확도 지표로 쓰는데 불확실성 표기가 없다. 같은 station의 설정 27개는 독립이 아니다
- **대상 (원고에 나오는 J, rows 파일이 있는 것):** X131 4 class (land · infra · struct · acoustic, ε 0.05, 1:1; `results/x137/X131_rows_*.jsonl`), X138 acoustic ε 0.005 (`results/x138/`), X144 세 창 × ε 2개 (`results/x144/`), X127 pooled J (`results/x137/X127_rows.jsonl`)
- **방법:** unit (station · 녹음기)을 복원 추출 (B = 2,000, seed 1). 표본마다 설정별로 unit을 모아 J = m / (n_str + n_fix − m), 그 중앙값 (X127은 pooled J). 95 % percentile 구간. 점추정은 원래 값 (`x137.jtab`과 같은 식)
- **판정 (미리 적음, 원고 문구용):** C1 원고가 '≥ 0.99' 또는 '0.99 이상'이라 쓴 값의 하한이 0.99 미만이면 본문에 구간을 적고 '구간이 0.99를 포함함'이라 밝힌다. C2 '0.99 미만'(acoustic 0.983)의 상한이 0.99 이상이면 같은 식으로 밝힌다. 판정을 다시 내리지 않는다 (등록 판정은 점추정 기준 그대로)
- **원고 (결과 전 고정):** Evaluation 정의 문단에 'J가 주 정확도 지표, 구간은 unit-cluster bootstrap' 한 문장; class 문단과 X144 문장의 J 뒤에 [하한, 상한]
- **출력:** `results/X145_j_ci.md`

### X144. 확인 (A12 E3, 새 data에서 설계 규칙): ε = 0.005가 규칙을 만든 data와 겹치지 않는 OBS 창에서도 streaming과 같은 event를 내는가 (2026-12-04 18:01, 계산 전에 고정)

- **문제 (A12 E3):** ε = 0.005는 X131 land · X129b W1 · 음향의 실패 뒤 같은 data에서 확인됐다. 겹치지 않는 data에서 확인이 필요하다
- **data:** byte 시험에는 너무 조용해 판정하지 않았던 세 창 — AACSE W2 (8 station, X129b), Blanco W1 · W2 (X129). 이 창들의 event 일치도는 계산한 적이 없다
- **설정:** X131과 같은 격자와 기준: 구조 9 (Tb × Ts) × k 3개 (X131의 KS), streaming (D2p 전체 run) vs 고정 시작 schedule (m = 2, s = L), 1:1 짝 (1 s), 설정마다 station을 모은 J. ε = 0.005 (판정)와 0.05 (보고)
- **예측:** E1: 세 창 각각에서 ε = 0.005의 J 중앙값 (설정별) ≥ 0.99. E2: 세 창 각각에서 J ≥ 0.95인 설정 비율 ≥ 0.90
- **원고 (결과 전 고정):** 지지 → '겹치지 않는 세 창에서 ε = 0.005가 확인됨' 한 문장, 서론의 'same-data' 표시 옆에 추가. 불지지 → 실패한 창 · 설정의 원인 해석, 설계 규칙의 범위 한정
- **출력:** `results/X144_disjoint_eps.md`

### X143. model 분석 (A12 E2): 설정 격자의 page별 checkpoint를 write time에 저장하는 기준선 vs schedule (2026-12-04 17:59, 계산 전에 고정)

- **문제 (A12 E2):** running mean의 상태는 몇 word다. 설정 격자 (Tb 3 × Ts 3)의 상태를 page마다 저장하면 조회는 q + 1 page만 읽고 streaming과 정확히 같다. 비용은 모든 written page에서 격자 전체의 recursion을 계산하는 것
- **model:** 격자 상태 = Bm (Tb마다 3) + Sd ((Tb, Ts)마다 9) = 12 × 32 bit = 48 B/page (flash의 1.2 %). write-time 계산 에너지의 **하한** = page마다 datapath 한 pass (9.0 µJ, 측정된 page당 최저값; 12 recursion은 이보다 크다). C1: 12,656 page/day (3성분 100 Hz), C2: 1.35 M page/day (32 kHz). schedule 조회: X136b 중앙값 0.35–1.12 mJ. 손익분기 조회 수/day = 하한 / 조회 비용
- **예측:** K1: C2에서 checkpoint 하한 ≥ 하루 예산 74 J의 10 %. K2: C1에서 ≤ 1 % (C1에서는 checkpoint가 격자 안의 θ에 대해 유효한 대안임을 원고에 쓴다)
- **원고 (결과 전 고정):** Discussion에 'checkpoint 격자' 문단: C1에서는 격자 안 θ에 대해 더 싸고 정확 (schedule의 값은 격자 밖 θ: 대역 · 검출기 · 시간 상수), C2에서는 write-time 비용이 schedule 조회 N회분. 미발표 sketch 수치 문장은 이것으로 대체
- **출력:** `results/X143_checkpoint_model.md`

### X142. 확인 (A11 E1, C2): 연속 warm-up은 겹치는 조회에 다른 답을 주는가, schedule은 그것을 몇 page로 막는가 (2026-12-04 17:16, 계산 전에 고정)

- **문제 (A11 E1):** C2에서 schedule의 비교 대상이 재시작뿐이다. 자연스러운 경쟁자는 조회 시작 L page 앞에서 한 run을 시작하는 연속 warm-up (q + L + 1 읽기, schedule보다 최대 s − 1 적음)이며, 이것은 조회마다 답이 달라질 수 있다
- **설정:** X136/X136c와 같은 60 조회 × Ts (512, 2048, 8192) × k (3.0, 4.5) × ε (0.05, 0.005). 조회마다 두 요청 (시작 s와 s + 1, q page). 연속 warm-up = page (s − L)의 통계로 시작한 한 run (기준 model, fixed point). schedule의 공유 page 일치는 board에서 측정됨 (X136 · X136b 720/720, X136c 240/240)
- **지표:** D1 = 공유 page (q − 1개)의 답이 두 요청 사이에서 다른 조회의 비율; D2 = event가 있는 공유 page 중 답이 다른 비율; 연속 warm-up의 streaming 대비 1:1 J; 읽기 (연속 q + L + 1, schedule q + s − c(s) + 1)
- **예측:** P1: ε = 0.05, k = 3에서 D1 ≥ 0.05인 Ts가 셋 중 둘 이상. P2: ε = 0.005, k = 3, Ts 8192에서 D1 > 0
- **원고 (결과 전 고정):** 지지 → C2 절에 '연속 warm-up은 겹치는 조회의 x %에 다른 답, schedule은 중앙값 y page 더 읽고 0' 한 문장. 불지지 → '이 data에서는 연속 warm-up도 실제로 거의 일관; schedule의 값은 보장과 재시작 대비 읽기 하한'으로 정직하게 한정
- **출력:** `results/X142_continuous_c2.md`

### X141. 확인 (A11 E2): 조회 시점 설정이 배치 전에 정한 낮은 문턱 write-time log보다 지진을 더 회수하는가 — X132 station (2026-12-04 17:11, 계산 전에 고정)

- **문제 (A11 E2):** X132의 이득 (0.93 대 0.50)은 몫 전체를 쓰는 고정 trigger (B1)에 대한 것이다. 재실행 없이 낮은 문턱 log를 write time에 남기고 catalog로 조회하는 기준선 (B2)이 없다
- **B2:** streaming running mean (D2p) 구조 × k (X132의 KL 격자 2.0–6.0)로 쓰는 시점에 event log를 남기고, 조회는 X132와 같이 catalog 도달 시각 ±60 s 창의 첫 log event (truth 창 안이면 회수). θ는 **배치 전**에 정한다: 개발 12 station (X116b, X120, X123)의 pooled 조회 recall 최대
- **조회 (lookups):** X132 행 그대로 (GLs, θ는 같은 창의 다른 station에서 held-out, 즉 배치 뒤 data)
- **예측:** Q1: 확인 묶음 (X129b W1 + W2, 16 station, event 가중) lookups − B2 ≥ +0.05. 보고 (판정 아님): B2 log의 하루 entry 수와 byte, B2를 같은 창 held-out으로 고른 경우 (θ 시점만의 효과 분리)
- **원고 (결과 전 고정):** 지지 → '배치 뒤 고른 설정이 배치 전 낮은 문턱 log보다 +x' 한 문장 (조회 시점 설정의 값). 불지지 → '조회 시점 설정의 회수 이득은 낮은 문턱 write-time log 대비 보이지 않았다; 재실행의 값은 재현성과 읽기 하한' 으로 서론 · 결론 한정
- **출력:** `results/X141_writetime_log.md`

### X140. 재확인 (X139 SNR 3 불지지 뒤, 같은 data): X129b W1의 SNR 3 이탈이 잔차 ε = 0.005로 메워지는가 (2026-12-04 16:30, 계산 전에 고정)

- **X139 결과:** SNR 10 S1 20/20 · S2 지지. SNR 3 S1 13/20 (0.65) 불지지, S2 20/20 지지. 이탈 7 station은 모두 X129b W1 (GLs / D2p 0.88–1.60); 나머지 세 묶음 12 station은 SNR 3에서도 1 % 안
- **근본 원인 (가설):** X129b W1은 ε = 0.05에서 event 일치도가 0.989로 부족했고 ε = 0.005로 0.9995가 된 묶음 (X129c, X134). SNR 3은 약한 지진을 truth에 넣어 recall 0.95의 문턱을 낮추고, trigger가 촘촘한 운영점에서 잔차가 event 경계 · 유무를 바꾼다 (ARGUMENT 72–73과 같은 원리)
- **설정:** X139와 같다 (SNR 3, X129b W1 8 station, held-out 규칙 · byte 정의 같음). 고정 시작 warm-up만 L = ⌈(T_s/P) ln 200⌉ (ε = 0.005)
- **예측:** T1: GLs / D2p 5 % 안 station 비율 ≥ 0.90 (8 station). T2: D2p가 도달한 station에서 GLs도 도달
- **원고 (결과 전 고정):** 지지 → 'SNR 3에서는 촘촘한 묶음에 ε = 0.005 필요' 한 문장, 설계 규칙의 세 번째 사례. 불지지 → 주장 범위를 SNR ≥ 5 (와 10)로 한정하고, SNR 3 이탈의 원인을 다시 해석
- **출력:** `results/X140_snr3_eps.md`

### X139. 민감도 (A10 E6, 같은 data): '보이는 지진' SNR 기준을 3과 10으로 바꿔도 고정 시작 warm-up = streaming인가 (2026-12-04 13:35, 계산 전에 고정)

- **문제 (A10 E6):** truth는 3–20 Hz envelope가 60 s 중앙값의 5배 이상 (SNR ≥ 5)인 catalog 지진이다. 이 기준이 결과를 정했을 수 있다
- **설정:** 네 OBS station 묶음 (X116b, X120, X123, X129b W1; 20 station)에서 sm16.SNR_MIN만 3 또는 10으로 바꿔 curve를 다시 계산. 나머지 (구조, held-out 규칙, byte 정의)는 X135와 같다. station별 truth 수를 함께 보고
- **예측:** S1: SNR 3과 10 각각에서 held-out recall 0.95의 GLs / D2p byte 비가 5 % 안인 station 비율 ≥ 0.90 (두 방법 모두 도달한 station 중). S2: D2p가 도달한 station에서는 GLs도 도달한다
- **원고 (결과 전 고정):** 지지 → 결과 절에 한 문장 ('SNR 3, 10에서도 ...'), 불지지 → 어느 기준 · station에서 갈리는지 원인 해석 후 원고의 주장 범위를 그 기준으로 한정
- **출력:** `results/X139_snr_sensitivity.md`

### X138. 기전 확인 (X137 Q2 불지지 뒤, 같은 data): X131 음향의 1:1 J 부족 (0.983)이 잔차 ε = 0.005로 메워지는가 (2026-12-04 13:08, X137 결과 뒤; 계산 전에 고정)

- **X137 결과:** 1:1 재채점에서 지진형 J 하락 ≤ 0.003 (Q1 7/7 지지), 음향 X131 P1만 met → not met (중앙값 0.9922 → 0.9834). Q2 11/12 불지지, Q3 지지
- **근본 원인:** X136 P3'와 같은 원리 (잔차 ε × 초기 불일치가 촘촘한 event의 경계를 움직이고, 예전 짝 세기 (두 방향 중 작은 값)는 한 event가 여러 event와 짝지어져 이 차이를 가렸다). 일반 원리: event가 촘촘한 신호 종류에서는 ε = 0.005가 기본값 (X133 land, X134 OBS W1, X136c board 음향에서 확인)
- **설정:** X131 음향과 같은 data · 격자 · 전처리 · 허용 오차 (0.1 s), L = ⌈(T_s/P) ln(1/ε)⌉, ε = 0.005, 1:1 짝
- **예측:** R1: 1:1 J 중앙값 (설정별) ≥ 0.99. R2: 설정별 J ≥ 0.95 비율 ≥ 0.90
- **원고 (결과 전 고정):** R1 지지 → 원고의 신호 종류 표는 1:1 J로 바꾸고 음향은 ε = 0.005 값을 함께 적으며, '촘촘한 event → ε = 0.005'를 설계 규칙으로. 불지지 → 음향의 차이가 경계 이동이 아닌 다른 원인 (예: 한 page에 여러 event가 붙는 분할 차이)인지 재해석 후 다시 예측
- **출력:** `results/X138_acoustic_eps.md`

### X136c. 재확인 (X136b P3' 불지지 뒤): 촘촘한 음향 event에서 작은 잔차 ε = 0.005가 1:1 일치도를 0.99 위로 올리는가 (2026-12-04 10:59, 실행 전 고정)

- **X136b 결과:** 1:1 J (k 3.0) 0.9906 / 0.9766 / 0.9810 (Ts 512 / 2048 / 8192) → P3' 불지지. P4' 최대 12.4 % (중앙값 3.0 %) 불지지 (원인 해석: firmware 경로 두 개 (3.6.2 st = 1, 3.6.4 st ≥ 2)의 page당 pass 수와 나눗셈 loop가 달라 한 선형식이 맞지 않음; 계산 cycle 주장은 원고에서 page당 중앙값 154 µs로만 보고). P1' · P2' · P5' 지지
- **근본 원인 (P3'):** ARGUMENT 70의 원리 (잔차 = ε × 초기 state 불일치)가 event가 촘촘한 신호에서는 event 경계를 움직인다 (k 3.0은 거의 page마다 event). 같은 원리가 land (X133)와 OBS W1 (X134)에서 ε = 0.005로 메워졌다. 일반 원리: 일치도 목표가 정해지면 ε는 event 밀도가 아니라 '경계 근처 event의 비율'에 맞춰 잡아야 하며, 보수적 기본값은 ε = 0.005 (warm-up 1.77배)
- **설정:** X136과 같은 조회 · Tb · k (3.0, 4.5). L = ⌈(T_s/P) ln 200⌉ = 2, 6, 22, st = ⌈L/2⌉ = 1, 3, 11. L ≤ RM_L_MAX (15)인 Ts 512 · 2048은 board 실행 (bit 단위 = 기준 확인 포함), Ts 8192 (L 22)는 board의 L 칸 상한을 넘어 기준 model로만 계산 (board = 기준은 X136/X136b 1,440 요청에서 확인)
- **예측:** Q1: 1:1 J ≥ 0.99 (k 3.0, Ts마다). Q2: board 실행분은 기준과 bit 단위 일치 · 공유 page 일치. Q3: 읽기 ≤ q + L + st + 1
- **원고 (결과 전 고정):** Q1 지지 → C2 절은 ε = 0.05에서 J 0.977–0.991, ε = 0.005에서 결과를 함께 보고하고 'event가 촘촘하면 ε = 0.005'를 설계 규칙으로. 불지지 → 근본 원인 재해석 (경계 이동이 아니라면 무엇인가) 후 다시 예측
- **출력:** `results/X136c_c2_eps.md`

### X137. 재채점 (X136 J > 1 발견 뒤): event 일치도 J를 1:1 짝으로 다시 계산 (2026-12-04 10:04, 계산 전 고정)

- **원인 (발견):** X136 report의 짝 수는 한 방향 (board event 중 0.1 s 안에 streaming event가 있는 수)이라 촘촘한 event에서 J > 1 (k 4.5: 1.0175, 1.0059). X127 · X129c · X134 · X131 · X133은 min(한 방향 두 개)를 썼다. 이 값은 최대 1:1 짝 수의 상한이라 J ≤ 1이지만 부풀 수 있다 (같은 streaming event를 두 event가 나눠 가짐)
- **고침:** 1:1 짝 = 정렬된 두 목록의 greedy two-pointer (1차원 허용 오차 짝에서 최대 짝; |a − b| ≤ tol이면 짝 짓고 둘 다 넘김, 아니면 작은 쪽을 넘김). 나머지 (data, 설정, 허용 오차 1 s / 0.1 s, 판정 기준)는 원래 규칙 그대로
- **대상:** X127 (12 OBS), X129c / X134 (X129b W1, ε 0.05 / 0.005), X131 (네 종류), X133 (land, ε 0.005 mech · conf), X136 (X136b로 board 재실행)
- **예측:** Q1: 지진 계열 (허용 1 s, event 드묾: X127, X129c/X134, X131 infra · struct · land, X133)은 J가 원래 값에서 0.003 이하로 내려간다. Q2: 원래 지지된 J 판정은 모두 그대로 지지 (X127 P1, X131 acoustic/infra/struct P1 · P2, land P1, X133 M2 · C1 · C2, X134 F4). Q3: 원래 불지지 (X129c F4 0.989, X131 land P2)는 그대로 불지지
- **원고 (결과 전 고정):** 원고의 모든 J는 1:1 값으로 바꾼다. 판정이 뒤집히면 그대로 보고하고 근본 원인 · 원리 · 개선 (CLAUDE.md). 수치 차가 0.001 미만이면 원고 수치만 바꾼다
- **실행:** `host/exp2/x137.py` (원래 script를 import하고 짝 함수만 바꿔 `results/x137/`에 출력), 2 worker, 20 GB 이하

### X136b. 재확인 (X136 P4 · P5 불지지 뒤, board 재실행) (2026-12-04 10:04, 실행 전 고정)

- **근본 원인 P4:** t_dev에 시험 장비 UART 송신 (event frame, 115200 baud, firmware가 보내는 동안 기다림)이 들어 있다. k = 3.0 행은 t_dev의 대부분이 송신이다 (event 1개 ≈ 37,900 cycle 추정). 일반 원리: 장치 시간은 계산과 시험 통로를 나눠 재야 하고, 계산 cycle만 읽기 model로 예측된다. END의 t_tx (I1 6)로 뺀다
- **근본 원인 P5:** 재시작 방식의 비용은 재시작 이후 시간 × 쓰기 속도에 비례하고, 이 녹음의 파일은 3시간 이하라 절대 비율이 1 %를 넘지 못했다 (중앙값 0.73 % at 9.7 µJ). 일반 원리: 읽기 하한의 이득은 비 R = (재시작 이후 page 수 + q) / (q + L + st + 1)로 정해지고, 하루 예산 중 비율은 R × schedule 비용이다. 원고는 절대 비율이 아니라 R과 재시작 간격으로 말한다
- **같은 조회 · 설정 (X136) board 재실행, 저장 추가:** event 위치 (1:1 짝 J용), t_tx
- **예측:** P1' · P2' X136과 같음 (bit 단위, 공유 page). P3' 1:1 J ≥ 0.99 (k = 3.0, Ts마다). P4' 계산 cycle (t_dev − t_tx) = a + b·읽기 + c·시작 page 최소제곱이 모든 조회에서 ±10 % 안. P5' 비 R: 자정 재시작 ≥ 100 (모든 조회), 파일 단위 재시작 ≥ 10 (중앙값)
- **원고:** 모두 지지 → C2 절은 P1–P3 · P5' · P6과 계산 cycle을 보고; X136 P4 · P5 불지지와 원인은 원고 · supplement에 그대로 적는다
- **출력:** `results/X136b_c2_board.md`

### X136. 확인 (C2, A9 E1, FPGA 측정): 읽기가 구속인 음향 node에서 정해진 출발점이 조회마다 streaming과 같은 답을 q + L + s page로 내는가 (2026-12-04 08:57, ARGUMENT 71; board 실행 전에 고정)

- **환경:** Arty A7-100T, v4 bitstream (SRAM, flash emulator 64 page, tR 2,500 clock, 50 MHz), firmware `fw/isp_fw`에 3.6.4 dispatch 추가 (tau bits [23:20] = 시작 간격 st; UART 적재, 보드 설정 FLASH는 쓰지 않음)
- **data:** Powdermill AudioMoth (X131 acoustic, 녹음 32 kHz · 배포 44.1 kHz 파일 그대로), Recording 1 · 2 · 4의 30분 unit. 전처리 X131과 같음 (seg − 평균 → int16, 16-tap bandpass [640, 8000] Hz는 board가 한다)
- **θ (고정):** T_b = 128, T_s ∈ {512, 2048, 8192}, k = 4.5. L = L* = ⌈(T_s/P) ln 20⌉ = 1, 3, 12. m = 3, st = max(1, ⌈L/2⌉) = 1, 2, 6 (st = 1은 3.6.2 경로)
- **조회 (고정):** 녹음마다 annotation box 20개 (seed 136, box가 있는 unit에서 무작위), 창 = [begin − 0.25 s, end + 0.25 s]를 덮는 page, q ≤ 32 (긴 box는 앞 32 page). 같은 창을 한 page 늦게 자른 두 번째 요청도 보낸다
- **board 적재:** 조회마다 64 page chunk, 시작 A = c(start) − st (st의 배수라 page 번호 함수가 보존됨; 3.6.2는 A = start − L − 1)
- **지표:** M1 기준 model (fixed-point golden, page별 warm-up W(k) 정의)과 bit 단위 일치; M2 두 요청의 공유 page 답 일치; M3 fixed-point streaming (unit 전체 한 run, golden)과 조회 page의 event J (0.1 s 짝); M4 읽기 = npages + start − c(start) + history 1, t_dev; M5 조회 에너지 = 읽기 × 9.7–31 µJ, 재시작 방식 (파일 단위 = 녹음 시작부터, 자정 = 00:00부터 연속 기록 가정) 읽기 × 같은 값
- **예측:** P1: M1 100 %. P2: M2 100 %. P3: T_s마다 M3 합산 J ≥ 0.99. P4: 읽기 ≤ q + L + st (모든 조회), t_dev가 page당 cycle의 선형 model ± 10 % 안. P5: 조회 에너지 중앙값이 schedule ≤ 74 J의 0.01 %, 파일 단위 재시작 ≥ 1 %
- **원고 (결과 전 고정):** 모두 지지 → System에 C2 추가, 평가에 'Read-bound node on the FPGA' 절 (board 측정), Discussion 계산 문단을 이 측정으로 바꿈. 불지지 → 근본 원인 해석 · 원리 일반화 · 개선 뒤 새 예측으로 재확인 (CLAUDE.md)
- **출력:** `results/X136_c2_board.md`
- **변경 (2026-12-04 09:12, 첫 실행 4 조회 뒤, 정직 기록):** k = 4.5에서 첫 4 조회 (Recording 1)는 board · 기준 · streaming 모두 event 0 (streaming 기준으로 box 창의 |y| 최대가 threshold ≈ 5.6 × 평균 편차 아래) → P1–P3이 공허해진다. X131 grid의 최저 k = 3.0을 추가하고 P3은 k = 3.0에서 판정한다 (k = 4.5 행도 표에 남김). P1 · P2는 두 k 모두, P4–P6은 k와 무관. 이 4 행은 버리고 처음부터 다시 실행한다
- **추가 2 (2026-12-04 09:07, 실행 전):** P4의 선형 model = 최소제곱 t_dev = a + b·읽기 + c·시작 page 수 + d·event 수 (모든 조회 한 번에 맞춤), 모든 조회가 ±10 % 안이면 지지. P5의 에너지 범위는 보수적으로 판정: schedule은 31 µJ/page, 재시작 방식은 9.7 µJ/page. 읽기 상한에는 history 1회를 더한다 (q + L + st + 1 미만이면 ≤ q + L + st + history)
- **추가 (2026-12-04 08:58, 실행 전, 사용자 '위성 수준으로 대역폭을 맞추어야 하지 않나?'):** M6 link 몫 = 조회 답 byte (목록 8 B/event + event마다 raw 창 128 sample × 2 B, `core.nbytes` 정의) / 위성 link. 속도 2.4 kbit/s (Iridium circuit급)에서 전송 시간, 하루 몫 SBD 72 B · dial-up 4 MB 대비 비율. board UART (115200)는 시험 장비 통로이며 모델링한 link가 아니다 (답 · 읽기 · cycle은 UART 속도와 무관). P6 (예측): 조회 답 중앙값이 dial-up 하루 몫의 1 % 이하이고 2.4 kbit/s에서 60 s 이하; 같은 조회를 raw로 보내면 (q page × 4 KiB) dial-up 몫의 1 % 초과 또는 60 s 초과

### X135. 민감도 (A9 E3, 기존 curve 재분석): station별 표와 R* = 0.8, 0.9에서 고정 시작 = streaming인가 (2026-12-04 07:52; 계산 전에 고정)

- **data:** 판정에 쓴 OBS 20 station의 curve (X116b, X120, X123, X129b W1), 새 data 없음
- **방법:** station마다 GLs, D2p, R2w의 bytes at held-out R* (R* ∈ {0.8, 0.9, 0.95}; 구조는 같은 배치 다른 station에서 그 R*로 고름, X116b와 같은 규칙). 정답 수, 비율 표
- **예측:** P1: R* = 0.8, 0.9 각각에서 GLs / D2p가 두 쪽 다 닿는 station의 ≥ 90 %에서 5 % 이내. P2: GLs가 D2p가 닿는 모든 station에서 닿는다. (보고) page-local 비율의 station 범위
- **원고 (결과 전 고정):** 지지 → '19 of 20' 옆에 R* 0.8 · 0.9 결과를 한 문장으로, station별 표는 supplement (released results)로. 불지지 → R*에 따라 달라짐을 본문에 적는다
- **출력:** `results/X135_sensitivity.md`

### X134. 기전 확인 (같은 data): X129b W1의 F4 부족 (0.989)이 작은 잔차 ε = 0.005로 메워지는가 (2026-12-04 07:44, X129c · X133 결과 뒤; 계산 전에 고정)

- **배경:** X129c F4 0.9894 < 0.99 (최저 LT15 0.970). X133에서 ε = 0.005가 육상 지진 어긋남을 없앴다
- **방법:** X129c와 같은 data · θ (held-out GLs 구조, k), GLs lookback L = ⌈(T_s/P) ln 200⌉ page. streaming D2p 대비 event 일치도 J (1 s), 정답 검출
- **예측:** P1: 합산 J ≥ 0.99. P2: 모든 station J ≥ 0.95. P3: 정답 검출이 streaming과 같다
- **성격:** 결과를 본 같은 data의 기전 확인이다. 원고에는 '같은 data에서의 확인'으로만 적고 새 확인으로 세지 않는다
- **원고 (결과 전 고정):** 지지 → X129c 문단의 'we did not test ... there'를 이 결과로 바꾼다. 불지지 → 그대로 두고 한계에 'OBS 일치도 부족은 ε로 설명되지 않음'을 적는다
- **출력:** `results/X134_obs_eps.md`

### X133. 재확인 (X131 land P2 불지지 뒤): 사건이 빽빽한 운영점에서는 warm-up 잔차 ε를 작게 잡아야 한다 — 육상 지진 (HV, 새 기간) (2026-12-04 06:32, X131 결과를 본 뒤 원인 해석; 새 data를 받기 전 · 계산 전에 고정)

- **X131 land 결과:** P1 지지 (J 중앙값 0.991), P2 불지지 (설정의 85 %만 J ≥ 0.95; 최저 0.931). 어긋난 설정은 모두 T_b = 32, J < 0.95인 unit-설정의 대부분이 SBL (21일 사건 최대 26만, 하루 약 12,000). 고정 시작의 사건이 streaming보다 5–20 % 적고, 고정 시작 사건은 거의 다 짝이 있다 (m_fix ≈ n_fix)
- **원인 해석:** L* = ⌈(T_s/P) ln(1/ε)⌉은 page 통계로 시작한 상태와 streaming 상태의 처음 차이를 ε (= 0.05)배로 줄일 뿐이다. 사건이 빽빽한 운영점 (문턱 k·s가 편차 분포의 몸통에 있음)에서는 사건 수가 잡음 크기에 매우 민감해서 (탄력도가 큼) 5 % 잔차가 사건 수 차로 커진다. 원리: 필요한 ε는 운영점에서 사건 수의 잡음 크기 탄력도에 달려 있다. 빽빽한 운영점은 더 긴 warm-up (작은 ε)이 필요하고, 읽기는 ln(1/ε)에 비례해 는다
- **M (기전, X131 land data, 보고 · 판정 따로):** M1: ε = 0.05에서 unit-설정별 (1 − J)와 하루 streaming 사건 수의 Spearman ≥ 0.5. M2: 같은 data에서 ε = 0.005 (L = ⌈(T_s/P) ln 200⌉)이면 설정의 ≥ 90 %가 J ≥ 0.95
- **C (확인, 새 data):** HV 같은 6 station (SDH, UWB, RIMD, PUHI, SBL, WRM) HHZ 100 Hz, 2021-09-10부터 21일 (X131과 겹치지 않음), label ComCat reviewed 15 km, 전처리 · 설정 grid · 지표는 X131과 같다. ε = 0.005로: C1: 설정별 J (unit 합산) 중앙값 ≥ 0.99. C2: 설정의 ≥ 90 %가 J ≥ 0.95. C3: |검출률 차| 중앙값 ≤ 0.02. ε = 0.05도 같은 data에서 보고
- **원고에 주는 것 (결과 전 고정):** M2 · C1–C3 지지 → '다섯 신호 class에서 같은 event; 사건이 빽빽한 운영점은 ε = 0.005 (warm-up 1.77배)'로 적고 명제 A의 ε 선택 규칙에 넣는다. C 불지지 → 육상 지진은 사건이 드문 운영점에서만 같다고 한정해 적고, 한계에 둔다
- **출력:** `results/X133_land_eps.md`

### X129b. 확인 (X129 가능성 미달 뒤): 큰 표본을 같은 AACSE 배치의 새 station · 새 기간에서 (2026-12-04 00:36, X129 W1 가능성 미달 — station마다 정답 2개; data를 받기 전에 고정)

- **원인 (X129 W1):** Blanco는 육지에서 멀어 ComCat M ≥ 1 사건이 드물다 (21일 정답 16, station마다 2). 큰 표본에는 catalog가 촘촘한 배치가 필요하다
- **배치:** EarthScope XO (AACSE, 알래스카, 2018-05–2019-09), X120의 4 station (LA32, LA33, LA34, LT13)은 뺀다
- **창:** 2018-08-01부터 21일 (W1), 2018-08-22부터 21일 (W2), 고정. ref = X120과 같은 규칙. 수직 channel이 두 창을 덮고 각 창 fill ≥ 0.95인 OBS station을 ref에서 가까운 순으로 8개
- **방법 · 예측 · 가능성:** X129와 같다 (F1–F3, F3 bootstrap, F4 일치도는 X127 방법으로 따로; 창마다 정답 ≥ 15이고 정답 ≥ 3인 station ≥ 4)
- **출력:** `results/X129bw1_aacse2_confirm.md`, `results/X129bw2_aacse2_confirm.md`
- **X132 data 수정 (계산 전, 같은 시각):** X132의 확인 data를 Blanco에서 X129b 16 unit으로 바꾼다 (Blanco는 정답이 너무 적다). Blanco는 보고만

### X132. 확인 (X128 불지지 뒤, 새 data): 조회 형식에 맞춰 설정을 고르면 catalog 조회가 몫을 다 쓰는 고정 trigger보다 지진을 더 회수하는가 — Blanco (2026-12-04 00:35, ARGUMENT 65 원인 해석; X129 Blanco 조회 계산 전에 고정)

- **원인 가설 (ARGUMENT 65):** X128의 조회는 일일 목록용 θ를 썼고, B1은 자기 지표로 구조를 골랐다. 질의 시점 설정은 질의 형식에 맞춰 골라야 한다
- **data (확인):** X129 Blanco 8 station × 두 창 (W1, W2) = 16 unit. 개발용으로 X128의 12 station도 같은 방법으로 계산하되 보고만 한다
- **B1:** X128과 같다 (D2p, k = 3 후보, 매일 peak |z| 큰 순 9개, 구조는 같은 창의 다른 station에서 recall 평균 최대)
- **조회 (형식에 맞춘 θ):** GLs, 구조 grid × k ∈ {2, 2.5, …, 6}. 같은 창의 다른 station에서 조회 recall 평균이 최대인 (구조, k) (held-out). 질의 = 하루 최대 9개 catalog 사건, 규모 큰 순. 답 = 예상 P ± 60 s 안 첫 trigger. 조회하지 않은 정답은 분모에 넣는다. 정답 = X129와 같다 (SNR ≥ 5)
- **예측:** P1: Blanco 16 unit 합산 정답 가중 recall 조회 − B1 ≥ +0.10. P2: 두 창 각각 station 평균 조회 ≥ B1
- **결정 (결과 전 고정):** 둘 다 지지 → 원고에 '질의 형식에 맞춘 설정이면 조회가 앞선다 (새 배치에서 확인)'를 X128 뒤에 적는다. 불지지 → 조회 이득 주장을 원고에서 접고 (Gorda 같은 잡음 많은 배치에서만 보고), 한계에 적는다
- **보고:** X128 θ (일일 목록용)로 한 조회는 Blanco curves가 있을 때만; 개발 12 station 결과
- **출력:** `results/X132_lookup_tuned.md`

### X131. 확인 (범용 1단, 신호 4종): 고정 시작 warm-up이 streaming trigger와 같은 event를 내는가 — 육상 지진 · 공중음파 · 구조물 진동 · 환경 음향 (2026-12-03 22:48, 사용자 '범용이면 타겟 응용의 신호를 다 덮어야'; data를 받기 전에 고정)

- **data (tmp/me/paper/1203-datasearch-4class.md):** (1) 육상 지진 HV Kīlauea 6 station HHZ 100 Hz, 2021-08-20부터 21일; label ComCat reviewed (15 km). (2) 공중음파 3E Yasur YIF1–5 CDF 400 Hz, 2016-07-27T04:25:30–08-01T22:01; label 없음 (제3자 code 실행 필요라 쓰지 않음). (3) 구조물 진동 CI.MIK, MIKB HNZ 100 Hz, 2024-08-05부터 21일; label ComCat M ≥ 1 (50 km). (4) 환경 음향 Powdermill AudioMoth 32 kHz, Recording 1 · 2 · 4 segment를 이어 붙인 연속 3구간; label 사람 annotation box
- **전처리 (고정):** int16로 맞춘 뒤 16-tap bandpass (datapath와 같은 golden 모델). 대역: 육상 · 구조물 [2, 25] Hz; 공중음파는 40 Hz로 decimate 뒤 [0.8, 10] Hz; 음향 [640, 8000] Hz. page 2048 sample
- **설정 (label 없이 고정):** OBS와 같은 구조 grid (sample 단위 (T_b, T_s)) × k ∈ {3, 4.5, 6}. 고정 시작은 L* page warm-up (GLs). 기준 = 기록 전체 한 번의 streaming (D2p). page-local (R2w)은 보고만
- **지표:** X127과 같은 event 일치도 J (1 s, 음향은 0.1 s 안 짝), class별로 unit 합산. label 있는 class는 같은 설정에서 정답 검출률 차 (정답: 지진은 SNR ≥ 5 · 창 [P − 3 s, S + 10 s], 음향은 annotation box와 겹침)
- **예측:** P1: 각 class에서 설정별 J (unit 합산)의 중앙값 ≥ 0.99. P2: 각 class에서 설정의 ≥ 90 %가 J ≥ 0.95. P3: label 있는 세 class에서 설정별 |검출률 차|의 중앙값 ≤ 0.02
- **원고에 주는 것 (결과 전 고정):** 네 class 모두 P1 · P2 지지 → '현장 재귀 trigger의 재실행이 원격 현장 node의 신호 다섯 종류 (해저 지진 포함)에서 streaming과 같은 event를 낸다'고 적는다. 어긋난 class → 그 class를 범위에서 빼지 않고, 원인 (배경 변화 속도 대비 warm-up 길이, sample rate 대비 시정수)을 해석해 원리로 적고 새 예측으로 다시 확인한다
- **한계 (미리 적음):** 구조물 station은 건물 (상시 전원)이다; 음향은 6.4 h, 새소리만; 공중음파는 label 없음
- **출력:** `results/X131_four_classes.md`

### X128. 재확인 (A8 리뷰 N1): SBD 몫을 다 쓰는 고정 trigger와 비교해도 catalog 조회가 지진을 더 회수하는가 (2026-12-03 22:38, A8 N1 'θ0는 몫의 5–20 %만 쓴다'; 계산 전에 고정)

- **data:** OBS 12 station (X116b, X120, X123), 21일씩, 같은 적재 · filter · 정답 (SNR ≥ 5, 창 [a, b))
- **공정한 고정 trigger B1 (몫을 다 씀):** streaming D2p, k = 3으로 후보를 만들고 매일 후보 peak |z|가 큰 순으로 9개를 보낸다. 구조 (T_b, T_s)는 같은 배치 다른 station에서 이 목록의 정답 recall 평균이 가장 큰 것 (held-out)
- **조회:** 하루 최대 9개 (SBD 몫). ComCat M ≥ 1, 거리 안 사건을 규모 큰 순으로 하루 9개까지. 창 = 예상 P ± 60 s를 덮는 page, 답 = 창 안 첫 trigger (GLs, X124의 held-out θ). 정답 창 안이면 회수. 조회하지 않은 정답도 분모에 넣는다
- **예측:** P1: 정답 가중 recall (12 station 합산) 조회 − B1 ≥ +0.10. P2: 세 배치 각각에서 station 평균 조회 ≥ B1
- **결정 (결과 전 고정):** 둘 다 지지 → 원고의 θ0 비교를 B1로 바꿔 적는다. P1 불지지 → abstract · 결론에서 '조회가 3배 회수' 문장을 빼고, 몫을 다 쓰는 고정 trigger가 비슷하게 회수한다고 적는다
- **보고:** 조회 D2p 시작 (streaming), θ0 (기존)
- **출력:** `results/X128_fair_lookup.md`

### X129. 확인 (A8 리뷰 N3): 네 번째 OBS 배치, 큰 표본 (Blanco X9, 8 station × 42일) (2026-12-03 22:38, A8 N3 '표본 · CI'; data를 받기 전에 고정)

- **배치:** EarthScope X9 (Blanco, 2012-09–2013-10, OBS 54대, 고도 < −100 m). 기존 세 배치와 겹치지 않는다
- **창:** 2013-03-01부터 21일 (W1), 2013-03-22부터 21일 (W2). 배치 기간 가운데 달 첫날부터, 고정. ref = 150 km 안에 다른 OBS가 가장 많은 OBS. 수직 channel (HHZ > BHZ > EHZ)이 두 창을 다 덮고 각 창 fill ≥ 0.95인 station을 ref에서 가까운 순으로 8개
- **방법:** X123과 같다 (정답 ComCat M ≥ 1, 230 km, SNR ≥ 5; held-out은 같은 창의 다른 7 station). 창마다 따로 판정하고 합친다
- **예측 (X123과 같은 F1–F3, 16 unit):** F1: D2p (c) 중앙값 ≤ 1 %. F2: D2p가 recall 0.95에 닿는 모든 unit에서 GLs도 닿고 GLs / D2p (a) 기하평균 ≤ 1.05. F3: (b) GLs − D2p 평균 ≥ −0.02, 정답 사건 단위 bootstrap 95 % CI (2,000회) 하한 ≥ −0.05. 추가 F4: X127 방식 같은 θ event 일치도 합산 ≥ 0.99
- **가능성:** 창마다 정답 ≥ 15이고 정답 ≥ 3인 station ≥ 4. 아니면 그 창은 판정하지 않음
- **page-local:** 보고만
- **출력:** `results/X129_blanco_confirm.md`

### X130. 비교 기준 (A8 리뷰 보완): 원시 기록을 무손실 압축만 해서 보내면 link에 실리는가 (2026-12-03 22:38; 계산 전에 고정)

- **data:** OBS 12 station의 저장 표본 (16 bit, 50 Hz 수직 channel) 21일. 다성분 (수평 2 + 압력) 크기는 station마다 3일만 받아 잰다
- **압축:** FLAC level 8 (16 bit mono), xz -9 (16 bit little-endian), miniSEED Steim2 (EarthScope가 준 파일 크기). 하루 단위
- **지표:** 하루 압축 크기 (최소 방법), Iridium SBD 몫 (72 B/day) · dial-up 몫 (4 MB/day) 대비 배수, 하루 중 몫에 실리는 시간
- **예측:** P1: 수직 channel 하나는 12 station 중 ≥ 8곳에서 dial-up 몫 (4 MB/day) 안에 든다. P2: 4성분 합은 잰 모든 station에서 dial-up 몫을 넘는다. P3: SBD 몫은 모든 station에서 하루 압축 기록의 0.01 % 미만이다
- **원고에 주는 것 (결과 전 고정):** 결과를 'Does the list fit the link?' 절에 그대로 넣는다. P1 지지 → dial-up OBS에서는 수직 channel 원시 기록을 압축해 보낼 수 있다고 인정하고, 선택이 필요한 경우를 다성분 · SBD · float로 한정해 적는다
- **출력:** `results/X130_compression.md`

### X127. 재확인 (A8 리뷰 N2): 같은 θ에서 고정 시작 warm-up의 event가 streaming trigger의 event와 같은가 (2026-12-03 22:04, 가상 리뷰 A8 N2 '"streaming-accurate"를 직접 보여라'; 계산 전에 고정)

- **목적:** 지금까지는 둘을 각자의 최적 θ에서 byte로만 비교했다. 같은 θ (구조, k)에서 event 단위로 같은지 직접 잰다. 하루 단위 재시작 (epoch restart, 매일 0시 page 통계로 새로 시작, warm-up 없음)을 단순 기준으로 같이 잰다
- **data:** OBS 12 station (X116b 4, X120 4, X123 4), 21일씩. X124와 같은 적재 · 16-tap filter
- **θ:** station마다 X124와 같은 θ (같은 배치 다른 station에서 고른 GLs 구조와 k). 세 방법 (streaming D2p = 기록 전체를 한 번에, 고정 시작 GLs, 하루 재시작)에 같은 (T_b, T_s, k)
- **지표:** streaming event를 기준으로, 1 s (50 sample) 안에 짝이 있는 event의 비율 (재현율 r, 정밀도 p), 일치도 J = 짝 수 / (합집합 수). 정답 지진 (SNR ≥ 5, X116b · X120 · X123와 같은 정의) 검출률을 방법마다 같은 θ에서. 첫 L* page (warm-up 불가)는 제외
- **예측:** P1: 고정 시작의 J ≥ 0.99 (전체 합산) 그리고 모든 station에서 J ≥ 0.95. P2: 정답 검출률 차 (고정 시작 − streaming)가 모든 station에서 |차| ≤ 0.02. P3 (보고): 하루 재시작의 J와 정답 검출률 차
- **판정이 원고에 주는 것 (결과 전 고정):** P1 · P2 지지 → 원고의 'streaming-accurate'를 '같은 θ에서 event의 J, 정답 검출률 차'로 직접 적는다. 불지지 → 그 문구를 원고에서 빼고 byte 비교 (S1)만 남기며, 어긋난 station의 원인 (warm-up 길이, 상태 차의 크기)을 해석한다
- **출력:** `results/X127_event_agreement.md`

### X125. 판정 (문제 A): 8 kB/h 상한에서 저장 후보를 순위 · 검토 되먹임으로 고르면 현행 시간 순 전송이 놓친 참고래 시간 presence를 되찾는가 (2026-12-03 19:01, ARGUMENT 58 · 59; 후보 계산 전에 고정)

- **data:** 개발 = DCLDE 2013 NOPP6 CH10 7일 (`host/realdata/narw2013`, 168시간). 확인 = NEFSC 6개 배치 각 1일 (`host/realdata/narw_nefsc`, X67과 같은 파일 · label). 판정은 확인 data만으로 한다. 개발 data는 아래 τ와 N을 정하는 데만 쓰고 결과는 보고만 한다
- **정답:** label `Species = RIWH`, `Detection_Confidence = Detected`. 시간 h가 presence = 그 시간에 Detected upcall이 1개 이상. Possibly_Detected만 있는 시간은 채점에서 뺀다
- **후보 검출기 (고정, spectrogram correlation, Mellinger · Clark 방식):** 2 kHz, Hann 256 sample, hop 64 (32 ms); 50–300 Hz bin만; 주파수 bin마다 지난 60 s의 중앙값을 빼고 (배경 제거) 음수는 0; kernel = 1.0 s 동안 80 → 160 Hz로 선형 상승하는 띠 (중심 ±15 Hz는 +1, 바깥 ±15–45 Hz는 −1/2로 합 0); 점수 = kernel과의 상관; 후보 = 2 s 안 국소 최대 중 점수 ≥ τ. 후보 item이 참 = 후보 시각이 어떤 Detected label의 [start − 1 s, end + 1 s] 안
- **τ (개발 data에서):** 상한 없이 모든 후보를 받으면 시간 presence recall ≥ 0.95가 되는 가장 큰 τ. 확인 data에 그대로 쓴다
- **link:** session 2시간마다 (0, 2, 4 … 시). session마다 item N개. **N (개발 data에서):** F가 전체 후보의 20 %를 보내는 가장 작은 N (Baumgartner 2019 p7). 확인 data에 그대로 쓴다 (장치 설정). 민감도: N/2, 2N 보고
- **정책 (ARGUMENT 58.3):** F, R1, D, S0, S. 지연 상한 24시간 (그보다 늦게 확인된 시간은 미확인). S의 되먹임은 검토 주기 T_r마다: T_r = 2 h (주), 24 h (현행 analyst, 0시 검토). 검토는 완벽 (참 item이면 확인). 확인 data의 각 1일 파일은 앞뒤가 없으므로 그 날 마지막 시간까지 보낸 뒤 24시간 동안 session을 더 연다 (기록은 node에 남아 있음); F · R1은 이 연장의 영향이 없다
- **지표:** cap-attributable recall = (상한 없이 참 후보가 있는 presence 시간 중 24시간 안 확인된 비율). 부: label 기준 recall (presence 시간 전체 중 확인 비율), 확인 지연 중앙값. 확인 data 6일의 시간을 모아 (pooled) 계산하고, 날마다 값도 표에
- **판정 (미리 적음):**
  - G (관문, 현장 실패 재현): F의 cap-attributable 놓침 (1 − recall) ≥ 0.05. 아니면 '우리 data에서 상한이 presence를 잃게 하지 않는다'로 보고하고 P1–P3은 판정하지 않는다 (문제 A의 참고래 근거가 우리 설정에서 재현되지 않음)
  - P1 (주): S (T_r = 2 h)의 놓침 ≤ 0.5 × F의 놓침
  - P2: S (T_r = 2 h) recall ≥ R1 recall (차이 보고; 같으면 저장의 몫 없음으로 해석)
  - P3: S (T_r = 24 h) recall ≥ F recall
  - 보고: D, S0의 값 (어느 요소가 몫을 내는지), N/2 · 2N 민감도
- **해석 한계:** 완벽한 검토 가정; 후보 검출기는 LFDCS가 아님 (점수 순서가 다를 수 있음); 확인 data는 6일; item 크기를 정하지 않고 N으로 맞춤 (현장 20 %에 맞춘 것이지 byte 단위 재현이 아님)
- **출력:** `results/X125_narw_retrieval.md`, `results/X125_rows.jsonl`

### X126. 재확인 (X125 뒤, 새 data · 큰 표본): Cape Cod Bay 2019 참고래, 녹음기 5대 × 15일 (2026-12-03 19:57, X125 한계 '확인 data의 상한 탓 놓침 6시간'; waveform을 받기 전에 고정)

- **data:** DCLDE 2027 공개본 'Array Monitoring of NARW in Cape Cod Bay' (MARU 5대, 2 kHz, 2019-02-17 – 06-12, 5-channel 15분 FLAC; `noaa-passive-bioacoustic/dclde/2027/`). 날짜는 waveform · label을 보기 전에 달력으로만 고른다: 2019-02-18부터 8일 간격 15일 (02-18, 02-26, 03-06, 03-14, 03-22, 03-30, 04-07, 04-15, 04-23, 05-01, 05-09, 05-17, 05-25, 06-02, 06-10). 각 날짜 d와 다음날 d+1을 받는다 (d+1은 상한 경쟁과 24시간 지연을 위해서만; 채점은 d의 시간만). channel 5개를 각각 별도 node로 본다 (node = channel × 날짜, 75 node-day)
- **검토자 (reviewer):** 공개 label은 사람 label이 아니라 CNN 검출기 (Koogu) 출력이다. 이것을 뭍의 검토자로 쓴다: item이 '참' = 같은 channel의 score ≥ 0.75 selection의 [begin − 1 s, end + 1 s] 안 (0.75는 논문이 고른 threshold, precision 0.857; Garcia et al. 2025 ESR 56:101). 그래서 이 시험의 지표는 **같은 검토자 기준의 상대 지표** (상한 없을 때 확인되는 시간 중 상한에서 확인되는 비율)이고, 사람 기준 presence recall은 재지 않는다
- **고정값 (X125에서 가져옴, 다시 맞추지 않음):** 후보 검출기와 τ = 347.13, session 2시간, N = 24 item/session (민감도 N/2, 2N), 정책 F, R1, D, S0, S (T_r = 2 h), S (T_r = 24 h), 지연 상한 24시간. session은 d 00:00 UTC부터 d+1 끝까지; d+1 후보도 같은 예산을 두고 경쟁한다
- **지표:** cap-attributable recall (X125와 같음), node-day를 모아 계산. 추가 보고: node-day별 F와 S의 차이 분포, 하루 후보 수
- **판정 (미리 적음):**
  - 실행 가능 조건: F의 상한 탓 놓침 시간 (pooled) ≥ 30. 아니면 'not feasible'로 보고하고 판정 안 함
  - G: F 놓침 ≥ 0.05
  - P1: S (T_r = 2 h) 놓침 ≤ 0.5 × F 놓침
  - P2: S (T_r = 2 h) recall ≥ R1 recall
  - P3: S (T_r = 24 h) recall ≥ F recall
  - P4 (새): node-day 중 S < F인 비율 ≤ 10 % (S가 드물게라도 F보다 나쁜 경우가 있는지)
- **해석 한계:** 검토자 = CNN (사람 아님); 5대가 같은 만 안 (수 km–십수 km)에 있어 node가 서로 독립은 아님; 후보 검출기와 τ는 DCLDE 2013 (2009, 다른 장비 이득)에서 정함 — 그대로 두는 것이 '배치 전 고정 설정'의 조건이다
- **출력:** `results/X126_ccb_retrieval.md`, `results/X126_rows.jsonl`

### X70. 탐색: data 사이에서 page-local 손실 크기를 정하는 변수 (2026-12-01 05시, SM10 · SM11 뒤; 계산 전에 고정; **탐색 (판정 없음)**)

- **질문:** 원리의 사전 예측이 4개 자연 data 중 2개에서 틀렸다. 손실 크기 (page-local − D2p)와 함께 움직이는 변수는 무엇인가
- **unit:** BirdVox X55 6 unit, 참고래 X67 10 unit (GA2016 제외), 대왕고래 casey2014 1 unit, fin whale X68 6일 (대조). 새 run 없이 저장된 curve와 label만 쓴다
- **손실:** unit마다 in-sample 예산 10배 최고 recall의 차 (page-local − D2p; SM8과 같은 oracle, 모든 검출기에 같음)
- **변수 (미리 정의, 가설 방향):** (1) D2p recall (낮을수록 손실 큼), (2) 기울기 = D2p recall(20배) − recall(5배) (클수록 손실 큼), (3) D2p precision (낮을수록 손실 큼), (4) n = 채점 event 수 / 채점 page 수 (작을수록 손실 큼), (5) r = label 길이 중앙값 / page 길이 (1 근처일수록 손실 큼; label에 끝 시각이 있는 data만: 참고래, 대왕고래, fin)
- **보고:** 각 변수와 손실의 Spearman 상관 (unit 전체, 그리고 data별 평균 4점), unit 표. 판정 없음, 12월 확인 실험의 예측 조건 후보를 고르는 데만 쓴다
- **출력:** `results/X70_loss_predictors.md`

### X71. 자연 data byte로 node 에너지: BirdVox, 검출 call당 에너지 (2026-12-01 05시, J4 · J5 시스템 리뷰 "에너지 순위가 설계 signal byte로만" 뒤; 계산 전에 고정; **분석 (판정 없음)**)

- **byte와 recall:** BirdVox 두 표본 (X55, X62), 검출기 page-local (R2w), 거꾸로 시작 (X55는 RBh, X62는 없음), L = 1, L = 2 (slot), stateful (D2p를 수렴까지 읽기, X64의 SE33 읽기 수). unit마다 R1b 선택 (예산 10배)의 held-out recall과 실현 rho, byte 비율 = rho × ideal byte / raw byte
- **에너지:** X64 식과 parameter 그대로 (`x64.per_query`, protocol overhead를 넣은 radio 4종, ASIC datapath 1.19 µJ/page). workload: 한 page 질의, 64 page scan
- **보고:** 요청 page당 에너지와 검출 call당 에너지 = page당 에너지 / (recall × page당 call 수), unit 평균 (기하평균), 최저 에너지 option. 설계 signal 순위 (X64)와 비교
- **출력:** `results/X71_energy_birdvox.md`

### X73. ASIC 면적 · leakage 추정: 공개 sky130 library로 datapath 합성 (2026-12-01 05시, J4 · J5 시스템 리뷰 "ASIC 추정이 연산 수 추정뿐" 뒤; 합성 전에 고정; **분석 (판정 없음)**)

- **방법:** `isp_accel.v` (현재 RTL, 고치지 않음; scratchpad 복사본에서 `ISP_RM_SLOTS`만 1 또는 3으로)를 yosys로 합성한다: `synth -top isp_accel; dfflibmap -liberty L; abc -liberty L; stat -liberty L`. L = SkyWater sky130_fd_sc_hd tt_025C_1v80 (공개 PDK, 130 nm). page buffer (4 KB 메모리 배열)는 SRAM macro로 둘 것이므로 blackbox로 빼고 따로 적는다
- **보고:** variant별 cell 면적 (µm²), flip-flop 수, cell 수, library의 cell leakage 합 (정적 전력의 상한 쪽 추정), slot 2개가 더하는 면적 비율. 동적 전력은 활동 simulation이 없어 내지 않는다 (한계로 적음). 130 nm 결과이며 45 nm 연산 에너지 추정 (X64)과는 다른 공정임을 적는다
- **출력:** `results/X73_asic_area.md`

### X72. 확인 실험 (예측 시험): 남극 대왕고래 다른 site 5곳, unit 안 시간 분할 선택 (2026-12-01 05시, SM10 · X70 뒤; audio를 받기 전에 고정; **확인용 (판정 있음)**)

- **배경:** 원리는 ABZ call에서 손실을 예측했지만 casey2014 smoke에서 손실이 없었다 (SM10). 그 site만의 예외인지 ABZ 일반인지 가른다
- **unit (5개, SM10과 겹치지 않음):** BioDCASE 2025 Task 2의 kerguelen2014, kerguelen2015, casey2017, ballenyislands2015, maudrise2014 (해역 · 연도 · 장비가 다른 자율 계류 녹음기). HTTP range로 해당 member만 받는다 (2.9 GB; 누적 9.7 GB)
- **pipeline:** SM10과 같다 (250 Hz, `firwin(16, [20, 30], fs=250)`, bma · bmb · bmz, truth = 중앙 시각, ±2,048, page 16부터, 검출기 D2, D2p, R2w, G1, G2, RB, Sp). file마다 64 page 구간 전부
- **지표:** unit 안 시간 분할 2-fold (X67c와 같은 정의: 시각 순 file의 앞 · 뒤 절반, 한 절반에서 예산 10배 최고 recall 설정을 골라 다른 절반을 재고 평균). 한 절반의 call이 10개 미만이거나 예산을 맞추는 설정이 없는 unit은 뺀다
- **판정 (미리 적음):** R2w − D2p의 95 % t 구간 상한 < 0이고 5 unit 모두 음수 (부호 뒤집기 p = 0.0625, 5 unit에서 가능한 최소)이면 "ABZ에서도 손실 (원리 예측 맞음)"; 하한 > −0.03이면 "ABZ에서 손실 없음 (원리 예측 틀림, casey2014와 같음)"; 그 밖은 결론 없음. 보고: G1, G2, RB, Sp − D2p, unit별 기울기 (X70 변수)
- **출력:** `results/X72_abz_sites.md`

### X74. BirdVox page의 full-SoC RTL 검증 (2026-12-01 08시, J5 · J6 "검증 trial의 88 %가 ECG, BirdVox page 없음" 뒤; 실행 전에 고정; **검증 (판정 있음)**)

- **trial:** BirdVox X55 구간 중 unit마다 annotation이 가장 많은 구간 하나 (6 trial), 처음 63 page를 flash image에 (X28과 같은 방법, 같은 front-end h). knob은 X28처럼 순환 (Tb 32 / 128 / 512, Ts 512 / 2,048 / 8,192, k 2.5 / 4 / 5.5)
- **mode:** RUNNING L = 0, lookback L = 1, L = 2 (`hw/sw/build/rm_check_flash.hex`, X28 · X38 · X51과 같은 program), 거꾸로 시작 (REV)
- **판정 (미리 적음):** (1) 전체 요청의 event가 golden (`golden.detect_fast`)과 같다 (bit-exact trial 수), (2) page마다 그 page만 요청한 답 = 전체 요청의 그 page. 모든 trial · mode에서 둘 다 성립하면 "BirdVox에서도 bit-exact"
- **simulator:** `hw/sim/verilator/build.sh`의 tb_soc_console target과 같은 option으로 scratchpad에 build (`-j 2`)
- **출력:** `results/X74_rtl_birdvox.md`

### SM12. smoke (12월 확인 실험의 실행 가능성): DCLDE 2018 HARP WAT-OC_01 참고래 upcall (2026-12-01 08시, 12월 후보 조사 뒤; audio를 받기 전에 고정)

- **목적:** 12월 확인 실험 후보 16 unit 중 9개가 HARP LF (2 kHz)다. 진폭 검출기가 이런 data에서 실행 가능한지 (D2p recall ≥ 0.3) 미리 본다. 이 unit은 smoke에 썼으므로 12월 확인 실험에서 빼고 예비 DCPP-A_01로 채운다
- **data:** `noaa-passive-bioacoustic/dclde/2018/audio/dclde_2018_wat-oc_01_*_lf/` file 2개 (0.28 GB, 누적 9.98 GB), label `WAT_OC_LF_full.csv` (header 없음: project, site, species, 시작, 끝, 품질; Eg 행 전부, truth = (시작 + 끝) / 2). 시각은 UTC로 보고 file 시작은 이름에서. label이 file 구간 밖이면 수를 보고
- **pipeline:** 2 kHz를 `resample_poly(x, 1, 2)`로 1 kHz (page 2.048 s), front-end `firwin(16, [50, 250], fs=1000)` (같은 양자화), match · 병합 ±2,048 sample, page 16부터, 검출기 D2, D2p, R2w, G1, G2, RB, Sp, 64 page 구간 전부
- **지표 (smoke, in-sample):** 예산 10배 안의 최고 recall
- **go/no-go (미리 적음):** D2p ≥ 0.3이면 "HARP LF에서 실행 가능 (go)"; 아니면 no-go이고 12월 후보에서 HARP unit의 실행 가능성을 다시 본다. page-local − D2p는 보고만
- **출력:** `results/smoke/SM12_watoc.md`

### X75. 독립 확인 실험: 새 battery 녹음기 16 unit, unit 안 시간 분할 선택 (2026-12-01 10시, 사용자 download 승인 뒤; audio를 받기 전에 고정; **확인용 (판정 있음, 1차 가설 하나)**)

- **배경:** page-local 손실은 BirdVox에서만 확인됐고, 독립 녹음 시험 (X67 · X67b 판정 불가, X67c · X72 결론 없음)은 지표 결함과 검정력 부족으로 결론을 못 냈다. 12/1 측정값 (unit별 차의 SD 0.06–0.09)으로 계산하면 효과 0.07, SD 0.08, 양측 α = 0.05, 검정력 90 %에 독립 unit 16개가 필요하다 (`tmp/me/paper/1202-confirmatory-protocol.md` §2)
- **unit (16개, 녹음기 serial × 배치가 다르면 다른 unit; 앞선 시험과 겹치지 않음):**
  - DCLDE 2018 HARP (NW Atlantic, `Bm`, 2 kHz): WAT-BP_01, WAT-HZ_01, HAT-A_02, HAT-A_03
  - DCLDE 2015 HARP (SoCal, `Bm` D call만, 2 / 3.2 kHz): CINMS-B_18, CINMS-B_19, DCPP-A_01, DCPP-A_02, DCPP-C_01
  - SanctSound SoundTrap ST500 `bluewhale_manual` (B call, 48 kHz): CI03_04, MB01_02, CI01_05
  - SanctSound ST500 `atlanticcod` (grunt, 48 kHz): SB01_01, SB01_12
  - BioDCASE 2025 Task 2 (ABZ, 250 Hz): greenwich2015, kerguelen2005
  - file 목록은 `tmp/me/paper/1202-dec-data-candidates.md` §4 그대로 (WAT-OC_01은 SM12에 썼으므로 빼고 DCPP-A_01을 넣음). audio 12.68 GB (누적 22.66 GB, 사용자 승인 12/1). 예비 (OC02_02, SB01_06)는 따로 승인을 받을 때만 쓴다
- **label (truth 시각):** DCLDE (header 없음: project, site, species, 시작, 끝, 품질): 2015는 eval · seasonal dev CSV, 2018은 `*_LF_full` · `*_LF_dev` CSV의 합집합에서 (시작, 끝)이 같은 행을 하나로, species `Bm` 행 전부 (good · poor 모두), truth = (시작 + 끝) / 2. SanctSound blue: `ISOStartTime` + 5 s (끝 시각이 없음). cod: 시작 + max(0, 끝 − 시작) / 2. BioDCASE: SM10과 같음 (bma, bmb, bmz, 중앙). 모든 시각은 UTC, file 시작은 이름에서. 각 unit의 label 중 file 구간 안에 든 수를 보고한다
- **pipeline:** `ffmpeg`로 decode하고 `aresample=resampler=soxr`로 작업 rate f_w까지 낮춰 int16으로 저장한 뒤 원본을 지운다 (BioDCASE는 SM10의 `read`, 250 Hz 그대로). f_w와 front-end (`firwin(16, band, fs=f_w)`, 같은 양자화):
  - HARP blue: 500 Hz, [20, 100] Hz (page 4.10 s)
  - SanctSound B call: 250 Hz, [15, 60] Hz (page 8.19 s)
  - cod: 2 kHz, [50, 400] Hz (page 1.02 s)
  - ABZ: 250 Hz, [20, 30] Hz (SM10 · X72와 같음)
  - 나머지는 SM8과 같다: 64 page 구간 (file 안에서 겹치지 않게 전부), 채점은 page 16부터, match · 병합 ±2,048 sample, 검출기 D2, D2p, R2w, G1, G2, RB, Sp, 같은 grid
- **지표:** unit 안 시간 분할 2-fold. unit의 64 page 구간을 시각 순으로 놓고 앞 ⌊n/2⌋개가 A, 나머지가 B. A에서 예산 10배 안의 최고 recall 설정 (동률이면 byte가 작은 것)을 골라 B에서 recall을 재고, 반대로도 해서 평균한다 (X67c · X72와 같은 정의)
- **포함 규칙 (미리 적음):** (i) 한 절반의 채점 call이 10개 미만이면 뺀다, (ii) 어느 fold에서든 예산을 맞추는 설정이 없으면 뺀다, (iii) 실행 가능성: D2p held-out recall (두 fold 평균) < 0.3이면 1차 분석에서 뺀다. 뺀 unit 수와 이유를 보고한다
- **1차 판정 (미리 적음):** d_u = R2w − D2p. 포함 unit의 d_u 평균의 95 % t 구간 상한 < 0이고 정확한 부호 뒤집기 p ≤ 0.05이면 **"독립 녹음에서 page-local 손실 재현"**; 하한 > −0.03이면 **"독립 녹음에서 손실 없음"**; 그 밖은 **"결론 없음"**. 포함 unit이 8개 미만이면 판정하지 않고 "검정력 부족"으로 적는다
- **민감도 (판정 바꾸지 않음):** (a) site 묶음: 같은 site의 unit (CINMS-B 18 · 19, DCPP-A 01 · 02, HAT-A 02 · 03, SB01 01 · 12)을 평균해 하나로 놓고 같은 계산, (b) label 구간: unit의 첫 label부터 마지막 label까지와 겹치는 구간만으로 같은 계산, (c) data 종류별 평균 (HARP, SanctSound blue, cod, ABZ)
- **2차 (보고, 판정 없음; G2만 동등 판정):** G1, G2, RB, Sp, D2 − D2p의 평균 · 95 % t · 부호 뒤집기 p. G2 − D2p의 95 % 구간이 ±0.05 안이면 "lookback L = 2 동등", 아니면 "동등 보이지 않음" (관측 SD로 ±0.05에 필요한 unit 수를 함께 보고)
- **예측 조건 (X70 후보, 미리 적음):** unit별 d_u와 (a) D2p recall 기울기 (unit 전체 합에서 예산 20배 최고 recall − 5배 최고 recall), (b) event 밀도 (채점 call / 채점 page), (c) label 길이 중앙값 / page 길이 (SanctSound blue는 끝 시각이 없어 (c)에서 뺀다)의 Spearman 상관. 가설 방향: (a) 기울기가 클수록, (b) 밀도가 작을수록 손실이 크다 (d_u가 더 음수). |ρ| ≥ 0.4, p ≤ 0.05, 방향이 맞으면 "조건 지지"
- **실행:** worker 2개, 구간마다 결과를 (unit, 절반, label 구간 여부, 검출기, 구조, knob)별 합으로 모은다. smoke SM13이 go일 때만 전체를 돌린다
- **출력:** `results/X75_confirmatory.md`, 합 `results/X75_sums.csv.gz`, unit 표 `results/X75_units.csv`

### SM13. smoke (X75 전에): SoundTrap 48 kHz pipeline, MB01_02 (B call)와 SB01_01 (cod) (2026-12-01 10시, X75와 함께 고정; audio를 받기 전에)

- **목적:** X75 unit 중 형식이 처음인 SoundTrap ST500 48 kHz file (decode, soxr 변환, 이름의 시각, onset만 있는 label)이 제대로 도는지 본다. HARP와 BioDCASE는 SM12 · X72에서 같은 경로를 이미 썼다
- **계산:** X75 pipeline 그대로 두 unit을 만들고, **D2p만** 돌려 held-out recall (실행 가능성)을 잰다. page-local과 다른 검출기는 계산하지 않는다. 그래서 두 unit은 X75에 그대로 남는다 (1차 결과에 쓰이는 차는 보지 않음)
- **go/no-go (미리 적음):** 두 unit 모두 (i) decode가 되고 file 길이가 이름의 다음 file 시작과 모순되지 않으며, (ii) 후보 조사의 call 수 (MB01_02 122, SB01_01 84)의 95 % 이상이 file 구간 안에 들고, (iii) 두 절반 모두 call ≥ 10이면 **GO**. 아니면 no-go: 원인을 고친 뒤 (CHANGELOG에 적음) SM13을 다시 돈다. D2p recall은 보고만 한다 (0.3 미만이면 X75 포함 규칙 (iii)으로 빠짐)
- **출력:** `results/smoke/SM13_soundtrap.md`

### SM14. smoke (X76 전에, 실행 가능성): Hainan gibbon C와 fin whale CINMS-C 20C (2026-12-01 12시, X75 판정 안 함 뒤; 사용자 승인 "smoke 뒤 자동 진행", 최대 4.55 GB; audio를 받기 전에 고정)

- **목적:** X76에 처음 넣는 두 종류 (gibbon, HARP fin)에서 진폭 검출기가 실행 가능한지 종류마다 go/no-go를 정한다. 대구는 X75에서 두 unit 모두 실행 가능했으므로 smoke 없이 X76에 넣는다
- **data:** gibbon: Zenodo 3991714 `Train.zip`의 `HGSM3C_0+1_20160501_051500.wav` 앞 2 h (deflate member를 앞에서부터 range로 받아 그만큼만 푼다), label `g_HGSM3C_0+1_20160501_051500.data` (file 시작부터의 초; Start, End). fin: Zenodo 4661495 zip의 `CINMS20C_d07_130226_125845.d100.x.flac` (0.096 GB), Raven `*.selections.txt`의 `Species Code = Bp` 행 (File Offset (s), 길이 = End − Begin). 후보 조사: `tmp/me/paper/1201-x76-candidates.md`
- **pipeline (X76과 같음):** gibbon: 9.6 kHz stereo의 channel 0, soxr로 4.8 kHz, `firwin(16, [500, 2000], fs=4800)` (page 0.427 s). fin: soxr로 125 Hz, `firwin(16, [15, 30], fs=125)` (SM9와 같음, page 16.4 s). truth = (시작 + 끝) / 2. window: gibbon은 file 시작부터 고정 시간 (unit 표), fin은 그 file의 첫 Bp label 시작부터 마지막 Bp label 끝까지. 나머지 (64 page 구간, page 16부터 채점, ±2,048, 같은 grid, 시간 분할 2-fold)는 X75와 같다
- **계산:** D2p만 (page-local과 다른 검출기는 계산하지 않음 → 두 unit은 X76에 남음)
- **go/no-go (종류마다, 미리 적음):** (i) window 안 label 수가 후보 조사 값 (gibbon C 99, fin 20C의 label span 전체 489)의 95 % 이상, (ii) 두 절반 모두 call ≥ 10, (iii) D2p held-out recall ≥ 0.3 (두 fold 평균, 예산 10배 설정이 두 fold 모두에 있어야 함). 셋 다 맞으면 그 종류는 **GO → X76에 넣는다**; 아니면 no-go → 그 종류의 나머지 unit은 받지 않는다
- **출력:** `results/smoke/SM14_gibbon_fin.md`

### X76. 독립 확인 실험 2: 실행 가능한 종류의 새 unit (2026-12-01 12시, X75 판정 안 함 뒤; audio를 받기 전에 고정; **확인용 (판정 있음, 1차 가설 하나)**)

- **배경:** X75는 16 unit 중 7개만 실행 가능해 판정하지 못했다 (HARP blue whale 2/9). X76은 실행 가능했던 종류와 가까운 종류의 새 unit만 쓰고, **X76만으로** 판정한다 (X75의 7 unit과 합치지 않음; 합친 값은 기술로만 보고)
- **unit (최대 12개, 앞선 시험과 겹치지 않음; 받을 file은 후보 조사 §1 그대로):**
  - 대구 (SanctSound ST300, 48 kHz → 2 kHz, X75 cod와 같은 pipeline · label 규칙): SB01_06 (file 2개), SB01_07 (file 2개). 항상 포함
  - Hainan gibbon (Song Meter SM3, `Train.zip`, 앞 W 시간): B (`20160305_060000`, 4 h), BD (`20160401_053700`, 4 h), AC (`20160309_055600`, 4 h), SOL (`20160405_053400`, 4 h), D (`20160429_051600`, 6 h), C (`20160501_051500`, 2 h). SM14 gibbon GO일 때만
  - fin whale 20 Hz (HARP, Zenodo 4661495, label span window): CINMS16C (`CINMS1$_disk04_110603_183500`), CINMS17C (`CINMS17C_d03_111211_113845`), CINMS20C, CINMS23C (`CINMS23C_d05_140224_064307`). SM14 fin GO일 때만
- **pipeline · 지표 · 포함 규칙 · 1차 판정 (미리 적음):** X75와 같다. d_u = R2w − D2p, 포함 unit의 95 % t 상한 < 0이고 정확한 부호 뒤집기 p ≤ 0.05이면 "독립 녹음에서 page-local 손실 재현", 하한 > −0.03이면 "손실 없음", 그 밖은 "결론 없음", 포함 unit이 8개 미만이면 "판정 안 함 (검정력 부족)"
- **민감도 · 2차 · 예측 조건:** X75와 같다. site 묶음은 대구 (SB01), gibbon (한 개체군), fin (CINMS-C)의 세 묶음이다. 추가 기술: X75 포함 7 unit과 합친 d_u의 평균 · 구간 (판정 아님)
- **실행:** 1차 검출기 (D2p, R2w)를 먼저, 2차 (D2, G1, G2, RB, Sp)를 뒤에 (X75와 같은 순서), worker 2개
- **출력:** `results/X76_confirmatory.md`, `results/X76_units.csv`, 합 `results/X76_sums_*.csv.gz`

### X77. 탐색: 독립 녹음 unit을 모은 기술 (2026-12-01 13시, X75 판정 안 함 · X76 실행 안 함 뒤; 계산 전에 고정; **탐색 (판정 없음, data를 이미 봄)**)

- **목적:** unit 안 시간 분할 선택으로 잰 독립 녹음 unit을 한데 모아 page-local − D2p의 크기와 일관성을 기술한다. 각 시험의 결과를 이미 봤으므로 판정이 아니고, 원고에는 기술로만 쓴다
- **unit:** X67c 포함 8 (참고래: DCLDE 2013 Cape Cod Bay 5일 + NEFSC 3 배치), X72 5 (ABZ site), X75 포함 7. 같은 정의 (시간 절반 2-fold, 예산 10배, 같은 포함 규칙)의 d_u = R2w − D2p
- **보고:** 평균, 95 % t, 정확한 부호 뒤집기 p, 음수 unit 수; 민감도: DCLDE 2013의 5일을 한 unit으로 묶은 값 (16 unit), data별 평균
- **출력:** `results/X77_pooled_independent.md`

### X78. 탐색: 명제 2의 bound로 BirdVox의 결정 불일치 예측 (2026-12-01 14시, J7 방법론 리뷰 W3 "분석과 data의 정량적 연결" 뒤; 계산 전에 고정; **탐색 (data를 이미 봄)**)

- **목적:** 분석 (원고 Section Analysis, eq. contract)이 실제 data에서 시작 방식별 결정 차이의 크기와 순서를 정량으로 맞히는지 본다
- **data:** X62 BirdVox 구간 중 unit마다 앞 50개 (300 구간), page 16–63
- **설정:** T_b ∈ {32, 128, 512} × T_s ∈ {512, 2048, 8192}, k = 3 하나 (결정 규칙 y − b > kCs, 평가와 같음)
- **시작:** page-local (L = 0), lookback L = 1, 2 (page j−L의 평균과 평균 |y − m|로 시작), 기준은 구간 처음부터의 stateful
- **예측 (계산 전 고정):** page j마다 측정한 시작 오차 (e_b(0), e_s(0); page j−L 시작에서 시작값 − stateful 상태)로 eq. contract의 δ_n = |e_b(n)| + kC|e_s(n)| 상한을 만들고, 예측 불일치 상한 = page j 표본 중 stateful margin |y − b* − kCs*| ≤ δ_n인 비율
- **보고:** (i) 관측 불일치 ≤ 예측 상한이 모든 page에서 성립하는지 (안 되면 유도나 code 오류), (ii) page 단위 예측 상한과 관측 불일치의 Spearman 상관 (설정별), (iii) 시작별 평균 관측 · 예측 (L = 0, 1, 2 순서), (iv) call 표본 (annotation ±64 sample) 안의 같은 값
- **출력:** `results/X78_bound_vs_birdvox.md`

### X79. 탐색: 독립 녹음에서 page-local이 놓친 call의 조건 (2026-12-01 14시, J8 "명제 3의 영역을 독립 data에서 시험하지 않음" 뒤; 계산 전에 고정; **탐색 (data를 이미 봄)**)

- **unit:** X75에서 실행 가능하고 label에 길이가 있는 unit: CINMS-B_18, DCPP-A_01 (HARP, call 길이 / page 0.6–0.8), greenwich2015 (ABZ), SB01_01, SB01_12 (cod)
- **설정:** unit마다 X75 합 (두 절반 합)에서 예산 10배 안 최고 recall 설정을 D2p와 R2w 각각 하나씩 (in-sample)
- **call 단위:** page 16 이후의 call 중 D2p가 잡은 것 (±2,048 안 event). 그중 R2w가 놓친 비율 (miss)
- **변수 (계산 전 고정):** (a) 그 page에서 label된 event가 차지하는 몫의 합 / ρ*(n_on) (κ = 2/π, R2w 설정의 k · T_s, n_on = call 시작의 page 안 위치), (b) call 시작 page 안 call 몫, (c) call 세기: D2p 설정에서 call 구간의 최대 (y − b*) / (C s*) / k
- **예측 방향 (명제 3):** miss는 (a)·(b)가 클수록, (c)가 작을수록 많다. 보고: 변수별 miss의 Spearman (call 단위, unit별과 합), 변수 사분위별 miss 비율
- **출력:** `results/X79_missed_calls_independent.md`

### X80. 분석: 신호 하나 (BirdVox 녹음기의 하룻밤 archive)에서 읽기 경로의 병목과 요구 서비스 (2026-12-01 14시, 사용자 "신호를 딱 하나 잡고 병목과 서비스 수준을 분석해야 가속할 이유를 설명할 수 있다" 뒤; 계산 전에 고정; **분석 (판정 없음)**)

- **workload:** 24 kHz, 하룻밤 10 h = 864 M sample = 421,875 page (4 KB, 1.73 GB). 질의 두 종류: (Q1) 아침 전체 scan ("어젯밤 flight call 목록"), (Q2) 점 질의 (한 page 또는 1분 = 23 page)
- **page당 비용 (모두 기존 측정 · 문헌 값):** flash 읽기 (W25N01GV, 2 KB page 2장): quad 104 MHz 129–199 µs, 9.7–16.4 µJ (model 11.35); quad 32 MHz 306–376 µs, 23–31 µJ (`results/X64_energy_sources.md`). 계산: running mean firmware, SoC RV32IM 50 MHz에서 측정 465,782 cycle (9.32 ms, 72.7 µJ at 156 pJ/cycle; `results/T2_bench_page.md`), Cortex-M4 추정 156–199 k cycle (64 MHz 2.4–3.1 ms, 24–31 µJ; `results/T3_estimates.md`), 가속기 측정 8,601 cycle awake (50 MHz 172 µs, core 1.34 µJ awake; ASIC 추정 1.19 µJ; T2 · x64_params). radio: 결과 byte (BirdVox 자연 byte 0.8 % of raw, X71) × BLE DLE 21.4 nJ/bit, goodput 702.8 kbit/s. raw 전송 비교 (같은 BLE)
- **계산:** Q1 scan 시간 = page 수 × max(flash, 계산) (pipeline 가정, 겹치지 않는 경우는 합을 함께 보고), 에너지 = page 수 × (flash + 계산 + radio). Q2 지연과 에너지 (lookback L = 0, 1, 2의 추가 읽기 포함). 일 예산 대비: battery 27 kJ / 365일 = 74 J/일 (x64_params)
- **보고:** 병목 (계산 / flash / radio)과 배수, 가속기가 병목을 어디로 옮기는지, lookback의 서비스 수준 비용, 정확도 (같은 workload에서 page-local의 recall 손실, X55 · X62)
- **출력:** `results/X80_birdvox_service.md`

### X81. 확인 실험 (명제 C): 결정에 필요한 것은 외생적이고 분산이 작은 시작인가 — T-A, T-B, T-E (2026-12-01 17시, IEEE 자문 뒤; 실행 전에 고정; **확인용 (판정 셋, Holm)**)

- **근거:** `paper/journal/ARGUMENT.md` 11절 (명제 C, 반증 기준 F1, F3, F4), 자문 `tmp/me/paper/1201-advice-meth.md` 2.4 · 3.3절
- **data:** BirdVox 6 unit, X52 · X55 · X62에서 쓰지 않은 64 page 구간을 unit마다 300개 새로 뽑음 (seed 8100 + unit, X62와 같은 제외 규칙에 X62 구간도 제외). 같은 6 녹음기이므로 '새 시간'에 대한 확인이다
- **기준 설정 θ_ref (새 data를 보지 않고):** unit u마다, **X62 curve**의 나머지 5 unit 합에서 page 단위 stateful (D2p)이 예산 10배를 맞추는 설정 중 recall 최고 (동률이면 byte 작은 것). 모든 시작에 같은 θ_ref (같은 filter, T_b, T_s, k)
- **포함 규칙 (기준 검출기만으로):** 새 구간에서 θ_ref의 D2p가 찾은 label call (±1,200 sample 안 event)이 30개 이상인 unit만. 포함 목록을 시작 변형을 계산하기 전에 결과 파일에 먼저 쓴다
- **시작 (모두 같은 θ_ref, page j마다 recursion을 page j에서 시작):** (1) page-local (내생적: page j의 평균, 평균 |y − m|), (2) **surrogate (오차 크기를 맞춘 외생적):** 시작 = stateful 상태 (b*_j, s*_j)에 같은 unit · 같은 구간의 다른 page j′ (무작위 순열)의 page-local 상대 오차를 얹음: b = b*_j + (m_{j′} − b*_{j′}) s*_j / s*_{j′}, s = s*_j · s0_{j′} / s*_{j′}, (3) 앞 page 통계 (외생, recursion 없음), (4) lookback L = 1, (5) L = 2, (6) **다음 page 통계 (lookahead, 외생, 비인과)**. 결정 규칙과 event 추출은 평가와 같다 (page 단위 event, 병합 1,200)
- **1차 endpoint:** 조건부 miss M = θ_ref의 D2p가 찾은 label call 중 그 시작이 놓친 몫 (짝 비교, call 단위; 같은 ±1,200 match). unit마다 M을 내고, 판정은 unit 단위 (6개 이하)
- **판정 (미리 적음, Holm으로 셋을 함께):**
  - **H-A (T-A, F1):** 비 R = M_surrogate / M_page-local (unit 합). R의 unit bootstrap 95 % 구간 상한 < 0.5이면 "외생성이 손실을 정함 (명제 C 지지)"; 하한 ≥ 0.5이면 "F1: 오차 크기가 정함, 슬로건 철회"; 그 밖은 결론 없음. 보조: unit별 M_PL − M_sur의 부호 뒤집기 p
  - **H-B (T-B, F3):** M_next가 M_prev와 M_PL의 중간 (M_PL + M_prev)/2보다 작으면 (unit 단위 차의 95 % t 상한 < 0) "외생성으로 충분 (시간 방향 무관)"; 중간보다 크면 (하한 > 0) "F3: 시간 방향이 중요, 원리 수정"; 그 밖은 결론 없음
  - **H-E (T-E, F4):** L = 1의 miss를 page j−1에 label call이 있는 page와 없는 page로 나눠 miss 비율의 비 Q (unit 합). Q의 unit bootstrap 95 % 하한 ≥ 2이면 "잔여 오차가 page j−L의 event에서 옴 (명제 2 지지)"; 상한 < 1.2이면 "F4"; 그 밖은 결론 없음 (page j−1에 call이 있는 page의 call이 20개 미만이면 판정 안 함)
  - 2차 (보고만): 예산 10배 recall (각 시작이 자기 knob을 고름), L = 2 − D2p 동등 (±0.05)
- **구현 세부 (실행 전 보충, 12/1 17시):** θ_ref는 `results/R1_x62_d2p_curves.csv.gz` (X62 구간의 D2p curve)에서 고른다. 다음 page가 필요하므로 채점 page는 16–62 (모든 시작에 같음). call 검출 = ±1,200 sample 안에 그 시작의 event가 하나라도 있음 (짝 비교라 일대일 matching 대신). Holm에 쓰는 p: H-A는 unit bootstrap (10,000회)에서 R ≥ 0.5인 비율, H-B는 unit 차 d = M_next − (M_PL + M_prev)/2의 단측 t (d < 0), H-E는 bootstrap에서 Q ≤ 2인 비율. Holm 보정 p ≤ 0.05이면 '지지'; 반증 조건은 위 그대로
- **smoke (SM15, 전체 전에):** unit 01의 **X62 구간** (이미 본 data, 새 구간은 쓰지 않음)으로 pipeline이 돌고, θ_ref D2p가 찾은 call ≥ 30, 모든 시작이 계산되면 GO. 결과는 보고만 하고 판정에 쓰지 않는다
- **출력:** `results/X81_exogeneity.md`, call 단위 표 `results/X81_calls.csv.gz`, 포함 목록 `results/X81_units.txt`

### X82. 확인 실험 (조건부): BirdVox 밖에서 손실 기전 — X75의 손실 unit에서 call 위치 가리기 대 무작위 가리기 (2026-12-01 17시, IEEE 방법론 자문 3.2절 6; 실행 전에 고정; **확인용, 조건부 질문**)

- **질문:** "page-local 손실이 있는 battery 녹음기 unit에서, 그 손실의 원인이 시작 통계 안의 event인가" (손실은 이미 봤으므로 손실의 유무가 아니라 원인을 묻는다)
- **unit 선택 규칙 (손실을 본 뒤라 그대로 적음):** X75 포함 unit 중 page-local − D2p < −0.05: CINMS-B_18 (HARP), DCPP-A_01 (HARP), MB01_02 (SoundTrap). X75 pipeline · 구간 그대로 (page 16–63)
- **θ_ref:** unit마다 X75 합 (두 절반)에서 D2p의 예산 10배 최고 recall 설정 (이미 본 data, in-sample; 원인 질문이라 허용)
- **시작 (같은 θ_ref):** PL (page-local), M (page 통계에서 label 상자 ± 상자 길이의 10 %를 빼고 계산; 남는 표본이 256개 미만이면 앞 page의 가리지 않은 표본을 붙임, X60과 같음), Mr (같은 page 안에서 같은 길이의 구간을 가린 상자와 겹치지 않게 무작위로 가림, seed 8200 + 구간 순번, SM7과 같은 규칙), L2 (lookback L = 2, 외생 기준). MB01_02 label은 onset만 있으므로 상자 = [onset, onset + 10 s] (B call 길이 추정, 1202 후보 조사)
- **endpoint:** 조건부 miss (θ_ref의 D2p가 찾은 label call 중 놓친 몫, ±2,048 sample 안 event 유무, X81과 같은 정의)
- **판정 (미리 적음):** **K1′:** 세 unit 모두 miss(M) < miss(Mr)이고, 세 unit을 합친 miss(Mr) − miss(M)의 구간 단위 bootstrap (구간을 다시 뽑음, 10,000회) 95 % 하한 > 0이면 "BirdVox 밖에서도 손실의 원인은 시작 통계 안의 event (기전 재현)"; 합친 차의 상한 < 0이면 반대; 그 밖은 결론 없음. **K2′ (보고):** miss(Mr) − miss(PL)이 ±0.05 안이면 "무작위로 가리는 것은 효과 없음"
- **출력:** `results/X82_mechanism_x75.md`

### X83. 측정 (N1): 최적화 firmware 기준선 — 읽기 경로는 firmware에서 계산에 묶이는가 (2026-12-01 17시, IEEE 아키텍처 자문 "firmware 기준선이 약하다"; 실행 전에 고정; **측정 (기준 하나)**)

- **설계:** `hw/sw/bench_page.c`에 running mean firmware의 최적화판을 더한다: 16-tap FIR을 완전히 펼치고 계수를 지역 상수로 두며, 함수에 `optimize("O3")`. 기존 -O2판과 같은 결과 (event 수)를 내야 한다. SoC (RV32IM 50 MHz) full-SoC Verilator에서 page당 cycle을 잰다 (T2와 같은 방법)
- **Cortex-M4 (실측 불가):** ARM TRM의 명령 cycle (LDRSH 1–2, MLA 1, 분기 1–3)로 펼친 FIR의 정적 cycle 하한을 계산해 함께 보고 (추정이라고 표기)
- **기준 (미리 적음):** 최적화판 cycle / page가 flash 읽기 시간 (quad 104 MHz 129–199 µs, 32 MHz 306–376 µs; 50 MHz에서 6,450–18,800 cycle)의 **2배 이상**이면 "firmware 읽기 경로는 계산에 묶인다 (R5 위반)"가 유지된다. 아니면 X80 · 원고의 동기를 고친다
- **출력:** `results/X83_firmware_baseline.md`

### X84. 검증 (E1 1단계): programmable stagger (02 3.6.4)의 full-SoC RTL bit-exact (2026-12-01 18시; 실행 전에 고정; **검증 (판정 있음)**)

- **구현:** firmware `hw_detect_range_stagger` (시작 page = s의 배수, 그 밖의 page는 RM_CTL LOAD = no-load, OUT = slot of c(k)), `rm_check_flash.c` metadata word 11 = s (s ≥ 2이면 stagger 경로)
- **data:** X74와 같은 BirdVox 6 구간 (unit마다 annotation이 가장 많은 X55 구간), 첫 63 page, knob은 X74와 같은 순환
- **경우:** RM_SLOTS = 3에서 (L, s) = (2, 2), (4, 2) — 두 번째는 slot 수보다 긴 lookback (warm-up 4–5 page)
- **기준:** 전체 요청의 event가 기준 model (page j의 답 = `golden.detect_fast` lookback L_j = j − c(j)의 page j 부분, history flag)과 bit 단위로 같고, 각 page의 답이 그 page만의 lookback L_j 요청 (HW)과 같으면 PASS. 12 run 모두 PASS이면 "3.6.4 bit-exact"
- **출력:** `results/X84_rtl_stagger.md`
- **X84b (결과를 본 뒤 추가한 보조 검사, 판정을 바꾸지 않음):** 같은 6 구간 · 두 경우를 T_s = 8,192로만 (warm-up 길이가 답을 바꾸는 설정). 기준과 출력은 같은 형식 (`results/X84b_rtl_stagger.md`). 그리고 RTL no-load 뒤 기존 mode 확인으로 X74를 새 시뮬레이터로 다시 돈다 (기준: 24 / 24 bit-exact, 1,512 / 1,512 page)

### X85. 측정 (E1 2단계): slot 수 m = 1, 2, 3, 4의 accelerator 면적 · timing, 그리고 질의당 읽기 Pareto (2026-12-01 18시; 실행 전에 고정; **측정 (예측 셋)**)

- **방법:** `isp_accel.v`만 Vivado 2024.2 out-of-context (xc7a100tcsg324-1, 50 MHz clock 제약). build마다 `isp_defs.vh` 사본의 `ISP_RM_SLOTS`만 바꾼다 (m = 1, 2, 3, 4). 'seed' 대신 place 지시어 3개 (Default, ExtraNetDelay_high, AltSpreadLogic_high)로 같은 netlist를 세 번 배치 · 배선 → LUT · FF · DSP · BRAM (합성 뒤), WNS (배선 뒤, 세 번의 범위)
- **질의당 읽기 (식, 3.6.4):** m slot, lookback L에서 s = max(1, ⌈L/(m − 1)⌉), 연속 질의 q page의 최악 읽기 q + L + s − 1 (m = 1은 keep bit: q(L+1)). L = 1 … 6에서 표로
- **예측 (미리 적음):** (P1) LUT · FF가 m에 대해 거의 선형 (slot당 증분이 m에 따라 ±30 % 안), (P2) 모든 build가 50 MHz를 만족 (WNS ≥ 0), (P3) 같은 L에서 m이 클수록 읽기가 줄고 면적이 는다 — Pareto 앞면에 m = 2 · 3이 모두 있다 (어느 하나가 다른 것을 지배하지 않음)
- **한계 (미리 적음):** m = 4는 LOAD field (2 bit)에 no-load 값이 없어 s = 1 (L ≤ 3)만 가능. folding 변형 (V5)은 RTL이 아직 없어 다음 단계
- **출력:** `results/X85_slots_pareto.md`, 보고서 `hw/vivado/reports_ooc_slots/`

### X86. 탐색 (T-C): 시작의 분산 대 오염 — 앞 page 마지막 W sample 대 page j 처음 W sample (2026-12-01 18시, IEEE 방법론 자문 2.4절 T-C; 계산 전에 고정; **탐색 (X81 구간을 다시 씀)**)

- **data · 기준 · endpoint:** X81과 같음 (BirdVox X81 새 구간 1,800, unit별 θ_ref, D2p가 찾은 call 중 놓친 몫). 이미 본 구간이라 탐색
- **시작:** PREVW (앞 page의 마지막 W sample의 평균 · 평균 |y − m|), FIRSTW (page j의 처음 W sample, SM1과 같은 종류), W = 128, 512, 2,048 (W = 2,048은 각각 앞 page 통계 · page-local)
- **예측 (명제 C, 미리 적음):** (i) 같은 W에서 PREVW가 FIRSTW보다 덜 놓친다 (FIRSTW는 page 앞부분의 call을 포함할 수 있음), (ii) PREVW의 miss는 W가 커질수록 준다 (분산 감소). 반증 기준 F2: PREVW(512)의 miss가 FIRSTW(512)만큼 크면 "분산 설명이 틀림"
- **출력:** `results/X86_variance_contamination.md`

### X87. 검증 · 측정 (E1 3단계, V5 folding): 같은 답, 더 작은 면적, 더 긴 detect pass (2026-12-01 18시 반; 실행 전에 고정; **검증 (판정) + 측정 (예측)**)

- **구현:** `isp_accel.v`에 `ISP_RM_FOLD` build 선택 (02 3.6.5). 기본 build는 바뀌지 않아야 한다
- **검증 (판정):** (V1) 기본 build의 단위 regression 110 / 110 그대로, (V2) folding build (RM_SLOTS = 3)로 full-SoC RTL: X84 · X84b의 24 run (stagger)과 X74의 24 run이 모두 bit-exact이면 "folding은 같은 답"
- **측정 (예측, 미리 적음):** X85와 같은 OOC 방법으로 folding build m = 2, 3, 4. (F1) folding m = 3의 LUT가 병렬 m = 3보다 작다, (F2) 50 MHz 충족, (F3) RUNNING multi page의 detect pass cycle이 병렬의 약 m배 (1,024 → 약 3,072)이고, 32-page 질의의 page당 cycle이 quad 104 MHz flash 읽기 (6,450 cycle)보다 짧다 (R5 유지). F3는 board가 아니라 full-SoC Verilator의 cycle 계수로 잰다
- **출력:** `results/X87_folding.md`, `hw/vivado/reports_ooc_fold/`

### X88. 검증 · 측정 (E2 1단계, RTL · 시뮬레이션만): QSPI flash read port (2026-12-01 19시 반, 사용자 "RTL · 시뮬레이션까지만"; 실행 전에 고정)

- **구현:** `qspi_flash_port.v` (I9), 시뮬레이션용 QSPI NOR 모델 (0x6B만), 단위 testbench (I4 요청을 DMAC처럼 냄: page 단위 순차 읽기, 임의 주소 읽기, page 사이 점프)
- **검증 (판정):** 무작위 내용의 flash image에서 8 page 순차 읽기와 무작위 주소 256개 읽기의 data가 image와 모두 같으면 PASS
- **측정 (예측, 미리 적음):** 4 KB page 하나를 순차로 읽는 clock = 16,464 ± 1 % (I9 설계값). 이 값은 board QSPI (quad 25 MHz SCK)의 page 읽기 시간 329 µs가 된다 → 가속기 page 처리 (병렬 137 µs, folding 178 µs)보다 길어, board flash에서는 읽기 경로가 flash에 묶인다 (folding의 시간 비용이 드러나지 않음)
- **출력:** `results/X88_qspi_sim.md`

### X89. 측정 (N2 1단계): sky130 place & route (2026-12-01 19시 반, 사용자 "설치도 병행" → ORFS docker; 실행 전에 고정)

- **대상:** `isp_accel` 기본 build (3 slot, 병렬)와 folding build (3 slot). page buffer `pbuf` (1,024 × 32)는 ASIC 전용 build 선택 `ISP_ASIC_SRAM`으로 OpenRAM macro `sky130_sram_1rw1r_128x256_8` 하나에 넣는다 (port 0 쓰기 · byte mask로 lane 선택, port 1 읽기 · lane 선택, 읽기 data 유지 register로 원래 의미를 그대로). 나머지 작은 배열은 flop
- **기능 확인 (판정):** `ISP_ASIC_SRAM` build가 OpenRAM 행동 모델과 함께 단위 regression 110 / 0 (기본 build와 같은 답)
- **흐름:** OpenROAD-flow-scripts (`openroad/orfs:latest`), platform sky130hd, clock 20 ns (50 MHz), core utilization 40 %, 나머지 ORFS 기본값
- **측정:** 배치 · 배선 뒤 면적 (std cell, macro, die), 20 ns에서 WNS, 배선 DRC 수, OpenROAD `report_power` (기본 활동률 — vectorless로 표시, 활동 기반 아님)
- **예측 (미리 적음):** Q1 두 build 모두 20 ns에서 WNS ≥ 0, 배선 DRC 0. Q2 std cell 면적은 X73 logic 면적 (3 slot 524,736 µm²)의 ±30 % 안 (flop이 된 작은 배열과 buffer · 배선 최적화 때문에 더 클 수 있음). Q3 folding build의 std cell 면적이 기본 build보다 작다 (X87 FPGA와 같은 방향). 전력은 예측 없음 (보고만)
- **해석 한계:** post-layout 추정이지 silicon이 아니다. OpenRAM macro의 timing / 전력 모델은 PDK 표준이 아니라 compiler 출력
- **출력:** `results/X89_sky130_pnr.md`, report는 `hw/asic/reports/`

### X90. 측정 (N2 2단계): 배선 뒤 netlist의 활동 기반 전력 (2026-12-01 20시 50분; 실행 전에 고정)

- **방법:** X89의 `6_final.v` (병렬, folding)를 gate 수준으로 시뮬레이션. sky130 cell 모델은 liberty (`sky130_fd_sc_hd__tt_025C_1v80.lib`)의 `function` · `ff` · `latch` 정의에서 생성 (functional, 지연 0). SRAM macro는 X89의 OpenRAM 모델 사본. 시뮬레이션 VCD를 OpenROAD `read_vcd`로 넣고 `report_power` (SPEF, typical corner)
- **workload:** 단위 testbench 시험 87 (NONSTAT, staggered lookback L = 2, 3 slot, 8 page, RUNNING), 두 build에 같은 입력
- **유효성 관문 (판정):** gate testbench는 RTL 사본 (`isp_accel_ref`)을 같은 입력으로 나란히 돌리고 (testbench가 보던 내부 신호는 RTL 사본에서 가져옴), **모든 출력을 매 clock 비교**한다. 시험 PASS와 출력 불일치 0이 두 build 모두에서 성립해야 전력을 보고한다. 아니면 전력은 보고하지 않고 원인만 적는다
- **예측 (미리 적음):** P1 활동 기반 총 전력 < X89 기본 활동률 값의 50 % (병렬 < 30.8 mW). P2 folding의 평균 전력 ≤ 병렬. P3 workload 전체 에너지 (전력 × 시간): folding ≥ 0.95 × 병렬 (folding은 면적을 줄이지 에너지를 줄이지 않는다)
- **해석 한계:** 지연 0 functional 시뮬레이션이라 glitch 전력 없음. 시험 87은 짧은 합성 workload. post-layout 추정, silicon 아님
- **출력:** `results/X90_activity_power.md`

### X91. 확인 분석: 무작위 event 기준선 (chance) 대비 X55 (2026-12-01 22시, J9 방법론 리뷰 M2 뒤; 실행 전에 고정)

- **질문:** X55의 운영점 (byte 예산 10배, held-out knob)에서 검출기들이 무작위 event보다 나은가, 그리고 stateful − page-local 손실이 event 수 차이만으로 설명되는가
- **data:** X55의 저장된 curve (`results/X55_birdvox_curves.csv.gz`, page 16부터 채점 W = 16)와 같은 360 trial. 정답 위치는 annotation과 trial의 구간 번호에서 다시 계산 (X55 `unit_trials`와 같은 식; 오디오 불필요). 검증: 다시 계산한 trial별 정답 수가 curve의 `n_truth`와 모두 같아야 한다 (아니면 분석 중단)
- **기준선:** 검출기 d와 unit g마다 X55와 같은 held-out 선택 (`held_out(G, d, budget)`)으로 고른 (struct, knob)의 trial별 event 수 M을 그대로 쓰고, 그 trial의 채점 구간 [0, n_s)에 M개의 위치를 균일 무작위로 놓아 같은 `core.match` (±1,200 sample)로 채점. unit의 trial을 모아 recall과 precision. 1,000번 반복 (`numpy.random.default_rng(9100)`), 평균을 chance 값으로
- **판정 (미리 적음; unit 6개, 95 % t 구간, 정확 sign-flip p도 보고):**
  - **A1:** D2 (stateful)의 관측 recall − chance recall: 구간 하한 > 0이면 "chance 위"
  - **A2:** R2w (page-local)도 같은 기준
  - **A3 (핵심):** (D2 − R2w)관측 − (D2 − R2w)chance: 구간 하한 > 0이면 "손실은 event 수로 설명되지 않음", 상한 < 0이면 "손실은 event 수 차이의 산물", 그 밖은 "결론 없음"
  - 보고만: G2 (L = 2)의 A1, 각 검출기의 precision / chance precision 비
- **예측 (미리 적음):** A1 충족, A2 충족 (작은 차), A3 충족
- **해석 한계:** 무작위 위치는 검출기 event의 병합 (1,200 sample)과 군집을 따르지 않는다. unit 6개
- **출력:** `results/X91_chance_baseline.md`

### X92. 검증 · 측정: recursive STA/LTA mode의 RTL (02 3.7) (2026-12-02 0시, 사용자 "아키텍처 보강", ARGUMENT 16; 실행 전에 고정)

- **구현:** golden model (`host/isp/golden.py`의 RUNNING에 sa), RTL (`isp_accel.v`: slot마다 As, 갱신 lane, 비교 입력 mux; FOLD build에도), 단위 testbench 시험 추가 (STAT · NONSTAT 각각: STA/LTA page-local 64 page, STA/LTA staggered lookback L = 2 (MULTI) 8 page, K = 1 drop path)
- **판정 (검증):** 기존 110개 시험 PASS 그대로 + 새 STA/LTA 시험 모두 PASS (golden과 bit-exact). 하나라도 실패하면 RTL을 commit하지 않는다
- **측정 · 예측 (미리 적음):** OOC (m = 3, 기본 build) LUT 증분 ≤ 488 (3 slot accelerator 4,876의 10 %), FF 증분 96 ± 48 (slot 3개 × 32 bit), 50 MHz 충족 (WNS ≥ 0)
- **출력:** `results/X92_stalta_rtl.md`

### X93. 확인 (software): recursive STA/LTA에서도 page-local 손실과 lookback 회복이 나타나는가 (2026-12-02 0시, ARGUMENT 16; 실행 전에 고정)

- **data · 채점:** X55와 같은 360 구간 (BirdVox 6 unit; 같은 dataset이므로 검출기에 대한 일반화이지 data에 대한 일반화가 아님을 원고에 적는다), 같은 front-end, ±1,200 sample match, 1,200 병합, page 16부터 채점, byte 예산 10배의 held-out recall (unit 하나씩 빼고 선택), unit별 stateful 대비 차, 6 unit 평균과 95 % t 구간
- **검출기 (float, 02 3.7과 같은 식):** S2 (stateful recursive STA/LTA, 처음부터 이어 감), S2w (page-local: b = page 평균, a = s = page의 |y − b| 평균에서 page마다 시작), SG2 (lookback L = 2: page j − 2의 통계로 시작해 page j까지). 구조: T_b ∈ {32, 128}, T_a ∈ {8, 32}, T_s ∈ {512, 2,048, 8,192} (12개). knob k ∈ {1.25 … 8} 20개 (기하 간격). event: a > k · s인 구간 (병합 규칙 X55와 같음), page 단위 event (S2w, SG2)
- **실행 가능성 (먼저 봄):** S2의 1차 지표 평균 recall ≥ 0.3, 아니면 "시험 불가"
- **판정:** **G-1** S2w − S2: 구간 상한 < 0 "비용 확인", 하한 > −0.03 "비용 없음", 그 밖 "결론 없음". **G-2** SG2 − S2: 구간이 ±0.05 안 "동등", 아니면 "동등 안 보임" (보고)
- **합성 확인 (판정):** tone burst (진폭 = 잡음의 10^4배, 8 sample/주기), T_b = 128, T_a = 32, k ∈ {2, 3, 4}, T_s ∈ {2,048, 8,192}, onset n_on ∈ {100, 600}: page-local S2w가 처음 놓치는 event 비율이 ρ*(n_on) = 1/(k κ (1 − 1/T_s)^{n_on}) (κ = 0.604)의 0.02 안이면 그 조합 "일치", ρ* > 1인 조합은 놓치지 않으면 "일치"
- **예측 (미리 적음):** 실행 가능, G-1 "비용 확인", G-2 평균 차 > −0.05 (판정은 검정력 때문에 "동등 안 보임" 가능), 합성 12 조합 중 10개 이상 "일치"
- **출력:** `results/X93_stalta_generalization.md`

### X94. 검증 (board, flash emulator): v4 bitstream (programmable stagger no-load + recursive STA/LTA) (2026-12-02 8시, 사용자 "board 작업도 진행, 논문은 flash emulator로"; 실행 전에 고정)

- **대상:** X92를 통과한 RTL로 `hw/vivado/build.tcl` bitstream, openFPGALoader로 **SRAM에만** 올림 (board flash에 쓰지 않음). firmware `fw/isp_fw` (RM_CTL에 sa 칸, tau 칸 검사에 sa 허용)
- **판정:** (1) Vivado implementation 50 MHz 충족 (WNS ≥ 0). (2) E3 bit-exact (`python -m isp.run exp E3`, STAT · NONSTAT, 모든 mode와 추가 설정 — RUNNING, lookback, 거꾸로 시작, **STA/LTA 2개**): 모든 run이 reference model과 bit-exact. 하나라도 다르면 board 결과를 원고에 쓰지 않고 원인을 적는다
- **예측 (미리 적음):** (1) 충족, (2) 모든 run bit-exact. 자원: accelerator LUT은 X45 board build (4,862)보다 X92 OOC 증분만큼 크다 (±10 %)
- **출력:** `results/board_v3/E3_bitexact_v4.csv`, `results/X94_board_v4.md`, Vivado report `hw/vivado/reports_v4/`

### X95. 분석: SLO (재질의 처리량, 세션, 점 질의) (2026-12-02 8시, 사용자 질문, ARGUMENT 17; 계산 전에 고정)

- **입력 (모두 기존 값, 새 측정 없음):** page 421,875개 (10 h, 24 kHz). page당 flash 읽기 129–199 µs (quad SPI 104 MHz) / 306–376 µs (32 MHz). 처리: firmware RV32IM 9.3 ms (최적화 6.1 ms), Cortex-M4 추정 2.4–3.1 ms, 가속기 board 122–143 µs (32-page 질의, 정정 E-1). 에너지: X80 (정정 뒤)의 scan 에너지. 하루 예산 74 J, 그중 질의에 쓸 수 있는 몫은 20 % (14.8 J; 민감도 10–40 %)
- **계산:** T_scan = 421,875 × max(flash, 처리); N_q,time = 14 h / T_scan; N_q,energy = 14.8 J / E_scan; 세션 SLO (T_sess = 1, 5, 15, 30분) 충족 여부; 점 질의 (한 page, lookback L = 2 포함) 지연
- **예측 (미리 적음):** RV32 firmware N_q,time ≈ 13/일, Cortex-M4 38–49/일, 가속기 ≥ 300/일 (flash 한계); 세션: firmware는 30분에서도 RV32 불충족, M4는 30분만 충족, 가속기는 5분 이상 모두 충족 (32 MHz flash에서는 3분 이상); N_q,energy의 가속기 / Cortex-M4 비는 1.3–1.7; 점 질의는 모든 설계가 1 s 안
- **출력:** `results/X95_slo.md`

### X96. 검증 (board, flash emulator): recursive STA/LTA on the evaluation trials (2026-12-02 8시 반, X94 bitstream; 실행 전에 고정)

- **절차:** `host/exp2/x28_board.py`에 `--sa` (STA shift, tau 칸 bits[7:4]) 추가. X28과 같은 74 trial (group마다 하나, 최대 64 page를 UART로 씀), knob 순환 Tb 32/128/512, Ts 512/2,048/8,192, k 2.5/4/5.5 — STA/LTA의 K는 k의 Q8.8 (02 3.7, C 없음). sa = 5 (T_a = 32). (a) L = 0, (b) L = 2 (history, 3 slot 경로)
- **판정:** (1) whole request가 reference model (golden.detect_fast)과 bit-exact, (2) page마다 한 page 질의 (history) = whole request의 그 page. 두 경우 모두 모든 trial · page에서 성립해야 "충족"
- **예측:** (a), (b) 모두 74 / 74 trial, 모든 page 일치
- **출력:** `results/board_v3/X96_board_stalta_L0.md/.csv`, `..._L2.md/.csv`

### X97. 확인: 자기 검열 시작 (censored page statistics) — CFAR의 표준 해법이 lookback 없이 손실을 지우는가 (2026-12-02 8시 반, J10 방법론 리뷰 M4; 실행 전에 고정)

- **배경:** J10 방법론 리뷰: "검출 → 검출 구간 제거 → 재추정"이 page buffer replay 한 번 (flash 읽기 없음)으로 가능하고 비교되지 않았다. 이것이 손실을 지우면 lookback과 slot 구조는 정확도에 필요 없다
- **검출기 R2c:** page마다 (1) R2w (page-local)를 같은 구조 · 같은 knob k로 돌려 z > k인 sample을 찾고, (2) 그 구간과 앞뒤 128 sample (1 block)을 지운 나머지로 평균 m과 |y − m| 평균을 다시 계산하고 (남은 sample이 page의 1/4 미만이면 지우지 않은 통계 사용), (3) 그 시작으로 R2w와 같은 recursion과 event 규칙. 보조 R2c3: 검열 문턱을 k 대신 3으로 고정
- **data · 채점:** X55와 같은 360 구간, 같은 front-end · match · 병합 · page 16부터 · 예산 10배 held-out recall · unit별 stateful (D2) 대비 차와 95 % t 구간. D2, R2w, G2를 같은 실행에서 다시 계산 (X55 수치와 같아야 함 — 다르면 보고)
- **판정:** **C-1** R2c − D2: 구간 상한 < 0이면 "검열은 손실을 지우지 못함", 구간이 ±0.05 안이면 "검열로 충분 (정확도에는 lookback 불필요)", 그 밖 "결론 없음". 보고: R2c − R2w, R2c3, G2 − D2
- **예측 (미리 적음):** C-1 "지우지 못함" (call이 문턱 근처라 검출되지 않은 call energy가 남음); R2c − R2w는 +0.05 안팎의 부분 회복
- **출력:** `results/X97_censored_start.md`

### X98. 확인: 새 구간에서 byte를 정확히 맞춘 page-local · sketch · lookback 비교, 기준 하나 (2026-12-02 11시, 사용자 '측정 중심 재구성', J11 리뷰; 실행 전에 고정)

- **data:** BirdVox-full-night 6 unit, unit마다 64 page 구간 300개를 X52 · X55 · X62 · X81 구간을 모두 뺀 나머지에서 `numpy.random.default_rng(9800 + unit 번호)`로 비복원 추출 (1,800 trial). 같은 밤의 새 구간 (한 밤이라는 한계는 남음)
- **pipeline:** X55 / X62와 같다 (16-tap 2–9 kHz front-end, ±1,200 sample match, 1,200 병합, page 16부터 채점)
- **검출기 (모두 page 단위 event):** D2p (기준: stateful, page 단위 event, 구간 처음부터 이어 감 = page 16 앞 16 page warm-up), R2w (page-local), Sa (앞 page의 17값 쓰기 시점 sketch로 시작), G1, G2 (lookback), Sk (앞 page 통계, oracle). 보고만: D2 (stateful, page 경계에서 event를 닫지 않음)
- **1차 지표 (byte 일치):** byte 예산 정확히 10배에서의 held-out recall — unit 하나씩 빼고, 나머지 unit에서 (rho, recall) 상단 envelope를 보간한 평균이 가장 큰 구조를 고르고, 빠진 unit의 그 구조의 envelope 값 (`host/exp2/r1.py` `interp_held_out`, R = 10). unit별 차, 6 unit 평균, 95 % t 구간, 정확 sign-flip p
- **판정:** **Q1** R2w − D2p: 구간 상한 < 0이면 "손실 확인 (byte 일치)". **Q2** Sa − G2: 구간이 ±0.05 안이면 "sketch가 lookback만큼 (flight call)", 하한 > 0 "sketch가 나음", 상한 < 0 "lookback이 나음", 그 밖 "결론 없음". **Q3** G2 − D2p: 구간이 ±0.05 안이면 "lookback = 기준 (동등)", 아니면 "동등 안 보임"
- **예측 (미리 적음):** Q1 손실 확인; Q2 평균 |차| < 0.03 (판정은 검정력 때문에 "결론 없음"일 수 있음); Q3 평균이 ±0.05 안 (판정은 "동등 안 보임"일 수 있음)
- **출력:** `results/X98_matched_bytes.md`

### X99. 확인: grid 끝 · 수렴 기준 · 더 싼 해법 · 고정 threshold (2026-12-02 11:40, J12 방법론 리뷰의 '가장 가치 있는 한 가지'; 실행 전에 고정)

- **data:** BirdVox 6 unit, unit마다 연속 두 64-page 구간 (i, i+1)이 모두 X52 · X55 · X62 · X81 · X98에서 안 쓰인 i를 `numpy.random.default_rng(9900 + unit 번호)`로 150개 (900 trial, 128 page = 10.9 s). page 0–95는 warm-up, **page 96–127 (32 page)만 채점**
- **front-end · match · 병합:** X98과 같다. 모든 검출기는 page 단위 event
- **검출기 (구조 T_b ∈ {32, 128} × T_s ∈ {512, 2,048, 8,192, 32,768, 65,536}):** REF (stateful, trial 처음부터 = 채점 전 96 page warm-up), R2w (page-local), B2 · B4 (정렬된 2 · 4 page block의 통계로 block 처음에서 시작해 그 page까지 이어 감; block 안의 뒤 page도 읽음), G1 · G2 · G4 · G8 (lookback), FX (고정 threshold: z = y / σ_u, σ_u = unit의 trial 첫 8 page 평균 |y|의 중앙값; 구조 없음)
- **지표:** (a) X98과 같은 byte 일치 운영점 (구조는 다른 unit에서, 운영점은 그 unit 자신의 envelope에서 정확히 10배 — unit별 oracle threshold), (b) 옮긴 threshold: 다른 unit에서 rho ≤ 10으로 고른 (구조, knob)을 그대로 적용 (`x55.held_out(…, budget)`). unit별 REF 대비 차, 95 % t, 정확 sign-flip p
- **판정 (지표 a 1차, b 보고):** **T1** R2w − REF 상한 < 0 → "grid를 넓히고 수렴 기준에서도 손실". **T3** B4 − G2: ±0.05 안 "block 정규화로 충분", 하한 > 0 "block 나음", 상한 < 0 "lookback 나음", 그 밖 "결론 없음". **T4** FX − REF: 하한 > −0.05 → "적응형 threshold 불필요 (R4 근거 없음)", 상한 < −0.05 → "적응형 필요", 그 밖 "결론 없음". 보고: 선택된 T_s 분포 (32,768 이상 비율), G1–G8의 REF 대비 차 (L에 대해 단조인가)
- **예측 (미리 적음):** T1 손실 확인; 선택 T_s의 절반 이상이 32,768 이상; T3 "lookback 나음" (block 통계에도 page의 event가 들어감); T4 "적응형 필요"; G_L은 L이 커질수록 REF에 가까워짐
- **출력:** `results/X99_extended.md`

### X99b. 재분석: X99를 하드웨어가 실행할 수 있는 grid로 제한 (2026-12-02 12시, J13 시스템 리뷰 M3; 계산 전에 고정)

- **이유:** datapath의 시간 상수 shift는 최대 15 (`RM_SHIFT_MAX`, T_s ≤ 32,768)인데 X99에서 G1 · G2는 12번 모두 T_s = 65,536을 골랐다 → 'datapath가 세 시작을 모두 지원'과 X99의 lookback 수치가 실행할 수 없는 설정에 기댐
- **방법:** 새 실행 없이 `results/X99_curves.csv.gz`에서 T_s = 65,536 구조를 모두 빼고 X99와 같은 지표 (a) · (b)와 판정 T1 · T3 · T4, L sweep, 선택 구조를 다시 계산. FX (구조 없음)는 그대로
- **판정:** X99와 같은 기준. 원고의 lookback · block 수치는 X99b 값으로 바꾼다 (X99 값은 'T_s 65,536 포함, 하드웨어 밖'으로 보고만)
- **예측 (미리 적음):** T1 손실 유지; G1 · G2는 T_s = 32,768을 고르고 recall이 조금 낮아짐; T3은 결론 없음일 수 있음
- **출력:** `results/X99b_hw_grid.md`

### X100. 확인 (독립 data): NBM 유럽 야간 철새 녹음에서 page-local 손실과 lookback (2026-12-02 12시, 사용자 '새 data okay'; data 구조만 보고 실행 전에 고정)

- **data:** NBM (Zenodo 14039937, 여러 기록자 · 장소의 프랑스 중심 야간 철새 녹음, 사람 label; 라이선스 표기가 CC BY 4.0 (논문) / CC BY-NC-ND 3.0 (Zenodo)으로 달라 비상업 연구 사용만). `train_nbm_orig`의 wav 중 크기 1–40 MB인 파일에서 `numpy.random.default_rng(10000)`으로 300개를 고른다 (범위 요청으로 해당 파일만 받음). ffmpeg로 24 kHz mono. 64 page 미만 파일은 버리고, 각 파일의 처음 min(128, 정수 page 수) page를 trial로
- **정답:** label 줄 중 종 이름이 라틴 이명 (정규식 `^[A-Z][a-z]+ [a-z]+$`)이고, 주파수 범위 (다음 `\` 줄)가 2.5 kHz 이상 · 8.5 kHz 이하와 겹치는 것의 시작 시각. 'Background', 'Autre …' 등은 정답에도 제외 구간에도 넣지 않는다. label 완전성은 보장되지 않는다 (한계)
- **pipeline:** X98과 같다 (front-end, ±1,200 match, 1,200 병합, page 16부터 채점, page 단위 event). 검출기: D2p (기준), R2w, Sa, G1, G2; 구조 T_b ∈ {32, 128, 512} × T_s ∈ {512, 2,048, 8,192}
- **group:** 녹음기 · 장소 정보가 없으므로 파일 번호의 무작위 순열로 6 group (fold; 독립 녹음기가 아님을 원고에 적음)
- **지표:** X98과 같다 — (a) 구조는 다른 group에서, 운영점은 그 group 자신의 envelope에서 정확히 10배 (oracle threshold), (b) 옮긴 threshold (`x55.held_out(…, budget)`)
- **실행 가능성 (먼저 봄):** D2p의 (a) 평균 recall ≥ 0.3, 아니면 "시험 불가"로 적고 판정하지 않는다
- **판정:** **N1** R2w − D2p 상한 < 0 → "독립 data에서 손실 재현", 하한 > −0.03 → "손실 없음", 그 밖 "결론 없음". **N2** G2 − D2p: ±0.05 안 "동등", 아니면 "동등 안 보임". 보고: Sa, G1, (b)
- **예측 (미리 적음):** 실행 가능 여부는 불확실; 가능하면 N1 손실 재현, N2 동등 안 보임
- **추가 (2026-12-02 12:05, J13 방법론 리뷰의 탐색 발견 뒤; NBM audio를 처리하기 전, 결과 없음):** 검출기 **Sk** (page j−1의 통계로 시작, 읽기 없음 oracle sketch)와 **P2** (page j−2의 통계로 시작, 읽기 없음 — 한 page 간격 'guard gap')를 더한다. 판정 **N3** P2 − G2: ±0.05 안 → "간격 시작 (읽기 없음)이 lookback만큼", 상한 < 0 → "lookback 나음", 하한 > 0 → "간격 시작 나음", 그 밖 "결론 없음". **N4** P2 − Sk: 하한 > 0 → "간격이 도움", 그 밖 보고. 예측: N3 ±0.05 안, N4 간격이 도움 (리뷰어의 X98 · X99 탐색: P2 − G2 −0.009 / +0.012, P2 − P1 +0.032 / +0.069)
- **출력:** `results/X100_nbm.md`

### X100b · X98b. 재분석: 구조 (T_b, T_s)를 고정한 시작 비교 (2026-12-02 12:55, J14 방법론 리뷰 M1; 계산 전에 고정)

- **이유:** held-out 선택에서 NBM은 모든 검출기가 T_s = 512 (시작 오차가 한 page 안에 사라짐, 수축 계수 (1 − 1/T_s)^{2P} ≈ 3·10^{-4})를 골라 시작 사이 차이가 구조상 없다; BirdVox도 검출기마다 다른 T_s를 골라 L sweep · lookback 초과가 구조 선택과 섞임
- **방법 (새 실행 없음):** `results/X100_curves.csv.gz`, `results/X98_curves.csv.gz`, `results/X99b_curves_hwgrid.csv.gz`에서 구조를 하나씩 고정하고 (각 T_s, T_b = 32), group마다 그 group 자신의 envelope에서 정확히 10배 byte의 recall (지표 (a)와 같은 운영점)을 읽어 기준 (D2p / REF) 대비 차, 95 % t 구간, 6 group 부호. 시작: page-local, sketch, page j−1 · j−2 (있는 data만), L = 1, 2 (X99b는 4, 8도). 수축 계수 (1 − 1/T_s)^{LP}를 같이 적는다
- **판정 (보고):** T_s ≥ 2,048인 구조에서 sketch − lookback L = 2의 구간 (상한 < 0이면 'lookback 나음'), page-local 손실이 모든 T_s에서 유지되는가
- **예측 (미리 적음):** T_s = 512에서는 모든 외생적 시작이 기준과 같고, T_s ≥ 2,048에서는 NBM · BirdVox 모두 lookback이 sketch보다 낫다
- **출력:** `results/X100b_fixed_structure.md`

### X98c. 재분석 (보고): 옮긴 threshold와 예산 곡선 (2026-12-02 12:55, J14 방법론 리뷰; 계산 전에 고정)

- **방법 (새 실행 없음):** `results/X98_curves.csv.gz`와 `results/X100_curves.csv.gz`에서 (1) 옮긴 threshold: 다른 group에서 rho ≤ R로 고른 (구조, knob)을 그대로 적용 (X55 `budget` 규칙), (2) 지표 (a) (구조는 다른 group, 운영점은 자기 envelope)를 R = 3, 5, 10, 20배에서. 각 시작의 기준 대비 차, 95 % t, group 부호
- **판정 (보고):** page-local 손실이 두 지표 · 모든 R에서 구간 상한 < 0인가
- **예측:** BirdVox는 모든 R · 두 지표에서 손실; NBM은 큰 R에서 손실이 작아짐
- **출력:** `results/X98c_budget_metric.md`

### X100c. 재분석 (보고): 모든 (T_b, T_s)에서 시작 비교 (2026-12-02 13:15, J15 방법론 M1; 계산 전에 고정)

- **배경:** X100b는 T_b = 32만 고정했고, 리뷰어가 다른 T_b에서 sketch − lookback 순위가 뒤집힌다고 지적
- **방법 (새 실행 없음):** X100, X98, X99b curve에서 grid의 모든 (T_b, T_s)마다 X100b와 같은 지표 (각 group 자기 envelope, R = 10). 각 시작 − 기준, sketch − L = 2, L sweep (X99b), 95 % t, group 부호
- **판정 (보고):** (1) sketch − L = 2의 부호가 T_b에 따라 바뀌는가, (2) page-local 손실이 T_s ≥ 2,048의 모든 T_b에서 남는가, (3) L = 2가 기준을 넘는 칸의 수
- **원고 반영 규칙:** 설계 지침은 이 표에서 모든 T_b에 걸쳐 같은 부호인 것만 쓴다; 나머지는 '구조에 따라 다름'
- **출력:** `results/X100c_full_structure.md`

### X101. 확인 실험: 손실 기전 — call page만 page-local vs call 없는 page만 page-local (hybrid oracle) (2026-12-02 13:58, J16 방법론 M1; 실행 전에 고정)

- **질문:** page-local 손실이 call이 든 page의 시작 통계에 call이 섞여서 (self-masking) 생기는가, 아니면 page마다 정규화해 page 사이 대비가 사라져서 (contrast removal: matched bytes에서 경보가 조용한 call 없는 page로 감) 생기는가
- **data:** X98 표본 그대로 (BirdVox, unit 6개, unit당 300 fresh 구간, `x98.unit_trials`; 다른 검출기로 이미 본 표본이라 이 점을 보고에 적음). 채점 page 16부터, TOL, DMERGE, events_paged 그대로
- **검출기 (모두 `dets._start_run`, 구조 T_b ∈ {32, 128, 512} × T_s ∈ {512, 2,048, 8,192}, knob D.KGRID):** OWN (모든 page를 자기 filter 출력 평균 · MAD로 시작), PREV (모든 page를 page j−1 통계로; page 0은 자기), HC (call page만 자기, 나머지 j−1), HF (call 없는 page만 자기, call page는 j−1). call page = 정답 onset이 그 page 안에 있는 page (label만 사용하는 oracle). 기준 D2p (X98과 같음)
- **지표:** X98 지표 (a) (구조는 다른 unit, 운영점은 자기 envelope, R = 10)
- **판정:** loss_C = HC − PREV, loss_F = HF − PREV (unit 6개, 95 % t). **M1** loss_C 상한 < 0 이고 loss_F가 ±0.03 안 → "self-masking이 손실을 만든다". **M2** loss_F 상한 < −0.03 → "대비 제거도 손실을 만든다". 둘 다 아니면 "결론 없음". 보고: OWN − PREV, (loss_C + loss_F) / (OWN − PREV), 각 검출기의 경보 중 call 없는 page에 떨어진 비율 (R ≈ 10 knob, pooled)
- **예측:** M1 (X66의 call mask 결과와 같은 방향)
- **출력:** `results/X101_hybrid.md`, `results/X101_curves.csv.gz`

### X101b. 확인 실험: X101을 NBM에서 (2026-12-02 14:02, X101 결과를 본 뒤; 실행 전에 고정)

- **data:** X100의 NBM trial 그대로 (`x100.trials(host/realdata/nbm/x100)`, 6 무작위 file fold, 정답 = 2.5–8.5 kHz와 겹치는 종 label onset). call page = 정답 onset이 든 page
- **검출기 · 지표:** X101과 같음 (OWN, PREV, HC, HF, 기준 D2p, 구조 3 × 3, 지표 (a), R = 10, group = fold)
- **판정:** X101과 같은 M1 / M2 / 결론 없음. 보고: loss_C · loss_F, 비율, call 없는 page의 경보 비율
- **예측:** loss_C < 0, loss_F 작음 (X101과 같은 방향); NBM은 page-local 손실 자체가 작음 (−0.073)
- **출력:** `results/X101b_hybrid_nbm.md`, `results/X101b_curves.csv.gz`

### X102. 확인 실험: NBM을 녹음 경로 단위 fold로 (2026-12-02 15:25, X100 · X100c · X101b 결과를 본 뒤; 실행 전에 고정)

- **동기:** X100의 fold는 무작위 file 단위라 같은 녹음자 · 장비의 파일이 학습 fold와 시험 fold에 함께 들어간다 (J14–J16 방법론 리뷰 공통 지적). NBM에는 site · 녹음자 metadata가 없다 (Zenodo record, zip 확인)
- **group (결과를 보기 전에 metadata만으로 셈, 29 group):** WAV header의 LIST/INFO IART (녹음자 이름, casefold)가 있으면 그 이름, 없으면 녹음 경로 서명 = (sample rate, bit, channel, chunk 순서). 같은 녹음자 · 장비 · 내보내기 도구의 파일은 같은 서명을 갖는다; 한 서명에 녹음자가 여럿 섞일 수 있으므로 "녹음 경로가 겹치지 않는 fold"이지 녹음자 단위가 보장되지 않는다. 녹음자 이름은 commit하지 않고 hash로만 쓴다
- **fold 배정:** X100 trial (≥ 64 page, label 있음)을 group으로 묶고, trial 수 내림차순 (같으면 group 키 사전순)으로 trial이 가장 적은 fold (같으면 번호가 작은 fold)에 group 통째로 배정, 6 fold
- **검출기 · 지표:** X100과 같음 (D2p 기준, R2w, Sa, Sk, P2, G1, G2; 구조 3 × 3; 지표 (a) R = 10, 구조는 다른 fold에서, (b) 옮긴 threshold; 95 % t 구간, sign-flip p)
- **실행 가능성:** 모든 fold가 trial 20개 이상이고 기준 평균 recall ≥ 0.3. 아니면 판정 안 함
- **판정:** Q1 page-local − 기준: 상한 < 0이면 "손실 재현", 하한 > −0.03이면 "손실 없음", 그 밖은 "결론 없음". Q2 lookback L = 2 − 기준: 구간이 ±0.05 안이면 "동등", 아니면 "동등 못 보임". 보고 (판정 없음): X100c처럼 모든 (T_b, T_s)에서 page-local · sketch · lookback − 기준
- **예측:** Q1 손실 재현 (X100 −0.073보다 구간이 넓어짐), Q2는 fold 간 차이가 커져 동등을 못 보일 수 있음
- **출력:** `results/X102_nbm_chainfold.md`, `results/X102_curves.csv.gz`, `results/X102_groups.csv` (group hash, trial 수, fold)

### X103. 측정: clock gating을 넣은 sky130 post-layout 전력 (현재 RTL) (2026-12-02 16:30, J11–J16 시스템 리뷰 "에너지 이득 없음, clock gating 없음"; 실행 전에 고정)

- **동기:** X90의 76.0 mW 가운데 79 %가 활동과 무관하다 (clock tree, flop clock pin, SRAM macro). 그래서 쪽당 에너지가 최적화 Cortex-M4 bound와 같은 수준이다 (표 I). X89 · X90은 STA/LTA lane을 넣기 전의 RTL이다
- **build (둘 다 현재 RTL, 3 slot 병렬, `ISP_ASIC_SRAM`):**
  - `par4`: X89 흐름 그대로 (clock gating 없음). 현재 RTL에서의 기준이다
  - `par4cg`: `par4`에 두 가지를 더한다. (1) Yosys clock gate 추론 (ORFS `INFER_CLKGATES=1`, `INFER_CLKGATES_MIN_NET_SIZE=8`; 같은 clock · enable을 쓰는 flop 8개 이상 묶음만 ICG `sky130_fd_sc_hd__dlclkp_1`로 바꿈). (2) RTL build 선택 `ISP_ASIC_CG` (ASIC 전용): SRAM macro의 두 port clock을 각각 ICG로 gating한다. enable은 port 0 = `take_ext` (쓰기), port 1 = `rd_en` (읽기)로, 원래 `csb`와 같은 신호다. macro의 liberty는 clock edge마다 `csb`와 무관하게 같은 내부 전력을 매기므로, macro 전력을 줄이는 방법은 clock gating뿐이다
- **흐름:** X89와 같음 (ORFS docker, sky130hd, 20 ns, utilization 40 %). `NUM_CORES=2`로 build를 하나씩 돌린다 (worker 2개 규칙)
- **기능 판정:** (a) 기본 build의 단위 regression 122/0 (바뀌지 않음). (b) `ISP_ASIC_SRAM` + `ISP_ASIC_CG` RTL (ICG 행동 model: CLK가 low일 때 GATE를 latch, GCLK = CLK AND latch; liberty statetable의 뜻 그대로)의 단위 regression 122/0. 둘 중 하나라도 실패하면 P&R을 하지 않는다
- **전력 유효성 관문 (X90과 같음):** 두 build의 routed netlist에서 시험 87을 gate 수준으로 돌리고, RTL 사본과 매 clock 출력을 비교한다. PASS와 불일치 0일 때만 전력을 보고한다. ICG cell의 gate model은 위 행동 model과 같다 (`lib2v.py`는 statetable cell을 만들지 못하므로 손으로 쓴다)
- **측정:** (i) 시험 87 전체의 전력 (X90과 같은 방법), (ii) 바쁜 구간의 전력 (RTL 사본의 `busy`가 처음 오른 시각부터 마지막으로 내린 시각까지, `read_vcd -begin_time/-end_time`), 성분 (sequential, combinational, clock, macro), std cell 면적, ICG 수, WNS, 배선 DRC. 쪽당 에너지 = (ii)의 전력 × 쪽당 처리 시간 122–143 µs + 기다리는 core 0.94 µJ (X80과 같은 식)
- **예측 (미리 적음):** G1 두 build 모두 20 ns에서 WNS ≥ 0, 배선 DRC 0. G2 `par4cg`의 std cell 면적 ≤ 1.05 × `par4`. G3 `par4cg`의 시험 87 전체 전력 ≤ 0.6 × `par4`. G4 `par4cg`의 macro 전력 ≤ 0.5 × `par4`. G5 `par4cg`의 쪽당 에너지 (core 포함) 상한이 최적화 Cortex-M4 bound 하한 9.5 µJ보다 작다 (지금은 10.2–11.8 µJ)
- **해석 한계:** post-layout 추정이고 silicon이 아니다. macro 전력은 compiler model이다 (clock edge마다 같은 값이라 clock gating 효과가 이 model에 크게 좌우된다). 지연 0 시뮬레이션이라 glitch 전력이 없다. 시험 87 하나뿐이다. X89의 macro 주변 전원망 short는 그대로 남는다 (signoff 아님). M4는 측정이 아니라 static bound다
- **출력:** `results/X103_clock_gating.md`, report `hw/asic/reports/par4`, `hw/asic/reports/par4cg`
- **변경 (2026-12-03 08:40, par4cg 결과 전, 정진님 승인):** 첫 `par4cg` run (`PLACE_DENSITY` 0.60, 기본값)은 CTS가 clock gate 161개를 3,187개로 복제 · 1,261개를 clkbuf_16 크기로 키운 뒤 상세 배선이 수렴하지 않아 (11 iteration, 위반 140k → 56.6k, 약 13시간) 멈췄다. 배치 혼잡도도 목표 1.01에 못 닿았다 (1.020; `par4`는 1.007). `par4cg`만 `PLACE_DENSITY = 0.35`로 다시 돌린다 (die · utilization 40 % · macro 위치는 그대로, cell을 고르게 펴서 CTS가 넣는 gate 자리를 만든다). 판정 G1–G5는 그대로. 배치 밀도 차이는 배선 길이로 전력에 들어가므로 결과에 두 build의 전체 배선 길이를 함께 적는다. 그래도 수렴하지 않으면 `INFER_CLKGATES_MIN_NET_SIZE`를 16으로 올리고 이것도 설계 변경으로 기록한다

### X105. 측정: 같은 공정 (sky130) 범용 core 기준선 — firmware 검출기의 page당 에너지 (2026-12-02 17:21, A1 리뷰 "기준선이 약하다", ARGUMENT 21 P2; 실행 전에 고정)

- **동기:** 지금 MCU 기준은 Cortex-M4 static bound (측정 아님)와 nRF52840 cycle당 에너지 (다른 공정)다. 가속기와 같은 공정 · 같은 흐름 · 같은 활동 측정으로 core의 page당 에너지를 잰다
- **대상 core:** SoC의 RV32IM core (`RISCV_TOP_netlist_ce`, Verilator 흐름이 Xilinx primitive를 평범한 logic으로 펼친 `hw/sim/verilator/core_ce_flat.v`; float 곱셈기의 DSP 4개는 firmware가 쓰지 않아 X83 시뮬레이션과 같이 stub) + 정수 register file (`REG_FILE`, 32 × 32 flop). custom float register file (CRF)은 firmware가 쓰지 않으므로 읽기 0으로 묶는다 (그 logic은 합성에서 지워진다). 새 ASIC wrapper `core_asic` (hw/asic/core/)
- **build:** X103과 같은 ORFS 흐름 (sky130hd, 20 ns, utilization 40 %, `NUM_CORES=2`, ORFS 실행은 한 번에 하나). `core` (clock gating 없음)와 `core_cg` (X103 `par4cg`와 같은 `INFER_CLKGATES=1`, `MIN_NET_SIZE=8`)
- **workload와 창:** `hw/sw/bench_page.c`의 X83 최적화 running mean firmware (FIR 펼침, O3), page 4개. full-SoC 시뮬레이션에서 core 자리에 routed netlist (gate model은 lib2v)를 넣고, 나머지 SoC는 RTL. (a) **firmware 창** = 최적화 firmware 구간의 앞뒤 cycle counter 읽기 사이, (b) **기다리는 core 창** = 가속기 running mode 구간 (B2)에서 core가 DMA · 가속기를 polling하는 동안. 창의 cycle 번호는 같은 firmware의 RTL 실행에서 먼저 얻는다 (core는 cycle 단위로 같아야 함, 아래 관문)
- **유효성 관문:** gate 수준 실행이 RTL 실행과 같은 UART 출력 (RESULT: PASS, 같은 cycle 수 출력)을 내야 전력을 보고한다
- **memory 에너지:** core의 명령 fetch와 data 접근 횟수를 시뮬레이션에서 센다. (i) **core logic만** (memory 0) = core 에너지의 하한, (ii) + OpenRAM sky130 macro 모델의 접근당 에너지 (가속기 page buffer와 같은 model, 접근한 bank만 clock) — 두 값을 모두 보고하고 결론은 (i)로 낸다
- **비교 양 (page당):** E_fw = P_fw × T_fw. 기호: P_fw = firmware 창의 core 전력, T_fw = 측정 page당 cycle × 20 ns. 가속기 쪽 E_acc = P_acc,busy × 122–143 µs (X103) + P_wait × 같은 시간. 기호: P_acc,busy = X103의 바쁜 구간 전력, P_wait = 기다리는 core 창의 core 전력 (지금의 0.94 µJ 추정을 대체)
- **예측 (미리 적음):** H1 (i) core logic만의 E_fw ≥ 3 × E_acc (clock gating을 둘 다 넣은 값끼리, 둘 다 뺀 값끼리 각각). H2 core 면적 (std cell) < 가속기 logic 면적. H3 firmware 창의 page당 cycle이 X83 측정 (303,132)의 ±2 % 안
- **해석 한계:** core는 FPGA용으로 mapping된 netlist를 다시 합성한 것이라 처음부터 ASIC으로 합성한 core보다 클 수 있다 (그래서 면적 비교는 보조). Cortex-M4 같은 상용 MCU의 실측이 아니다. memory 모델은 compiler 출력이다. post-layout 추정이다
- **출력:** `results/X105_core_baseline.md`, report `hw/asic/reports/core`, `hw/asic/reports/core_cg`

### X109. 기준선: 유한 창 검출기 — L page 안에서 stream과 정확히 같은 답을 내는 검출기와 재귀 검출기 비교 (2026-12-02 17:50, A1 리뷰 우려 3 "재귀는 스스로 만든 문제", ARGUMENT 21 (8); 실행 전에 고정)

- **동기:** 창이 L page 안에 들어가는 유한 창 (boxcar) 검출기는 lookback L로 돌리면 stream 답과 구성상 정확히 같다 (시작 문제가 없다). 재귀 검출기 (running mean)를 쓰는 이유를 결과로 보인다
- **FW 검출기 (새, `dets.py`):** b[n] = 마지막 W sample의 평균, s[n] = C × (마지막 W개의 |y[i] − b[i]| 평균), 결정 (y − b) / s > k (D2와 같은 결정 꼴, C = √(π/2)). 기호: W = 창 길이 [sample], y = filter 출력. 창이 쌓이기 전 (run 처음)에는 있는 sample만으로 평균
- **검출기 (variant `x109`, X48과 같은 신호 7종 · 채점 (page 16부터) · held-out 선택):** SE33 = stateful D2 (기준, X48과 같음), PL = page-local R2w, G2 = 재귀 lookback L = 2 (page 통계 시작), **FW2** = FW를 lookback L = 2로 (W ∈ {256, 512, 1,024, 2,048}; 2W − 1 ≤ 2P이므로 page k의 답이 stream FW와 정확히 같음), **FWs** = FW를 trial 전체에 stream으로 (같은 W)
- **지표:** held-out recall 0.95의 byte (X41)를 SE33 대비 비로; 신호 7종 기하평균 (95 % t 구간)과 최악값. 후보 수 비 = byte 비 (W2 고정)
- **판정 (미리 적음):** Q1 (관문) FW2와 FWs의 채점 구간 결정이 모두 같다 (불일치 0; 아니면 구현 오류로 보고 판정 안 함). Q2 FW2 / SE33 기하평균이 [0.90, 1.10] 안이면 "유한 창도 경쟁력 있음". Q3 G2 / FW2 기하평균의 95 % 구간 상한 ≤ 1.05이면 "재귀 lookback이 유한 창보다 나쁘지 않음", 하한 > 1.05이면 "유한 창이 낫다", 그 밖은 "결론 없음"
- **비용 비교 (분석, data 없음):** 읽기는 둘 다 q + L. 상태 기억: 재귀 = (b, s) register 2개; FW = W개의 y와 W개의 |y − b| (2W × 16 bit, W = 2,048이면 8 KB) + 빠져나가는 sample을 빼는 경로. 그래서 Q3이 "나쁘지 않음"이면 재귀는 같은 정확도를 O(1) 상태로 낸다는 근거가 된다
- **해석 한계:** 설계 신호 (실제 배경 + 합성 주입 5종, ECG 2종)뿐이다. 동물 외 실제 event 신호 묶음은 데이터를 확보한 뒤 같은 규칙으로 추가한다
- **출력:** `results/X109_finite_window.md`, `results/X109_matched_bytes.csv`

### X111. 확인 (ARGUMENT 28.4 E1 · E2): 연속 warm-up의 질의 경계 의존과 network trigger (2026-12-02 18:50, A2 위험 3; 논증 28절 뒤, 실행 전에 고정)

- **data:** Ridgecrest 2019 (X26 · X43과 같음: station 6개 × 48 h, 20 Hz, 1–9 Hz front-end, X29a 이득). C1 domain의 지진 실제 data다 (지금 local에 있음). page = 2,048 sample = 102.4 s
- **방식:** page k의 답을 warm-up W page로 낸다 (`lookback(fn, W)`: page k − W의 page 통계로 시작해 page k까지). 연속 warm-up CW_L에서 질의가 page k에서 시작하면 W = L, 질의 안 깊은 곳 (32 page 뒤)이면 W = L + 32. 엇갈린 schedule (s = 1)은 언제나 W = L이다 (23절, 구성상 같은 답)
- **검출기:** running mean (구조 (T_b, T_s) ∈ {32, 128, 512} × {512, 2,048, 8,192}), recursive STA/LTA (X43 구조 (sta, lta) ∈ {8, 16, 32} × {256, 1,024, 4,096}); threshold k ∈ {3, 4, 5, 6} (STA/LTA는 X43의 ratio grid 중 2.5, 3, 4, 5)
- **L:** L = 2와 L* = ⌈(T_s / P) ln(1/ε)⌉ (ε = 0.05; STA/LTA는 T_s 대신 lta)
- **E1 지표:** page k (k ≥ L + 32)에서 W = L과 W = L + 32의 page 단위 event 집합이 다른 page 비율 (둘 중 하나라도 event가 있는 page 중). station · 구조 · k마다
- **E2 지표 (network trigger):** 같은 시각 창 10 s 안에 station 6개 중 3개 이상에 event가 있으면 network trigger 1개 (화산 감시의 정족수 방식). station마다 질의 계획을 무작위로 (질의 길이 1–8 page 균일, 시작은 이어서; seed 0–19) 정해 CW_L로 답을 모으고, network trigger 집합이 '모든 page를 W = L + 32로 낸 경우'와 다른 비율 (대칭차 / 합집합)을 계획 20개에서 평균. SS (W = L 고정)는 계획과 무관하게 한 집합 (구성상)
- **예측 (미리 적음):** E1a L = 2에서 불일치율은 T_s / (L P)가 클수록 크다 (running mean: T_s = 512에서 < 1 %, T_s = 8,192에서 > 1 %; 구조 9개의 순위 상관 Spearman ρ > 0.5). E1b L = L*에서 모든 구조의 불일치율 ≤ 2 %. E2 CW_L (L = 2)의 network trigger 집합 변동이 계획 사이에 0보다 크다 (T_s = 8,192 구조에서 평균 > 1 %), SS는 0
- **해석 한계:** 실제 event 하나 data (Ridgecrest, 여진 많음). 정확도가 아니라 일관성 지표다. SS의 0은 구성상 (구현 확인으로 무작위 page 100개에서 질의 시작 3곳의 답이 같은지 본다)
- **출력:** `results/X111_cut_dependence.md`

## 3. 일정 요약

```
 11/26 X0a, X0b, X1 -- 11/28 X7 -- 11/30 X1b, X3 -- 12/3 X2, X4, X6 -- 12/6 X5 -- 12/10 원고
```
