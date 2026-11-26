# SPEC: Team 16 In-Storage Detection SoC (v2)

> **이 폴더가 구현과 실험의 유일한 기준이다.** 코드와 이 문서가 다르면 문서가 맞고 코드가 틀렸다 (문서가 틀렸으면 문서를 먼저 고친다 → `CHANGELOG.md`).
> **v2 (2026-11-24, 제안, Q20):** 11/24 교수님 피드백 뒤 연구 층 (주장, 실험, milestone)을 논문 v2에 맞춰 다시 썼다. 구현 층은 그대로다. v1 연구 층은 `archive/v1-1110/`.

**Punchline (X1b 결과 뒤, 11/27):** *"Any page, no history: a first stage that calibrates each flash page by itself answers any page range like the whole log, at the accuracy of generic triggers, and cuts node energy 2–9× against shipping the log."*

- 이전 (v2): *"Move the first-stage detector to the flash read path: each page calibrates itself, so any page range can be asked again with one knob."*
- 근거와 조건: `00` 0.1절, `results/X_v21_summary_1126.md`

---

## 두 층

| 층 | 파일 | v2에서 |
|---|---|---|
| **연구 층** (무엇을 주장하고 어떻게 보이나) | `00-claim-and-assumptions.md`, `experiments.md`, `milestones.md` | **다시 씀** (v1은 `archive/v1-1110/`) |
| **구현 층** (이미 만든 HW / firmware / golden의 정의) | `01-conventions.md`, `02-algorithm.md`, `03-architecture.md`, `interfaces/I1`–`I8`, `parts/P1`–`P6` | **그대로** |

- `02-algorithm.md` 6절 (평가)과 8절 (합성 data)은 v1 실험과 golden `evalm.py`의 정의로 남는다. v2 실험의 지표와 data는 `experiments.md` 1절이 정한다 (같은 맞춤 규칙을 쓴다)

## 읽는 순서

| 순서 | 파일 | 내용 | 누가 꼭 읽나 |
|---|---|---|---|
| 1 | `00-claim-and-assumptions.md` | 문제, 주장 C1–C9, 가정, 논증, 범위 | 모두 |
| 2 | `experiments.md` | v2 실험 X0a–X7 (규칙 고정), energy model, 재사용하는 v1 결과 | 실험 담당 |
| 3 | `milestones.md` | 수업 MS와 논문 PM | 모두 |
| 4 | `01-conventions.md` | 이름, 숫자 형식, address map, 공통 상수 | 구현 |
| 5 | `02-algorithm.md` | detection의 정의 (bit-exact) | 구현, 실험 |
| 6 | `03-architecture.md` | block, 실행 mode, 요청 하나의 동작 | 구현 |
| 7 | `interfaces/`, `parts/` | block 사이 계약, part별 할 일 | 자기 part |

## 우선순위 (모순이 있을 때)

```
 00-claim-and-assumptions  >  02-algorithm  >  01-conventions
        >  interfaces/*  >  03-architecture  >  parts/*  >  experiments, milestones
```

## 규칙 요약 (자세히는 `../CLAUDE.md`)

1. 자기 part의 파일만 고친다 (`OWNERS.md`)
2. interface와 공통 상수는 혼자 바꾸지 않는다. 바꿔야 하면 `QUESTIONS.md`에 적고 멈춘다
3. "완료" = part 문서의 Done when test, 실험은 `experiments.md`의 완료 조건
4. 실험 규칙 (parameter, split, 운영점)은 결과를 보기 전에 고정하고, 바꾸면 `CHANGELOG.md`에 남긴다
5. P03의 기존 기능은 깨지면 안 된다

## 상태

| 항목 | 상태 |
|---|---|
| 구현 층 | v1 (2026-11-10 이후 Q1–Q14 반영), 구현과 board 검증 끝남 |
| 연구 층 | **v2.1 (2026-11-26, HJJ).** 방향은 LJH 동의 (Q20, Q21), 실험 세부 규칙 확인 대기 (Q22) |
| 논문 | `paper/esl_paper_overleaf/paper.tex` (v2 placeholder), 이전 원고 `paper_v1_1120.tex` |
