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
