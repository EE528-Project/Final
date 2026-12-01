# 02. Algorithm (bit-exact 정의)

> Golden Model (P1), SW ISP (P5), HW Accelerator (P3)는 **이 문서의 식을 그대로** 구현한다. 같은 input, 같은 설정 → **같은 event 목록**. 구현 방법 (pass 구조, buffer 사용)은 달라도 되지만 **결과는 같아야 한다.**

## 1. 기호

| 기호 | 뜻 | 형식 |
|---|---|---|
| x[n] | sample. n = 요청 시작 page의 첫 sample을 0으로 센 번호 | int16 (Q1.15) |
| h[i] | coefficient, i = 0..15 | int16 (Q1.15), Σ\|h[i]\| ≤ 32767 |
| y[n] | filter 출력 | int32 (bound: \|y\| ≤ 32768. 실제 범위는 coefficient에 따라 그보다 좁다) |
| j | 요청 안에서의 page 번호 (0부터) | |
| P(j) | page j의 sample 집합 = { n : 2048·j ≤ n < 2048·(j+1) } | |
| τ_j | page j의 threshold | int32 |
| K | ADAPTIVE, ROBUST mode의 dial (k를 변환한 값) | uint16, Q8.8 |
| b(n) | sample n의 block 번호 (ROBUST, 3.5). block = 128 sample, page당 16개 | 0 … 15 |
| B[b] | page j의 block b에 속한 y의 합 (ROBUST) | int32 |
| L_c[b] | ROBUST 위치 후보 c (0 … 4)가 block b에 주는 위치 | int32 (\|L\| ≤ 32767) |
| S_c | 후보 c의 잔차 합 Σ\|y[n] − L_c[b(n)]\| (ROBUST) | uint32 |
| c* | page j에서 고른 후보 (ROBUST) | 0 … 4 |
| d[n] | ROBUST에서 τ와 비교하는 값 = y[n] − L_c*[b(n)] | int32 |

## 2. Filter

```
  acc[n] = sum_{i=0..15} h[i] * x[n-i]          int32, exact (no overflow: |acc| < 2^30)
  y[n]   = acc[n] >> 15                          arithmetic shift (floor)
  x[n]   = 0  for n < 0                          (reset at request start)
```

- L1 조건 Σ\|h\| ≤ 32767 때문에 \|acc\| ≤ 32767 · 32768 < 2^30
- C: `int32_t` 곱과 합, `>>`는 GCC에서 arithmetic. Python: `int`의 `>>`는 floor. 둘이 같다
- filter 상태 (직전 15 sample)는 page 경계를 넘어 이어진다

## 3. Threshold

### 3.1 Mode

| mode | 입력 | τ_j |
|---|---|---|
| `FIXED` (0) | τ (int32) | τ_j = τ, 모든 j |
| `ADAPTIVE` (1) | K (uint16) | τ_j = `tau_from_sum(SUM_j, K)` |
| `ROBUST` (2) | K (uint16) | τ_j = `tau_from_sum(S_c*, K)`, 비교는 d[n] (3.5). V9 (Q10, Q13) |
| `RUNNING` (3) | K (uint16), sb, ss | sample마다 τ[n], 비교는 d[n] (3.6). v3, 2026-11-30, Q28 |

### 3.2 Page 통계

```
  SUM_j = sum_{n in P(j)} |y[n]|        uint32  (max 2048 * 32768 = 2^27)
```

- page의 **모든** sample을 쓴다 (threshold를 넘은 sample도 포함)

### 3.3 τ 계산 (`tau_from_sum`)

```
  m_j   = SUM_j >> 11                    mean |y| over 2048 samples (floor)
  tau_j = (K * m_j) >> 8                 uint32 multiply (K <= 65535, m_j <= 32768 -> < 2^31)
```

- ROBUST는 SUM_j 자리에 S_c* (3.5)를 넣는다. \|d\| ≤ 65534라 m_j ≤ 65534, K·m_j < 2^32: 같은 uint32 곱셈 그대로 (overflow 없음)

- Firmware의 C 함수 `uint32_t tau_from_sum(uint32_t sum, uint16_t K)` 하나로 SW ISP와 HW ISP가 공유한다. Golden Model은 같은 식
- τ_j는 int32로 해석해 비교한다 (값은 항상 0 이상)

