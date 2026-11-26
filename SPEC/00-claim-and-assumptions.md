# 00. Claim, Assumptions, Argument (v2.1, 2026-11-26)

> **v2.1 (11/26, HJJ, 방향은 LJH 동의 11/24, 세부 Q22):** review 2건에 맞춰 결과 전에 주장을 좁혔다. 새로운 것은 "읽을 때 돈다" 자체가 아니라 **page 하나로 끝나 warm-up이 필요 없는 adaptive 1단과 그 read-path HW**다. 바뀐 곳: 0.0 문제, C2–C6, A6, 0.5. `CHANGELOG.md` v2.1

> **v2 제안 (HJJ, LJH 합의 전, Q20).** 11/24 교수님 피드백 (Q17–Q19) 뒤 논문 방향 (`tmp/me/paper/paper-direction.md` v1)에 맞춰 다시 썼다. v1 (2026-11-10 이후)은 `archive/v1-1110/00-claim-and-assumptions.md`.
> 바뀐 것: (1) 문제를 "범용 1단 검출이 쓸 때 고정된다"로 좁혔다 (2) 주 지표를 F1에서 **recall과 보낸 byte**로 바꿨다 (3) data를 sensor node 신호 7종으로 줄였다 (4) page에 맞춘 창의 이득을 주장으로 추가했다.
> 바뀌지 않은 것: HW / firmware / golden의 정의 (`01`, `02` 1–5절, `03`, `interfaces/`, `parts/`).

## 0.0 무엇을 푸는가

- **대상:** flash에 raw를 기록하고 느린 radio (BLE, LoRa)로 일부만 보내는 저전력 sensor node. 착용형 ECG patch, 무선 진동 sensor, 지진 / 음향 관측 node
- **실제 system의 구조:** 싼 **범용 1단 검출** (trigger)이 후보 event를 고르고, 비싼 **특화 2단 판정**이 그 후보만 본다 (지진 STA/LTA → 위상 판독, neural threshold → spike sorting, radar CFAR → 분류, MEMS wake-up → MCU 알고리즘). node 밖으로 나가는 byte는 1단이 정한다
- **문제:** 고정 threshold 1단은 잡음이 바뀌면 깨진다 (고정 τ = 4σ에서 잡음 2배 → false alarm 약 700배, **고정 threshold의 예로만** 쓴다). 잡음에 적응하는 1단 (running, STA/LTA, CFAR, MAD)은 **history** (시간 상수, reference 창)가 필요하다. 저장된 log를 아무 page에서나 다시 묻는 read-time query에서는 그 history가 없거나, 앞 page를 더 읽어야 (warm-up) 한다
- **raw를 저장하므로 어떤 검출기든 읽을 때 다시 돌릴 수는 있다.** 그래서 우리 기여는 "읽을 때 돈다"가 아니라 아래 답이다
- **node 밖으로 나가는 것:** 후보 event와 그 주변 raw 창 (2단이 파형을 봐야 하므로). radio byte ≈ 후보 수 × (8 B + 2 B × W2). 2단은 host에서 돌아 node energy에 들어가지 않는다 (A7)
- **우리의 답:** 1단을 **저장 장치에서 읽을 때** 돌린다. NAND page를 기준 창으로 써서 page마다 기저선과 잡음을 다시 정하고 (PACT = ROBUST mode), raw는 남긴 채 아무 page 범위나 다른 k로 다시 묻는다. 2단은 host에 둔다

## 0.1 Punchline

**One line:**

> **"Any page, no history: a first stage that calibrates each flash page by itself answers any page range like the whole log, at the accuracy of generic triggers, and cuts node energy 2–9× against shipping the log."** (11/26, 결과 뒤)

- 이전 (v2): "Move the first-stage detector to the flash read path: each page calibrates itself, so any page range can be asked again with one knob."
- 11/26판 "any knob ... matches the best tuned generic trigger on unseen signals"는 X1b (설계에 안 쓴 data)에서 지지되지 않아 뺐다
- 앞 절반 (any page, no history)의 근거: X6 (one-page 일관성 98.8 % vs 최대 92.8 %), X2 공통 knob (ρ ≤ 2 recall 0.874, running 0.873, R95 7/7 vs 5/7)
- 뒤 절반 (2–9×)은 **1단을 두는 것 자체의 이득** (raw 전송 대비, ECG 1.9–2.0×, 드문 event 4.6–9.3×). PACT만의 energy 이득이 아니다. 지금의 3 pass PACT는 읽기 energy가 1 pass의 3배라 1단끼리 비교에서는 약간 손해 (64 page: PACT HW 7.5 mJ vs running ≥ 6.2 mJ, `results/X2_energy.md`)

