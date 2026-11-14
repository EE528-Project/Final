# I8. Golden Vectors (검증 규약)

> **정답은 Golden Model (P1, `host/isp/golden.py`) 하나.** RTL testbench, SW ISP, board 결과는 모두 Golden Model이 만든 기대값과 비교한다.

## 1. 만드는 법

```
  cd host
  python -m isp.gen                     # vectors/STAT, vectors/NONSTAT
  python -m isp.golden --all            # expected files for the standard settings
```

## 2. 표준 설정 (expected 파일을 미리 만드는 조합)

| data set | mode | 값 |
|---|---|---|
| STAT, NONSTAT | ADAPTIVE | k = 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0 (K는 `02-algorithm` 3.4) |
| STAT, NONSTAT | FIXED | τ = `meta.json`의 `tau_fixed` (`02-algorithm` 8.1) |
| STAT, NONSTAT | ROBUST | ADAPTIVE와 같은 k (같은 K) (`02-algorithm` 3.5) |
| 모두 | | start_page = 0 고정, npages ∈ {64 (전체), 8 (MS1 baseline, T5.0), 4, 1 (짧은 testbench)} |

- 표준 설정 밖의 drop 확인용 (page당 event > 64): FIXED τ = 0과 ROBUST K = 1, npages ∈ {1, 4}

## 3. 파일 (`vectors/<SET>/`)

| 파일 | 형식 |
|---|---|
| `samples.bin` | int16 LE, 131072개 |
| `samples.memh` | 32-bit word hex 8자리, 한 줄에 하나, 65536줄 (`$readmemh`용) |
| `coef.txt` | 정수 16줄 (h[0] … h[15]) |
| `truth.csv` | header `t,a`. 진짜 pulse 시작 위치와 진폭 |
| `meta.json` | `seed`, `sigma_in`, `a`, `sigma_y`, `A`, `tau_fixed`, `noise_scale_per_page` |
| `expected_<MODE>_<P>_<S>_<N>.csv` | header `page,pos,peak`. 보고 순서대로. MODE = `ADAPTIVE` / `FIXED` / `ROBUST`, P = `K1283` (ADAPTIVE, ROBUST) 또는 `T<tau_fixed>` (예: `T1109`), S = start_page, N = npages. ROBUST의 peak는 d (`02` 3.5) |
| `expected_<MODE>_<P>_<S>_<N>_pages.csv` | header `page,sum,tau,n_events,drop`. page별 SUM (ADAPTIVE의 pass 1 값, FIXED도 계산), 쓴 τ, 보고한 event 수 (**마지막 page는 flush event 포함**), drop. **ROBUST:** header `page,sum,tau,n_events,drop,cand,s0,s1,s2,s3,s4`. sum = τ를 만든 S_c*, cand = c*, s0 … s4 = S_0 … S_4 (s0 = SUM) |
| `expected_ROBUST_<P>_<S>_<N>_blocks.csv` | header `page,b0,…,b15`. page별 block 합 B[b] (`02` 3.5, I2 `BSUM`) |

### 3a. 실제 data (S1, Q14)

`host/realdata/write_vectors.py`가 `vectors/R<nn>_<CODE>_<ii>/`에 위 형식으로 쓴다. 차이:

- `samples.bin`은 항상 64 page (짧은 trial은 뒤를 0으로 채움). `samples.memh`, `expected_*`는 쓰지 않는다 (`exp S1`이 Golden을 바로 계산)
- `meta.json` 추가 key: `group` (data 종류), `trial`, `npages` (실제 길이), `n_events`, `match_tol` (event 위치 허용 오차, 없으면 `MATCH_TOL`), `ignore_peaks` (목표가 아닌 알려진 event의 filter peak 위치: 그 `match_tol` 안의 event는 TP도 FP도 아님), `board` (true면 `exp S1 --port`가 board에서 돌림). `tau_fixed` = round(4 · std(y))

## 4. 비교 기준 (pass 조건)

| 대상 | 비교 | pass |
|---|---|---|
| P3 Accel testbench | page별 `SUM`, FIFO에서 꺼낸 (pos, peak) 순서. ROBUST: `BSUM`, `LSUM`, c* | `_pages.csv`의 sum (ROBUST: s0 … s4, cand), `_blocks.csv`, event 목록이 **완전히 같다** |
| P5 SW ISP (board 또는 sim) | I1로 받은 EVENTS의 (page, pos, peak), END의 drop | expected csv와 완전히 같다 |
| P4 SoC testbench | HW_ISP의 EVENTS, END | 같음 |
| P6 Host mode | PC 계산 결과 | Golden 그 자체 (같은 함수) |

- "완전히 같다" = 행 수, 순서, 모든 값이 같다. 허용 오차 없음