### 3.4 k → K 변환 (Host만 한다)

```
  K = round_half_up( k * sqrt(pi/2) * 256 )       e.g. k = 4.0 -> K = 1283
```

- √(π/2): Gaussian에서 σ = E\|y\| · √(π/2)
- 실험의 k: 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0

### 3.5 ROBUST (V9): 위치 후보와 선택

page마다 잡음의 위치 (기저선)를 후보 5개 중 잔차가 가장 작은 것으로 고르고, 그 위치를 뺀 d로 τ와 event를 정한다 (Q10 V9, 정의는 Q13). 후보 계산은 Firmware (`isp_v9.c`), 합과 비교는 Accel (I2 `BSUM`, `LSUM`, `LOC_*`).

```
  b(n)      = (n mod 2048) >> 7                      block of sample n (128 samples, 16 per page)
  B[b]      = sum_{n in P(j), b(n) = b} y[n]         int32 (|B| <= 128 * 32767 < 2^22)
  M_r[i]    = (B[r*i] + ... + B[r*i + r - 1]) >> (7 + log2 r)     r = 4, 2, 1 ; i = 0 .. 16/r - 1
  loc_r[i]  = med( M_r[i + e] for e in (-2, -1, +1, +2) if 0 <= i + e < 16/r )
  P         = med( M_1[0 .. 15] )
  L_0[b] = 0   L_1[b] = P   L_2[b] = loc_4[b >> 2]   L_3[b] = loc_2[b >> 1]   L_4[b] = loc_1[b]
  S_c       = sum_{n in P(j)} | y[n] - L_c[b(n)] |   uint32 (< 2^27) ; S_0 = SUM_j
  c*        = the smallest c with S_c = min(S_0 .. S_4)
  tau_j     = tau_from_sum(S_c*, K)                  3.3 (m_j <= 65534, K * m_j < 2^32)
  d[n]      = y[n] - L_c*[b(n)]                      4.1 with d in place of y
  med(v)    = sort v ; odd count -> the middle value ;
              even count -> (the two middle values summed) >> 1
```

- 기호: r = 묶는 block 수 (4 → 512 sample, 2 → 256, 1 → 128), i = 묶음 번호, M_r[i] = 묶음 i의 y 평균 (floor), e = 이웃 거리, loc_r[i] = 이웃 묶음 평균의 중앙값, P = page 위치 (128 block 평균 16개의 중앙값), L_c[b] = 후보 c의 block b 위치, S_c = 후보 c의 잔차 절대값 합, c* = 고른 후보, d[n] = 비교 값
- **guard:** loc_r[i]는 자기 자신 (e = 0)을 빼고 이웃만 쓴다. pulse가 자기 block의 위치를 끌어올려 자기를 가리지 않게 한다. page 밖 이웃은 없음 (가장자리는 이웃 2–3개)
- 큰 block의 평균은 128 block 합을 **먼저 더한 뒤** 한 번 shift (평균의 평균이 아님). 모든 `>>`는 arithmetic (floor), 2절과 같음
- 선택 순서: S가 같으면 작은 c (0 → page → 512 → 256 → 128)
- c* = 0이면 L = 0, S_0 = SUM_j이므로 τ_j는 ADAPTIVE와 같다
- 범위: 2절의 \|acc\| ≤ 32767 · 32768에서 \|y\| ≤ 32767 (1절의 32768은 느슨한 상한) → \|M\|, \|L\| ≤ 32767 → \|d\| ≤ 65534 → S_c ≤ 2048 · 65534 < 2^27
- 후보 규칙은 Firmware와 Golden에만 있다. Accel은 table을 받아 합과 비교만 하므로 후보를 바꿔도 RTL은 그대로다

### 3.6 RUNNING (v3): page-restarted running mean

page마다 기저선 (running mean)과 scale (running mean absolute deviation)을 page 전체 통계에서 다시 시작해 sample마다 갱신하고, 잔차 d[n]을 sample마다의 τ[n]과 비교한다. 평가의 page-restarted running mean (`host/exp2/dets.py` `d2_running_pageinit`, 논문의 R2w)을 고정소수점으로 옮긴 것이다. 통계 계산은 Firmware (I2 `BSUM`, `LSUM`, `LOC_*`를 그대로 씀), 갱신과 비교는 Accel (I2 `RM_*`).