**Abstract 뼈대 (논문 `paper/esl_paper_overleaf/paper.tex`와 같음):**
1. sensor node는 flash에 기록하고 느린 radio로 보낸다. 실제 system은 범용 1단 + 특화 2단이고, 1단이 보내는 byte를 정한다
2. 지금 1단은 쓸 때 돌고 기준이 고정된다
3. 우리는 1단을 read path로 옮긴다: page 하나를 tR 1번, page register 3번 읽어 그 page의 기저선과 잡음을 구한다. 상태와 page buffer가 없다
4. 결과 (X2, X3, X7): 같은 recall에서 범용 trigger보다 적은 byte, page align의 energy 이득, FPGA bit-exact, datasheet 추정 energy

## 0.2 주장 (논문 기여와 같은 번호)

| # | 주장 | 증거 (실험) | 상태 |
|---|---|---|---|
| C1 | 실제 system은 범용 1단 + 특화 2단이고 1단이 보내는 양을 정한다 | 문헌 (X0b) | 출처 확인 필요 |
| C2 | 고정 threshold는 잡음 변화에 깨지고, adaptive 1단은 read-time query에서 warm-up (추가 tR, energy)이 든다 | 계산 (Q(4) → Q(2), 고정 τ만), X2 step FA (NONSTAT-R), X3 / X6 warm-up 비용 | 일부 있음 |
| C3 | page를 기준 창으로 쓰면 warm-up 0으로 아무 page 범위나 같은 답. stateful 검출기는 같은 일관성에 warm-up page가 든다 | X6 (warm-up w = 0, 1, 2별 일관성과 비용. 기존 98.6 % vs 58 %는 w = 0 비교) | X6로 다시 |
| C4 | 같은 query 조건 (읽을 때, baseline에 구조 tuning 허용)에서 PACT는 공통 front-end 위의 threshold 규칙보다 같은 recall에서 적은 byte를 보낸다. 차이가 추정기와 page align 중 어디서 오는지 분리한다 | X2 (종별 / 공통 knob, ablation A1, A2), X1b (설계에 안 쓴 data) | **11/26 결과: 지지 안 됨 → C4'로 낮춤.** 종별 tuning에서 running이 같거나 약간 나음 (+0.009, p = 0.049). C4': 모르는 신호에 knob 하나 (LOSO)로 가장 좋은 범용 1단 수준 (ρ ≤ 2 recall 0.874 vs running 0.873, R95 7/7 vs 5/7). **11/27 X1b: 설계에 안 쓴 data (SVDB ECG, simulated spike)에서는 지지 안 됨** (모든 검출기에서 공통 knob이 옮겨 가지 않고, PACT도 판정 기준 미달; knob을 X1b에서 고르면 spike에서 STA/LTA 0.906 > PACT 0.79). align은 정확도 손해 없음 (sliding PACT p = 0.71), 성능은 기저선 후보 추정기에서 (page MAD 6종 R 미달) |
| C5 | 같은 log에 다른 질문을 여러 번 할 때, PACT (node) + 특화 2단 (host)의 누적 node energy가 node에서 특화 검출기를 다시 돌리는 것보다 작다. 한 번 묻는 byte와 정확도에서 이긴다고 주장하지 않는다 (ECG는 dense라 byte 이득이 작음) | X5 (ECG, Se vs bytes 곡선, f / q별 energy) | **11/26 결과:** PACT event 목록만으로 Se 99.69 / +P 99.34 % (node PT 99.37 / 99.70, 같은 byte). 창 + host PT는 47 % byte에 Se 98.2 % (무손실 raw 51.5 %) → ECG에서 창 전송은 이득 없음. energy 곡선은 X4 대기 |
| C6 | page에 맞춘 창은 어긋난 창보다 tR이나 buffer가 적게 들고, 창 크기의 최적점은 칩의 page register 크기에 묶인다. buffer 없는 3 pass의 이득은 면적 (SRAM 0)이고, energy 이득은 bus가 싼 경우 (controller / package 안)에만 말한다 | X3 (4칸 읽기 방식, e_o 두 값), X0a | **11/26 결과:** 정확도는 W ≥ 1,024에서 평탄, align 영향 없음. 1-page query energy: page-local + buffer 11.3 µJ, 어긋난 창 / warm-up 1 page 22.6, 64 page에서는 차이 1.5 %. 3 pass는 e_o < 1.9 pJ/B에서만 이김 (칩은 300–1,300배 큼) → buffer 없음 = 면적 이득만 |
| C7 | HW가 작고, 다른 signal에 쓰려면 계수 16개와 k만 바꾼다 | X7 (2,432 LUT, BRAM 0), X2 (7종 같은 HW와 k) | 있음 |
| C8 | FPGA prototype은 기준 model과 bit 단위로 같다 | 기존 E3, S1 (600개 이상 board run) | 있음 |
| C9 | HW의 이유는 energy (core 일 약 119배 감소, Q15) | 기존 E10, X4 | 있음 (조건 붙여서) |

## 0.3 가정

