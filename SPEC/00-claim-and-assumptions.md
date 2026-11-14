# 00. Claim, Assumptions, Argument

## 0.0 무엇을 푸는가: 실제 문제

- **대상은 실제 센서 log다.** 심전도, 지진파, 중력파 strain, 베어링 진동, 환경음, 생체 잡음, 천체 광도곡선처럼 SSD에 쌓인 긴 기록에서 host는 드문 event의 위치만 원한다. 실제 신호의 잡음은 크기와 기저선 (잡음이 머무는 높이)이 시간에 따라 변하고, Gaussian이 아니다
- **주장의 근거는 실제 data다.** 정확도는 실제 data 10종 (9개 출처, S1)으로, 시간과 전송량은 board 측정으로 주장한다
- **합성 data (STAT, NONSTAT)는 통제 실험이다.** 잡음 분포와 정답을 정확히 알기 때문에 다음에만 쓴다. 합성 data 결과만으로 정확도를 주장하지 않는다
  1. 세 구현 (HOST, SW_ISP, HW_ISP)이 bit-exact인지 확인 (MS3)
  2. 예측식이 맞는지 확인. 잡음 분포를 알아야 식과 측정을 비교할 수 있다 (MS2, MS5, MS5b)
  3. 가정을 하나씩 깨 보는 실험 (noise 크기 변화, 기저선 offset, link 속도)

| data | 정답 | 역할 | milestone |
|---|---|---|---|
| 실제 data 10종, real events 4종 (ECG, ECG + 전극 잡음, Kepler 보정 / 원시) | 의사 annotation, 확인된 행성 transit | 주장 (정확도) | MS7 |
| 실제 data 10종, real noise + injected 6종 (NSTDB, EEG, 지진파, 환경음, 진동, 중력파) | 주입한 pulse 위치 | 주장 (정확도, 실제 잡음에서) | MS7 |
| 합성 STAT, NONSTAT | 생성한 pulse 위치 | 통제 실험 (bit-exact, 예측식, 시간 측정의 기준 입력) | MS1–MS6 |

- 시간과 전송량 (MS1, MS4, MS6)은 data 내용보다 event 수와 page 수로 정해지므로 STAT을 기준 입력으로 쓰고, 실제 data의 board 실행 (S1, 종마다 1 trial)에서도 같은 시간 model이 맞는지 함께 보고한다

## 0.1 Punchline

**One line:**

> **"One dial, k, sets both accuracy and data movement — and we can predict both before we run."**

**Abstract (3 sentences):**

> In-storage processing wins only when it moves less data, but how much less depends on a detection threshold that also decides accuracy — and a fixed threshold breaks the moment noise changes.
> We make the threshold self-calibrating inside the storage device: each flash page is re-read from the on-chip page register (one tR, then two passes for ADAPTIVE or three for ROBUST) to measure its own noise level and baseline before detecting, spending cheap internal bandwidth to save scarce link bandwidth.
> As a result, a single dimensionless dial k sets both accuracy and data movement: under Gaussian noise the accuracy–speedup Pareto front is predicted analytically, and on ten real-data benchmarks one rule with one k stays within 0.10 F1 of a fixed threshold chosen with ground truth — all confirmed bit-exact on an FPGA SSD emulator.

**Tagline:** "We don't compute faster. We move less — and we know exactly how much less."

**적용 범위 (Q10 결정, 실제 data 기준):**

- **전송량과 시간:** α와 speedup은 event 수와 page 수로 정해지고 board에서 측정한다. data 종류와 무관하다
- **false alarm 비율의 예측:** 잡음이 Gaussian이면 식 (`02` 7절)으로. 실제 data는 대부분 꼬리가 두꺼워 식이 FP 수를 크게 틀리므로, 같은 data의 앞 절반으로 1회 보정한다 (뒤 절반을 대부분 0.9–1.1배, 범위 0.76–1.63배로 맞힘)
- **정확도:** ROBUST (V9) 하나의 규칙과 k 하나 (3.5)로 실제 data 10종에서 정답을 보고 고른 고정 τ와 0.10 F1 이내 (평균 0.66 vs 0.71). 기저선 0을 가정하는 ADAPTIVE는 같은 조건에서 0.47. data마다 k를 정답으로 고르면 0.05 이내지만, 이것은 "튜닝 없이"가 아니다
- **범위 밖:** page 안의 짧은 잡음 burst (크기 통계로 목표와 구분 불가, 예: 뇌파), 구조가 있는 간섭 (예: ECG T파), 모양을 모르는 pulse (A5), 아래로 향하는 event (한쪽 비교 d > τ)