```
  F       = RM_FRAC_BITS = 16                         state fraction bits
  Sy      = sum_{b} B[b]  (= sum_{n in P(j)} y[n])    int32, B from 3.5 (|Sy| <= 2048 * 32767 < 2^26)
  m       = Sy >> 11                                  page mean, floor
  S1      = sum_{n in P(j)} | y[n] - m |              uint32 (< 2^27): LSUM[1] with L_1[b] = m for all b
  Bm      = Sy << (F - 11)                            baseline state at the page start (int32, Q.16)
  Sd      = S1 << (F - 11)                            scale state at the page start (uint32, Q.16)
  for n in P(j), in order:
      Bm    = Bm + (((y[n] << F) - Bm) >> sb)         baseline update (sb = log2 Tb)
      d[n]  = y[n] - (Bm >> F)                        residual (|d| <= 65535)
      Sd    = Sd + (((|d[n]| << F) - Sd) >> ss)       scale update (ss = log2 Ts)
      tau[n]= (K * (Sd >> 8)) >> 16                   40-bit multiply (K <= 65535, Sd >> 8 < 2^24): the scale keeps 8 fraction bits
      event rule (4.1) with d[n] in place of y and tau[n] in place of tau_j
```

- 기호: F = 상태의 소수 bit 수, Sy = page의 y 합, m = page 평균 (floor), S1 = 평균에서의 절대 편차 합, Bm = 기저선 상태 (Q.16), Sd = scale 상태 (Q.16, 평균 절대 편차), sb / ss = 기저선 / scale 시간 상수의 log2 (0 … 15), K = Q8.8 knob, d[n] = 잔차, tau[n] = sample n의 threshold
- **2026-11-30 수정 (X28b):** 처음 정의는 tau[n] = (K · (Sd >> 16)) >> 8 (scale을 정수 count로 내림)였다. 잡음이 약 1 count인 20 Hz 지진 기록 (page 평균 절대 편차 중앙값 1.05)에서 threshold가 0 근처로 뭉개져 어떤 knob도 byte 예산을 못 맞췄다. scale의 소수 8 bit를 남긴다 (DSP 1개, 16 × 24 bit)
- 모든 `>>`는 arithmetic (floor). 중간값 ((y << F) − Bm), ((\|d\| << F) − Sd)는 34 bit signed로 계산한다 (overflow 없음). Bm은 int32, Sd는 uint32 범위 안에 머문다 (EMA는 입력과 시작값 사이에 있고 floor는 입력 쪽으로만 내림)
- 순서는 평가의 R2w와 같다: 갱신 뒤 비교 (기저선과 scale이 현재 sample을 포함). R2w의 C = √(π/2)는 K에 넣는다 (3.4와 같은 변환: K = round_half_up(k · √(π/2) · 256)). R2w의 EPS는 없다 (Sd >> F = 0이면 tau = 0)
- page마다 다시 시작하므로 답은 그 page와 앞 15 sample (filter history)에만 의존한다 (page-local). PAGE_SCOPED_EVENTS = 1에서만 정의한다
- 요청: DETECT의 tau 칸 = sb | (ss << 8) | (L << 12) (I1 3), K 칸 = K

#### 3.6.1 lookback L (v3, 2026-11-30, X37 / Q29)

tau 칸의 bits[15:12] = L (0 … RM_L_MAX = 15). L = 0이면 위와 같다 (page마다 다시 시작). L > 0이면 요청의 page j (전체 log에서 page a = start_page + j)의 답을 다음 run에서 얻는다.

```
  s       = max(0, a - L)                              run의 첫 page (log 처음에서는 잘림)
  filter  : page s에서 새로 시작 (history flag가 있고 s > 0이면 page s 앞 15 sample부터, 없으면 0부터)
  Bm, Sd  : page s의 통계로 시작 (위의 Sy, S1, Bm, Sd 식을 page s에 적용)
  pages s .. a, in order : 위의 sample 갱신 (Bm, Sd, d[n], tau[n])을 그대로 이어 간다 (page 사이에서 다시 시작하지 않음)
  pages s .. a - 1       : event와 drop을 버린다 (warm-up)
  page a                 : event rule (4.1), page 단위 event, drop은 page a의 것만
  event pos              : 요청 기준 n = j * PAGE_SAMPLES + (page a 안의 위치)
```

