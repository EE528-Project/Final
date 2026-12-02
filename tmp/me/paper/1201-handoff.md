# Handoff: 밤샘 자동화 (branch `tmp`)

**마지막 갱신:** 12/2 16:00 KST. 단계마다 갱신한다. `/clear` 뒤 새 session은 이 문서부터 읽는다.

> **사용자 연장 (12/1 00:5x):** "오후 10시까지 자동화 진행" → 종료 시각 12/1 22:00 KST. 종료 절차 (summary, Kakao, memory, push 알림)는 22:00에 한다.

## 0. 새 session이 처음 할 일

1. `CLAUDE.md`와 memory를 확인한다 (`MEMORY.md` index는 자동으로 읽힌다)
2. 이 문서 → `tmp/me/paper/1201-autorun-plan.md` (단계 표) → `paper/journal/PLAN.md` §4–5 순서로 읽는다
3. §3의 진행 중 작업을 **결과 파일로** 확인한다. `/clear`를 하면 이전 session의 background 작업 알림은 오지 않는다
4. loop가 돌고 있지 않으면 §6의 명령으로 다시 시작한다

## 1. 사람과 권한

- 사용자는 정진 (HJJ), 팀원은 지환님 (LJH)뿐이다. 다른 이름을 지어내지 않는다
- 지환님은 12/2까지 부재다. 방향과 범위는 우리가 정하고, 되돌릴 수 없거나 밖으로 나가는 일 (merge, 투고)만 사용자에게 묻는다
- `tmp`에서만 공통 SPEC / defs / interface를 혼자 바꿀 수 있다 (QUESTIONS에 기록). `main` merge와 PR #31 merge는 하지 않는다. backup/main-1111, backup/main-1114는 동결

## 2. 방향과 핵심 결과

- **venue:** IEEE Internet of Things Journal (대안 IEEE Sensors Journal). 투고 목표 2027-01-31, 늦어도 2/28 (3월로 넘기지 않음). 4쪽 ESL letter (`paper/esl_v4`)는 v4.5에서 동결
- **초안:** `paper/journal/main.tex` / `main.pdf` (IEEEtran, 7쪽). 계획은 `paper/journal/PLAN.md`
- **주장:** host가 질의 때 filter와 threshold를 고르는 read-path 검출기에서, page 답이 질의 시작점에 좌우되지 않게 하는 세 방법 (page-local, 거꾸로 시작, lookback L)을 검증된 한 datapath (keep bit, 3 slot, 거꾸로 replay)로 지원하고, 언제 lookback이 필요한지 설계 규칙을 준다
- **X55** (BirdVox 확인 실험, 새 구간, byte 예산 10배): page-local recall 0.22 vs stateful 0.41 (−0.19, 95 % −0.28 … −0.09), 거꾸로 시작 −0.21 (회복 못 함), L = 1 / 2는 유지 (+0.01 / +0.05)
- **X56** (page 크기 sweep, 예측 미리 고정): page-local 손실이 page가 길수록 단조로 줄어든다 (43 ms −0.23, 85 ms −0.19, 171 ms −0.09, 341 ms −0.02). 43 ms에서는 L = 1도 부족 (−0.07), L = 2는 모든 크기에서 유지 → 설계 규칙: lookback 길이 L × P가 event 길이를 덮어야 한다 (L: lookback page 수, P: page당 sample 수)
- **HW:** Q29 keep bit, Q30 3 slot, Q31 거꾸로 replay (RM_CTL.REV) 모두 RTL과 board에서 bit-exact. board 전력은 on-board sensor를 XADC로 읽어 측정 (X54). Vivado는 `AUTO_INCREMENTAL_CHECKPOINT 0` 유지
- **12월 dataset:** 조사 보고서 `tmp/reports/페이지 로컬 검출 데이터셋 후보.md`. 후보를 r = event 길이 / page 길이, n = page당 event 수로 미리 분류한다. r ≳ 1이고 n ≪ 1이면 page-local 손실, n ≳ 1 (촘촘한 주기 event)이면 손실 없음

## 3. 진행 중 / 대기 (갱신마다 고침)

