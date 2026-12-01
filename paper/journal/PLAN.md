# Journal 원고 계획 (2026-11-30, 긴 형식 SCI Q1)

사용자 결정 (11/30 16:05): 4쪽 ESL letter 대신 긴 형식 SCI Q1 journal에 도전한다. `paper/esl_v4`는 v4.5 (62289d8)로 동결하고, 그 원고의 알려진 오류 (SPEC/CHANGELOG.md "리뷰 O" 항목)는 여기서 고친다.

## 1. venue와 투고 시점

- **장비 결정 (12/1 17시, 사용자): 지금 있는 FPGA (Arty A7-100T)만으로 진행.** 12월 순서: (1) board의 실제 QSPI flash를 읽기 경로에 연결 (emulator 대체, bit-exact · 지연), (2) XADC로 datapath 전력, (3) 원고 TCAS-I 분량 · Related Work (선행 판정 반영), (4) 수업 deck. NAND 에너지는 datasheet, Cortex-M4는 추정으로 명시. 논증 · 시스템 기준: `ARGUMENT.md`, `SYSTEM.md`
- **venue 결정 (12/1 15시, 사용자): IEEE TCAS-I, 아키텍처 중심으로 서술.** 구성: workload · 병목 (제안서의 "data를 덜 옮긴다 → SW는 계산 병목 → HW 가속" 사슬, X80) → 질의 모양 문제 → 설계 공간 표 (시작 방식 · 하드웨어 기법 · cycle · 정확도) → 분석 (설계 근거) → Architecture (page buffer, reversed replay, 3 staggered slot, keep bit, Q.16) → 평가 (구현 비용, 시스템, 정확도). 원고 14쪽 → TCAS-I 분량 기준을 확인하고 줄여야 함. 남은 약점: 실측 전력 · post-layout 없음 (sky130 합성 면적, Vivado 추정, board 전류만), 실제 NAND 없음
- **J4 판단 (12/1 01:1x, 판단 규칙 적용):** J4 가상 리뷰 (commit 64233a4) 시스템 0/5/38/57, 방법론 1/6/43/50 → reject 평균 53.5 % > 50 %. 11/30 22:48에 사용자와 정한 규칙대로 **목표 venue를 IEEE Sensors Journal로 바꾸고 원리 · 설계 지침 중심으로 쓴다** (되돌릴 수 있는 계획 변경; 투고 직전 사용자 확인). 두 리뷰어 모두 상위 3개 요구를 채우면 reject 20 % (시스템 5/30/45/20, 방법론 4/26/50/20)라고 했다. 공통 요구: 주장을 등록 판정 수준으로, 독립 data 재현 (한 밤 · 6 녹음기 한계), held-out 지표 (R1은 knob이 oracle), 시스템 시나리오 (query-time filter 동기, 저장 상태 menu 비용, 24 kHz audio는 1 Gbit NAND에 47분만 들어감), ASIC · 실제 flash. 12월에 독립 재현이 확인되면 12/14에 IoT-J 재검토
- **J5 (12/1 04시, commit 7fa865e):** reject 평균 Sensors J 45 %, IoT-J 63.5 %. 두 리뷰어 모두 상위 3개를 채우면 Sensors J reject 15 %. 12월 1순위: unit 안 시간 분할 선택으로 미리 등록한 독립 확인 (새 녹음, 10–15 unit), 2순위: fixed-point datapath로 BirdVox 확인과 실제 SPI NAND 측정, 3순위: 자연 data byte로 에너지

- **사용자 결정 (11/30 16:5x):** 자동화 동안 추천대로 진행. **투고는 2027년 1–2월, 3월로 넘기지 않는다.** journal은 상시 투고라 venue가 아니라 준비가 시점을 정한다
- **선택: IEEE Internet of Things Journal** (상시 투고, Q1로 알려짐 — 투고 전 JCR 확인). 대안: IEEE Sensors Journal (범위가 맞지 않다는 판정을 받으면)
- 형식: IEEE journal 2단 (`IEEEtran`, journal mode). 아래 후보 모두에 이 형식으로 맞출 수 있다
- IoT-J를 고른 이유: sensor node의 저장 · 질의 · 무선 에너지와 HW를 한 system으로 다루는 논문의 범위에 가장 가깝다
- 대안: IEEE Sensors Journal (sensor system, 검출 쪽), ACM TOSN (archival sensor network 선행 연구와 바로 이어짐, 단일 칼럼), IEEE TCAS-I (datapath 중심)
- **투고 전에 확인할 것:** 최신 JCR 분기 (해마다 바뀜), 쪽수 제한과 초과 요금, 확장판 규정

## 2. 주장 (journal 버전)

요청 형태 (어느 page부터 읽는가)와 무관하게 page마다 같은 답을 내는 flash read-path 검출의 설계 연구:

1. **특성화:** lookback L에 따른 정확도와 에너지를 recursive 검출기 (running mean)와 창 길이 검출기 (STA/LTA)에 대해 설계 data, 자연 data, 설계에 안 쓴 data에서 잰다
2. **설계 지침:**
   - L = 2는 안전하다 (설계 data 0.99배, 0.96–1.02; unseen data에서도 기준 통과)
   - page-local 비용은 조건부다 (주입 비정상 배경에서 1.20배, 0.98–1.48, false alarm 1.9배; 자연 / unseen data에서는 안 보임)
   - recursive 검출기는 버퍼의 page를 거꾸로 돌린 시작값으로 비용 대부분을 읽기 없이 지운다 (1.04배)
   - 창 길이 검출기는 창만큼 lookback이 필요하다 (지진 STA/LTA)
   - 에너지 최적 선택은 radio와 질의 형태에 달렸다
3. **검증된 datapath:** page-local, 거꾸로 시작 (만들 예정), lookback (3 slot, keep bit)을 모두 지원하고 RTL / board에서 bit-exact, 전력 실측

## 3. 구성과 출처

| 절 | 내용 | 있는 결과 | 새로 필요 |
|---|---|---|---|
| I | 서론 | v4.5 서론 | 주장 2–3 반영 |
| II | 배경 · 선행 연구 | v4.5 + 리뷰 지적 (warm-up / backcasting, keyframe, overlap-save, sliding-window aggregation) | 정리 |
| III | 문제: 요청 형태 의존 | page 일치 시험, warm-up (X32, X34, X35) | — |
| IV | 답의 종류와 read model | page-local, 거꾸로 시작, lookback (두 시작), K page 재시작, 쓰기 때 state / sketch (X39, X44) | — |
| V | datapath | 3 slot (Q30), keep bit (Q29), cycle, Vivado | 거꾸로 시작 HW, ASIC 추정 |
| VI | 평가 방법 | 7 signal, LOGO, 1차 / 2차 지표, 같은 recall 비교, 사전 규칙, deviation | 채점 구간 0 / 4 / 16 모두 보고 |
| VII-A | 정확도 대 lookback | X37, X41, X47, X48 | 두 지표 × 세 구간 표 |
| VII-B | 비용이 어디서 오나 | X37 분해, fold 진단 | — |
| VII-C | robustness | SNR (X46b), seed (X40), shared knob | group 단위 계층 bootstrap |
| VII-D | 자연 event | 지진 (X43) | **자연 비정상 배경 data** |
| VII-E | 설계에 안 쓴 data | X49 (구분 못 한 시험으로 정직하게) | — |
| VII-F | 에너지 | X36, X36_x48 | **board 전력 실측** |
| VII-G | 검증 | X38, X45, E3 | 거꾸로 시작 경로 |
| VIII | 논의: 설계 지침, 한계 | — | — |

## 4. 부족한 것 (우선순위, 예상 시간)

**11/30 밤 (X55, X56):** 자연 data에서 page-local 손실이 확인됐다 (BirdVox 새 구간, 판정 규칙 미리 고정: recall −0.19, 거꾸로 시작도 못 고침, lookback은 유지). page 크기만 바꾼 기전 시험 (X56, 예측 미리 고정)에서는 page가 길수록 손실이 단조로 줄어 설명이 지지됐다 (43 ms −0.23 → 341 ms −0.02). 논문의 중심을 "lookback (3 slot)이 필요한 경우와 그 비용"으로 옮긴다. 설계 규칙: lookback 길이 L × P가 event 길이를 덮어야 한다 (L: lookback page 수, P: page당 sample 수). 다음 확인은 아래 1번의 dataset 계획 (조사 보고서는 git 밖 local: `tmp/reports/페이지 로컬 검출 데이터셋 후보.md`)

**11/30 저녁 상태:** 거꾸로 시작 HW 검증 완료 (RTL / board 74/74, E3 280/280, cycle), 전력 실측 완료 (on-board sensor, X54 / X54b), 통계 보강 완료 (X53 bootstrap, 1차 / 2차 지표), 자연 data X52 (BirdVox)는 **결론 없음**: 진폭 검출기가 tonal call을 거의 못 잡음 (recall 0.02–0.11). 남은 핵심은 "검출기가 잡을 수 있는 자연 event가 비정상 배경 위에 있는 data"와 ASIC 추정