- 기호: a = 답을 낼 page의 log 번호, s = run의 첫 page, L = lookback page 수
- page a의 답은 page s … a (와 history flag가 있으면 page s 앞 15 sample)에만 의존한다. 요청이 page a 하나든 긴 범위든 같은 답 (결정적). 평가의 G_L (`host/exp2/dets.py` `lookback(d2_running_pagestart, L)`)을 고정소수점으로 옮긴 것이다 (X37: 정수 = float)
- HW: page s는 위의 RUNNING 그대로, page s + 1 … a는 `RM_CTL.KEEP` = 1로 ARM해 Bm, Sd를 이어 간다 (I2 1, 4). page a 하나에 L + 1 page를 읽고 처리한다

#### 3.6.2 staggered lookback (v3, 2026-11-30, 리뷰 L-emb W6 / Q30)

연속 요청 (start_page … start_page + npages − 1)을 history flag와 함께 L ≤ RM_SLOTS − 1 (= 2)로 처리하는 같은 답의 다른 구현. state를 RM_SLOTS (= 3)개 둔다.

```
  s = max(0, start_page - L) ; filter: page s 앞 15 sample (history)부터 한 번 시작해 끝까지 이어 간다
  page k = s, s+1, ..., in order:
      통계 pass 1, 2 (위의 Sy, S1)        -> slot ((k - s) mod RM_SLOTS)의 Bm, Sd를 page k의 통계로 시작
      DETECT pass                         -> 모든 slot이 sample마다 위의 갱신을 한다
                                             event와 tau는 page max(s, k - L)에서 시작한 slot의 d[n], tau[n]
      k < start_page: event와 drop을 버린다
```

- 각 slot은 page k − L에서 page 통계로 시작해 page k까지 이어 간 run이므로 page k의 답은 3.6.1 (history flag 있음)과 bit 단위로 같다. filter가 15 sample만 기억하므로 page s부터 이어 간 filter 출력은 page k − L에서 history로 시작한 것과 같다
- 읽기: page마다 flash 1회 (통계 pass와 DETECT는 page buffer replay), 요청 전체로 npages + (start_page − s) page + history 1회. 처리: page마다 pass 3회 (L = 0과 같음)
- history flag가 없으면 3.6.1의 정의 (run마다 filter를 0에서 시작)와 다르므로 firmware는 이 구현을 쓰지 않는다 (KEEP 경로). 한 page 요청도 KEEP 경로가 pass가 적어 그쪽을 쓴다 (답은 같음)

#### 3.6.4 programmable stagger (v4, 2026-12-01, IEEE 아키텍처 자문, ARGUMENT 3.5 · 11절)

slot m개 (m = RM_SLOTS)로 lookback L보다 큰 warm-up을 허용하는 다른 답 정의. 시작 간격 s = max(1, ⌈L / (m − 1)⌉) (m ≥ 2).

```
  시작 page   : log page 번호가 s의 배수인 page (질의 시작과 무관한 고정 함수 -> 질의 모양 무관 (R2))
  page k의 답 : 시작 page c(k) = s * floor((k - L) / s) 에서 page 통계로 시작해 page k까지 이어 간 run의 page k 부분
                (c(k) <= k - L, warm-up W(k) = k - c(k) in [L, L + s - 1])
  요청 (start_page .. start_page + npages - 1): 첫 시작 page c(start_page)부터 읽는다
      page k = c(start_page), ..., in order:
          k가 s의 배수                       -> 통계 pass 1, 2, slot ((k / s) mod m)을 page k의 통계로 시작
          k가 s의 배수가 아님                -> 통계 pass 없음, 어떤 slot도 시작하지 않음 (RM_CTL.LOAD = no-load)
          DETECT pass                        -> 모든 slot이 갱신; event와 tau는 slot ((c(k) / s) mod m)
          k < start_page: event와 drop을 버린다
```

