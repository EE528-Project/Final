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
## 2. download

- 12/2 16:20: Zenodo · Dryad metadata JSON과 zip central directory (합계 1 MB 미만)
- 12/2 17:17: Volcano OSDI 2006 PDF 1.5 MB
- 12/2 17:38: vEpiSet base_info + MAT 1개 (136 MB, 구조 확인용; SM12 철회 뒤 삭제), 후보 탐색 agent의 label · metadata 약 17 MB