1. **두 번째 자연 domain과 음성 대조군 (가장 중요).** 리뷰어 모두의 1순위였던 "주입 신호에서만 보인다"는 X55로 답했고, 남은 요구는 다른 data에서의 재현이다. battery sensor node나 wearable이 기록한 signal이어야 한다. 후보는 손실이 날 조건으로 미리 나눈다. r = d / T_page, n = λ × T_page (d: event envelope 길이 [s], T_page = 2,048 / f_s: page 길이 [s], f_s: sampling rate [Hz], λ: event 발생률 [1/s], n: page당 평균 event 수). 예측: r ≳ 1이고 n ≪ 1이면 page-local 손실, n ≳ 1 (촘촘한 주기 event)이면 현재 page와 앞 page가 똑같이 오염돼 손실 없음
   - **양성 재현:** DCASE 2024 Task 5 PB / PB24 (Baltic 철새 flight call, 44.1 kHz → page 46 ms, onset label 있음; 녹음기 전원과 licence 확인 중), 숲 총성 (Belize AudioMoth clip으로 pilot → Congo ELP SWIFT 연속 녹음으로 확인, 8 kHz → page 256 ms; 총성 envelope 길이 r 확인 중)
   - **음성 대조군 (손실 없음 예측):** CinC 2016 심음 (2 kHz → page 1.02 s, page마다 심장 주기 약 1개), Icentia11k (battery chest patch ECG, 250 Hz → page 8.2 s). 여기서 손실이 나오면 설명이 틀린 것이다
   - **밀도 dose-response (선택):** Kīlauea 2018 summit 지진 (100 Hz → page 20.5 s, collapse 62회마다 1–3일 crescendo로 n이 오름)
   - **page 단위 배경 전환 (선택, supplement 또는 후속):** BUT QDB (Faros 180 wearable ECG, 잡음 수준 전환 label, beat label 없음), SINGA:PURA (node 전원 확인 중)
   - 모든 시험은 X55 틀을 쓴다: 규칙 미리 고정, feasibility (stateful recall ≥ 0.3), unit별 차의 95 % t, equivalence margin 0.05. 대조군은 event가 모든 page에 있어 byte 예산 지표가 포화할 수 있으므로 지표를 따로 정한다
   - 큰 download (Icentia11k subset 약 20 GB, Congo site-day 약 1.4 GB 단위)는 사용자 확인 뒤
2. **board 전력 실측 (사용자).** 절차와 program 준비됨: `results/board_v3/R4_power_procedure.md`. 0.5일
3. **거꾸로 시작 HW (Q31).** page buffer를 거꾸로 replay하는 pass. 예상 3–4시간 + 평가. **11/30 시작**
4. **ASIC 추정 (3 slot datapath).** 지금 추정은 이전 PACT datapath 기준. 0.5일
5. **통계 보강.** 두 지표와 세 채점 구간을 모두 보고, group 수가 적은 signal을 반영한 계층 bootstrap. 0.5일
6. 창 길이 검출기 (STA/LTA)의 lookback 경로 (firmware 또는 HW): 선택
7. **원고:** 10–14쪽, supplement 표 재사용. 3–4일

## 4b. 12/1 자동화 뒤 상태와 12월 계획 (목표 Sensors J, 12/14에 IoT-J 재검토)

**12/1에 확인된 것:** page-local 손실 (BirdVox 두 표본, knob까지 held-out으로 6 unit 모두; datapath 정수 정의에서도 같음, X69), 원인 = 시작 통계 안의 call (X66: call 위치 가리기 > 무작위 가리기), 최근 가중 write-time sketch는 탐색에서 상태를 만들지만 확인은 결론 없음 (X65)이고 archival node에서는 lookback이 싸다 (X64b).
**12/1 낮 X75 (16 unit 등록 확인 실험, 사용자 download 승인):** 미리 정한 포함 규칙으로 7 unit만 실행 가능 → **판정 안 함 (검정력 부족)**. HARP 저주파 대왕고래는 9개 중 2개만 실행 가능 (진폭 검출기가 recall < 0.3이거나 오경보가 예산을 넘음), SoundTrap B call 2/3, 대구 2/2, ABZ 1/2. 포함 7 unit 기술값 −0.075 (−0.154 … +0.004), 6/7 음수. 예측 조건 셋 지지 안 됨. → 다음 확인 실험 (X76)은 **실행 가능한 종류만** (SoundTrap B call, 대구, ABZ 등)으로 새 unit ≥ 10개, X76만으로 판정 (후보 조사 `tmp/me/paper/1201-x76-candidates.md`, download는 승인 필요)

**12/1 오후: 원고를 분석 중심으로 재구성 (사용자: "펀치라인과 data 없는 논리 논증이 없어 주장이 흔들린다").** 명제 1 (질의 모양 무관 → 창 함수, 정확한 상태는 write-time 저장뿐), 명제 2 (인과적 시작의 오차 ≤ (1−1/T)^{LP} × 시작 오차), 명제 3 (비인과적 시작은 자기 가림: event 몫 > 1/(kCκ)이면 SNR과 무관하게 놓침, page-local 손실에 상한 없음). T1 합성 검산이 두 bound와 일치. X75 2차: 미리 등록한 lookback L = 2 동등 **확인** (+0.000, −0.012 … +0.012; 7 unit), 거꾸로 시작 −0.093. X77 (탐색): 독립 20 unit −0.054, 16/20 음수. 노트 `tmp/me/paper/1201-theory.md`

