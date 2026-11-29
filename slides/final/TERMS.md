# 공개용 용어 (논문 · 발표 · 대본, 2026-11-29)

논문과 발표에서는 아래 오른쪽 열만 쓴다. 왼쪽 내부 이름 (실험 번호, 설계 버전, code 상수)은 SPEC / results / commit에서만 쓴다. `check_final.py` C8이 deck (본문 + 대본)과 논문에서 내부 이름을 찾으면 build가 실패한다.

| 내부 이름 | 공개 용어 (영어) | 한 줄 정의 |
|---|---|---|
| PACT | PACT | page-local 검출기 (front-end filter + page 통계 + τ = kσ̂) |
| v2.1 HW, 3-pass, board bitstream | FPGA prototype (the prototype) | page register를 세 번 지나가는, board에서 잰 설계 |
| v3 HW, `PAGE_BUFFER` | buffered accelerator | 4 KB buffer로 page를 한 번 읽는 설계 (simulation 검증) |
| `PAGE_SCOPED_EVENTS` = 1 | page-scoped events | page 끝에서 열린 event를 닫는 규칙 |
| v2.1 event 규칙 | events carried across pages | page 경계를 넘어 event를 잇는 이전 규칙 |
| golden model | reference model | bit-exact Python 기준 구현 |
| ROBUST mode | (쓰지 않음) | PACT의 기저선 후보 선택이 기본 |
| X6, X6b | page-agreement test | page 하나 질의 vs 전체 log 답 |
| X2, X16 | detector comparison (seven signals) | 같은 front-end · byte 예산의 held-out recall |
| X1b | held-out test | 설계에 쓰지 않은 data 두 묶음 |
| X3 | window sweep | 창 크기 / 정렬별 정확도와 읽기 energy |
| X5 | MIT-BIH evaluation | ECG, Pan-Tompkins와 비교 |
| X14 | seismic case | 원격 지진 관측소 template 재검색 (기각) |
| X15, X15b, X15c | energy model | datasheet 값으로 exact query의 node energy |
| E10 | board cycle measurement | board에서 잰 page당 cycle |
| T1 | synthesis estimate | yosys synth_xilinx 자원 추정 |
| T2 | SoC simulation | Verilator 전체 SoC에서 잰 page당 cycle |
| D2, A1, A2, PL1 등 | 이름으로 (running mean, page median + MAD, sliding PACT, ...) | |
| S01–S10 (slide ID) | (발표 안에서는 쓰지 않음) | |
