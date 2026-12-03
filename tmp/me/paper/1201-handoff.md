# Handoff: 자동화 (branch `tmp`)

**마지막 갱신:** 12/3 14:35 KST (자동화 종료). **기준: `paper/journal/ARGUMENT.md` 34–48절, 원고 `paper/journal/main_iotj.tex` 9쪽. 진행 중인 실험 · 리뷰 없음.** 최근 리뷰 A6 (`tmp/me/paper/1203-rev-A6-iotj.md`): reject 0.27 / major 0.60. 사용자 결정 대기: 펀치라인 v6 (S5 · 시작 정책 중심으로 좁힐지), 분량 확대 · Origin 그림, 12/16 deck, tmp merge (카톡 초안 `tmp/1203-kakao-ljh.txt`). 실험 규칙: worker 2개, 메모리 20 GB (`systemd-run --user --scope -p MemoryMax=20G`). 요약 `tmp/me/paper/1203-autorun-summary.md`.

## 0. 새 session이 처음 할 일

1. `CLAUDE.md`와 memory를 확인한다 (`MEMORY.md` index는 자동으로 읽힌다; 특히 `esl-paper-status`, `review-after-substantive-change`, `downloads-auto-approved`)
2. 이 문서 → `tmp/me/paper/1203-autorun-summary.md` (§1 흐름 표) → `paper/journal/ARGUMENT.md` 25, 29.1, 31, 33, 34–48절 순서로 읽는다 (15–18절은 옛 기준)
3. 원고는 `paper/journal/main_iotj.tex` (IoT-J 투고 후보, 12/3 초안; main_sensj.tex는 옛 판), 장부는 `paper/journal/supplement.tex`, 규칙 `SPEC/experiments.md` (X87–X102), 변경 기록 `SPEC/CHANGELOG.md`
4. 진행 중 작업은 §3 맨 아래 표 줄 (X103 clock gating 등). background 작업 notification은 /clear 뒤 사라지므로 결과 파일로 확인한다

## 1. 사람과 권한

- 사용자는 정진 (HJJ), 팀원은 지환님 (LJH)뿐이다. 다른 이름을 지어내지 않는다
- 방향과 범위는 우리가 정하고, 되돌릴 수 없거나 밖으로 나가는 일 (main merge, 투고)만 사용자에게 묻는다
- `tmp`에서만 공통 SPEC / defs / interface를 혼자 바꿀 수 있다 (QUESTIONS에 기록). `main` merge는 하지 않는다. board는 SRAM programming만 (FLASH 쓰기 금지)
- 새 data download는 묻지 않고 해도 된다 (12/2 15:15). untrusted 처리와 크기 기록은 그대로
- 가상 리뷰는 큰 약점 하나를 새 data · 측정으로 푼 뒤에만 돌린다 (12/2 15:15)

## 2. 방향과 핵심 결과 (12/2 16:00; **12/2 16:50 방향 전환: ARGUMENT 19절이 우선 — on-device 아키텍처 논문, 신호 묶음 평가, Sensors J 내림**)

