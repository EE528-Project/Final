# 12/1 저녁 – 12/2 16:00 자동화 요약 (branch `tmp`)

기준 문서: `paper/journal/ARGUMENT.md` (15절 J9 수정 계획, 16절 일반화, 17절 SLO), `SYSTEM.md`. 기록 `SPEC/CHANGELOG.md`, 규칙 `SPEC/experiments.md` (X87–X97), 장부 `paper/journal/supplement.pdf`.

## 0. 한 줄 결론

**venue를 IEEE Sensors Journal로 바꿨다 (12/2 08:30, 정진님).** 공정한 기준 (최적화 Cortex-M4)에서 가속기는 하룻밤 scan이 5–11배 빠르지만 에너지는 같은 수준이고, TCAS-I 가상 리뷰는 두 번 연속 reject 약 60 %였다. 강점은 문제 정의, 원인 규명 (사전 등록 시험과 chance · 검열 대조), slot 구조족과 RTL · board bit-exact 검증이다.

## 1. 흐름

| 시각 | 일 | 결과 |
|---|---|---|
| 12/1 18–19시 | X87 folding | bit-exact 48/48, 3 slot 3,838 LUT (병렬 4,876), page당 137 → 178 µs |
| 19–20시 | X88 QSPI port (RTL · 시뮬레이션) | 8,448 읽기 오류 0, page당 16,468 clock |
| 20–21시 | X89 sky130 P&R (ORFS docker, 정진님 설치 동의) | 50 MHz, 배선 DRC 0, logic 0.772 mm² + SRAM 0.722 mm²; macro 전원망 short 521곳 (signoff 아님) |
| 21–22시 | X90 활동 기반 전력 | 유효성 관문 통과 (RTL과 매 clock 같음); 76.0 / 68.0 mW, 79–85 %가 clock · flop · SRAM (clock gating 없음) |
| 21시 | TCAS 12쪽 축약본, J9 리뷰 | arch reject 60, methods desk 15 / reject 45 |
| 22시 | 정정 E-1 · E-2 | 표 I의 8,601 cycle은 PACT 값 → running-mean board cycle; sky130 에너지 반영 |
| 22시 | X91 chance 기준선 | stateful +0.295, L = 2 +0.311, page-local +0.083 위; 손실은 event 수로 설명 안 됨 (+0.213) |
| 22시 | 분석 과장 수정 | R6 ≡ CFAR 삭제, 명제 2 · 3 범위, 따름정리 C → Heuristic C |
| 12/2 0–8시 | 사용자 '아키텍처 보강' → SPEC v4 3.7 recursive STA/LTA | X93 (software): page-local 손실 −0.347, L = 2 −0.12, 합성 예측 0/12 실패 (κ 상쇄, 사후 1–18 %) |
| 8시 | X92 RTL STA/LTA | regression 122/0, fold 8/8; +857 LUT / +183 FF (예측보다 큼: 가변 shift) |
| 8시 | X94 board v4 (flash emulator, SRAM만) | 50 MHz, E3 284/284 bit-exact |
| 8시 | X95 SLO | 에너지가 모든 설계의 재scan을 하루 약 1회로 묶음 → 가속의 이유는 세션 지연 |
| 8시 반 | J10 리뷰, 정정 E-3 | M4 추정이 둘 (compiled 156–199 k, 최적화 61–94 k) → 최적화 기준: 가속기 지연 5–11배, 에너지 동등 |
| 8시 반 | venue → IEEE Sensors J (정진님) | |
| 8시 반 | X97 자기 검열 시작 | 손실을 지우지 못함 (−0.187), 문턱 3 검열은 +0.05 |
| 9시 | Sensors J판 원고 (9쪽), J11 리뷰 (Sensors J 기준) | 시스템 reject 55 / major 37, 방법론 reject 50 / major 40; 수렴 warm-up이 싸고 정확해 slot 동기가 약함 (확인), 녹음 20.3 J/밤이 예산에서 빠짐 (확인) |
| 9–10시 | X96 board STA/LTA 74 trial | L = 0 · L = 2 모두 74/74 bit-exact, 4,678/4,678 page |
| 10:50 | 정진님: **측정 중심 재구성** | ARGUMENT 18: page 단위 정규화 실패 + 외생적 시작 세 가지 (sketch · warm-up · lookback) 비교 + 셋을 지원하는 flash-bound datapath |
| 11시 | X98 (새 구간 1,800, byte 정확히 일치, 기준 하나) | page-local −0.191 (6 unit 모두); **lookback L = 2가 sketch보다 0.045 나음** (6 unit 모두); L = 2 대 기준 +0.026 (동등 안 보임) |
| 11시– | Sensors J판 재구성 | 진행 중 |

## 2. 가상 리뷰

| 리뷰 | venue | 아키텍처 | 방법론 |
|---|---|---|---|
| J9 (12/1 21시) | TCAS-I | 60 / 35 / 4 / 1 | desk 15 / reject 45 / major 35 / minor+ 5 |
| J10 (12/2 8시) | TCAS-I | 60 / 34 / 5 / 1 | desk 20 / reject 45 / major 30 / minor+ 5 |
| J11 (12/2 9시) | Sensors J | 55 / 37 / 7 / 1 | 50 / 40 / 8 / 2 |

## 3. 정진님이 정할 것 · 알아 둘 것

- Sensors J판 원고 (`paper/journal/main_sensj.tex`) 검토
- 남은 약점: 정확도 확증이 BirdVox 한 밤 6 unit; 에너지 이득 없음 (clock gating 없는 구현); M4는 static bound (측정 아님)
- 수업 deck (12/16) 구성안 확인 대기
- download 누적 약 27.9 GB (ORFS image 4.86 GB 포함)
