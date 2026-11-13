# CHANGELOG

interface, 상수, algorithm 정의가 바뀔 때마다 기록한다 (날짜, 무엇, 왜, 누가 합의).

## v1 draft — 2026-11-10

- 최초 작성: claim/assumptions, conventions, algorithm (same-page 2-pass adaptive threshold), architecture, I1–I8, P1–P6, experiments E1–E10, milestones MS1–MS6
- 이전 내부 메모와 달라진 결정:
  - coefficient: energy 정규화 → **L1 정규화** (Σ\|h\| ≤ 32767, int32 overflow 불가)
  - 비교: \|y\| > τ → **y > τ** (예측식과 같은 한쪽 방향)
  - σ̂: 이전 page의 지수 평균 → **같은 page (pass 1)** (시차 문제 해결, `00` 0.3절)
  - DMEM 제거, flash를 DMAC memory port에 연결. DMAC AWIDTH 8 → 16
  - accuracy 지표: P_D → **F1** (Pareto front가 의미를 갖도록)
- 독립 검토 반영 (같은 날, 17건):
  - 새 AHB slave 공통 규칙 (`01` 5절): 읽기만 HTRANS로 거름, 쓰기는 HTRANS 안 봄, `sw` 직후 `lw`는 쓴 값
  - Accel FIFO: pass당 닫힌 event 수로 drop 판정, ARM_DETECT / FLUSH는 EVCNT = 0일 때만, POP은 BUSY 중 무시
  - tR 길이: 첫 요청 clock 포함 정확히 TR_CYCLES (I4, I6)
  - 열린 page 닫기: DMAC `FLASH_CTRL` (I3 0x10) + flash `close_pages`, 모든 DETECT 시작 때
  - I1 END에 `t_tx` 추가 (20 byte), 시간 model은 `t_proc = t_dev − t_tx` 사용 (UART 시간 이중 계산 제거)
  - P_FA 이름 분리: 측정 `P_FA,ev`, 예측 `P_exc = Q(k_eff)`
  - FIXED τ: `meta.json`의 `tau_fixed` 하나만 사용 (`02` 8.1)
  - P4 변경 목록 보강 (HREADYOUTM2/M9 배선, PSEL에 따른 EN, sorter 주소), P4 ↔ P5 순환 의존 제거
  - OWNERS의 `hw/` 겹침 제거, HOST mode 검사 범위 명시
- 합의: 팀 검토 전

## 2026-11-10 담당 확정

- P1, P2, P3, P6: HJJ. P4, P5: LJH (LJH 선택, proposal 역할과 맞춤)
- 예외: T6.0 (`host/baseline/`)은 LJH. T5.0 firmware와 출력 형식을 맞추며 board에서 같이 반복한다
- 실험: E2, E5, E6, E8 HJJ / E1, E4, E7, E9, E10 LJH / E3 둘 다 (sim HJJ, board LJH)
- `OWNERS.md`, 각 part 문서 Owner 갱신

## 2026-11-11 P1 구현 (T1.1–T1.7)

- `02` 7.1 예측식: P_exc에 오염 g 반영 (k → k(1+g)), c_cl을 k별 값 c_cl(k)로. E8 측정 결과로 P_D와 N_FA 예측이 seed 10개 평균과 10% 안에서 맞음 (k = 2.0–4.0)
- `golden.py --all`이 표준 설정 외에 drop 검증용 `expected_FIXED_T0_0_1`, `expected_FIXED_T0_0_4`도 만든다 (page당 event > 64)
- `gen.py` 위치 뽑기 규칙 확정: 난수 순서 = 위치 → noise. NONSTAT은 구간마다 t ∈ [구간 시작 + 64, 구간 끝 − 80]

## 2026-11-12 Q1, Q2, Q6–Q8 결정 (HJJ + LJH)

- Q6: P03 core에 wait-state 지원 추가 (`core_ce = HREADY`, P4 파일 안). interface 변경 없음. `01` 5절 갱신
- Q7: jump 직후 곱셈형 word bug → 모든 firmware를 `fix_mul_shadow.py` + `check_image.py`로 build. `01` 5절에 규칙 추가
- Q8: MS1 baseline 8 page = 32 KB. `P5` T5.0, `P6` T6.0 수정
- Q2: T6.0 = `isp.run exp E1` (P6 code). `P6` T6.0 수정
- Q1: 확인만 (spec 변경 없음)

## 2026-11-13 Q9 결정, Q2 보완 (HJJ + LJH)

- Q9: P03 UART receiver가 붙어 오는 byte를 잘못 받음 → final SoC의 `uart_receiver.v` 수정 (P4). I1은 8N1 그대로. P03 board는 PC 쪽 stop bit 2개: `isp.run --stopbits 2` (P6) 또는 `host/baseline/run2stop.py`
- Q2: T6.0 명령에 `--stopbits 2` 추가. `P6` T6.0과 CLI 절 수정
- `isp.plots --no-tr`: P03 board data는 tR 없이 fit (PR #4)