- m 개의 slot이 동시에 살아 있어야 하는 최대 수: 시작이 s마다, 각 slot은 L + s − 1 page까지 쓰이므로 ⌈(L + s) / s⌉ ≤ m이면 충분 (s = ⌈L / (m − 1)⌉에서 성립)
- s = 1이면 3.6.2와 같다 (W(k) = L). m = 2, s = L이면 TIIR식 (W ∈ [L, 2L − 1])
- 읽기: 요청 전체로 npages + (start_page − c(start_page)) ≤ npages + L + s − 1 page + history 1회. 처리: 시작 page는 pass 3회, 나머지는 DETECT 1회
- 답은 3.6.1 (lookback L)과 다르다 (warm-up이 page마다 W(k)). 기준 model은 이 정의로 따로 둔다
- **no-load (I2 RM_CTL):** MULTI = 1이고 LOAD ≥ RM_SLOTS이면 DETECT ARM에서 어떤 slot도 싣지 않는다 (RM_SLOTS = 3이면 LOAD = 3). 기존 firmware (LOAD 0–2)는 영향 없음

#### 3.6.5 folding (구현 선택, v4, 2026-12-01, IEEE 아키텍처 자문 V5)

답의 정의는 3.6.2 / 3.6.4와 같고 (bit 단위로 같은 event), 하드웨어 구현만 다른 build 선택 (`ISP_RM_FOLD`).

```
  MULTI = 1인 REPLAY_DETECT pass: page buffer에서 RM_SLOTS clock마다 한 word를 읽는다
  word마다 slot 0, 1, ..., RM_SLOTS - 1의 순서로 갱신기 하나 (R1 - R3)가 한 clock씩 slot의 Bm, Sd를 갱신한다
  event · tau · SUM은 slot OUT의 차례에서만 (word당 한 번)
  pass 끝 commit은 OUT 차례에서, DONE은 그 뒤 RM_SLOTS clock (남은 slot의 갱신이 끝난 뒤)
```

- folding build에서 MULTI는 REPLAY_DETECT로만 쓴다 (stream ARM_DETECT에서는 slot 0만 갱신). firmware는 이미 그렇게 한다 (3.6.2, 3.6.4)
- detect pass의 cycle: 1,024 word × RM_SLOTS. 다른 pass와 MULTI = 0은 그대로

#### 3.6.3 거꾸로 시작 (backward-pass start, v3, 2026-11-30, 리뷰 N-emb / O-emb, Q31)

tau 칸의 bit 16 (`RM_TAU_REV`) = 1이면 (L = 0이어야 한다) 요청의 page j (log page a)의 답을 다음으로 얻는다. page마다 다시 시작하지만 시작값을 page 전체를 거꾸로 한 번 돌린 recursion의 끝값으로 잡는다.

```
  Sy, S1, Bm, Sd : 3.6과 같이 page a의 통계로 시작 (filter는 history flag 규칙 그대로)
  x_r[i] = x[a * P + P - 1 - i],  i = 0 .. P - 1            page a의 raw sample을 거꾸로
  y_r    = 3.2의 filter를 x_r에 적용, 앞 15 sample은 0 (history 없음)
  for i = 0 .. P - 1, in order : Bm, Sd를 3.6의 식으로 y_r[i]에 대해 갱신 (event 없음)
  for n in P(a), in order      : 3.6의 sample 갱신과 event rule을 y[n]에 대해, Bm, Sd를 위의 끝값에서 이어 간다
```

- 기호: P = PAGE_SAMPLES, x_r = page a의 raw sample을 거꾸로 놓은 열, y_r = x_r의 filter 출력 (history 0)
- page a의 답은 page a (와 history flag가 있으면 앞 15 sample)에만 의존한다 (page-local, flash 읽기 1 page). 평가의 RB (`host/exp2/dets.py` `d2_running_revstart`, X46a)는 앞으로 filter한 y를 거꾸로 돌리지만, HW의 page buffer에는 raw만 있으므로 raw를 거꾸로 filter한다. filter가 대칭이면 y_r[i]는 y[P - 1 - i + 15]와 같다 (page 끝 15 sample 근처 제외). 이 정의의 정확도는 X50에서 따로 잰다
- HW: 통계 pass 2회 뒤 `RM_CTL.REV` = 1로 REPLAY_DETECT (I2 1, 4), 이어서 `RM_CTL.KEEP` = 1로 REPLAY_DETECT. page마다 pass 4회, flash 읽기 1회

### 3.7 recursive STA/LTA (v4, 2026-12-02, ARGUMENT 16)

