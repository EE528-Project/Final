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
| 모두 | | start_page = 0 고정, npages ∈ {64 (전체), 8 (MS1 baseline, T5.0), 4, 1 (짧은 testbench)} |

## 3. 파일 (`vectors/<SET>/`)

| 파일 | 형식 |
|---|---|
| `samples.bin` | int16 LE, 131072개 |
| `samples.memh` | 32-bit word hex 8자리, 한 줄에 하나, 65536줄 (`$readmemh`용) |
| `coef.txt` | 정수 16줄 (h[0] … h[15]) |
| `truth.csv` | header `t,a`. 진짜 pulse 시작 위치와 진폭 |
| `meta.json` | `seed`, `sigma_in`, `a`, `sigma_y`, `A`, `tau_fixed`, `noise_scale_per_page` |
| `expected_<MODE>_<P>_<S>_<N>.csv` | header `page,pos,peak`. 보고 순서대로. MODE = `ADAPTIVE` / `FIXED`, P = `K1283` 또는 `T<tau_fixed>` (예: `T1109`), S = start_page, N = npages |
| `expected_<MODE>_<P>_<S>_<N>_pages.csv` | header `page,sum,tau,n_events,drop`. page별 SUM (ADAPTIVE의 pass 1 값, FIXED도 계산), 쓴 τ, 보고한 event 수 (**마지막 page는 flush event 포함**), drop |

## 4. 비교 기준 (pass 조건)

| 대상 | 비교 | pass |
|---|---|---|
| P3 Accel testbench | page별 `SUM`, FIFO에서 꺼낸 (pos, peak) 순서 | `_pages.csv`의 sum과 event 목록이 **완전히 같다** |
| P5 SW ISP (board 또는 sim) | I1로 받은 EVENTS의 (page, pos, peak), END의 drop | expected csv와 완전히 같다 |
| P4 SoC testbench | HW_ISP의 EVENTS, END | 같음 |
| P6 Host mode | PC 계산 결과 | Golden 그 자체 (같은 함수) |

- "완전히 같다" = 행 수, 순서, 모든 값이 같다. 허용 오차 없음
