# Slide spec

각 slide의 기준. pptx의 slide 오른쪽 아래 ID (`S05`)와 이 문서의 ID가 같다. 핵심 메시지는 영어 초안이며, 둘이 합의하면 상태를 `합의 (날짜)`로 바꾼다 (README 2절).

## 1. 흐름과 담당

```
 S01 Title
 S02 ISP --> S03 SW vs HW ISP --> S04 Related work          LJH  1:30
 S05 Problem (what) --> S06 Assumptions --> S07 How V9 works (how) --> S08 Demo (why)   HJJ  2:00
 S09 Plan --> S10 SW baseline result                         LJH  1:30
 S11 Summary (shown, not presented)
 B0 Backup --> B1 .. B7 --> R References
```

| ID | slide | 담당 | 시간 | 핵심 메시지 상태 |
|---|---|---|---|---|
| S01 | Title | 공동 (정리: HJJ) | | 초안 |
| S02 | Background: ISP | LJH | 0:30 | 초안 |
| S03 | SW ISP vs HW ISP | LJH | 0:30 | 초안 |
| S04 | Related Work | LJH | 0:30 | 초안 |
| S05 | Problem | HJJ | 0:30 | 초안 |
| S06 | Approach: Assumptions | HJJ | 0:30 | 초안 |
| S07 | Approach: How V9 Works | HJJ | 0:30 | 초안 |
| S08 | Demo: One Rule on Real Data | HJJ | 0:30 | 초안 |
| S09 | Implementation Plan | LJH | 0:30 | 초안 |
| S10 | Baseline Results: SW ISP | LJH | 1:00 | 초안 |
| S11 | Summary (말하지 않음) | HJJ | 0 | 초안 |
| B0 | Backup (구분) | HJJ | | |
| B1–B6, B8 | Backup | HJJ | | 초안 |
| B7 | Backup | LJH | | 초안 |
| R | References | 공동 (정리: LJH) | | |

- 말하는 slide는 S02–S10, 합계 5:00. 장면 전환 여유가 없으므로 각자 리허설에서 몇 초씩 줄인다
- 순서 근거: 배경 (LJH) → 문제와 해법 (HJJ) → 계획과 baseline (LJH). 원래 계획 `tmp/me/ppt_plan.txt`
- 메시지 일관성: S05의 punchline과 S11의 요약은 같은 문장을 쓴다. S06–S08은 S05의 punchline을 순서대로 논증한다 (가정 → 원리 → 증거)
- 용어: 본 발표에서 "adaptive threshold" = V9 하나로 통일한다. V9도 adaptive이며 (page마다 잡음 크기와 기저선을 맞춤), 지금 ADAPTIVE mode (V0, 기저선 0 가정)는 V9의 특수한 경우다. mode 이름 "ADAPTIVE"와 V0 vs V9 구분은 B3에서만 쓴다
- pass 수: V9는 같은 page를 3번 읽는다 (tR은 한 번). "read twice"라고 쓰지 않는다 (`SPEC/00` abstract의 "read twice"는 ADAPTIVE 기준, 고칠지는 HJJ + LJH 합의)

## 2. 본 발표 slide

### S01 Title
- 핵심 메시지: (없음. 제목이 punchline을 드러내게) — 초안: `[Project title]`
- 보여줄 것: 제목, `Team 16`, 이름 두 명, `EE.50078 Digital SoC · Final Project Proposal`, 날짜 2026.11.18
- Done when: 제목 합의, 이름 두 명 모두 있음

### S02 Background: In-Storage Processing (ISP) — LJH, 0:30
- 핵심 메시지 (초안): "ISP moves computation to the data, so only the results cross the slow host link."
- 보여줄 것: 다이어그램 2개. 왼쪽 = 지금 방식 (raw data 전부 SSD → link → host), 오른쪽 = ISP (SSD 안에서 처리, 결과만 이동)
- 말할 것: ISP가 무엇인지, 왜 data 이동이 줄어드는지
- 재료: `docs/explainer/ssd_isp_detection.html` (작동 원리 그림), `SPEC/03-architecture.md`
- Done when: 다이어그램 2개가 같은 모양 (host, link, SSD 위치 같음)이고 다른 곳은 "무엇이 link를 지나는가" 하나

