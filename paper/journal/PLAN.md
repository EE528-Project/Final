# Journal 원고 계획 (2026-11-30, 긴 형식 SCI Q1)

사용자 결정 (11/30 16:05): 4쪽 ESL letter 대신 긴 형식 SCI Q1 journal에 도전한다. `paper/esl_v4`는 v4.5 (62289d8)로 동결하고, 그 원고의 알려진 오류 (SPEC/CHANGELOG.md "리뷰 O" 항목)는 여기서 고친다.

## 1. venue와 투고 시점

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

**11/30 밤 (X55):** 자연 data에서 page-local 손실이 확인됐다 (BirdVox 새 구간, 판정 규칙 미리 고정: recall −0.19, 거꾸로 시작도 못 고침, lookback은 유지). 논문의 중심을 "lookback (3 slot)이 필요한 경우와 그 비용"으로 옮긴다. 다음 확인: 두 번째 자연 domain (dataset 조사 결과 참고), page 길이 / event 길이를 바꾼 기전 시험

**11/30 저녁 상태:** 거꾸로 시작 HW 검증 완료 (RTL / board 74/74, E3 280/280, cycle), 전력 실측 완료 (on-board sensor, X54 / X54b), 통계 보강 완료 (X53 bootstrap, 1차 / 2차 지표), 자연 data X52 (BirdVox)는 **결론 없음**: 진폭 검출기가 tonal call을 거의 못 잡음 (recall 0.02–0.11). 남은 핵심은 "검출기가 잡을 수 있는 자연 event가 비정상 배경 위에 있는 data"와 ASIC 추정

1. **자연 비정상 배경의 실제 event data (가장 중요).** 리뷰어 모두의 1순위: page-local 비용이 주입 신호에서만 보인다. battery sensor node가 기록하는 signal이어야 한다. 후보:
   - BirdVox-full-night: 자율 녹음 장치 (sensor node)의 야간 철새 call, 사람 annotation, 바람 · 곤충 등 비정상 배경
   - 실제 환경 소리 event data (TUT / DCASE의 실제 녹음, annotation 있음)
   - wearable EEG의 seizure (CHB-MIT): event가 길어서 검출 정의를 따로 정해야 함
   - 예상: data 받기 + trial 생성 + 실행 1–2일. 큰 download는 사용자 확인 뒤
2. **board 전력 실측 (사용자).** 절차와 program 준비됨: `results/board_v3/R4_power_procedure.md`. 0.5일
3. **거꾸로 시작 HW (Q31).** page buffer를 거꾸로 replay하는 pass. 예상 3–4시간 + 평가. **11/30 시작**
4. **ASIC 추정 (3 slot datapath).** 지금 추정은 이전 PACT datapath 기준. 0.5일
5. **통계 보강.** 두 지표와 세 채점 구간을 모두 보고, group 수가 적은 signal을 반영한 계층 bootstrap. 0.5일
6. 창 길이 검출기 (STA/LTA)의 lookback 경로 (firmware 또는 HW): 선택
7. **원고:** 10–14쪽, supplement 표 재사용. 3–4일

## 5. 일정 (투고 1–2월, 3월 넘기지 않음)

| 기간 | 할 일 | 끝 조건 |
|---|---|---|
| 11/30 | 거꾸로 시작 HW (Q31) RTL / board 검증, 자연 data X52 (BirdVox) 규칙과 첫 실행 | 결과 파일 |
| 12/1–12/12 | 전력 실측 (사용자), 통계 보강, ASIC 추정 (가능하면), 그림 1 갱신 | 실험 동결 후보 |
| 12/16 | 수업 발표 (deck은 그대로) | |
| 12/17–1/10 | 전체 초고 (10–14쪽), 지환님 검토, 가상 리뷰 2회 | 초고 완성 |
| 1/11–1/31 | 수정, supplement, cover letter | **목표 투고 1/31** |
| 2/1–2/28 | 여유 (늦어도 2/28 투고) | 3월로 넘기지 않음 |

- 범위를 맞추려고 뺄 수 있는 것: ASIC 추정 (없으면 FPGA 수와 한계로), STA/LTA HW 경로 (빼기로 함). 빼면 안 되는 것: 자연 data (X52), 전력 실측, 거꾸로 시작 HW 검증

## 6. 결정할 것

- 사용자: venue 확정, 자연 data 후보 선택 (특히 큰 download), 전력 측정 일정
- 지환님: Q25–Q31 검토, merge 시점, 원고 공저 범위
