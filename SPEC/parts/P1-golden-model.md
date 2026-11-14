# P1. Golden Model, Data, Prediction (Python)

**Owner:** HJJ  **Block:** B6  **Interfaces:** I7, I8 (제공), 공통 상수 (제공)

## 목표

정답의 기준을 만든다. data 생성, bit-exact detection, 평가, 예측 model. **다른 모든 part의 완료 기준이 P1의 출력에 의존하므로 가장 먼저 시작한다.**

## 소유 파일

```
 host/isp/defs.py        single source of constants (01-conventions 4)
 host/isp/gen_defs.py    -> hw/.../isp/isp_defs.vh, fw/lib/isp_defs.h  (generated files are owned by P1 too)
 host/isp/gen.py         data sets (02-algorithm 8, 9)
 host/isp/golden.py      bit-exact detection (02-algorithm 2-5) + expected files (I8)
 host/isp/evalm.py       metrics (02-algorithm 6)
 host/isp/model.py       prediction (02-algorithm 7)
 host/tests/test_golden.py, test_gen.py
```

## Task

| ID | 내용 | MS | 의존 |
|---|---|---|---|
| T1.1 | `defs.py` + `gen_defs.py` (상수 표 옮기기, `.vh` / `.h` 생성) | M1 공통 | — |
| T1.2 | `gen.py`: STAT, NONSTAT, coefficient 양자화, 출력 파일 | MS1 | T1.1 |
| T1.3 | `golden.py`: FIXED / ADAPTIVE, page limit, flush, expected 파일 | MS1, MS3 | T1.2 |
| T1.4 | `evalm.py`: 맞춤, P_D, precision, F1, P_FA, α | MS2 | T1.3 |
| T1.5 | `model.py`: detection 예측 + time 예측 | MS2 | T1.4 |
| T1.6 | E8 calibration: N_eff, c_cl, g를 측정해 `model.py`에 고정 | MS2 | T1.4 |
| T1.7 | 자체 검증 test (아래 Done when) | MS3 | T1.3 |
| T1.8 | ROBUST (V9, `02` 3.5): `defs.py` 상수, 느린 / 빠른 구현, expected 파일 (I8: `cand`, `s0..s4`, `_blocks.csv`), test. **Q13: LJH가 구현, HJJ가 review** | MS3 | T1.3 |

## 구현 메모

- `golden.py`에는 **두 가지 구현**을 둔다: (a) `02-algorithm` 5절 pseudo-code를 그대로 옮긴 느린 sample 단위 구현, (b) numpy로 page 단위 y를 한 번에 구하는 빠른 구현. 두 결과가 같은지 test한다. expected 파일은 (a)로 만든다
- `gen.py`는 `numpy.random.default_rng(seed)` 사용. 같은 seed → 같은 파일
- HOST mode의 PC 계산은 P6가 `golden.py`의 빠른 구현을 호출한다

## Done when

- `pytest host/tests` 통과:
  - (a)와 (b)가 STAT, NONSTAT, 표준 설정 전체 (ROBUST 포함)에서 같은 event 목록과 page 기록
  - \|acc\| < 2^30, SUM < 2^27, K·m < 2^31 (ROBUST: S_c* < 2^27, K·m < 2^32) assert가 한 번도 실패하지 않음
  - ROBUST 규칙을 손으로 계산한 값과 같다 (`test_robust_rules_by_hand`), c* = 0인 page의 τ는 ADAPTIVE와 같다
  - Σ\|h\| ≤ 32767
  - STAT, ADAPTIVE k = 2.5에서 seed 10개 평균 N_FA (false event 수)가 `model.py` 예측의 0.5 … 2배 안 (k = 4는 false event가 1–3개뿐이라 test로 쓰지 않는다)
  - `meta.json`의 `tau_fixed`가 `02-algorithm` 8.1 식과 같다
- `vectors/`와 expected 파일이 I8 형식대로 생성됨
- `isp_defs.vh`, `isp_defs.h`가 `defs.py`에서 생성되고 내용이 일치 (test)