- **venue:** IEEE Sensors Journal, 측정 중심 (정진님 12/2 08:30, 10:50). 원고 `main_sensj.tex` 10쪽, abstract 250 단어, 제목 'Adaptive Event Detection on Archived Flash Pages: Page-Level Normalization Loses Recall, Three Exogenous Starts, and a Read-Path Datapath'. `main.tex` = 전체본, `main_tcas.tex` = TCAS-I판 (보관)
- **주장:** query 시점에 설정하는 recursive 검출기를 archive page에서 page 자기 통계로 시작하면 recall을 잃는다 → page의 event와 무관한 시작 (17값 sketch, 수렴 warm-up, lookback L, 4-page block)을 정확도 · 비용으로 비교 → 셋을 모두 지원하는 flash-bound datapath (RTL · board bit-exact, flash emulator)
- **손실 (모두 6/6):** BirdVox X98 −0.191 (byte 맞춤), X99b −0.129 (수렴 기준); NBM X100 −0.073 (무작위 file fold), X102 −0.082 (녹음 경로 fold, site 정보 없음); X100c: T_s ≥ 2,048의 18/18 칸
- **sketch 대 lookback:** BirdVox에서는 lookback이 sketch보다 나쁜 적 없음, NBM에서는 T_b에 따라 순위가 바뀜 → 설계 지침은 '정규화가 빠르면 sketch로 충분, 느리면 lookback이 나쁜 적 없지만 sketch가 확실히 나쁘지도 않음'
- **기전:** X101 (BirdVox) 손실이 call page에 몰림 (판정은 여유 차로 결론 없음), X101b (NBM) 반반 (예측 틀림), X82 등록판 결론 없음 → '왜'는 주장하지 않음
- **가상 리뷰:** J16 reject 50 % (시스템) / 40 % (방법론); J11–J16 내내 40–55 %
- **다음 (새 측정이 필요, 효과 큰 순):** (1) site 단위 독립 data (여러 site 밤샘 annotated flight call 공개 data는 아직 못 찾음; BirdVox 한 밤, Baltic PB는 X57에서 floor, NBM은 clip), (2) 실제 NAND와 측정한 Cortex-M4, (3) 녹음 front end 포함 에너지 예산과 clock gating, (4) 믿을 수 있는 call 길이 (X60 추정은 18 %가 표본 1개)
- **사용자 결정 대기:** 원고 검토, 카톡 초안 `tmp/1202-kakao-ljh.txt` 전송, 12/16 발표 deck 구성안, `tmp` merge 여부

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
| **X103 clock gating (12/2 16:30 규칙)** | 규칙 고정 (`SPEC/experiments.md` X103). RTL `ISP_ASIC_CG` (SRAM port clock ICG), ORFS `par4` / `par4cg` (config.mk), GL 도구 (`hw/asic/sim/x103_gl.sh`, lib2v ICG, busy window). 순서: unit regression (기본, ASIC+CG 각 122) → commit → `NUM_CORES=2 hw/asic/orfs/run.sh par4 <work>` → par4cg → `x103_gl.sh` 각각 → 결과 | `results/X103_clock_gating.md`, ORFS work `scratchpad/orfs_x103/` |
| **방향 재정의 (12/2 16:50–17:20)** | ARGUMENT 19–21이 기준: on-device 1단 범용 engine, 저장 model (stream별 page / interleave, spare 서술자), 목적 (stream별 recall ≥ 0.95에서 node 에너지 최소, byte 예산 손잡이), 기준 배치 = 원격 field node (LoRa · 위성; Volcano OSDI 2006 근거), A1 리뷰 보완 목록 P1–P5. 진행 중: 동물 외 실제 event data 탐색 (agent, 결과 `tmp/me/paper/1202-nonanimal-candidates.md`), X103 par4 P&R. 다음: X105 규칙 (같은 공정 core 기준선; core가 Xilinx netlist라 변환 방식 결정 필요), 유한 창 검출기 기준선, 배치 class 표 · Amdahl | `paper/journal/ARGUMENT.md` 19–21, `tmp/me/paper/1202-rev-A1-punchline.md`, `1202-deployment-evidence.md` |
| **12/2 17:30–17:55 진행** | ARGUMENT 22 (실행 가능성) → 22.1 결정 (선택지 3: 주장 = 문제 · 방법, hardware 보완, IoT-J) → 23 (slot R2 증명) → 24 (범용 = 원격 field node domain 안; 생체 신호 제외). X109 완료 (유한 창 1.67배, `results/X109_finite_window.md`). X105 규칙 · 준비 완료 (실행 대기). SM12 철회. 진행 중: 화산 지진 · 구조 진동 실제 event data 탐색 (agent → `tmp/me/paper/1202-fieldnode-candidates.md`), X103 par4 P&R (scratchpad orfs_x103). ORFS 대기열: par4 → par4cg → core → core_cg (`NUM_CORES=2 hw/asic/orfs/run.sh <variant> <work> [config_core.mk]`) | ARGUMENT 22–24 |
| **12/2 19:05 기준 상태** | 기준 문서 순서: CLAUDE.md 논문 작업 규칙 → ARGUMENT 25 (SLO · 시스템, 확정) → 29.1 (C1 = telemetry 빈약 지구물리 node, 확정) → 28 (연속 warm-up 기준선, R2 가치, 예측 E1–E3, 펀치라인 v4) → 27 (A2 정정). 다음: 펀치라인 v4를 29.1에 맞춰 확정 → E1–E3 규칙 (SPEC) → C1 data (MERMAID MH 망 EarthScope에 20 Hz trigger 구간 있음, 1년 buffer 공개 여부 미확인; 대안 AVO Iliamna). X103: par4 완료 (`hw/asic/reports/par4`), par4cg 실행 중 (scratchpad orfs_x103/par4cg.log), 다음 GL 전력 `hw/asic/sim/x103_gl.sh par4 <work> <gl>` (P&R과 동시에 돌리지 않음, worker 2개) | ARGUMENT 25–29 |
| **일정 (12/2 19:45 정진님께 보고)** | 12/2 저녁: SLO 정리 (A2의 S6 · S3 · byte 예산) → E3 smoke 규칙 (AVO 화산 VT, S1 정확도) → AVO smoke 받기 (약 0.11 GB) · 실행 → GO면 확인 실험 규칙 · 다른 화산. par4cg 배선 끝나면 GL 전력 par4 → par4cg (각 약 30분, 순서대로) → X103 결과. 밤사이: X105 core / core_cg P&R과 core GL. 12/3 오전: X105 · E3 확인 결과, ARGUMENT 반영. 12/3 10–18시: IoT-J 원고 초안 (새 파일, ARGUMENT 25–30 기준). 18–20시: A3 가상 리뷰 (전체 초안) · 보완. 20–22시: 요약 · handoff · memory · 카톡 초안 (제안서 대비 변화 설명 포함) · push 알림 · 자동화 종료. 이후 (사용자): 12/14 venue 판단, 12/16 수업 발표 | 이 표 |