### S03 SW ISP vs HW ISP — LJH, 0:30
- 핵심 메시지 (초안): "SW ISP runs detection in SSD firmware; we add a HW accelerator, and SW ISP is our baseline."
- 보여줄 것: 다이어그램 2개. SW ISP (SSD core의 firmware가 filter + detection), HW ISP (flash 옆 accelerator). 아래에 `Baseline` / `Ours`
- 말할 것: 두 방식의 차이, baseline은 SW ISP
- 재료: `SPEC/03-architecture.md` 4–5절 (block diagram), P03 SoC 구조
- Done when: 두 그림에서 다른 block 하나 (core vs accelerator)가 눈에 띈다

### S04 Related Work — LJH, 0:30
- 핵심 메시지 (초안, 확인 필요): "Prior ISP offloads fixed functions; ours makes the offloaded detector set its own threshold per page."
- 보여줄 것: 표 (Work / What it does / What it does not do), 마지막 줄 = Ours
- 말할 것: 어디까지 이미 있었는지, 우리가 다른 점 하나
- 재료: 논문 (References R에 추가)
- Done when: 표의 모든 행에 출처 번호, 마지막 줄의 차이가 S05의 문제와 같은 말

### S05 Problem — HJJ, 0:30
- 핵심 메시지 (초안): "A fixed threshold fails when noise changes; we make τ adapt to each page."
- punchline (상자, 초안, `SPEC/00` 0.1 그대로): "One dial, k, sets both accuracy and data movement — and we can predict both before we run."
- 보여줄 것: 가운데 punchline 상자, 아래에 작은 그림 (noise가 바뀐 page에서 고정 τ가 false alarm을 쏟아내는 모습)
- 말할 것: 출력 크기와 정확도가 같은 threshold로 정해진다 → 고정 τ는 noise 2배에서 false alarm 약 700배
- 재료: `SPEC/00-claim-and-assumptions.md` 0.1, 0.3 (3)
- 합의할 것: punchline을 `00` 그대로 쓸지 (S08이 실제 data 결과라 "predict" 부분과의 연결을 S06–S07에서 설명해야 함)
- Done when: 이 slide만 보고 "무엇을 개선하는가 (τ)"를 한 문장으로 말할 수 있다

### S06 Approach: Assumptions — HJJ, 0:30
- 핵심 메시지 (초안): "Three assumptions make one dial enough: sparse events, a link-bound system, and noise that is stable within a page."
- 보여줄 것: 카드 3개 = A2 (sparsity), A1 (link-bound), A3 (page 안 stationarity). 각 카드에 근거 한 줄
- 말할 것: 가정이 왜 성립하는지, 깨지면 어떻게 되는지 (깨지는 경우는 B2, B3으로)
- 재료: `SPEC/00-claim-and-assumptions.md` 0.2
- Done when: 카드 3개, 각 카드 = 가정 하나 + 근거 하나

### S07 Approach: How V9 Works — HJJ, 0:30
- 핵심 메시지 (초안): "The baseline must be removed; V9 removes it in the threshold and keeps the matched filter, picking each page's baseline by the smallest residual."
- 보여줄 것: 단계 3개 + 화살표
  ```
   [1] pass 1: block sums     [2] 5 baseline candidates,     [3] pass 2-3: tau and detection
       (16 blocks / page) -->     smallest residual wins  -->     around that baseline
  ```
- 식 (한 줄, 기호 정의 포함): τ = k · √(π/2) · (1/N) Σ |y − L|
  - τ: threshold, k: 사용자가 정하는 dial, y: filter 출력, L: 고른 기저선 (block별), N: page의 sample 수 (2048)