RUNNING (3.6)의 상태에 짧은 평균 As를 하나 더 두고, 잔차 대신 As를 긴 평균 Sd의 k배와 비교한다. 지진 검출의 recursive STA/LTA를 3.6의 고정소수점으로 옮긴 것이다. tau 칸의 bits[7:4] = sa (0이면 3.6 그대로, 1 … RM_SHIFT_MAX이면 이 절), `RM_CTL` bits[21:18] = sa (I2).

```
  Sy, S1, m, Bm, Sd : 3.6과 같다 (page 통계로 시작)
  As      = Sd                                         짧은 평균 상태의 시작값 (uint32, Q.16; HW: RM_S0을 같이 싣는다)
  for n in P(j), in order:
      Bm    = Bm + (((y[n] << F) - Bm) >> sb)          3.6과 같다
      d[n]  = y[n] - (Bm >> F)                          3.6과 같다
      Sd    = Sd + (((|d[n]| << F) - Sd) >> ss)        긴 평균 (LTA), 3.6과 같다
      As    = As + (((|d[n]| << F) - As) >> sa)        짧은 평균 (STA)
      v[n]  = As >> F                                   (0 … 65535)
      tau[n]= (K * (Sd >> 8)) >> 16                     3.6과 같다
      event rule (4.1) with v[n] in place of y and tau[n] in place of tau_j  (peak = v)
```

- 기호: As = 짧은 평균 상태 (Q.16, |d|의 지수 평균), sa = 짧은 시간 상수의 log2, v[n] = 비교값 (As의 정수부). 나머지는 3.6과 같다
- K는 비율 threshold k의 Q8.8 (K = round_half_up(k · 256)); 3.6과 달리 C를 곱하지 않는다 (Host만 한다)
- 중간값 ((|d| << F) − As)은 34 bit signed (3.6의 Sd와 같은 범위). As는 uint32 범위 안에 머문다
- 3.6.1 (lookback), 3.6.2 / 3.6.4 (slot, stagger), 3.6.3 (거꾸로 시작), 3.6.5 (folding)는 Sd와 같은 규칙으로 As도 싣고 (`RM_S0`), 이어 가고 (`KEEP`), slot마다 두고, 거꾸로 돌린다. OUT slot의 v[n], tau[n]이 event를 낸다
- 평가 model: `host/exp2/dets.py`의 recursive STA/LTA (X93)를 이 식으로 옮긴다

## 4. Event

### 4.1 정의

| 항목 | 정의 |
|---|---|
| 넘음 | sample n이 page j에 속할 때 **y[n] > τ_j** (int32 signed 비교) |
| 시작 | 열린 event가 없고 y[n] > τ_j |
| 계속 | 열린 event가 있고 y[n] > τ_j → peak 갱신 |
| 끝 | 열린 event가 있고 y[n] ≤ τ_j → n에서 닫힘 (n은 포함 안 됨) |
| pos | 구간 안에서 y가 최대인 n. 최대가 여럿이면 **가장 작은 n** (갱신 조건: `y[n] > peak`) |
| peak | 그 최대 y |
| page 경계 | **v3 (`PAGE_SCOPED_EVENTS` = 1, 2026-11-29):** page 끝에 열린 event는 그 page에서 닫는다 (flush, FIFO 제한 밖). 그래서 page j의 event는 page j와 그 앞 15 sample만의 함수다. v2.1 (= 0): 열린 event는 다음 page로 이어진다 |
| 요청 끝 | 마지막 sample 처리 후 열린 event가 있으면 닫는다 |
| 보고 page | event는 **닫힌 page**에 속한다 (요청 끝에서 닫힌 것은 마지막 page) |
| 순서 | 보고 순서 = 닫힌 순서 = pos 순서 |
| ROBUST | 이 표의 y를 d[n] (3.5)로 읽는다: 넘음 = d[n] > τ_j, pos = d가 최대인 n, peak = 그 d. 다음 page로 이어진 event는 다음 page의 L_c*와 τ로 비교한다 |

### 4.2 Record

```
  byte  0..3 : pos   uint32 LE   (index of y, NOT corrected for filter delay)
  byte  4..7 : peak  int32  LE
```

- filter 지연 보정 (pos − 15)은 **평가 단계 (Host)에서만** 한다

### 4.3 FIFO 넘침 (HW와 SW 공통 의미)