## 4. 규칙 요약

- rules before results: 규칙을 `SPEC/experiments.md`에 commit한 뒤 실행하고, 실행 뒤 바꾼 것은 `SPEC/CHANGELOG.md`에 적는다. 원고 숫자는 results / CHANGELOG에 있는 것만
- worker 최대 2개 (`host/exp2/_jobs.py`)
- 받은 data는 untrusted (새 빈 directory, script는 따로, `python3 -I` / `-P`, 그 안에서 실행 금지); 'battery node data'라고 주장하지 않는다
- 단계마다 commit하고 `tmp`에 push. message 끝에 `[P6]`과 attribution 두 줄
- 문서는 한국어 (전문용어는 영어), 발표 자료는 영어, 논문과 deck은 public term만 (`TERMS.md`); 'first' / 'novel'을 단독으로 쓰지 않는다
- 원고는 10쪽 유지 (넘으면 중복 문장부터 줄임)

## 5. 주요 파일

- 12/2 요약 `tmp/me/paper/1202-autorun-summary.md`, 카톡 초안 `tmp/1202-kakao-ljh.txt`
- 리뷰 `tmp/me/paper/1202-rev-J1[1-6]-*.md`, 감사 `tmp/me/paper/1202-audit-rules.md`
- 실험 code `host/exp2/` (x98 · x99 BirdVox, x100 · x100c · x101 · x102 NBM, `dets.py` 검출기), 결과 `results/X9*_*.md`, `results/X10*_*.md`
- data `host/realdata/` (BirdVox, NBM 300 파일 `nbm/x100`; git 밖)

## 6. 다시 시작할 때

자동화를 다시 돌릴 때는 사용자가 종료 시각과 작업을 정한다. 예:

```
/loop Continue on git branch tmp (repo: the Final project) until <종료 시각> KST. First read tmp/me/paper/1201-handoff.md and tmp/me/paper/1202-autorun-summary.md. Reply in Korean. Task: <작업, 예: site-disjoint independent data (search, download allowed), rule first>. Rules: rules before results, max 2 workers, commit+push tmp with [P6] and attribution lines, no main merge, no board FLASH writes, no deck production, virtual reviews only after a substantive change. At the end: summary, handoff, memory esl-paper-status, Kakao draft, push notification, ScheduleWakeup stop.
```

## 7. 최근 commit (branch `tmp`)

- d4ac8cb 요약 최종 줄 (16:00)
- c57b8dd 요약 · handoff · 카톡: 15:08 정정, 리뷰 · download 방침, X102
- 16acc3f X102 결과와 원고 반영 (NBM 녹음 경로 fold, 손실 −0.082)
- 7eda8b8 X102 규칙 (실행 전)
- 78ffe4f 결론 정정 (NBM 재현, lookback > sketch를 flight call로 한정)
- c180271 Limitations 정정 (X100 · X100c)

## 12/3 15:20 갱신 — major revision (사용자: "major revision을 지금 다 수정하자", "push를 하자")

- 펀치라인 v6 (ARGUMENT 49): S5 중심. 제목 · 초록 · 기여 다시 씀. 명제 P 정확식 (초과 편차 ρ_E) + 증명
- X120 (알래스카 OBS, 등록): 종합 불지지 — page-local 2.76배, warm-up 0.80배 (ARGUMENT 50)
- X119 / X119b / X119c: 모두 불지지 — ρ_E (창 몫, 초과 편차)가 손실을 예측 못함 (ARGUMENT 51, 52). 같은 unit 추가 재시험은 하지 않음
- 원고: 고정 시작 warm-up을 기본값으로, page-local은 확인된 질의 종류에만. 새 절 sec:eval:rho. Fig. 3 (8 station), Fig. 4 (조회), 답 크기 표. 10쪽, \pending 없음
- 정정: X116b 0.351은 G10B (이름순 열)
- 진행 중: A7 가상 리뷰 → tmp/me/paper/1203-rev-A7-iotj.md. 다음: 확인된 지적만 반영, 구현 절 보강 (12쪽까지 여유), Kakao 초안 v6 반영

## 12/3 16:15 갱신

- A7 리뷰 (reject 0.28, major 0.62): E1–E14를 file과 대조해 반영, E15는 확인 못해 보류. 리뷰 원문 tmp/me/paper/1203-rev-A7-iotj.md
- 새 명제 (ARGUMENT 53): 고정 시작 schedule이 읽기 최적 (q + L + ⌈L/(m−1)⌉), 증명 + host/exp2/opt_schedule_check.py 전수 확인. pane/epoch 정렬과의 차이를 관련 연구 · 명제 뒤에 적음
- 구현 절: datapath 그림 (figs/fig_datapath.tex) + schedule과 연결. 원고 10쪽
- Kakao 초안 tmp/1203-kakao-ljh.txt를 v6로 다시 씀
- 다음 후보: A8은 새 data가 생길 때만. E15 (비용 절 1 kHz 표기) 확인
