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
| 11시 | Sensors J판 재구성 (10쪽), J12 리뷰 | 시스템 reject 50, 방법론 35 (major 50); 정정 E-4 (byte 일치 지표는 unit별 oracle 운영점) |
| 11:30 | X99 (T_s 65,536까지, 96 page 수렴 기준, block 정규화, 고정 threshold, L sweep) | 손실 −0.132, 기준 최적 T_s 8,192 (grid 안쪽), 고정 threshold −0.242, L = 4 · 8 기준과 0.021 안 |
| 11:45 | J13 리뷰 · X99b · 문헌 | J13 시스템 45, 방법론 35 (major 55); X99b: 하드웨어 grid (T_s ≤ 32,768)로 다시 — 손실 −0.129, block 대 lookback 결론 없음; block마다 정규화를 다시 시작하는 발표 검출기 4개 (PDF 원문 확인) |
| 11:45 | 정진님: 새 data 승인 → NBM (유럽 야간 철새 녹음) 300 파일 (zip 범위 요청, 1 GB) | |
| 12:37 | **X100 (독립 data)** | **page-local 손실 재현 −0.073 (6 fold 모두), lookback L = 2 기준과 동등 (±0.05, 처음 통과)**, sketch · page j−1 · j−2 모두 기준의 0.01 안 (guard-gap 효과 없음) |
| 12:40 | 원고 반영, J14 리뷰 | J14 시스템 45, 방법론 40 (major 50); 지적: NBM은 모두 T_s = 512를 골라 시작 차이가 원리상 없음 |
| 12:55 | X98c (예산 3–20배, threshold 옮김) | page-local 손실 16/16 칸 |
| 13:05 | J15 리뷰 반영 (시스템) | 속도 비율 정확히 (104 MHz 4.8–11.4배, 32 MHz 2.5–4.8배), '하루 재scan 1회'에 '녹음 front end 뺀 예산' 단서, block 정규화를 4번째 선택지로, 명제 3 → supplement 부록 |
| 13:08 | **X100c (모든 T_b × T_s)** | 방법론 리뷰 지적이 맞음: page-local 손실은 18/18 칸 튼튼, 그러나 **NBM에서 sketch − lookback 순위가 T_b에 따라 뒤집힘** → 설계 지침을 'T_b 전체에서 같은 부호'만으로 다시 씀; L = 2의 기준 초과 (+0.02–0.04)는 설명 못 함으로 |
| 13:10 | X82 규칙 이탈 발견 | SoundTrap 상자가 등록 규칙 [onset, onset+10 s]가 아닌 label 중심 |
| 13:26 | **X82 등록 규칙판** | MB01_02에서 call mask가 무작위보다 나쁨 → **K1′ '지지' → '결론 없음'**; BirdVox 밖 기전 증거는 HARP 두 unit뿐. 원고 · ledger · 한계 정정 |
| 13:36 | 등록 시험 11개 코드 대 규칙 감사 | 판정 바뀌는 이탈 없음; 작은 이탈 5개 기록 (FX scale, X81 j′ = j, NBM 선택 script 커밋 · 바이트 동일 재현) |
| 13:40– | Fig. 1 교체, 표 I 각주, 서론 정정 | 기준 대비 차 + 95 % 구간 (X98 · NBM), RV32IM 에너지는 추정 표기 |
| 13:50 | J16 리뷰 반영 | call 길이 추정이 망가짐 (18 %가 표본 1개) → '0.06 page' 전제 삭제; FX는 bound; X82 SoundTrap 정보 없음; 'recover most of the loss' |
| 14:00 | **X101 (hybrid oracle)** | call page만 page-local: −0.165 (6/6, 손실의 94 %); call 없는 page만: −0.010 (−0.036 – +0.017) → 판정은 '결론 없음' (±0.03 여유를 0.006 놓침), 그러나 손실은 call page에 있고 대비 제거 기여는 0.036 이하 |
| 14:04 | **X101b (NBM에서 반복)** | 결론 없음, 예측 틀림: call page −0.029, call 없는 page −0.036 (둘 다 6/6) → NBM에서는 onset 없는 page가 손실의 절반 (label 누락 · page 넘는 call · 대비 제거 구분 불가). 원고에서 'call page에 손실'을 BirdVox로 한정 |
| 15:08 | Limitations · 결론 정정 (새 숫자 없음) | X100 뒤 남은 낡은 문장 셋 ('등록 손실은 BirdVox 한 밤뿐', 'lookback 대 sketch는 이 data뿐', '독립 data 증거는 기술적') 정정; 결론에 NBM 재현, 'lookback > sketch'를 flight call로 한정 |
| 15:15 | 정진님: 리뷰는 큰 수정 뒤에만; 새 data download는 자동으로 해도 됨 | memory `review-after-substantive-change`, `downloads-auto-approved` |
| 15:30 | **X102 (NBM, 녹음 경로 단위 fold)** | NBM에 site metadata 없음 → WAV header의 녹음자 (IART, hash) 또는 형식 서명으로 29 group, 6 fold. **page-local 손실 재현 −0.082 (−0.120 – −0.043, 6/6, 9개 구조 칸 모두)**; lookback L = 2 동등 못 보임 (−0.030, −0.060 – −0.001). 원고 · ledger 반영, 10쪽 |
| 13:40 | 재scan 결론을 예산과 무관하게 | scan당 에너지가 비슷하므로 어떤 예산이든 재scan 횟수는 같고 이득은 지연 → '녹음 front end 빠진 예산' 지적이 결론을 못 바꿈 |
| 12:50 | X100b · X98b (구조 고정 재분석) — **13:08 X100c로 일부 정정** | ~~T_s ≥ 2,048에서 두 data 모두 lookback > sketch~~ (NBM은 T_b에 따라 순위가 뒤집힘), T_s = 512에서는 모두 같음; ~~구조 고정 L sweep은 단조 수렴~~ (아님: 느린 구조에서 L = 2가 기준을 0.02–0.04 넘음) → 설계 지침: '정규화가 page보다 빠르면 sketch, 느리면 lookback' (문헌의 '빠르면 무해'와 일치) |