| 항목 | 상태 | 결과가 쌓이는 곳 |
|---|---|---|
| 사전 확인: 총성 envelope 길이, Congo 발생 시각 | **완료 (20:25).** Belize clip 40개: r 중앙값 1.03 (−20 dB, IQR 0.54–1.60) → 손실이 예측되는 영역 (양성 시험). clip 4.000 s (15.6 page), label은 clip 단위 (onset 없음), 총성 747 / 배경 35,235. Congo 표는 Dryad login이 필요해 자동으로 못 받음, 발생 시각 column은 없을 가능성이 큼; AWS는 site-day당 1.38 GB | `tmp/me/paper/1130-dataset-check-gunshot.md` |
| 사전 확인: PB / PB24, SINGA:PURA, CinC 2016, Icentia11k의 battery 여부와 download | **완료 (20:31).** PB / PB24 통과 (Wildlife Acoustics SM2, D-cell battery 기종; 배치 전원은 원문에 없음), 서로 다른 recording 9개 (PB24가 PB file 하나를 중복), POS 555개, call 평균 0.115 s, CC BY 4.0, Zenodo zip 21.9 GB 안에서 range request로 PB 671 MB / PB24 430 MB만 꺼냄. Icentia11k 통과 (patient 1명 약 107 MB). CinC 2016과 SINGA:PURA 탈락 | `tmp/me/paper/1130-dataset-check-eligibility.md` |
| J2 가상 리뷰 (시스템, 방법론; commit 13c2840 기준) | **완료.** 시스템 0/4/36/60, 방법론 0/2/30/68. 요구를 다 채우면 2/25/55/18, 5/25/50/20. 공통 요구: 독립 자연 data + 음성 대조군, 기전 직접 시험, 정확한 보고 (X55 대조군 판정 오보고, X52 C1 · X55 2차 지표 누락, 189 run, 17.8 출처 X35, "these two" 값, keep bit L = 2 전력 phase −1.4 mW 미보고, Capsule 인용 오류, abstract 338 → 250 단어) | `tmp/me/paper/1130-rev-J2-sys.md`, `1130-rev-J2-meth.md` |
| X60 기전 시험 | **완료 (b5a66dd).** 가린 시작 +0.019 (손실 사라짐, 오염 지지), 중앙값 시작 −0.187, PACT −0.217 (효과 없음), 앞 page 통계 +0.025, 17값 sketch +0.027 (lookback 수준이나 판정은 결론 없음). 잰 call 구간 중앙값 5 ms → 설명을 "call 에너지"로 고침 | `results/X60_mechanism_starts.md` |
| X57 PB / PB24 | **완료 (e43a82c): 실행 가능성 기준 못 맞춤** (0.148 < 0.3), 모든 판정 시험 불가. 44.1 kHz 보조는 실행 안 함 | `results/X57_pb_replication.md` |
| **방향 전환 (사용자 21:50)** | "근본 문제를 분석하고 원리를 일반화해서 개선하는 방식으로 하자". 분석 문서 `tmp/me/paper/1201-root-cause.md`: 손실 = 시작 통계의 event 에너지 오염; 시작 상태 오차 = (a) 오염 + (b) 통계량 불일치 + (c) 시간 차; event는 몰려 있고 배경 변화는 퍼져 있으므로 에너지 큰 block을 빼는 시작 (block-trimmed)이 읽기 없이 (a)를 줄인다 | `tmp/me/paper/1201-root-cause.md` |
| X61 block-trimmed 시작 | **완료 (e53a68e):** 실패 (BirdVox −0.149, 설계 signal 1.15배), 꼬리 진단 1.00으로 "통계량 불일치" 가설 기각 → 원리를 "미래 편향 + 분산 + 시간 차"로 고침 | `results/X61_trimmed_start.md` |
| smoke 규칙 (사용자 제안 22:00) | 확인 실험 전에 작은 smoke로 go/no-go. `SPEC/experiments.md` "Smoke 규칙", memory `smoke-go-no-go` | |
| SM1 smoke | **완료 (d7f5b77): NO-GO** (page 첫 block 시작 −0.14, −0.13; 분산 문제) | `results/smoke/SM1_first_block.md` |
| X62 저장 sketch 확인 실험 | **완료 (98fb74a):** BirdVox 새 구간에서 page-local 비용 재현 (−0.125), sketch +0.001 (결론 없음); 설계 signal에서 sketch 1.13배, 앞 page 통계 1.18배, L = 1 1.01배 → "앞 page 평균은 묵은 값, lookback만 최근 가중 상태를 만든다" | `results/X62_sketch_start.md` |
| SM2 smoke | **완료 (5a5abc2): NO-GO (근소)** — 적응형 lookback은 설계 signal에서 1.054배 (기준 1.05) | `results/smoke/SM2_adaptive.md` |
| SM3 smoke (총성) | **완료 (9759cbb): 예측과 다름** — 손실 없음 (강한 impulsive event는 여유가 있음) | `results/smoke/SM3_gunshot.md` |
| SM4 smoke (손실 call의 성질) | **완료 (da44318): NO-GO** — call 하나의 SNR · page 몫이 아니라 운영점 (event page에서만 threshold가 올라감) | `results/smoke/SM4_missed_calls.md` |
| 원리 (확정) | page 통계는 검출기 상태가 아니다: 미래를 봄 / 흔들림 / 묵음. lookback만 상태를 그대로 만든다 → 3 slot datapath의 근거 | `tmp/me/paper/1201-root-cause.md` §2, §4 |
| 원고 | **원리 중심으로 재구성 완료 (d385491):** abstract 242단어, 서론 findings, 자연 data 문단 (두 번째 확인 실험, precision, 2차 지표, X52 판정, PB 시험 불가), 새 §"Why Page-Local Detection Loses: The Start State" + 표, 설계 지침, 한계, 결론. 남은 것: SM3 (총성 손실 없음)과 SM4 (선택적 threshold 올림)를 start-state 절과 설계 지침에 한두 문장으로 넣기, node 수준 에너지 (J2 시스템 리뷰 1순위) | `paper/journal/main.tex` |
| **X64 node 수준 model** | **완료, 원고 반영까지 (규칙 b84a68a, 결과 5ed9a9f, 원고 52c0289):** overhead를 넣어도 option 순위는 거의 그대로 (한 page: BLE 거꾸로 시작, 802.15.4 · LoRa L = 2; 연속 질의: slot lookback). raw 전송은 3.3–8배, MCU firmware lookback은 BLE에서 25–31 % 더 듦. datapath 추정 0.25 µJ/page (Horowitz 45 nm, 읽기의 2 %). 수명은 센싱 · 쓰기를 뺀 값 | `results/X64_node_energy.md`, `host/exp2/x64_params.json` |
| node 수준 에너지 출처 | **완료 (23:27).** BLE nRF52840: DLE 있으면 18.3–24.5 nJ/bit, 없으면 62–84 (event overhead 넣으면 118까지). 802.15.4 CC2420 + ACK: 293–398 nJ/bit (3.0 V). LoRa SF7 255 B: 17.0–18.1 µJ/bit (EU 1 % duty cycle이면 4 KB page당 11.3분 이상). MCU 154.7 pJ/cycle, 16-tap FIR 약 52 cycle/sample (추정), EMA 12–20 (추정), sleep 3.16 µA. W25N01GV 4 KB 읽기 9.7–16.4 µJ (104 MHz quad), nRF52840 32 MHz QSPI면 23–31 µJ. 수명: 2,500 mAh × 3 V = 27 kJ. ASIC (Horowitz 45 nm): 32-bit 곱 3.1 pJ, 8-bit 곱 0.2 pJ, 32-bit 덧셈 0.1 pJ, 8 KB SRAM 64-bit 읽기 10 pJ | `tmp/me/paper/1201-energy-sources.md` |
| J3 가상 리뷰 (commit b93cb03) | **완료. 시스템 0/3/32/65, 방법론 0/2/33/65** (J2와 같은 수준; 요구를 다 하면 3/27/50/20, 3/22/55/20). 공통 1순위: **독립 녹음 · 장소 · 밤에서 미리 고정한 재현 + 음성 대조군** (시도한 data 모두 보고, PB −0.01 포함). 시스템 2순위: system 평가 (SPI NAND · radio overhead, ASIC, slot 비용, firmware 기준, 하루 에너지). 방법론 2순위: 주장과 판정 일치 (고침 dbcf807), 1차 지표 앞세우기, **예산 recall 보간** (지금 규칙은 거의 같은 검출기가 0.18 / 0.39로 갈림), 기전을 고정 설정에서 시험. 방법론 3순위: **최근 가중 write-time sketch** 시험, 자연 data byte와 connection overhead로 에너지. 방법론 재분석: BirdVox 손실은 6 recorder 모두, 예산 3–20배 모두에서 보임. 시스템 지적은 고침 6e7c423 (L = 2 범위, call 구간, slot 비용, CFAR 위치, 상태 저장 기준) | `tmp/me/paper/1130-rev-J3-sys.md`, `1130-rev-J3-meth.md` |
| **빠른 결론 (23:40, 사용자에게 보고)** | J3 두 리뷰어 모두 reject 65 %. 원리 재구성으로는 판정이 안 움직였고, 둘 다 1순위가 **독립 자연 data의 양성 재현**이다. node 수준 평가만으로는 J4의 reject가 35 % 아래로 내려가기 어렵다. 권고: (1) 오늘 밤 node 수준 평가 (S6), 최근 가중 sketch smoke (SM5), 보간 지표 재분석을 하고 J4로 잰다 (판단 규칙 그대로), (2) 12월에 원리가 손실을 예측하는 독립 data (진폭 검출기로 실행 가능, event가 page 통계의 큰 몫, threshold에 민감한 운영점) 하나를 smoke → 확인 실험으로 시험, (3) 12/14: 독립 재현이 확인되면 IoT-J, 아니면 Sensors J (원리 · 설계 지침 중심). 원고 abstract는 J3 수정 뒤 256단어라 250 이하로 줄일 것 | 이 표 |
| **결론 시점과 판단 기준 (사용자에게 약속, 22:48)** | J3 23:30 → node 수준 평가 02:00 → J4 (node 수준 평가 포함 원고) 02:30. J4의 reject 평균이 35 % 이하이면 IoT-J 유지, 35–50 %이면 12월 독립 재현 뒤 12/14 판단, 50 % 초과이면 Sensors J 또는 원리 · 설계 지침 중심 재구성 | 이 표 |
| **SM5 smoke** | **완료 (58bd687): GO (Sp).** Sp (147값, 검출기 기준선 중심) BirdVox −0.001 (−0.029 … +0.026), 설계 0.996 (L = 1 대비 0.989). Sr (54값, 리뷰 M6 그대로)은 설계 1.082로 탈락 (척도 중심 불일치). 원리 보강: 시작 상태 = 과거만 보는 최근 가중 상태, 읽을 때 (lookback) 또는 쓸 때 (시간 상수 짝마다 충분 통계) 만들 수 있다 | `results/smoke/SM5_recency_sketch.md` |
| **X65 확인 (Sp)** | **완료 (afe7479): F1 결론 없음 (+0.030, −0.041 … +0.100), F2 보이지 않음 (0.987, 0.81–1.21).** 보간 · D2p 기준 보조 −0.011 (−0.025 … +0.002). 새 injection seed에서 page-local 비용 1.286 (1.06–1.56) — 설계 쪽 확인 결과로 원고 abstract에 넣음. unseen (spike, ECG)에서 Sp 해 없음 | `results/X65_recency_sketch_confirm.md` |
| **R1 보간 예산 recall** | **완료 (afe7479).** page-local 비용이 두 표본 모두 남음 (−0.21, −0.20; 구간 좁음), X62에서 L = 1 · 2가 D2p와 ±0.05 안. D2 (page 넘는 run)는 D2p보다 −0.045 | `results/R1_interpolated_budget.md` |
| **X64b 쓰기 대 읽기 에너지** | **완료 (558561c).** sketch 쓰기 page당 4.05 µJ (ASIC: 계산 0.59 + 저장 3.45) / 332 µJ (MCU), lookback 질의당 12.5 (L = 1) / 25.1 µJ (L = 2). 손익분기 쓴 page당 한 page 질의 0.19개 (L = 2, ASIC), MCU면 16개. 24 kHz node 수명: lookback 1.42년 (질의 수와 무관), sketch ASIC 1.32년, MCU 0.19년 → 3 slot 근거 강화 | `results/X64b_write_vs_read.md` |
| **SM6 smoke (고정 설정 기전)** | **완료 (b996e9f): NO-GO.** call 위치 threshold 1.104배, call 없는 page 척도 1.020배, 그러나 false alarm 0.749배 (기준 0.8–1.25). 같은 설정 recall 0.41 → 0.20. 중앙값 시작도 1.096배 (M4 모순 설명). 원고의 '선택적 올림'은 가설로 낮춤 | `results/smoke/SM6_fixed_setting.md` |
| **D1 독립 재현 후보 조사** | **agent 실행 중 (00:20 시작).** 원리 조건 (약한 event, r ≈ 0.3–3, n ≪ 1, battery 장치, event 단위 label, 익명 download ≤ 5 GB)으로 후보 3–6개와 추천 1개 | `tmp/me/paper/1201-d1-candidates.md` |
| **J4 + 판단** | 시스템 0/5/38/57, 방법론 1/6/43/50 → reject 평균 53.5 % → 규칙대로 **Sensors J 목표** (PLAN §1; 되돌릴 수 있음, 투고 전 사용자 확인). 상위 3개를 채우면 reject 20 % | `tmp/me/paper/1201-rev-J4-{sys,meth}.md` |
| **R1b / SM7 / X66** | R1b (knob held-out): page-local −0.22 / −0.21, 6 unit 모두 음수 (p = 0.031). SM7 GO → **X66 확인: call 위치 가리기가 무작위 가리기보다 +0.127 (+0.108 … +0.147) 더 회복, 무작위는 효과 없음** | `results/R1b_*.md`, `results/X66_mask_control.md` |
| **원고 (aa95292)** | J4 반영: 주장을 등록 판정 수준으로, 표 IV에 held-out 보간 열과 무작위 가리기 대조, X66, 각종 수정, supplement (등록 시험 장부) | `paper/journal/main.tex`, `supplement.tex` |
| **D1 독립 재현: 참고래 upcall** | agent 보고 `tmp/me/paper/1201-d1-candidates.md`. **SM8 smoke GO** (481f30e): page-local 0.209 대 D2p 0.334 (in-sample). **X67 확인 규칙 3272ad8** (11 unit: DCLDE 나머지 5일 + NEFSC 독립 배치 6개; R1b; N1 · N1b · N2–N4). audio download 진행 중 (background), 다음: `cd host && python3 -P exp2/x67.py check` → `run` (약 1.5시간) → 분석 | `results/X67_narw_confirm.md` |
| **참고래 X67 · 음성 대조군 · 대왕고래** | X67 판정 불가 (knob이 배치 사이에 옮겨 가지 않음), X67b도 불가; 탐색 in-sample: page-local −0.049, 10 unit 중 8개 (p = 0.008). X68 fin 대조군 시험 불가 (0.297). SM10 대왕고래: 예측과 다름 (손실 없음), SM11로 '가파른 운영점' 가설도 반박. → 원인은 확인 (X66)됐지만 어느 data에서 손실이 날지 예측 조건은 모름. 원고 b5530e9에 그대로. budget sweep 그림 7fa865e | `results/X67*`, `X68*`, `smoke/SM8–SM11` |
| **J5 · X69** | J5 reject 평균 Sensors J 45 %, IoT-J 63.5 % (반영 시 Sensors J 15 %); 원고 a651853에 반영 (R1 잔여 값 → R1b, 표현 등). X69 확인: datapath 정수 정의에서도 page-local 손실 (−0.219, −0.206), 정수 = float (0.006 안) → 461e3fd | `tmp/me/paper/1201-rev-J5-*.md`, `results/X69_*.md` |
| **새 session 할 일 순서 (12/2 11:10; 자동화 16:00까지)** | **venue IEEE Sensors J, 측정 중심 재구성 (정진님 결정)** — ARGUMENT 18. 원고 `paper/journal/main_sensj.tex` (재구성 중); main.tex = 전체본, main_tcas.tex = TCAS 축약본 (보존). 오늘 끝난 것: X92 · X94 · X96 (STA/LTA RTL · board), X95 SLO, X97 자기 검열, X98 (byte 일치 확인 시험), 정정 E-3 (최적화 M4 기준). 요약 `tmp/me/paper/1202-autorun-summary.md`. 남은 큰 약점: 정확도 증거가 BirdVox 한 밤 (새 밤 · 장소 data는 download 승인 필요), 에너지 이득 없음 (clock gating 없음), M4는 static bound. 하지 않을 것: board flash 쓰기, deck 제작, main merge | |
| 다음 단계 | (1) 원고에 SM3 · SM4 반영 — **완료 b93cb03**, (2) J2 시스템 리뷰 1순위인 node 수준 평가: radio protocol overhead를 넣은 에너지, duty cycle과 수명, datapath 없는 node 기준, ASIC 추정 (GE 가중치 script), (3) Icentia11k는 원리상 비용 없음이 예측되고 설계 set의 ECG가 이미 보였으므로 낮은 순위 | plan 파일 표 |
| **12/2 16:00 종료 상태** | 원고 `paper/journal/main_sensj.tex` (10쪽, 제목 'Page-Level Normalization Loses Recall'). 12/2 오후: X100c, X82 등록판 (결론 없음), X101 · X101b (hybrid, 결론 없음), X102 (NBM 녹음 경로 fold: 손실 재현 −0.082, L = 2 동등 못 보임), limitations · 결론 정정. J16 reject 50 % (시스템) / 40 % (방법론). **리뷰는 큰 수정 뒤에만, 새 data download는 자동 승인 (정진님 15:15).** 다음: site 단위 독립 data, 녹음 front end 포함 에너지와 clock gating, 실제 NAND · 측정 M4, call 길이 | `tmp/me/paper/1202-autorun-summary.md`, `results/X102_nbm_chainfold.md` |