- 말할 것: 기저선은 반드시 지워야 한다. V9는 filter (pulse 모양에 맞춘 matched filter)를 그대로 두고 threshold 쪽에서 지운다. 정답 없이 잔차가 가장 작은 기저선을 고른다 (V0 = 기저선 0, V6 = 128 block은 특수한 경우). 같은 page를 3번 읽지만 tR은 한 번이고 나머지는 내부 bandwidth뿐
- 표현 주의: "V9가 기저선 문제를 푼다"가 아니라 "기저선을 지우는 한 가지 방법". filter에서 지우는 방법 (zero-mean 계수)과의 비교는 B8
- 재료: `SPEC/02-algorithm.md` 3.5, `SPEC/QUESTIONS.md` Q10
- Done when: 식의 모든 기호가 slide에 정의돼 있고, 단계 3개가 hardware pass와 대응

### S08 Demo: One Rule on Real Data — HJJ, 0:30
- 핵심 메시지 (초안): "One rule and one k across 10 real-data benchmarks: within 0.10 F1 of a fixed threshold chosen with ground truth."
- 보여줄 것: dumbbell chart, data 10개 (세로). 회색 = best fixed τ (**chosen with ground truth**, trial마다 고른 상한, 실제로는 쓸 수 없음), 남색 = V9 (**k = 3.5 하나로 10종 모두**). 위 4개 = real events, 아래 6개 = real noise + injected pulses
- 숫자 (repo ROBUST 정수 구현, bench10 trial, k = 3.5 고정):

  | data | ① | ② | ③ | ④ | ⑤ | ⑥ | ⑦ | ⑧ | ⑨ | ⑩ | 평균 |
  |---|---|---|---|---|---|---|---|---|---|---|---|
  | 상한 | 0.90 | 0.57 | 0.47 | 0.06 | 0.81 | 0.62 | 0.94 | 0.86 | 0.93 | 0.94 | 0.71 |
  | V9, k = 3.5 | 0.81 | 0.48 | 0.42 | 0.04 | 0.79 | 0.54 | 0.90 | 0.87 | 0.91 | 0.85 | 0.66 |
  | ADAPTIVE, k = 3.5 | 0.12 | 0.00 | 0.41 | 0.00 | 0.75 | 0.54 | 0.52 | 0.83 | 0.90 | 0.58 | 0.47 |

  - 최대 차이 0.095 (①, ②, ⑩) → "within 0.10". k = 3.5는 {3, 3.5, 4, 4.5, 5} 중 10종 평균이 가장 높은 값으로 **한 번** 고른 것 (data마다 고르지 않음)
  - data마다 best k를 고르면 최대 차이 0.042 ("within 0.05"). 이것은 data마다 k를 정답으로 고른 결과라 "no tuning"이라고 쓰지 않는다 (질문이 오면 말로)
- 말할 것: 상한은 정답을 보고 고른 값, V9는 정답 없이 page마다 스스로 정하고 k 하나로 10종을 다 한다. 기저선 0을 가정하는 방식은 같은 조건에서 0.47
- 주의: 상한은 **지금 filter로 만든 y에서** 고른 고정 τ다. ④ Kepler 원시의 0.06은 물리 한계가 아니라 지금 filter (box, DC gain 1)의 한계다 (zero-mean 계수로 0.39, B8)
- 재료: `host/realdata/bench10.py` + repo `golden` ROBUST (그림 새로 그림), `results/S1_summary.csv` (LJH, Q14)
- 합의할 것: Q14의 k 범위 (bench10 3–5 vs S1 2–5). 범위가 바뀌면 위 표를 다시 잰다
- Done when: label에 "chosen with ground truth"와 "one k for all", 숫자가 repo 정수 구현 기준

### S09 Implementation Plan — LJH, 0:30
- 핵심 메시지 (초안): "We are on track: proposal 11/18, internal complete 12/5, final 12/16."
- 보여줄 것: timeline, milestone 5개 (날짜 + 한 단어)
- 말할 것: 날짜만
- 재료: `SPEC/milestones.md`
- Done when: 날짜가 `SPEC/milestones.md`와 같다

