# 00. Claim, Assumptions, Argument

## 0.1 Punchline

**One line:**

> **"One dial, k, sets both accuracy and data movement — and we can predict both before we run."**

**Abstract (3 sentences):**

> In-storage processing wins only when it moves less data, but how much less depends on a detection threshold that also decides accuracy — and a fixed threshold breaks the moment noise changes.
> We make the threshold self-calibrating inside the storage device: each flash page is read twice from the on-chip page register, once to measure its own noise and once to detect, spending cheap internal bandwidth to save scarce link bandwidth.
> As a result, a single dimensionless dial k fixes the false-alarm rate regardless of noise level, so the accuracy–speedup Pareto front can be predicted analytically and is confirmed on an FPGA SSD emulator.

**Tagline:** "We don't compute faster. We move less — and we know exactly how much less."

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
        |
 (6) Evidence      MS1-MS6: predicted curves vs FPGA measurements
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