**확인되지 않은 것:** 독립 data 재현 (참고래 X67 판정 불가 · 탐색에서 10 unit 중 8개 손실, 대왕고래 SM10 손실 없음, 총성 SM3 손실 없음), lookback 동등 (±0.05 안 보임), 선택적 올림 (SM6 no-go), 어느 data에서 손실이 날지 예측하는 조건 (SM11 반박).

| 순위 | 할 일 | 끝 조건 |
|---|---|---|
| 1 | **(X75: 판정 안 함, 실행 가능 7/16 → X76: 실행 가능한 종류의 새 unit ≥ 10개)** 독립 확인 실험 (등록 초안 `tmp/me/paper/1202-confirmatory-protocol.md`; 효과 0.07, SD 0.08 → 독립 unit 16개; 후보 16 unit · 12.4 GB 확보 (DCLDE 2015/2018 HARP 9, SanctSound 5, BioDCASE 2), download 승인 필요):** 새 녹음 (참고래 등 약한 call, 10–15 unit), **unit 안 시간 분할 선택** (앞 절반으로 고르고 뒤 절반으로 채점)과 held-out 보간 지표를 미리 등록, 검정력 계산 (unit 사이 SD 0.025–0.075 → 6–25 unit) | 12/14 |
| 2 | 손실 크기를 정하는 변수 비교 (call의 page 몫, precision, recall 기울기, call 길이 / page; BirdVox, 참고래, 대왕고래, 총성) → 예측 조건을 가설로 세워 1의 data에서 미리 시험 | 12/14 |
| 3 | 실제 SPI NAND를 board에 붙여 읽기 시간과 에너지 측정, query latency 보고 | 12/20 |
| 4 | ASIC 추정 (활동 기반 전력, slot · reversed replay · sketch 쓰기 경로) | 12/20 |
| 5 | 자연 data byte (BirdVox, 참고래)로 에너지 순위, 검출 event당 에너지 | 12/20 |
| 6 | 공개 등록 (OSF 또는 tagged public repo)와 code · trial list 공개 | 투고 전 |
| 7 | 12/14 판단: 1이 확인되면 IoT-J 재검토, 아니면 Sensors J (원리 · 설계 지침, 한 data 확인) | 12/14 |

## 5. 일정 (투고 1–2월, 3월 넘기지 않음)

| 기간 | 할 일 | 끝 조건 |
|---|---|---|
| 11/30 | Q31 HW 검증, 전력 실측 (X54), 통계 보강 (X53), BirdVox X52 / X55 / X56, dataset 조사 | 완료 |
| 12/1–12/3 | PB / PB24 재현 (battery 규칙 통과 시; 12/14 판단에 양성 재현이 필요해서 맨 앞). call이 BirdVox보다 3–6배 드물어 구간 선택 규칙과 44.1 kHz front-end를 실행 전에 고정 | 결과 파일 |
| 12/3–12/5 | 음성 대조군: CinC 2016 심음, Icentia11k subset (download 크기 확인 뒤) | 결과 파일 |
| 12/6–12/12 | 총성 pilot (Belize, onset 수작업 label), ASIC 추정 | 결과 파일 |
| 12/13–12/20 | 총성 확인 (Congo, 시각 확보 시) 또는 Kīlauea density sweep. **12/14 판단** (IoT-J 유지 / Sensors J) | **12/20 실험 동결** |
| 12/16 | 수업 발표 (deck은 그대로) | |
| 12/17–1/10 | 전체 초고 (10–14쪽), 지환님 검토, 가상 리뷰 2회 | 초고 완성 |
| 1/11–1/31 | 수정, supplement, cover letter | **목표 투고 1/31** |
| 2/1–2/28 | 여유 (늦어도 2/28 투고) | 3월로 넘기지 않음 |

- 범위를 맞추려고 뺄 수 있는 것: ASIC 추정 (없으면 FPGA 수와 한계로), Kīlauea, BUT QDB / SINGA:PURA, STA/LTA HW 경로 (빼기로 함). 빼면 안 되는 것: 두 번째 자연 domain 재현 1개 (PB 또는 총성), 음성 대조군 1개

## 6. 결정할 것

- 사용자: 큰 download 승인 (Icentia11k subset, Congo site-day), 투고 전 최종 확인
- 지환님: Q25–Q31 검토, merge 시점, 원고 공저 범위