### S10 Baseline Results: SW ISP — LJH, 1:00
- 핵심 메시지 (초안, LJH 확정): MS1 그대로 "In the SW baseline, data movement is the bottleneck."
- 보여줄 것: 왼쪽 = 측정 그래프, 오른쪽 = 기억할 숫자 하나
- 말할 것: board 측정 조건 (P03 bitstream, baud), 결과, 그래서 HW ISP가 필요한 이유
- 재료: `results/E1_*.csv`, `results/E2_time.csv`, `results/fig_MS1.png`, `host/baseline/README.md`
- Done when: 숫자가 `results/`의 파일과 같고, 측정인지 예측인지 표시

### S11 Summary — HJJ (말하지 않음)
- 핵심 메시지 (초안): S05 punchline과 같은 문장
- 보여줄 것: takeaway 3개 (문제, 방법, 증거)
- Done when: 3개가 S05, S07, S08의 핵심 메시지와 같은 말

## 3. Backup

B0 구분 slide에 아래 8개 제목을 나열한다. B1–B4와 B8을 먼저, B5–B7은 시간 되면.

### B1 Why a UART Link? — HJJ
- 핵심 메시지 (초안): "Our link is deliberately narrow; the claim rests on the ratio, not the absolute speed."
- 보여줄 것: 표 (Internal bandwidth / Host link / Internal ÷ link)
  - 우리 FPGA: accelerator 약 200 MB/s (2 sample/clock × 2 B × 50 MHz) vs UART 11.5 KB/s → 약 10^4 배
  - 실제 SSD: flash channel 합 약 10–30 GB/s vs PCIe Gen4 x4 약 8 GB/s, Gen5 x4 약 16 GB/s → 약 2–4 배 (**출처 확인 필요**)
- 말할 것: 우리 비율이 과장돼 있음을 먼저 인정 → speedup이 아니라 α (보내는 byte 감소)와 시간 model로 주장. UART인 이유: Arty에 PCIe가 없고 UART는 P03에 있음

### B2 What If the Link Gets Faster? — HJJ
- 핵심 메시지 (초안): "ISP wins only while the link is the bottleneck."
- 보여줄 것: `results/fig_MS6.png` (x = link bandwidth, y = speedup, speedup = 1 선) + UART, PCIe Gen3/4/5 위치, ISP가 지는 구간 (약 100 MB/s 이상)
- 말할 것 (질문이 오면): HBF는 GPU 쪽 flash bandwidth를 키우는 기술이라 축이 다르다. 내부 bandwidth가 커지는 쪽이라 ISP에 유리한 방향

### B3 Only Synthetic Data? — HJJ
- 핵심 메시지 (초안): "One rule, 10 real-data benchmarks from 9 sources."
- 보여줄 것: `host/realdata/figs/fig1_f1_10sets.png` (repo ROBUST로 다시 그림) + 구성 (real events 4: ECG, ECG + noise, Kepler × 2 / real noise + injected 6: NSTDB, EEG, seismic, audio, vibration, GW)
- 말할 것: 지금 ADAPTIVE는 기저선 (잡음 평균 0 가정)에서 깨짐 (ECG 0.21, 지진파 0.59, GW 0.61) → V9가 고침

### B4 Why Re-read the Same Page? — HJJ
- 핵심 메시지 (초안): "Estimating τ from the previous page fails when noise changes."
- 보여줄 것: 왼쪽 = 이전 page τ (1 pass, noise가 바뀐 page에서 false alarm 약 700배), 오른쪽 = 같은 page를 다시 읽음 (tR은 처음 한 번, 2–3번째 읽기는 열린 page register에서)
- 숫자 (page당, Verilator STAT 4 pages 평균): FIXED 1 pass 3,749 / ADAPTIVE 2 pass 4,845 / V9 3 pass 8,665 cycle. V9 추가분 = pass 1개 1,024 + firmware 약 2,800. page 하나 UART 시간 (약 355 ms) 대비 0.1 % 미만
- 재료: `SPEC/QUESTIONS.md` Q13 (구현과 결과), `SPEC/02-algorithm.md` 3.5

### B5 Is the Prediction Right? — HJJ (시간 되면)
- 핵심 메시지 (초안): "k sets accuracy and data movement; both are predicted."
- 보여줄 것: `results/fig_MS5.png` ("predicted" 표시, 측정점이 생기면 추가)

