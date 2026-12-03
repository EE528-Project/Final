# 12/2 16:40 – 12/3 22:00 자동화 요약 (branch `tmp`)

앞 요약은 `tmp/me/paper/1202-autorun-summary.md`. 기록은 `SPEC/CHANGELOG.md`, 규칙은 `SPEC/experiments.md` (X103–).

## 0. 한 줄 결론

(진행 중)

## 1. 흐름

| 시각 | 일 | 결과 |
|---|---|---|
| 12/2 16:20 | site 단위 독립 flight call data 다시 검색 | 쓸 수 있는 것 없음: Nighthawk (audio 비공개), Osterhaus 2025 Dryad (검출기 출력뿐, 조명 연구), Israel flyway Zenodo 20845361 (BirdNET 검출 3 s clip, 모든 call label 아님). 받은 것은 metadata · zip central directory뿐 |
| 12/2 16:30 | X103 규칙 (clock gating 넣은 sky130 post-layout 전력, 현재 RTL) | 예측 G1–G5 고정, regression 122/0 두 build, commit 5f3908c; par4 P&R 시작 |
| 12/2 16:50 | **방향 전환 (정진님):** 문제부터, 1단 범용인데 신호 하나는 이상함, 신호 저널보다 아키텍처 · on-device | ARGUMENT 19절: 문제 (raw 전송 불가, 녹음 뒤 여러 질의, 칩 설계 때 신호 모름) → 병목 사슬 → 평가 E-A (같은 공정 RV32IM core 기준선, X105) · E-B (X103) · E-C (신호 묶음 최악값) · E-D (설계 공간) · E-E (bit-exact); venue는 E-A · E-B 뒤 TVLSI / TCAS-I 또는 IoT-J |
| 12/2 16:50–17:09 | 정진님과 문제 재정의 | ARGUMENT 19.7 저장 model, 19.8 layout을 engine parameter로 (interleave 사례), 19.9 정보량 같음 · 부가 비용 0.1–1 %, 19.10 목적 (stream별 recall ≥ 0.95, byte 최소), 19.11 신호 묶음 (동물은 한 칸; 동물 외 실제 event 손실 증거가 얇음), 19.12 read disturb, 20 펀치라인 · 시스템 정의 |
| 12/2 17:14 | A1 가상 리뷰 (펀치라인 · 시스템만, 아키텍처 리뷰어) | TVLSI reject 40 %, IoT-J 25 %; 1순위 시나리오 (왜 회수하지 않고 느린 radio로 다시 묻나), 2순위 기준선 (DSP MCU, 같은 공정 core, 유한 창 검출기). ARGUMENT 21 보완 (목적 하나 = node 에너지, label 없는 byte 예산 손잡이, R8 내림, R7 좁힘, 펀치라인 v2) |
| 12/2 17:16 | 기준 배치 = 원격 field node (정진님 선택) | 화산 감시 OSDI 2006 원문: 지진 + 음향 100 Hz를 flash에 시각 붙은 block으로, 두 EWMA 비 trigger, 배치 전에 고정한 설정으로 검출 약 1–5 %, "현장에서 바꿔 보지 못했다" (p.7) → 질의 때 설정의 직접 동기 (`1202-deployment-evidence.md`) |
| 12/2 17:30 | 실행 가능성 점검 (ARGUMENT 22) | 문제는 섬 (화산 감시). 그러나 최적화 MCU 대비 hardware 이득은 scan당 하루 예산의 최대 5–8 % (24 kHz 음향), 지진 · 진동은 2 % 이하; LoRa 용량 때문에 출력은 event 목록 + 선택적 창 가져오기 |
| 12/2 17:35 | **정진님 결정: 선택지 3** | 주장 = 문제 · 방법 (firmware · hardware 무관), hardware는 보완 측정; venue 1순위 IoT-J (22.1) |
| 12/2 17:40 | slot schedule R2 증명과 닫힌 식 (ARGUMENT 23) | 고정 (L, m, s)에서 질의 모양 무관 증명, (m, s)는 θ의 일부 |
| 12/2 17:21 / 17:31 | X105 규칙 (같은 공정 core 기준선) · 준비 (core_asic wrapper, ISP_ASIC_CORE, config_core.mk) | 실행은 P&R 순서 뒤 |
| 12/2 17:36 | **X109 유한 창 기준선** | 관문 통과; L = 2 안에서 정확한 유한 창은 byte 1.67배 (최악 4.42배, NSTDB는 0.95 못 닿음); G2 / FW2 0.59 (0.32–1.09) 결론 없음, 그러나 G2가 어떤 신호에서도 더 나쁘지 않음 → 재귀는 짧은 warm-up과 O(1) 상태로 긴 기억 |
| 12/2 17:45–17:50 | SM12 (EEG 간질파) 규칙 → **철회 (실행 안 함)** | 정진님: 범용은 기준 배치 domain 안 (원격 field node: 지진 · infrasound · 구조 진동 · 환경 음향); ARGUMENT 24; 생체 신호 제외. 화산 지진 · 구조 진동 실제 event data 탐색 (agent) |
| 12/2 17:55 | CLAUDE.md '논문 작업 규칙' 등록 (정진님) | 순서: 문제 (SLO) · 시스템 → 펀치라인 → 논증 → 실험 (확인만); 예측과 다르면 근본 원인 · 일반 원리; 위임 결과는 그 사이 바뀐 결정에 다시 맞춤. memory paper-work-order, recheck-delegated-results |
| 12/2 18:05–18:15 | ARGUMENT 25 SLO · 시스템 정의 → 정진님 확정 (C1 주, SLO 값, 재질의 빈도는 가정) | |
| 12/2 18:20 | ARGUMENT 26 펀치라인 v3 · 논증 | |
| 12/2 18:35 | A2 리뷰 (SLO · 시스템 · 펀치라인 · 논증) | IoT-J reject 25 %, TVLSI 60 %. 화산 감시 인용 정정 (설정 몫 101/589 약 17 %, 설정은 원격 변경 가능, 시간당 5회), 빠진 기준선 = 연속 warm-up (우리 이득은 R2 하나) (ARGUMENT 27) |
| 12/2 18:45 | ARGUMENT 28: 연속 warm-up 기준선, L = ⌈(T_s/P) ln(1/ε)⌉, R2의 사용자 가치 (network 일치 판정 · cache · 감사), 예측 E1–E3, 펀치라인 v4 | |
| 12/2 18:16 | X103 par4 배선 완료 | WNS +5.11 ns, DRC 0, 1,575,295 µm²; par4cg 시작 |
| 12/2 19:00–19:05 | C1 근거 문헌 (21편, 원문) → **C1 = telemetry가 빈약한 지구물리 node (Iridium · 음향 modem)로 확정** | MERMAID: buffer 지진 213개 중 10개만 전송, 원격 문턱 변경 · buffer 요청; DART II; 극지 PASSCAL · GLISN. 저장 raw에 새 설정으로 다시 검출하는 시스템은 없음 (ARGUMENT 29, 29.1) || 12/2 19:10 | **X111 연속 warm-up의 질의 경계 의존 (Ridgecrest 6 station)** | E1a 지지, **E1b 예측 실패** (L* 까지 데워도 page 36–41 % 다름) → ARGUMENT 30 원리: 결정 일치는 상태 오차가 아니라 여유 분포; 정확히 같은 답은 고정 시작으로만. E2: 3-of-6 network trigger 약 5 %가 질의 계획에 따라 바뀜 (지지) |
| 12/2 19:55 | ARGUMENT 31 SLO 정리 | S6 삭제, C1에서 S3 · S4는 묶이지 않음, k는 page와 무관 (host가 예산으로 정함) |
| 12/2 20:00–21:05 | SM13 · SM13b · SM13c (AVO Iliamna 화산 VT) | SM13 · 13b 실행 불가 (catalog 정답이 단일 station에서 약함; ±1 s 창이 P 뒤 검출을 놓침 — 규칙 작성 실수). SM13c (사후 창 변경, 탐색): 실행 가능, G_L* 0.933 (S1 만족), **page-local 손실 없음 (0.979)** → NO-GO. ARGUMENT 32 · 33: 손실 ∝ event의 page 통계 몫 × threshold 민감도 |
| 12/2 21:15 | **주장 수정 (정진님 "그러자")** | ARGUMENT 34: page-local 기본 + 조건부 고정 시작 warm-up, 펀치라인 v5, 명제 P · A' · C, X112 계획 |
| 12/2 21:25 | 같은 청음기에 지진과 고래 (정진님 질문) | NOAA/OSU AUH 원문: battery 자율 청음기가 T파와 고래 call을 함께 기록 (Matsumoto 2006 p.1) → 두 사용자가 한 archive를 다른 θ로 (ARGUMENT 34.4) |
| 12/3 00:20 | SM15 규칙 (X112 실행 가능성: X75 HARP file에 ComCat 지진 정답) | 후보 121개 (200 km 안), 정답 = 청음기 SNR ≥ 5; 고래 쪽은 같은 file의 X75 (R2w − D2p −0.198, −0.112; G2 ≈ D2p). commit 2945fbb |
| 12/3 00:35 | **SM15 (HARP 지진 smoke)** | GO: 청음기에 보이는 지진 25개; page-local 기하평균 0.934배 (명제 P와 맞음) |
| 12/3 00:40 | IoT-J 원고 초안 `main_iotj.tex` | ARGUMENT 25–34 기준, 명제 P · A' · C와 증명, 표 2개 (시작 비교, 증거) |
| 12/3 01:00–01:35 | **X112 (같은 청음기 두 사용자, 확인)** | download 4.37 GB. E 지지 (지진 0.984배) 그러나 판별력 낮음 (recall 0.95에 raw 5–47 %); 고래 W1 · W2 실행 불가 (unit 1개: −0.127, warm-up −0.030). ARGUMENT 35: 예산 안 검출 가능성이 먼저, 몰린 call에는 file 단위 held-out |
| 12/3 02:15 | X112b (고래 file 단위, 탐색) | 판정 안 함 (file 1개); 방향은 6/6 (page-local < stream, warm-up ≥ stream − 0.001) |
| 12/3 03:30 | **A3 가상 리뷰 (원고 전체)** | reject 50 / major 42 / minor 7 / accept 1. 숫자 지적 모두 확인 → 원고 수정 (sketch 복원, L* 불일치 25 % / 36–41 %, 기하평균, 고래 표시 정직하게, panes 인용). ARGUMENT 36 |
| 12/3 03:40 | **X111b (L*에서 연속 warm-up, network 정답 채점)** | E2* 지지 (L*에서도 trigger 0.91 %가 질의 계획에 따라 바뀜), E3 일부 실패 (schedule recall +0.006, trigger +2.3 %로 기준 2 % 초과). ARGUMENT 37 |
| 12/3 03:50 | X103 par4 GL 전력 | 78.3 mW (clock gating 없음, 현재 RTL), GL = RTL 25,876 clock. par4cg는 배선 중 (위반 약 61k, 수렴 느림) |
| 12/3 04:40 | **X113 (배치 전 θ 하나 대 두 사용자)** | Q1 지지 (지진 θ로 고래 recall 0.06 대 0.14), Q2 지지 안 됨 (1.20배); ARGUMENT 38 |
| 12/3 05:10 | 원고 에너지 숫자 정정 | page당 flash read 9.7–31 µJ 하나로; 1 kHz · 24 kHz scan 비용 재계산 |
| 12/3 08:40 | par4cg 재실행 (정진님 승인) | 첫 run (밀도 0.60) 13시간 비수렴 → `PLACE_DENSITY` 0.35로, 1시간 13분에 DRC 0 |
| 12/3 09:57 | **X103 (clock gating)** | G1 · G2 · G4 지지, G3 · G5 지지 안 됨: 78.3 → 66.0 mW (0.84배), page당 9.0–10.4 µJ; clock network +35 %. ARGUMENT 39: 에너지 이득 주장 안 함. X105 보류 |
| 12/3 10:05 | **A4 가상 리뷰** | reject 40 / major 50 / minor 9 / accept 1. 오류 14건 확인 후 수정 |
| 12/3 10:08 | **X114 (S2 link 몫)** | P1 지지 (list 0.5–870 KB/일, dial-up 몫 안), P2 판정 불가 (SBD 몫이 k 범위 밖); ARGUMENT 40 |
| 12/3 10:17 | **X115 (SBD 운영점, k ≤ 30)** | 정보 없음 (held-out이 ILW 하나, 그마저 몫 밖); in-sample recall 0.21–0.33; ARGUMENT 41: SBD node는 2단 필요 |
| 12/3 10:20–10:50 | 원고 형식 | data availability, Fig. 1 시스템 (TikZ, Visio형), Fig. 2 고정 시작 schedule |
| 12/3 10:55–11:05 | **SM16 (자율 OBS smoke)** | 첫 실행은 reader 버그 (int32, rate 표기)로 station 2개 → 고쳐 재실행 GO: 정답 83, recall 0.95에 raw 0.10 % |
| 12/3 11:16 | X116 (2012–13 OBS, 7일) | 판정 불가 (정답 18, station 2개); 방향은 모두 예측 쪽 |
| 12/3 11:36 | **X116b (같은 station, 다음 21일)** | **종합 지지**: 정답 45, stream 0.039 % raw, page-local 0.75배 · recall −0.024, warm-up 1.00배, 하루 1–40개. ARGUMENT 42. 원고 반영 |
| 12/3 11:45 | A5 리뷰 | reject 0.30 / major 0.57 / minor 0.11 / accept 0.02. 문장 · 표기 오류 수정 (station별 비, 공개 사항, X115 판정, Prop. A 표현, Cascadia data availability) |
| 12/3 11:55–13:21 | **X117 (목표 재질의 대 고정 daily list, SBD 몫)** | 종합 불지지: **T1b 지지 (0.36 → 0.93, +0.33)**, page-local pick 0.84 (T1a · T2 불지지). 메모리: `dets.lookback` view 문제 고침 (bit-identical), 20 GB cgroup |
| 12/3 13:30 | X117b (SM16, 복제) | 종합 불지지: 세 시작이 0.04 안 (44절 원리 철회 → 45절). 재질의 이득은 유지 (0.83–0.87 대 0.34) |
| 12/3 13:31 | 원고 | 초록 · 기여 · 새 절 'Re-querying within a short-burst-data share' · 증거 표 · 한계 (8쪽) |
| 12/3 13:41 | 관련 연구 | PRESTO, Capsule, multi-resolution storage, TinyDB, Lance, VoxNet, Baumgartner (PDF 확인) — VoxNet 때문에 '재실행' 자체는 기여 아님 |
| 12/3 13:49 | A6 리뷰 | reject 0.27 / major 0.60. X117 이득은 기록에서 옴 (write-time log 41/45 확인) → 절 재구성, 단위 통일, novelty 재진술 (ARGUMENT 46) |
| 12/3 14:21 | X118 (15분 고래 존재, SBD 몫) | 종합 불지지: θs log J −0.02, θw J 0.05 → 질의 때 θ는 필요조건이지 충분조건 아님 (ARGUMENT 48) |
| 12/3 14:35 | 마무리 | 카톡 초안 `tmp/1203-kakao-ljh.txt`, 메모리 esl-paper-status 갱신. 남은 일은 사용자 결정 (펀치라인 v6, 분량 · Origin 그림, deck, merge)이라 자동화를 일찍 멈춤 |

## 2. download

- 12/2 16:20: Zenodo · Dryad metadata JSON과 zip central directory (합계 1 MB 미만)
- 12/2 17:17: Volcano OSDI 2006 PDF 1.5 MB
- 12/2 18:50: 배치 근거 문헌 PDF 21편 약 110 MB (`tmp/me/paper/refs/deploy/`, git 밖), field node 후보 탐색 약 23 MB (scratchpad)
- 12/3 11:00–11:30: Cascadia Initiative OBS (7D) miniSEED 231 MB (SM16) + 426 MB (X116) + 1.3 GB (X116b), ComCat CSV
- 12/3 01:00: DCLDE 2015 HARP flac 8개 4.37 GB (X112; 변환 뒤 삭제, s16 약 2.4 GB 남김), ComCat catalog 약 0.5 MB
- 12/2 17:38: vEpiSet base_info + MAT 1개 (136 MB, 구조 확인용; SM12 철회 뒤 삭제), 후보 탐색 agent의 label · metadata 약 17 MB