## 4. 규칙 요약 (자세히는 plan 파일)

- rules before results: 규칙을 `SPEC/experiments.md`에 commit한 뒤 실행하고, 실행 뒤 바꾼 것은 `SPEC/CHANGELOG.md`에 적는다
- worker 최대 2개. 평가 data는 battery sensor node나 wearable 기록만
- 새 download는 dataset당 5 GB, 합계 10 GB까지만. 받은 data는 untrusted (새 빈 directory, script는 따로, `python3 -I`)
- 단계마다 commit하고 `tmp`에 push. message 끝에 `[P6]`과 attribution 두 줄
- 문서는 한국어 (전문용어는 영어), 발표 자료는 영어, 논문과 deck은 public term만 (`TERMS.md`)

## 5. 주요 파일

- 11/30까지의 요약 `tmp/me/paper/1130-autorun-summary.md` (§0부터). 밤샘 요약은 22:00에 `tmp/me/paper/1201-autorun-summary.md`로 쓴다
- Kakao 초안 `tmp/1130-kakao-ljh.txt` (한 메시지로, 지환님 아이디어는 출처 표시)
- 실험 code `host/exp2/` (`x52.py` BirdVox loader와 unit별 모음, `x55.py` 확인 실험 틀과 held-out 선택, `x56.py` page 크기 sweep, `dets.py` 검출기), 결과 `results/X5*_*.md`
- data `host/realdata/` (BirdVox 6.2 GB, git 밖)