| ID | 가정 | 깨지면 | v1과 차이 |
|---|---|---|---|
| A1 | **radio-bound:** radio가 node 처리보다 훨씬 느리다 | link가 약 5 Mbit/s를 넘으면 raw 전송이 firmware 검출보다 빠르다 (기존 E7 model) | 이름만 (link → radio) |
| A2 | **sparsity:** event는 드물다 (page당 몇 개) | σ̂가 event로 부풀고 보낼 byte도 많다 | 같음 |
| A3 | **창 안 잡음 steady:** 잡음 크기가 창 (기본 page) 안에서 일정, 창 사이에서는 변해도 됨 | 그 창의 τ가 어긋난다. **X3이 창 크기로 이 가정을 직접 시험한다** | 창 크기를 변수로 |
| A5 | **template을 안다:** matched filter 계수를 signal마다 정할 수 있다 | SNR 손실 | 같음 |
| A6 | **raw 보관이 system 요구다** (의료 기록 감사, 사후 재분석): 대상 node는 원래 raw를 다 기록한다 | 이 전제가 없으면 "쓸 때 검출하고 raw를 버림"이 쓰기 energy (page program 약 16–29 µJ)만큼 유리하다. 그 비교는 X5 B에서 따로 보인다 | 전제로 명시 (v2.1) |
| A7 | **2단 구조:** node가 내보내는 것은 1단 결과 = event 목록 **+ event마다 주변 raw 창 W2** (2단이 파형을 봐야 판정하므로 기본으로 보낸다, Q21)이고, 정확한 판정은 host의 2단이 한다. **2단은 host (폰, gateway, 서버)에서 돌아 node의 energy 예산 밖이다:** 무겁고 특화된 알고리즘 (Pan-Tompkins 전체, 딥러닝, spike sorting)이어도 된다. low power가 필요한 것은 1단뿐이다 | 1단이 최종 판정까지 해야 한다면 특화 검출기가 맞다 (범위 밖) | **새로** (v1의 "event 목록만 필요" 대체), 11/24 Q21로 raw 창과 energy 예산 명시 |
| A8 | **page register 재출력:** tR 1번 뒤 page register를 여러 번 출력할 수 있다 | 3 pass마다 tR이 든다 → energy 증가. **X0a가 실제 SPI NAND로 확인한다** | 확인 실험 추가 |
| A9 | **기저선은 128 sample block보다 천천히 변한다** | 기저선 추정이 어긋난다 | 같음 |
| A10 | **1단에서 놓친 event는 2단이 되살릴 수 없다:** 그래서 1단 평가의 주 지표는 recall이다 | (정의) | **새로** |

- v1의 A4 (filter 출력 잡음 Gaussian)는 정확도 주장에 쓰지 않는다. byte 예측식 (`02` 7절)의 통제 실험에만 쓴다

## 0.4 논증

```
 (1) 규모와 병목   sensor node는 많이 쓰이고, radio가 byte와 energy를 정한다 (A1)
        |
 (2) 실제 구조     범용 1단 -> 특화 2단. 1단이 node 밖으로 나갈 byte를 정한다 (C1, A7)
        |
 (3) 문제          지금 1단은 쓸 때 돌고 기준이 고정된다
        |          잡음 2배 -> false alarm 약 700배, 버린 data는 다시 못 본다 (C2)
        |
 (4) 아이디어      1단을 읽을 때 돌린다. 그런데 query가 아무 page에서나 시작하면 history가 없다
        |          -> NAND page를 기준 창으로: tR 1번, page register 3번 읽기 (A8)
        |             상태 없음, page buffer 없음, 아무 범위나 같은 답 (C3)
        |
 (5) 지표          1단의 일은 놓치지 않으면서 적게 보내는 것 (A10)
        |          -> recall vs 보낸 byte로 범용 trigger와 비교 (C4, X2)
        |          -> 2단까지 붙여 최종 정확도 확인 (C5, X5)
        |
 (6) system        창을 page에 맞추는 이득과 창 크기의 최적점 (C6, X3, X0a)
        |
 (7) 구현          RISC-V SoC FPGA, bit-exact, 작은 HW, energy (C7-C9)
```

## 0.5 적용 범위와 범위 밖

- **적용:** 잡음이 창 (page) 안에서는 steady하고 창 사이에서 변하는 신호, event가 드문 log, radio가 병목인 node, host에 2단이 있는 system
- **범위 밖:** page 안의 짧은 잡음 burst (크기 통계로 목표와 구분 불가), 구조가 있는 간섭 (예: ECG T파), 아래로 향하는 event (한쪽 비교), event 분류 (2단의 일), signal 하나에 질문이 영원히 고정된 장비 (특화 검출기가 맞음), 즉시 판정이 필요한 경우 (조기 경보 등, host 2단까지 radio 왕복 지연)
- **말할 때 조건 (과장 금지):** energy는 datasheet 추정, flash는 FPGA emulator, radio는 유선 UART, PACT 규칙은 bench10 (7종 포함)에서 설계, k와 baseline 구조는 group 단위 LOGO로 고름, 정확도는 float model (golden과 검증), 7종 중 5종은 합성 target, accelerator는 flash 경로 옆 MCU 쪽 (in-package 아님)
