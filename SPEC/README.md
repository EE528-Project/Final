# SPEC: Team 16 In-Storage Detection SoC

> **이 폴더가 구현의 유일한 기준이다.** 사람도 Claude도 여기 적힌 대로 만든다. 코드와 이 문서가 다르면 **문서가 맞고 코드가 틀렸다** (문서가 틀렸으면 문서를 먼저 고친다 → `CHANGELOG.md`).

**Punchline:** *"One dial, k, sets both accuracy and data movement — and we can predict both before we run."*

---

## 읽는 순서

| 순서 | 파일 | 내용 | 누가 꼭 읽나 |
|---|---|---|---|
| 1 | `00-claim-and-assumptions.md` | 주장, 가정 A1–A8, 논증 | 모두 |
| 2 | `01-conventions.md` | 이름, 숫자 형식, address map, 폴더 구조, 공통 상수 | 모두 |
| 3 | `02-algorithm.md` | **detection의 정의 (bit-exact)**, 평가 지표, data set | 모두 |
| 4 | `03-architecture.md` | block, 실행 mode, 요청 하나의 동작 순서 | 모두 |
| 5 | `interfaces/I1`–`I8` | block 사이 계약 | 자기 part가 쓰는 것 |
| 6 | `parts/P1`–`P6` | part별 할 일, 파일, 완료 기준 | 자기 part |
| 7 | `experiments.md` | 실험 E1–E10, 각 실험의 출력 | 실험 담당 |
| 8 | `milestones.md` | MS1–MS7 (주장 단위, MS7 = 실제 data), 날짜 | 모두 |

## 우선순위 (모순이 있을 때)

```
 00-claim-and-assumptions  >  02-algorithm  >  01-conventions
        >  interfaces/*  >  03-architecture  >  parts/*  >  experiments, milestones
```

## 규칙 요약 (자세히는 `../CLAUDE.md`)

1. 자기 part의 파일만 고친다 (`OWNERS.md`)
2. interface (`interfaces/`)와 공통 상수 (`01-conventions.md` 4절)는 **혼자 바꾸지 않는다.** 바꿔야 하면 `QUESTIONS.md`에 적고 멈춘다
3. "완료" = part 문서의 **Done when** test가 통과
4. P03의 기존 기능 (UART, counter, sorter, DMA)은 깨지면 안 된다

## Part 한눈에

| Part | 내용 | 주요 interface |
|---|---|---|
| P1 Golden | data 생성, bit-exact 정답 model, 평가, 예측 model | I7, I8 |
| P2 Flash | Flash Emulator RTL (256 KB, page latency) | I4, I6 |
| P3 Accel | ISP Accelerator RTL (FIR, threshold, event FIFO) | I2, I5 |
| P4 SoC | DMAC 확장, SoC 통합, 합성 | I3, I4, I5, I6 |
| P5 Firmware | RISC-V C: UART protocol, 세 mode 실행 | I1, I2, I3, I6 |
| P6 Host | PC Python: protocol client, 실험 실행, 그래프 | I1, I8 |

## 상태

| 항목 | 상태 |
|---|---|
| Spec | v1 draft (2026-11-10) — 팀 검토 전 |
| Owner | 미정 → `PLAN/1110-task-assignment.xlsx`로 결정 후 `OWNERS.md`에 기록 |