## 6. loop 다시 시작 (새 session에 그대로 붙여 넣기)

```
/loop Continue the overnight autorun in tmp/me/paper/1201-autorun-plan.md on git branch tmp (repo: the Final project). First read tmp/me/paper/1201-handoff.md (row "새 session 할 일 순서" gives the order) and tmp/me/paper/1201-root-cause.md. Direction (user, 11/30 21:50): analyze the root cause, generalize the principle and improve, rather than searching more datasets; run a small smoke test with a go/no-go rule before any full run (user, 22:00). Order: S6 node-level energy model X64 (fill host/exp2/x64_params.json from tmp/me/paper/1201-energy-sources.md, commit the SPEC X64 rule, run, update the draft's Energy section), SM5 smoke (recency-weighted write-time sketch), interpolated budget-recall re-analysis, J4 reviewer pair, then a principle-guided independent replication candidate (smoke first). Rules before results (commit each SPEC/experiments.md rule before running), post-hoc changes in SPEC/CHANGELOG.md, at most 2 worker processes, battery-node or wearable data only, new downloads at most 5 GB per dataset and 10 GB in total without asking, commit and push to tmp after each step, update the status table. Keep tmp/me/paper/1201-handoff.md current after every step. Stop at 2026-12-01 22:00 KST: write tmp/me/paper/1201-autorun-summary.md, update the Kakao draft and memory, send a push notification, then end the loop.
```

## 7. 22:00 종료 절차

1. `tmp/me/paper/1201-autorun-summary.md`: 밤새 한 일, 결과, 남은 일
2. Kakao 초안 갱신 (지환님 12/2 복귀)
3. memory `esl-paper-status.md` 갱신
4. 남은 tracked 변경 commit, push
5. push 알림 한 줄, loop 종료 (`ScheduleWakeup` stop)

## 8. 최근 commit (branch `tmp`)

- 60f7e70 PLAN: PB / PB24 재현을 12월 맨 앞으로
- 13c2840 PLAN: 12월 dataset 순서와 12/20 실험 동결
- 684336a journal 초안에 X56 기전과 설계 규칙
- e007665 X56 결과 (기전 지지)
- 95de928 X56 규칙 (실행 전)