---

## 0.2 Assumptions

| ID | 가정 | 근거 | 깨지면 |
|---|---|---|---|
| **A1** | **Link-bound:** host link bandwidth B_L ≪ device 내부 처리 속도 R_D | SSD 내부 flash bandwidth > host interface. 우리: UART 11.5 KB/s vs 내부 수십 MB/s | ISP 이득 소멸 → **MS6에서 경계를 보인다** |
| **A2** | **Sparsity:** event sample 비율 ε ≪ 1 (page당 event ≤ 2) | 이상 event는 드물다 (STAT: 50 event / 131072 sample) | α 증가, σ̂ 오염 |
| **A3** | **Page 단위 piecewise stationarity:** noise 크기는 page (2048 sample) 안에서 일정, page 사이에서는 자유롭게 변함 | 환경 변화 (온도, gain)는 page보다 느리다 | 그 page의 threshold가 어긋남 → **MS5b가 이 가정을 시험** |
| **A4** | **Filter 출력 noise는 Gaussian** | 16-tap 가중합 → 중심극한정리. synthetic data는 정확히 Gaussian | σ = √(π/2)·E\|y\| 계수 보정 필요 (실제 data) |
| **A5** | **Pulse 모양을 안다** | matched filter는 white Gaussian noise에서 SNR 최적 | SNR 손실 (정확성은 유지) |
| **A6** | **Data는 이미 저장되어 있다** | SSD의 일반 상황 | 쓰기는 측정에서 제외 (모든 mode 동일) |
| **A7** | **Host에게 필요한 것은 event 목록뿐** (pos, peak) | 이상 감지, indexing, triage | raw가 필요하면 ISP 무의미 |
| **A8** | **내부 bandwidth는 싸다:** 열린 page를 다시 옮기는 비용 ≪ link 비용 | NAND는 tR 한 번으로 page register를 채우고 여러 번 전송 가능 | adaptive의 2번째 pass 비용 증가 |
| **A9** | **잡음의 위치 (기저선)는 128-sample block보다 천천히 변한다** | 실제 신호의 기저선 흔들림은 호흡, drift, 미세 진동처럼 느린 성분이다 | 위치 추정이 어긋나 τ가 틀림. ADAPTIVE는 위치를 0으로 가정하므로 기저선이 0이 아니면 바로 깨진다 → **ROBUST (V9, `02` 3.5)** |

**실제 data에서 가정의 상태 (S1, Q10):**

| 가정 | 실제 data 10종에서 | 대응 |
|---|---|---|
| A1 | data와 무관 (system 조건) | MS6에서 경계를 보인다 |
| A2 | 대부분 성립. ECG는 page당 약 7 event로 경계 (FIFO drop 0) | 평균 \|y − L\|가 event에 끌려 τ가 커진다 (detection에는 불리하지 않음) |
| A3 (크기) | 대체로 성립. 짧은 burst에서 깨짐 (뇌파 0.58 vs 상한 0.62) | 범위 밖으로 명시 |
| A4 | 대부분 깨짐 (두꺼운 꼬리) | FP 예측은 1회 보정 (적용 범위) |
| A5 | 주입 6종은 성립. 실제 event는 근사 (ECG는 half-sine, Kepler는 transit 길이의 box filter) | `SETCOEF`로 계수 교체 (hardware 그대로) |
| A9 | 지금 ADAPTIVE의 "위치 0"은 ECG, 지진파, 중력파에서 깨짐 (F1 0.21, 0.59, 0.61) | ROBUST가 후보 5개 중 잔차 최소로 위치를 고름 |

