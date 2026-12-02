# CLAUDE.md — Team 16 Final Project (EE.50078 Digital SoC)

이 repo에서 일하는 Claude는 아래 규칙을 따른다.

## 시작 전에

1. `SPEC/README.md`를 읽고, 거기서 안내하는 순서대로 공통 문서 (00–03)를 읽는다
2. 맡은 part의 `SPEC/parts/P*.md`와, 그 part가 쓰는 `SPEC/interfaces/I*.md`를 읽는다
3. `SPEC/OWNERS.md`에서 내가 고칠 수 있는 파일을 확인한다

## 반드시 지킬 것

- **SPEC이 기준이다.** SPEC에 없는 동작을 추측으로 만들지 않는다
- **자기 part 파일만 고친다.** 다른 part 파일, `SPEC/interfaces/`, 공통 상수 파일 (`host/isp/defs.py`와 거기서 생성된 `isp_defs.vh`, `isp_defs.h`)은 고치지 않는다
- spec이 애매하거나 모순이면 **구현을 멈추고** `SPEC/QUESTIONS.md`에 질문을 추가한다 (날짜, part, 질문, 내가 생각한 안)
- 숫자 (address, offset, bit 위치, 크기)는 코드에 직접 쓰지 않고 공통 상수에서 가져온다
- "완료"는 part 문서의 **Done when** test 통과로만 판단한다. test를 고쳐서 통과시키지 않는다
- P03 기존 기능을 깨지 않는다. P03 regression testbench를 유지한다
- bit-exact가 필요한 계산은 `SPEC/02-algorithm.md`의 식을 **한 줄씩 그대로** 따른다 (shift, 반올림, 부호)

## 문서 작성 규칙

- 계획·정리 문서는 한국어, 전문용어는 영어. 발표 자료는 영어
- code block 안 다이어그램은 ASCII만
- 수식을 쓰면 모든 변수의 뜻을 적는다

## git

- 사용자가 요청할 때만 commit, push
- commit message 끝에 담당 part 표시 (예: `[P3]`)

## 논문 작업 규칙 (2026-12-02, 정진님 지시)

### 순서: 문제 → 시스템 → 펀치라인 → 논증 → 실험

1. **문제 정의 (SLO)와 시스템 정의를 먼저 확고히 한다.** 누가 무엇을 언제 묻는가, 서비스 수준 (지연 · 에너지 · 정확도 목표), 기준 배치, node · 저장 · 질의 · 출력의 정의. 이것이 정해지기 전에는 펀치라인을 쓰지 않는다
2. **그 다음 펀치라인을 잡는다.** 한 문장으로, 문제와 시스템 정의에서 나와야 한다
3. **펀치라인에서 논리적 논증을 구축한다.** 요구 조건 → 구조의 필연성 → 명제 → 예측. 논증은 `paper/journal/ARGUMENT.md`에 실험 전에 적는다
4. **실험은 확인이며 증거 생산용이다.** 실험 결과로 논증을 만들지 않는다. 실험마다 예측과 판정 규칙을 실행 전에 `SPEC/experiments.md`에 고정한다
5. **예측과 다르게 나오면:** 결과에 맞춰 주장을 바꾸지 말고, 근본 문제를 해석하고 일반화된 원리를 찾아 개선한다. 그 원리와 개선을 다시 논증 (ARGUMENT)에 넣고, 새 예측으로 다시 확인한다

### 위임 · background 결과는 지금의 결정에 다시 맞춘다

- subagent나 background 작업을 띄운 뒤 사용자와 범위 · 배치 · domain · 목적을 바꿨으면, 결과를 쓰기 전에 **그 사이 바뀐 결정에 맞는지 먼저 거른다.** 맞지 않는 후보는 쓰지 않는다
- 결정이 바뀌면 진행 중인 작업에 바뀐 기준을 알리거나 (SendMessage), 멈추고 새 기준으로 다시 띄운다
- 지금의 결정은 `paper/journal/ARGUMENT.md`의 최신 절 (예: 22.1 선택지, 24 domain)이 기준이다. 결과를 쓰기 전에 그 절과 대조한다
- 사례 (12/2): 기준 배치 (원격 field node)를 정하기 전에 띄운 data 탐색이 EEG를 추천했고, 그대로 smoke 규칙을 만들었다가 철회했다 (SM12)