- 한 page의 pass 2 동안 닫힌 event가 `FIFO_DEPTH` (64)를 넘으면, 65번째부터 **버리고** drop 수를 센다. 다음 page에서 0부터 다시
- 요청 끝의 flush event는 이 제한에 포함되지 않는다 (HW에서는 FIFO를 비운 뒤 들어가므로)
- SW ISP와 Golden Model도 **같은 규칙**을 흉내 낸다 (page당 최대 64개, 넘으면 drop count) → bit-exact 유지
- drop > 0인 측정은 **무효**로 표시한다

## 5. 한 요청의 계산 순서 (정의용 pseudo-code)

```
  state: hist[15] = 0 (v3, request flag DETECT_FLAG_HISTORY and start_page > 0: hist[k] = x[start - 1 - k]),
         open = false, pos = 0, peak = 0
  for j in 0 .. npages-1:
      L[0 .. 15] = 0
      if mode == ADAPTIVE:
          SUM = sum |y[n]| over P(j)        # computed from hist at start of page j
          tau = tau_from_sum(SUM, K)
      elif mode == ROBUST:
          B, L_0 .. L_4, S_0 .. S_4 over P(j) (3.5)   # same y, from hist at start of page j
          c = smallest c with min S ; L = L_c ; tau = tau_from_sum(S_c, K)
      elif mode == RUNNING:
          Sy, m, S1 over P(j) ; Bm, Sd at the page start (3.6)   # same y; d[n], tau[n] per sample below
      else:
          tau = TAU
      events_j = []
      for n in P(j):
          y = filter(n) - L[b(n)]           # advances hist ; ROBUST: y is d[n]
          if y > tau:
              if not open: open, pos, peak = true, n, y
              elif y > peak: pos, peak = n, y
          elif open:
              emit (pos, peak) to events_j ; open = false
      apply FIFO limit (64) to events_j -> drop_j
      if (PAGE_SCOPED_EVENTS or j == npages-1) and open:   # flush: after the limit, never dropped
          append (pos, peak) to events_j ; open = false
      report events_j
```

- ADAPTIVE의 SUM, ROBUST의 B와 S_c는 page j 시작 시점의 filter 상태에서 page j를 계산한 값 (= 같은 y[n])

## 6. 평가 (Golden Model의 `evalm.py`)

| 지표 | 정의 |
|---|---|
| 정답 위치 | pulse 시작 t → 기대 pos = t + 15 |
| TP 맞춤 | 정답을 t 순서로 보면서, 아직 안 맞은 event 중 \|pos − (t+15)\| ≤ 8 이고 거리가 가장 작은 것과 맞춘다 (같으면 pos가 작은 것) |
| P_D (recall) | TP / N_ev |
| precision | TP / M_out (M_out = 0이면 1) |
| **F1** | 2·precision·P_D / (precision + P_D) (둘 다 0이면 0) |
| **P_FA,ev** | false event 비율 = (M_out − TP) / N (N = 전체 sample 수). 측정에서 쓰는 이름 |
| α | (UART로 보낸 byte 수, frame overhead 포함) / S |
| α_payload | M_out · 8 / S (frame overhead 제외, `00` 0.3절의 식) |
| speedup | T_e2e(HOST) / T_e2e(mode) |

## 7. 예측 model (P1 `model.py`)

### 7.1 Detection

```
  s      = sqrt((pi/2 - 1) / N_eff)          relative std of sigma_hat   (N_eff from E8)
  k_eff  = k / sqrt(1 + k^2 * s^2)            CFAR loss
  P_exc  = Q( k*(1+g) / sqrt(1 + k^2 * s^2) ) per-sample exceedance prob. (ADAPTIVE)
  N_FA   = N * P_exc / c_cl(k)                c_cl(k) = mean exceedance run length (E8)
  P_FA,ev = N_FA / N                          comparable with measured P_FA,ev (6)
  P_D    = Q( (k*(1+g) - A/sigma) / sqrt(1 + k^2 * s^2) )    g = contamination (E8)
  F1     from TP = N_ev*P_D, FP = N_FA
```