## 2. 가상 리뷰

| 리뷰 | venue | 아키텍처 | 방법론 |
|---|---|---|---|
| J9 (12/1 21시) | TCAS-I | 60 / 35 / 4 / 1 | desk 15 / reject 45 / major 35 / minor+ 5 |
| J10 (12/2 8시) | TCAS-I | 60 / 34 / 5 / 1 | desk 20 / reject 45 / major 30 / minor+ 5 |
| J11 (12/2 9시) | Sensors J | 55 / 37 / 7 / 1 | 50 / 40 / 8 / 2 |
| J12 (12/2 11시) | Sensors J | 50 / 40 / 8 / 2 | 35 / 50 / 13 / 2 |
| J13 (12/2 12시) | Sensors J | 45 / 42 / 11 / 2 | 35 / 55 / 8 / 2 |
| J14 (12/2 12:40) | Sensors J | 45 / 46 / 8 / 1 | 40 / 50 / 8 / 2 |
| J15 (12/2 13:00) | Sensors J | 50 / 42 / 7 / 1 | 35 / 52 / 11 / 2 |
| J16 (12/2 13:50) | Sensors J | 50 / 40 / 8 / 2 | 40 / 47 / 11 / 2 |

## 3. 정진님이 정할 것 · 알아 둘 것

- Sensors J판 원고 (`paper/journal/main_sensj.tex`) 검토
- 남은 약점 (새 측정이 필요): site 단위 독립 data (NBM은 녹음 경로 단위 fold까지, site 정보 없음; 여러 site의 밤샘 annotated flight call data는 BirdVox 한 밤 · Baltic PB (이미 시험, floor) · NBM (clip) 말고 찾지 못함); 녹음 front end를 넣은 에너지 예산과 clock gating; 실제 NAND와 측정한 Cortex-M4; 믿을 수 있는 call 길이
- 리뷰는 위 약점 중 하나를 새 data · 측정으로 풀었을 때만 다시 돌린다 (정진님 15:15)
- download: NBM 일부 1 GB (전체 zip 15 GB는 속도 때문에 받지 않음)
- 수업 deck (12/16) 구성안 확인 대기
- download 누적 약 27.9 GB (ORFS image 4.86 GB 포함)

---

**최종 (12/2 16:00 종료):** 원고 `paper/journal/main_sensj.tex` 10쪽 (16acc3f 이후). page-local 손실은 BirdVox (X98 −0.191, X99b −0.129)와 NBM (X100 −0.073, 녹음 경로 fold X102 −0.082)에서 모두 6/6. J16 가상 리뷰 reject 50 % (시스템) / 40 % (방법론). 원고로 고칠 수 있는 것은 거의 고쳤고, 남은 것은 새 측정: 녹음 front end를 넣은 에너지 예산, 실제 NAND와 측정한 Cortex-M4, clock gating, site 단위 독립 data, 믿을 수 있는 call 길이. 리뷰는 이 중 하나를 푼 뒤에만 다시 돌린다.