---

## 0.3 Argument

```
 (1) Observation   events are sparse (A2), link is scarce (A1)
        |
 (2) Insight       output size alpha*S is set by the threshold,
        |          and the threshold also sets accuracy
        |          -> accuracy and data movement are ONE knob
        |
 (3) Problem       an absolute threshold tau has no fixed meaning:
        |          noise x2   -> false alarms x700 -> alpha explodes
        |          noise x0.5 -> P_FA ~ 0, accuracy left on the table
        |
 (4) Mechanism     per-page self-calibration (CFAR) inside storage:
        |          pass 1: page register -> measure this page's noise
        |          pass 2: page register -> detect with tau = k * sigma_hat
        |          internal bandwidth only (A8), zero link bandwidth
        |
 (5) Guarantee     P_FA ~ Q(k_eff) on every page, any noise level (A3, A4)
        |          -> alpha(k), speedup(k), F1(k) predictable from k
        |          (controlled test: synthetic Gaussian data, MS2 / MS5 / MS5b)
        |
 (6) Real data     baseline is not zero, noise is not Gaussian (A4, A9 break)
        |          -> ROBUST: also pick the baseline per page (3 passes, 1 tR)
        |          -> one rule, one k: within 0.10 F1 of the ground-truth-chosen
        |             fixed tau on 10 real-data benchmarks (MS7)
        |
 (7) Evidence      MS1-MS6: predicted curves vs FPGA measurements (synthetic)
                   MS7: real data, Golden on all trials + board bit-exact
```

**(2)의 식.** α_payload = M_out · e / S, M_out ≈ N_ev · P_D + N_FA. P_D와 N_FA는 threshold로 정해진다. (측정의 α는 frame overhead를 포함한다: `02-algorithm` 6절)

- α: 출력 크기 ÷ 입력 크기, M_out: 출력 event 수, e: event 하나 크기 (8 byte), S: 입력 크기 (byte)
- N_ev: 진짜 event 수, P_D: detection 확률, N_FA: false alarm 수

**(3)의 크기.** (여기서 P_FA는 sample당 넘음 확률 P_exc, `02` 7.1) k = 4로 맞춘 고정 τ에서 noise가 2배 → 실효 k = 2 → P_FA: Q(4) ≈ 3.2×10⁻⁵ → Q(2) ≈ 2.3×10⁻² (약 700배). noise가 절반 → 실효 k = 8 → P_FA ≈ 6×10⁻¹⁶.

**(4)가 "같은 page"여야 하는 이유 (시차 문제).** 이전 page로 σ̂를 추정하면 noise가 바뀐 page에서 threshold가 늦게 따라온다. 빠르게 따라가게 하면 추정 오차가 커진다. causal 추정으로는 둘을 동시에 잡을 수 없다. 같은 page를 두 번 읽으면 page 단위 지연이 0이고, 두 번째 읽기는 열린 page라 flash latency도 link 비용도 없다.

**(5)의 정밀한 형태.** `02-algorithm.md` 7절의 예측식 (CFAR loss, event 오염 보정 포함).

---

## 0.4 주장 ↔ 가정

| Milestone | 주장 | 가정 |
|---|---|---|
| MS1 | data movement가 bottleneck | A1, A6, A7 |
| MS2 | 수식이 측정을 예측 | A1–A4 |
| MS3 | in-storage detection이 bit-exact | (정의의 일치) |
| MS4 | HW ISP가 가장 빠르다 | A1, A2, A8 |
| MS5 | k 하나로 예측 가능한 Pareto front | A2–A5 |
| MS5b | noise가 바뀌어도 P_FA 유지 | A3 |
| MS6 | link가 빨라지면 ISP가 지는 구간 | A1을 일부러 깬다 |
| MS7 | 실제 data에서 하나의 규칙과 k 하나로 작동 | A1, A2, A3 (크기), A5, A9. A4는 필요 없음 (정확도 주장은 예측식에 기대지 않음) |