- Q(·): 표준 정규분포의 위쪽 꼬리 확률. A/σ = 5 (STAT)
- N_eff, c_cl, g는 **E8에서 Golden Model로 측정**해 고정한다 (`model.py`, `results/E8_calibration.csv`). 측정값 (seed 20개): N_eff = 222.1, g = 0.023, c_cl = 5.54 / 4.71 / 4.11 / 3.49 (k = 2.0 / 2.5 / 3.0 / 3.5)
- g는 P_D와 P_exc **둘 다**에 들어간다: pulse가 mean|y|를 (1+g)배 올려 τ 자체가 올라가기 때문 (g를 빼면 N_FA를 15–35% 과대 예측)
- c_cl은 k에 따라 변한다 (noise run이 높은 τ에서 짧아짐). 측정 run이 100개 이상인 k만 표로 쓰고, 그 위는 c_cl(k) = c_cl(3.5)·3.5/k (측정에서 k·c_cl ≈ 11–12.5로 거의 일정)
- FIXED mode: P_exc = Q(τ/σ_page), 즉 page의 실제 σ에 따라 달라진다 (MS5b)

### 7.2 Time

```
  B_L       = baud / 10                                      byte/s (8N1)
  T_HOST    = T_proc,HOST + bytes_HOST / B_L + T_pc
  T_ISP     = T_proc,ISP  + bytes_ISP  / B_L
  T_proc    = (t_dev - t_tx) / CPU_HZ      measured from END (I1); excludes UART send
  bytes_*   = payload + frame overhead (I1 7)
  T_proc,HW ~ npages * ( TR + passes * PAGE_WORDS + c_fw ) / CPU_HZ
              passes = 1 (FIXED), 2 (ADAPTIVE), 3 (ROBUST: BSUM, LSUM, DETECT)
              c_fw measured (E10), per mode (ROBUST adds candidates + LOC table writes)
  T_proc,SW ~ npages * ( TR + PAGE_SAMPLES * c_sw ) / CPU_HZ
              c_sw = cycles per sample of SW detection, measured in E1 (ROBUST: own c_sw)
              (E1 runs on unmodified P03 with data in main memory: no TR there)
```

- UART 전송 시간은 bytes / B_L 항으로만 센다 (t_tx를 빼서 이중 계산을 막는다)
- 순차 실행 (sequential) 기준. 전송과 계산의 overlap은 하지 않는다 (stretch)

## 8. Data set (P1 `gen.py`)

| 항목 | STAT | NONSTAT |
|---|---|---|
| 길이 | 131072 sample = 64 page | 같음 |
| pulse 모양 | s[i] = sin(π(i+0.5)/16), i = 0..15 | 같음 |
| coefficient | 9절 | 같음 |
| noise | Gaussian, σ_in = 1000 LSB | page 0–15: ×1, 16–31: ×2, 32–47: ×0.5, 48–63: ×1 |
| pulse 진폭 | filter 출력에서 A = 5·σ_y (σ_y: σ_in = 1000일 때 y의 noise std) | STAT과 같은 진폭 |
| event 수 | 50 | 52 (구간당 13) |
| 위치 | 무작위, 시작 t ∈ [64, N − 80], 서로 64 sample 이상 떨어짐 | 추가로 구간 경계에서 64 sample 이상 |
| seed | 20261110 | 20261111 |
| 양자화 | x = clip(rint(noise + a·s), −32768, 32767) | 같음 |

출력 파일 (`vectors/<set>/`): `samples.bin` (int16 LE), `samples.memh` (32-bit word hex, 한 줄에 하나, testbench용), `coef.txt` (16줄 정수), `truth.csv` (t, a), `meta.json`, `expected_*.csv` (형식은 I8).

### 8.1 σ_y와 FIXED τ (한 곳에서만 계산)

```
  sigma_y   = sigma_in * sqrt( sum_i h[i]^2 ) / 32768      analytic, using quantized h, sigma_in = 1000
  A         = 5 * sigma_y
  tau_fixed = round_half_up( 4 * sigma_y )                  integer
```

- P1이 `meta.json`에 `sigma_y` (float), `A`, `tau_fixed` (int)를 쓴다. **다른 part는 다시 계산하지 않고 이 값을 읽는다**
- NONSTAT도 σ_in = 1000 기준의 같은 값 (구간별 noise는 `noise_scale_per_page`)

## 9. Coefficient 양자화

```
  h_real[i] = s[15 - i] / sum_k s[k]                    (time-reversed pulse, L1 = 1)
  h[i]      = round_half_away( h_real[i] * 32767 )
  while sum |h| > 32767:  h[argmax |h|] -= sign   (first index on tie)
```