### B6 Hardware Cost — HJJ (시간 되면)
- 핵심 메시지 (초안): "The accelerator is small next to the FPGA."
- 보여줄 것: 숫자 카드 3개. isp_accel LUT +2.7 %, FF +1.5 % (XC7A100T 대비, yosys 추정 → Vivado로 확정), V9 추가 시간 page당 약 3,800 cycle (UART 시간 대비 0.1 % 미만)

### B7 Is ISP Used in Industry? — LJH (시간 되면)
- 핵심 메시지 (초안): "Fixed functions are deployed; general offload is still niche."
- 보여줄 것: 표 (Product / Vendor / What it offloads). 후보: Samsung SmartSSD (FPGA 내장), ScaleFlux (압축), NGD Systems, Eideticom (**출처 확인 필요**). 표준: SNIA Computational Storage, NVMe Computational Programs
- 말할 것: 압축, 암호화 같은 고정 기능은 data center에 들어갔지만 범용 offload는 아직 niche (programming model, 비용)

### B8 Why Not a Zero-Mean Filter? — HJJ
- 핵심 메시지 (초안): "A zero-mean filter removes the baseline for free but loses pulse energy; which one wins depends on the pulse shape."
- 보여줄 것: 표 (data마다 best k의 F1, bench10 trial, repo 정수 구현)

  | data | ① ECG | ② ECG + 잡음 | ③ Kepler 보정 | ④ Kepler 원시 | ⑤ NSTDB | ⑥ EEG | ⑦ 지진파 | ⑧ 환경음 | ⑨ 진동 | ⑩ 중력파 |
  |---|---|---|---|---|---|---|---|---|---|---|
  | V9 (지금 filter) | 0.87 | 0.56 | 0.43 | 0.06 | **0.89** | 0.58 | 0.90 | **0.87** | **0.91** | 0.90 |
  | zero-mean filter | **0.96** | **0.63** | **0.56** | **0.39** | 0.63 | **0.64** | **0.98** | 0.75 | 0.47 | **0.99** |

  - 모든 data에 k 하나: V9 평균 0.66, 최대 차이 0.095 / zero-mean 평균 0.65, 최대 차이 0.54 (진동). zero-mean + V9는 zero-mean과 같다
- 식 (기호 정의 포함):
  - zero-mean 계수: h_zm[i] ∝ h[i] − (1/16) Σ_k h[k] → Σ h_zm = 0이라 기저선 B가 y에서 사라짐 (지금 계수는 Σ h ≈ 32768이라 B가 그대로 남음)
  - 대가 (white 잡음에서 matched filter 대비 SNR 효율): η = |s − s̄|² / |s|². s: pulse 모양, s̄: 그 평균. half-sine η = 0.19 (약 7.3 dB 손실), 길이 D의 box는 η = 1 − D/16
- 말할 것: 기저선이 크고 pulse에 DC가 적으면 (실제 event 4종, 지진파, 중력파, 뇌파) zero-mean이 낫고, 기저선이 없고 pulse에 DC가 많으면 (주입 half-sine + 진동, NSTDB, 환경음) V9가 낫다. 계수는 `SETCOEF`로 바꿀 수 있어 hardware 비용은 0. 정답 없이 둘 중 하나를 고르는 규칙은 final에서 실험한다
- Kepler: 1 sample = 29.4분, 16 tap ≈ 8시간. zero-mean box는 "transit 구간 − 바로 옆 구간"이라 8시간 scale에서 기저선을 지운다. V9의 가장 가는 scale은 128 sample (2.6일)이라 수 시간 단위 흔들림을 못 따라간다 (가정 A9가 깨짐)
- 재료: `host/realdata/zm_vs_v9/` (`zm_vs_v9.py`, `run.log`, `results.json`)

### R References — 공동 (정리: LJH)
- 각자 자기 slide에서 인용한 것을 추가. 형식 `[n] Authors, "Title," Venue, Year`, 20pt 이상
