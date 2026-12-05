# 논증: 문제 → 요구 조건 → 구조의 필연성 → 새로움 → trade-off (2026-12-01, 원고의 기준 문서)

목적: 원고의 뼈대를 **실험 전에 논리로** 고정한다. 실험은 아래 명제의 예측을 확인하는 증거로만 쓰고, 증거가 없는 주장은 원고에 쓰지 않는다. 숫자의 출처는 `results/`, 규칙은 `SPEC/experiments.md`.

## 0. 펀치라인 (12/1 저녁, 자문 반영으로 수정 — 11절)

> **검출 결정에 필요한 것은 수렴한 상태가 아니라, page의 event와 무관한 (외생적) 시작이다.** (분산 조건은 X86에서 효과가 작아 보조로 낮춤)
> 질의 때 설정하고, 질의 모양과 무관하며, 읽는 양이 유한한 답은 page 창의 함수다. 그래서 정확도 (R6)를 결정하는 것은 recursion의 시작이다. page 자신의 통계로 시작하면 (내생적) page의 event가 자기 threshold를 올리고, 읽기를 늘려도 줄지 않는다. 앞 page에서 recursion을 다시 돌리면 (lookback) 시작이 외생적이고 분산이 작으며 L에 따라 stream 검출기로 수렴한다. 수렴에는 약 18 page가 필요하지만 결정에는 1–2 page면 된다. 이것을 질의당 몇 page의 읽기와 작은 면적으로 만드는 구조가 m개 slot의 programmable stagger다.

## 1. 문제 정의

battery 센서 node가 raw 신호를 flash에 archive하고, host가 **녹음 뒤에** event를 질의한다 (TSAR, StonesDB, Volcano의 system model).

- 질의 q: (구간 [a, b), 검출기 설정 θ = (FIR h, T_b, T_s, k)). θ는 녹음 뒤에 정해진다 (종, 대역, threshold를 나중에 고름)
- 답: 구간 안 event 위치 목록 (raw의 약 1 %) → radio로 전송
- 저장 단위: page (P = 2,048 sample, 4 KB). flash는 page 단위로 읽는다

## 2. 요구 조건 (이것이 문제를 정한다)

| ID | 요구 | 근거 (왜 필요한가) |
|---|---|---|
| R1 | 질의 때 설정 (θ가 쓸 때 알려지지 않음) | 1절의 사용 방식. θ가 쓸 때 고정이면 쓸 때 검출하면 되므로 문제가 없다 |
| R2 | 질의 모양 무관: page j를 포함하는 모든 질의가 page j에 같은 답 | host가 질의를 합치고, cache하고, 다시 묻는다. 답이 질의 경계에 따라 바뀌면 같은 event가 생겼다 사라진다 |
| R3 | 읽기 제한: 질의 하나의 읽기 ≤ q + c (c는 작은 상수) | flash 읽기와 radio가 node 에너지와 지연을 정한다 (X80: page당 11–31 µJ, 129–376 µs) |
| R4 | 적응형 검출: baseline과 scale을 따라가는 recursive 검출기 | 실제 센서의 배경은 변한다. 고정 threshold는 깨진다 (ECG F1 0.21 → 적응형 0.87, 11/14) |
| R5 | 계산이 병목이 아님: page당 처리 시간 ≤ flash 읽기 시간 | 아니면 질의 시간과 에너지를 계산이 정한다 (firmware는 flash의 12–72배, X80; 최적화 firmware 기준선으로 다시 잴 것, N1) |
| R6 | 정확도: page j의 결정이 stream으로 돌린 stateful 검출기의 결정과 (event 수준에서) 같다 = test 표본의 잡음 추정이 그 표본의 신호와 독립 (CFAR 원리) | **R1–R5는 page-local 검출도 모두 만족한다** (자문 지적). 시작 방식을 가르는 것은 R6이다. 기준이 stateful인 이유: live stream 검출기와 같은 답, host 기준 model과의 일관성. 기준 자체도 log 시작의 cold start 관례 (BirdVox는 page 16부터 채점) |

## 3. 구조의 필연성 (요구 조건에서 한 단계씩)

**3.1 R2 + R3 → 답은 page 창의 함수 (관찰 1)**
page j에서 시작하는 질의는 page j−c … j만 읽을 수 있다. R2 때문에 page j의 답은 그 질의의 답과 같아야 하므로, page j의 답은 page j−c … j (와 쓸 때 저장한 값)의 함수다.

**3.2 R4 → 정확한 상태는 쓸 때 저장해야 한다**
recursive 검출기는 impulse response가 무한하다 (sample u를 바꾸면 모든 t > u의 상태가 바뀐다). 어떤 창 함수도 stateful 답과 같을 수 없다. 정확한 상태를 얻는 길은 쓸 때 저장하는 것뿐이다.
- 그런데 R1: θ를 모르니 그 θ의 상태를 저장할 수 없다
- 대안은 θ와 무관한 sketch (시간 상수 쌍마다 최근 가중 raw 모멘트, page당 147값, 쓰는 sample마다 곱셈 144번)
- 이것은 모든 쓰기에 비용을 낸다 (X64b: 쓴 page당 질의가 0.19개 미만이면 손해)

**3.3 그러면 남는 설계 변수는 recursion의 시작 하나다 (축은 외생 / 내생; 11절)**
읽기 쪽의 답은 "page j−c에서 어떤 시작값으로 recursion을 시작하나"로 완전히 정해진다. 시작값은 두 종류뿐이다.
- **비인과적:** page j 자신의 sample로 만든 시작 (page 통계, 거꾸로 pass). stateless한 page별 정규화 = CFAR식 국소 정규화
- **인과적:** page j보다 앞의 sample로 만든 시작 (lookback L: page j−L의 통계로 시작해 j−L … j−1을 지나옴; 앞 page sketch; 저장 상태)

**3.4 외생적이고 분산이 작은 시작이어야 하는 이유 (명제 2, 3, C)** — 아래의 '인과적'은 '외생적'으로 읽는다 (lookahead 시작도 page j의 event와 독립이면 외생적, R3 안). lookback은 외생적이면서 L → ∞에서 stream 검출기를 재현하는 선택이다
- **명제 2 (수렴):** lookback의 상태 오차 ≤ (1 − 1/T_s)^{LP} × (page j−L 시작 오차) (+ T_b/(T_s − T_b) 배의 baseline 항). L을 늘리면 stateful 답으로 간다. page j의 event는 시작에 들어가지 않는다
- **명제 3 (자기 가림):** 비인과적 시작의 scale에는 page j의 event 에너지가 들어간다. 평균 0인 event가 page의 약 1/(kCκ) 이상을 page 앞쪽에서 차지하면 SNR과 무관하게 놓친다. 유한 강도에서는 threshold 근처의 약한 event를 놓친다. 오차를 줄일 parameter는 page 길이뿐이다
- **결론:** 인과적 시작만 "더 읽으면 더 정확해진다"는 손잡이를 가진다. 비인과적 시작은 손잡이가 없다

**3.5 질의당 몇 page 비용이어야 하는 이유 → slot (수정: L+1개가 필연이 아님, 11절)**
lookback을 그대로 하면 page마다 L page 앞에서 새 검출기를 시작한다. 읽기와 계산이 page마다 (L+1)배가 되어 R3, R5를 어긴다 (keep bit 경로: q(L+1) 읽기).
- **관찰:** 연속 질의에서 page i, i+1, …를 위한 검출기들은 같은 sample stream 위에서 1 page씩 엇갈려 시작한 복사본이다. 어느 순간에도 살아 있는 것은 L+1개뿐이다
- 그래서 **L+1개의 상태 slot**이 같은 filter 출력을 공유하며 동시에 돈다. 읽기는 q+L, 계산은 pass 하나다
- **수정 (아키텍처 자문):** 시작 위치를 page 번호의 고정 함수로 두고 warm-up을 '최소 L page'로 보장하면 R2가 지켜지므로, slot m개와 시작 간격 s = ⌈L/(m−1)⌉로 warm-up L … L+s−1, 읽기 q + L + s − 1의 구조족이 된다. m = L+1 (s = 1, Glacier식)은 읽기 최소, m = 2 (s = L, TIIR식)는 면적 최소. 병렬 slot이냐 시간 folding이냐는 R5와 flash 속도가 정한다 (104 MHz에서는 folding이 R5를 어기고 32 MHz에서는 지킨다는 자문 추정 → E1에서 측정). 기여는 'L을 질의 때 정하는 programmable stagger + 이 Pareto'다
- slot 하나는 상태 레지스터와 EMA 갱신기뿐이다 (filter, buffer, 제어는 공유) → 면적이 L에 대해 거의 선형이고 작다

**3.6 page buffer와 거꾸로 replay가 있어야 하는 이유**
page 통계 시작 (평균 m, 평균 |y − m|)은 검출 전에 같은 page를 두 번 더 읽어야 한다 (통계 2 pass + 검출 1 pass). flash를 다시 읽으면 R3을 어긴다 → 4 KB buffer에서 replay한다. 거꾸로 replay도 같은 buffer로 추가 읽기 0이다 (비인과적 시작의 비교 대상을 같은 하드웨어로 제공).

**3.7 하드웨어여야 하는 이유 (R5)**
firmware에서는 16-tap filter와 EMA가 page당 156–466 k cycle이고 flash의 12–72배다 (X80). slot은 firmware에서 EMA 일을 L+1배로 늘리지만, 하드웨어에서는 병렬 레지스터라 cycle이 거의 그대로다 (board: 32-page 질의에서 page당 L = 0 6,079, slot 6,506 cycle).

**3.8 고정소수점 bit-exact여야 하는 이유**
host가 같은 θ로 기준 model을 돌려 node의 답을 검증하거나 다른 node와 합칠 수 있어야 R2가 장치를 넘어서도 성립한다 → datapath를 Q.16 정수 정의로 고정하고 기준 model과 bit-exact로 맞춘다.

## 4. 새로움 (선행 연구와의 차이)

| 선행 | 하는 것 | 우리와의 차이 |
|---|---|---|
| 센서 archive (TSAR, StonesDB, MicroHash, Antelope) | 쓸 때 요약 / index | R1이 없다 (θ 고정) |
| Computational storage (Summarizer, INSIDER, Biscuit, Active Flash) | 읽기 경로 filter | filter가 stateless이거나 요청마다 reset → R2와 시작 문제가 없다. data center 대상 |
| Streaming 검출기 회로 | live stream | 과거가 항상 있다 → 시작 문제가 없다 |
| CFAR와 그 대책 (trimmed, OS, guard cell) | 국소 창 정규화, 자기 가림 완화 | 창 안의 대책이다 → 비인과성은 그대로라 손잡이가 없다 (우리 실험에서도 회복 못 함) |
| 유한 과거 기법 (overlap-save, keyframe, block 병렬 IIR, backcasting) | FIR, codec, 예측의 시작 | 적응형 검출기의 정확도와 질의 일관성 요구는 다루지 않는다 |
| Sliding-window 집계의 pane | 겹치는 창의 부분 상태 공유 | 집계 연산 대상이다. recursive 검출기 상태에 적용한 하드웨어는 없다 |

**우리 기여 (세 줄)**
1. **문제:** 질의 때 설정한 적응형 검출기를 page 단위 읽기 경로에서 질의 모양과 무관하게 돌리는 문제를 처음 세운다 (R1–R5). 그 귀결로 남는 설계 변수가 시작 하나임을 보인다
2. **원리:** 인과적 시작은 수렴하고 비인과적 시작은 자기 가림이 생긴다. 흔한 해법 (page별 정규화, CFAR식 대책)이 왜 실패하는지 설명한다
3. **구조:** L+1 엇갈린 slot + page buffer replay로 인과적 시작을 질의당 L page, page당 pass 하나로 만들고, 고정소수점 bit-exact로 구현한다

## 5. Trade-off (식으로)

| 축 | 식 / 관계 | 손잡이 |
|---|---|---|
| 정확도 대 읽기 | 오차 ≤ (1−1/T_s)^{LP} e(j−L); 읽기 q + L | L |
| 정확도 대 면적 | slot 하나 ≈ +3.8 % logic (slot 2개 +7.7 %, sky130) | L (= slot 수 − 1) |
| slot 대 keep bit | 읽기 q + L (slot, L ≤ slot 수 − 1) 대 q(L+1) (keep bit, 면적 0) | L이 slot 수를 넘으면 keep bit |
| 읽을 때 대 쓸 때 | lookback: 질의당 L × E_page; sketch: 쓴 page당 E_sketch → 손익분기 질의 / 쓴 page = E_sketch / (L E_page) (X64b: 0.19) | 질의 빈도 |
| page 크기 P | P↑: 비인과적 자기 가림 몫 ↓, page당 수축 ↑, buffer 면적 ↑, 질의 단위 ↑ | P |
| 계산 위치 | firmware: 면적 0, page당 2.4–9.3 ms; 하드웨어: 0.525 mm², 172 µs | 하드웨어 여부 |

## 6. 명제 → 예측 → 증거 (실험은 여기서만 쓴다)

| 명제 / 주장 | 예측 | 증거 | 상태 |
|---|---|---|---|
| 3.1–3.2 (창 함수, 시작이 필요) | lookback 없이는 page 답이 읽기 시작에 따라 달라진다 | page 일치 시험: running mean 15.3 %, STA/LTA 71.8 % 불일치 (X6b) | 있음 |
| 명제 2 (수렴) | L = 1, 2가 stateful에 가깝고, bound가 불일치를 감싼다 | BirdVox L = 2 0.45 대 0.41 (X55), 독립 7 unit 동등 (X75 2차, 등록), bound가 388,800 page를 감싸고 null보다 순위를 잘 맞힘 (X78) | 있음 |
| 명제 3 (자기 가림) | page 통계 시작은 event가 시작 통계에 들어갈 때 손실 | BirdVox −0.19 / −0.13 (등록 2회), call 위치 가리기가 무작위 가리기보다 +0.13 회복 (X66, 확인), 합성에서 ρ*(n_on) 0.01 안 (T1), 독립 data에서 놓친 call은 약한 call (X79) | 있음 (크기는 data 의존) |
| 창 안 대책은 손잡이가 아님 | trimmed, median, 거꾸로 시작이 회복 못 함 | X55 거꾸로 −0.21, X61 trimming 실패, median −0.19 | 있음 |
| 3.5 slot | 읽기 q + L, cycle ≈ L = 0, 면적 작음 | board cycle 6,506 대 6,079, sky130 +7.7 % (X73), bit-exact (X38, X74) | 있음 |
| 3.7 하드웨어 | 가속기로 flash에 묶임 | X80 (RV32IM 측정, M4 추정) | M4 실측 없음 |
| 5 읽을 때 대 쓸 때 | 손익분기 0.19 질의 / 쓴 page | X64b | 추정 |
| 시스템 에너지 | 실제 NAND, 실측 전력 | — | **없음.** 12/1 결정: 장비는 지금의 FPGA (Arty A7-100T)뿐 → NAND 에너지는 datasheet model (104 / 32 MHz 민감도), M4는 명령어 수 추정으로 명시 |
| 실제 flash 읽기 경로 (12월 1순위) | board의 QSPI flash에서 page를 읽어도 bit-exact이고, page 처리 (172 µs)가 flash 읽기보다 짧거나 같아 flash에 묶임 | board 측정 (계획) | 계획 |
| datapath 전력 (12월 2순위) | slot mode의 증분 전력이 작음 (Vivado 추정 +12 mW) | XADC 측정 (X54 방식) | 계획 |

## 7. 근본 문제와 일반화 (펀치라인 다음 단계)

**근본 문제:** block 단위로 처리하는 **적응형 연산자**를 block 자신의 통계로 시작하면 비인과적이 된다. 그러면 신호가 자기 정규화를 오염시킨다. event 검출만의 문제가 아니다.

**같은 구조를 가진 연산자 (일반화 대상)**
- CFAR / STA-LTA / 적응형 threshold: 창 통계로 정규화 (이미 일부 다룸: STA/LTA는 창을 덮는 lookback 필요)
- AGC, 정규화 층 (block 단위 평균 · 분산 정규화)
- LMS / RLS 적응 filter, Kalman: 상태와 공분산의 시작
- 압축 · 부호화의 적응형 양자화 (block마다 scale)

**일반 원리 (가설로 세울 것)**
1. 수축률 r (연산자의 상태가 시작 오차를 잊는 속도)이 있는 연산자는 L ≥ ln(1/ε) / (P ln(1/r)) page의 인과적 lookback으로 ε 안에 든다
2. 상태 차원이 d인 연산자의 엇갈린 slot 비용은 (L+1) d개의 레지스터와 갱신기이고, 입력 경로 (filter, buffer)는 공유한다
3. 비인과적 정규화의 손실은 block 안 신호 에너지 몫과 margin 분포에 달려 있고, 최악 사례는 상한이 없다

**개선 방향 (원리에서 나오는 것)**
- **적응형 L:** page j−L의 검출 출력 (lookback이 어차피 계산함)에 event가 있으면 한 page 더 거슬러 간다. 명제 2의 잔여 오차가 page j−L의 event에서 오므로, 필요한 곳에서만 읽기를 늘린다
- **slot 수와 T_s의 공동 설계:** 수축률 (1−1/T_s)^P에서 목표 ε에 필요한 L을 정하고 slot 수를 맞춘다
- **혼합 저장:** 기본 θ 하나의 상태 (2값)만 쓸 때 저장하고, 다른 θ는 lookback으로
- **일반 연산자로 확장:** 같은 slot 구조로 STA/LTA, AGC, LMS를 지원하는 상태 slot 인터페이스
- 각 개선은 먼저 이 문서에 명제와 예측을 적고, 그다음 smoke (go/no-go를 미리 정함), 그다음 서로 겹치지 않는 data로 확인한다

## 8. 일반화의 논리 (실험 전, 2026-12-01 16시)

**8.1 대상: 수축하는 상태 연산자**
x_{n+1} = f(x_n, y_n). x는 상태 (차원 d), y는 입력 sample이다. 출력은 g(x_n, y_n)이고 threshold 비교를 포함한다. 연산자가 **시작을 잊는다**는 것은 같은 입력에서 두 시작 x_0, x'_0에 대해 ‖x_n − x'_n‖ ≤ C r^n ‖x_0 − x'_0‖ (0 < r < 1)이라는 뜻이다. r은 수축률, C는 상수다.

| 연산자 | 상태 | 수축률 r의 근거 |
|---|---|---|
| running mean (이 논문) | (b, s), d = 2 | 1 − 1/T (명제 2) |
| EMA 기반 AGC · 정규화 | 평균, 분산 | 1 − 1/T |
| STA/LTA (유한 창 W) | 창 안의 합 | W sample 뒤에 정확히 0 (r^n 대신 n ≥ W에서 0) |
| LMS 적응 filter | 계수 벡터 | 입력이 충분히 들뜨면 1 − μλ_min (μ: step, λ_min: 입력 공분산 최소 고유값) |
| Kalman filter | 상태 추정, 공분산 | 관측 가능 · 안정이면 초기 조건을 지수적으로 잊음 |

**8.2 일반 명제 (명제 2의 일반화)**
lookback L이면 page j의 첫 sample에서 n ≥ LP이므로 상태 오차 ≤ C r^{LP} e(j−L). 목표 ε에 필요한 L ≥ ln(C e / ε) / (P ln(1/r)). 유한 창 W 연산자는 LP ≥ W이면 정확하다 (STA/LTA: page-local은 손실, 1 page lookback이면 W ≤ P에서 정확 — 이미 지진 data에서 본 결과와 같음).

**8.3 일반 명제 (명제 3의 일반화)**
block 자신의 신호로 정규화 통계를 만드는 연산자 (CFAR, block 정규화, block마다 scale을 정하는 적응형 양자화)는 신호가 통계를 오염시킨다. 통계가 신호 크기에 선형 (평균 절대값, RMS)이고 결정이 "신호 / 통계 > k"이면, 신호 몫 ρ가 1/(k · 통계당 신호 기여)를 넘을 때 신호 크기와 무관하게 결정이 막힌다.

**8.4 구조의 일반화**
- 연속 질의에서 살아 있는 시작 복사본은 L+1개다 → 상태 slot (L+1) × d개의 레지스터와 갱신기, 입력 경로 (filter, buffer)는 공유
- slot 비용은 d에 비례한다. running mean은 d = 2라 slot이 싸다 (+3.8 % / slot). LMS (d = tap 수)나 Kalman (d² 공분산)은 slot이 비싸다 → **d가 큰 연산자에서는 write-time 상태 저장 (쓰는 page당 d값)과 read-time slot의 손익분기가 달라진다.** 이것이 일반화된 trade-off다: 손익분기 질의 / 쓴 page ≈ (쓰기 비용 ∝ d) / (L × 읽기 비용)

**8.5 개선 후보와 각자의 예측 (실험은 예측을 확인할 때만)**
| 개선 | 원리에서의 근거 | 예측 | 확인 방법 |
|---|---|---|---|
| 적응형 L (page j−L의 검출 출력에 event가 있으면 한 page 더) | 명제 2의 잔여 오차는 page j−L의 event에서 옴 | T1 b의 실패 경우 (page j−L의 강한 event)가 사라짐; 점 질의 평균 읽기는 고정 L = 2보다 적음 | 합성 (T1 b 확장) → BirdVox 점 질의 |
| T_s에 맞춘 slot 수 | L ≥ (T_s / P) ln(1/ε) | 같은 ε에서 T_s = 8,192는 L이 더 필요; 지금 3 slot이 정확도를 잃는 설정이 예측 가능 | X78 bound로 설정별 필요 L 계산 → 기존 결과와 대조 |
| 일반 연산자 slot (STA/LTA, AGC) | 8.2 | STA/LTA: L = ⌈W / P⌉에서 정확; AGC: running mean과 같은 수축 | 기존 지진 결과 + 합성 |
| 혼합 저장 (기본 설정 하나의 상태만 저장) | 3.2 (정확한 상태는 저장뿐) | 기본 설정 질의는 L = 0으로 정확, 나머지는 lookback | 비용 계산 (X64b 확장) |

순서: 위 표의 예측을 원고 Discussion의 "general principle"로 먼저 쓰고, 각 개선은 smoke (go/no-go를 미리 정함) → 겹치지 않는 data로 확인.

## 9. 선행 연구 확인 뒤의 새로움 (2026-12-01 17시, PDF 전문 확인; 근거 `tmp/me/paper/1201-gap-systems.md` 26편, `1201-gap-signal.md` 16편)

| 주장 | 판정 | 이미 있는 것 (반드시 인용) | 남는 새로움 |
|---|---|---|---|
| 조합: R1 + R2 + R4를 node flash 읽기 경로에서 | **찾은 범위에서 새로움** | Summarizer는 page를 넘는 data를 "more complex strategy"로 미룸, INSIDER는 요청 단위 상태 | R2 (질의 모양 무관)를 요구 조건으로 세운 문헌 없음 |
| (a) 창 함수 → 정확한 상태는 저장뿐 | 부분 선행 | TiLT (ASPLOS 2023): 유한 lineage 연산자는 겹쳐 읽으면 partition 무관; Blelloch 1990, Nehab 2011: 선형 recursion은 block 경계를 scan으로 정확히 넘음 | (수정, 방법론 자문) s도 b를 먼저 구하면 2단 scan으로 정확히 계산된다. 막는 것은 비선형성이 아니라 **R1 + R3**: page별 요약 \|y − b\|가 질의 때의 θ (h, T_b)에 달려 미리 만들 수 없고, 과거 전체를 읽으면 R3을 어긴다. scale을 RMS로 정의하면 θ와 무관한 raw 2차 통계 (autocovariance)로 임의의 h에 거의 정확한 sketch가 가능하다 → '저장 불가'가 아니라 **쓰기 비용 논증** (X64b 손익분기)으로 쓴다. 남는 새로움: 이 비용 구조와 R2를 요구로 세운 문제 |
| (b) 인과적 수렴 대 비인과적 자기 가림 | 부분 선행 | 수렴: TA-Lib "unstable period", Belletti 2015, TIIR, ObsPy warm-up; 자기 가림: Rohling 1983 (p.610), Trnkoczy NMSOP-2 §4.3 (LTA가 event를 포함하면 ratio가 깎임; frozen LTA), Gurakan 2012 (lagging window), Bello 2005 | **"검출 결정에는 수렴이 아니라 인과성"** 의 분리 (못 찾음), L이라는 손잡이가 인과적 쪽에만 있다는 대비, page 전체가 참조가 되는 경우의 닫힌 형태 조건 |
| (c) 엇갈린 slot | 부분 선행 | **Glacier (PVLDB 2009, §4.4):** 겹치는 창마다 회로 복사본 ⌈k/l⌉+1개, cyclic shift register로 가장 오래된 창을 닫음; **TIIR (TSP 1997):** 보조 상태를 N step 앞서 시작해 넘겨받음; pane / Two-Stacks / DABA는 associative 결합 전제 | recursive 적응형 검출기의 **warm-up**에 적용 (seed → L page 버림 → 마지막 page만 출력), filter · buffer를 공유해 slot 비용이 상태 차원 d에 비례, flash 읽기 q + L이 목적 함수, bit-exact. **associative가 아니라서 pane식 공유가 불가능 → 복사본 방식이 필연**이라는 논리 |

**원고에서 쓰지 않을 문장:** "first to propose lookback / staggered slots", "causal starts do not self-mask" (인과적 상태도 event에 끌려감 — STA/LTA의 LTA, 우리 검출기는 trigger 중 갱신을 멈추지 않음을 명시), "novel" 단독. 쓸 문장: "known effects, quantified and resolved for a new setting; replicated per-window state as in Glacier, applied to the warm-up of a non-associative recursive detector".

**제출 전 확인할 것:** TS-CSD (NVMSA 2025, paywall, 기능상 가장 가까움), Active Flash (FAST'13), Gandhi & Kassam 1988, Nitzberg 1986 원문. Rohling 1983 · Pan-Tompkins 1985 PDF는 강의 페이지의 IEEE 사본이라 개인 참고용 (repo에 넣지 않음).

## 10. FPGA만으로 하는 실험 계획 (12/1 사용자: "SCI급 주제를 지금 장비만으로 실험 가능하게")

장비: Arty A7-100T 하나. 모든 실험은 위 표의 "남는 새로움"이나 6절 증거 지도의 빈칸 하나를 채운다. 각 실험은 시작 전에 명제 · 예측 · go/no-go를 `SPEC/experiments.md`에 commit한다.

| # | 실험 | 채우는 것 | 예측 |
|---|---|---|---|
| E1 | 같은 FPGA에 5개 설계: firmware, page-local datapath, keep-bit lookback, 3-slot lookback, **TIIR / Glacier식 복사본 기준선** (가장 가까운 선행의 공정한 적용) | (c)의 새로움, trade-off 표 | 3-slot은 keep bit보다 읽기 · cycle이 작고, 복사본 기준선과 면적이 비슷하되 filter · buffer 공유로 더 작음 |
| E2 | board의 실제 QSPI flash에서 page 읽기 → end-to-end 질의 지연 · 처리량 | R5, "emulator" 지적 | bit-exact, page 처리 ≤ flash 읽기 |
| E3 | XADC 전력: mode별 (page-local, slot, keep bit, 거꾸로) | 비용 축 | slot 증분 전력이 작음 |
| E4 | slot 수 L = 1, 2, 3에 따른 LUT · FF · Fmax | 정확도 대 면적 | 면적이 L에 선형, Fmax 거의 그대로 |
| E5 | 두 번째 연산자 (recursive STA/LTA)를 같은 slot 틀로 | 8절 일반화 | LP ≥ W이면 정확, slot 비용 ∝ d |
| E6 | (분석, 실험 아님) 선형 EMA scan 대 비선형 상태: scan으로 b는 정확, s는 불가함을 식과 작은 수치로 | (a)의 남는 새로움 | b는 exact, s는 page 통계 근사 오차 |

## 11. 실험 전 IEEE 자문 반영 (2026-12-01 저녁; `tmp/me/paper/1201-advice-arch.md`, `1201-advice-meth.md`) — 이 절이 앞 절보다 우선한다

**11.1 논증 수정**
1. **R6 (정확도)를 추가한다.** R1–R5는 page-local도 만족한다. 시작 방식을 가르는 것은 R6 (stream stateful과 같은 결정)이다
2. **축은 인과 / 비인과가 아니라 외생 / 내생 (page j의 event에 대해)이다.** lookahead 시작 (page j+1 … 의 통계)도 외생적이고 R3 안이다. CFAR의 양쪽 참조 창 + guard cell과 같은 원리다
3. **슬로건 교체:** "causality, not convergence"는 우리 data와 모순된다 — page 처음 512 sample 시작은 대부분의 call에 인과적인데도 −0.13 (SM1, 분산이 큼), 설계 신호에서 앞 page 통계 1.18 대 거꾸로 pass 1.04 (X61, drift). 새 문장: **"For detection decisions, the start state must be exogenous to the page's events and of low variance (and low drift); it need not be converged."** 지지 증거: 앞 page 통계 (recursion 0 page, 수렴 안 함, 외생적)가 BirdVox에서 stateful과 같음 (X61 A / X60, +0.025)
4. **명제 C (결정 수준의 충분 조건; 명제 2와 3을 잇는 corollary):** 결정 feedback 없음 (A2), T_b < T_s (A3)에서, (i) 결정이 달라지는 것은 stateful margin u가 1 + δ 안인 event뿐이다 (δ: 시작 오차가 만든 상대 threshold 초과), (ii) 외생적 시작의 δ는 page j의 event 진폭과 독립이고, 내생적 시작의 δ는 page j의 event 관련 에너지에 따라 커진다, (iii) 놓치는 몫 M ≈ Pr(u < 1 + δ) — 필요한 L은 u의 분포와 외생 시작 오차가 정하고 수렴 (16.8 page)과 별개이며, 내생적 시작의 M은 L로 줄지 않는다 ((iii)은 근사, 시험으로 확인)
5. **median · trimming이 실패하는 이유 (정량):** contamination ε일 때 median-scale 비 = Φ⁻¹(0.5 + 0.25/(1 − ε)) / Φ⁻¹(0.75). ε = 0.06–0.1이면 1.08–1.13으로 SM6의 1.096과 맞는다. event 관련 에너지가 진폭이 아니라 시간 위치로만 구별되기 때문이고, X61 trimming 실패와 X66 가리기 결과를 함께 설명한다
6. **구조 (3.5 수정):** m slot · stagger s의 구조족, Glacier (m = L+1)와 TIIR (m = 2)는 끝점, 병렬 대 folding은 R5와 flash 속도가 정한다
7. **scan · sketch (9절 수정):** s도 2단 scan으로 정확; 막는 것은 R1 + R3. RMS scale이면 θ와 무관한 sketch가 거의 정확 → 쓰기 비용 논증
8. **일반화 (8절 수정):** 8.2는 contraction theory (Lohmiller & Slotine 1998)의 따름. LMS 수축률 표현과 Kalman d² 비용은 틀림 (Kalman 공분산은 data와 무관). 정규화 층 · 적응 양자화에는 threshold 결정이 없어 '결정이 막힘'은 근거 없음 → 본문에는 조건을 붙인 한 문단만
9. **표기 수정:** 명제가 실험 뒤에 유도되었으므로 명제에 대한 확인 증거는 X66과 page 크기 sweep 둘뿐. T1 · X78은 수치 확인, X79는 명제 3의 share 예측이 지지되지 않음 (원고 표기 수정), X75 1차는 '판정 못 함', L = 2 동등은 assay sensitivity가 약함

**11.2 반증 기준 (등록 시험의 판정에 쓴다)**
- F1: 시작 오차 크기를 맞춘 외생적 surrogate가 내생적 시작만큼 잃음 (≥ 50 %) → 외생성은 무관, 슬로건 철회
- F2: 외생적이고 분산이 작은 시작 (앞 page 마지막 512 / 2,048 sample)이 SM1만큼 잃음 → 분산 설명이 틀림
- F3: lookahead 시작이 page-local 쪽에 가까움 → 외생성으로 부족, 시간 방향이 중요 (원리 수정)
- F4: L = 1의 miss가 page j−1에 call이 있는 층에 몰리지 않음 (비 < 1.2) → 명제 2의 잔여 오차 위치 예측이 틀림

**11.3 합친 우선순위 (두 자문의 공통 · 필수)**
| 순 | 일 | 종류 | 채우는 것 | 규모 |
|---|---|---|---|---|
| 1 | 논증 · 원고 문장 수정 (R6, 외생 / 내생, 명제 C, 슬로건, 가정 A1–A7, X79 · X75 · T1 · X78 표기) | 원고 | 자기 data와의 모순 제거 (가장 큰 신뢰 위험) | 1일 |
| 2 | **등록 software 시험 하나 (T-A 오차 크기 맞춘 외생성, T-B lookahead, T-E 잔여 오차 위치)**: 아직 쓰지 않은 BirdVox segment (지금까지 약 6 % 사용), 1차 endpoint = 고정 θ_ref에서 stateful이 찾은 call 중 놓친 몫 (짝 비교, call 단위, unit sign-flip), 다중성 Holm | software (Q.16 model, X69로 bit-exact 확인) | 명제 C의 유일한 직접 확인. 조건부 endpoint라 '검출기 실행 불가' 위험이 낮음 | 2–3일 |
| 3 | E6 분석: θ와 무관한 sufficient statistic (RMS 대 MAD) | 분석 | 쓰기 비용 논증의 근거 | 1일 |
| 4 | X75의 손실 unit (CINMS-B_18, DCPP-A_01, MB01_02)에 X66 방식 기전 시험 | software | BirdVox 밖에서 유일한 기전 재현 | 1–2일 |
| 5 | N1 최적화 firmware 기준선 (RV32IM -O3 실측, M4는 TRM 정적 cycle) | FPGA | R5 · 가속할 이유를 공정하게 | 2–3일 |
| 6 | **E1: V1 page-local, V2 keep bit, V3 m = 2, V4 m = 3, V5 folding을 처음부터 합성, P&R seed 3개, 면적 대 읽기 Pareto** (+ programmable stagger RTL 변경) | FPGA | 구조 기여 (Glacier / TIIR 대비) | 1–2주 |
| 7 | E2: board QSPI NOR flash (STARTUPE2 quad read, ping-pong buffer, BirdVox page 기록, board bit-exact, 중단 후 재개 시연; NOR라고 명시) | FPGA | 'emulator' 지적, R5 | 1주 |
| 8 | N2: sky130 OpenROAD P&R + SRAM 포함 활동 기반 전력 ("post-layout estimate, not silicon") | 도구 | ASIC 비용 | 3–5일 |
| 9 | E3: 최종 bitstream XADC A/B 차분 + Vivado SAIF 교차 | FPGA | 전력 | 1–2일 |
| — | E5 (STA/LTA 일반화), E4 (E1에 합침) | 후순위 | | |

**11.4 판정 예측과 위험 (자문)**
- 아키텍처 자문 (잘 실행 시): accept 2 / minor 13 / major 45 / reject 40 % (지금 원고 그대로: reject 72 %)
- 방법론 자문 (잘 실행 시): desk 10 / reject 35 / major 45 / minor 10 % (지금 그대로: reject 55–65 %)
- 공통 위험: "알려진 효과 (Rohling, warm-up, Glacier / TIIR) + 작은 FPGA + 큰 효과는 BirdVox 하나"로 읽힘. 방어선: R2를 요구로 세운 문제 정의, 명제 C와 그 **사전 등록 확인 (T-A)**, programmable stagger의 Pareto (E1)

## 12. 첫 등록 확인 (X81, 12/1 17시)

명제 C를 실험 전에 고정한 뒤의 첫 등록 시험 (`results/X81_exogeneity.md`):
- **H-A 지지 (F1 기각):** 시작 오차 크기를 page-local과 같게 맞춘 외생적 surrogate는 page-local이 놓치는 것의 30 % (0.18–0.41)만 놓친다 → 손실을 정하는 것은 크기가 아니라 외생성
- **H-B 지지 (F3 기각):** 다음 page 통계 (lookahead, 비인과 · 외생) 0.314 ≈ 앞 page 통계 0.322 ≪ page-local 0.775 → 시간 방향은 무관, 외생성이면 충분
- **H-E 결론 없음:** L = 1의 miss가 page j−1에 call이 있을 때 1.64배 (1.30–2.12), 예측 2배에 못 미침
- 증거 지도 갱신: 명제 C의 (ii) (외생 시작의 δ는 event와 독립, 내생 시작의 δ는 event 에너지로 커짐)는 **확인**, (iii) (필요한 history는 수렴과 별개)는 L = 2 0.163 · 앞 page 통계 (recursion 0) 0.322로 뒷받침 (수렴 16.8 page 대비)
- **X82 (확인 · 조건부):** battery 녹음기 unit 3개 (HARP 2, SoundTrap 1)에서 call 위치 가리기가 무작위 가리기보다 조건부 miss를 0.336 (0.295–0.376) 더 줄임, 세 unit 모두 → 명제 3의 기전 (시작 통계 안의 event)이 BirdVox 밖에서도 재현. 이제 기전 증거는 X66 (BirdVox) + X82 (battery 녹음기) **[12/2 정정: SoundTrap 상자를 등록 규칙 [onset, onset+10 s]로 다시 돌리면 MB01_02에서 call mask가 더 나빠 K1′ 결론 없음 → BirdVox 밖 기전 증거는 HARP 두 unit뿐]**
- **X83 (측정):** 최적화 firmware 303,132 cycle / page (6.06 ms), Cortex-M4 정적 하한 0.96–1.47 ms → flash의 2.6–47배, R5 위반 유지 (기준 ≥ 2배). 여유가 가장 작은 경우는 SIMD M4 + 32 MHz QSPI (2.6배)

## 13. E6 정리와 E1 구현 계획 (12/1 17시 반)

**E6 (분석, 계산 없음): 질의 때 θ에 대해 쓸 때 저장할 수 있는 충분 통계**
- baseline 시작 b0 = EMA_{T_b}(h ∗ x) = h ∗ EMA_{T_b}(x): **선형** → 후보 T_b마다 raw 평균 (와 filter history)만 저장하면 임의의 h에 정확
- MAD scale 시작 s0 = EMA_{T_s}|y − b|: |·| 때문에 h에 대한 유한 차원 충분 통계가 없다 → θ와 무관하게 저장할 수 없음
- RMS scale이면 EMA_{T_s}(y − b)² = hᵀ R h (R: (T_b, T_s) 쌍마다 EMA 가중 autocovariance 16 lag) → 쌍마다 16값 + 평균, 9쌍이면 약 147값 / page. 이것이 원고의 recency-weighted sketch (Sp)이고, MAD로는 Gaussian 변환 √(2/π)를 곱해 근사 (비 Gaussian 신호에서 오차: ECG에서 2.5배 과대, X65)
- **결론:** "R1이라 저장 불가"가 아니라 "저장하면 쓰기마다 비용 (곱셈 144번 / sample, 147값 / page)" → 쓰기 대 읽기 손익분기 (X64b: 쓴 page당 질의 0.19개)로 판단. scale을 RMS로 바꾼 검출기는 sketch가 정확해지는 대신 같은 쓰기 비용을 낸다

**E1 구현 계획 (다음 작업, 며칠)**
1. **RTL (isp_accel.v):** multi mode에서 LOAD field가 RM_SLOTS 이상 (지금 3)이면 어떤 slot도 시작하지 않음 (`load_any = rm_multi ? (rm_ld < NS) : !rm_keep`). 기존 firmware는 LOAD 0–2만 쓰므로 호환. `ISP_RM_SLOTS`를 parameter로 build마다 2 / 3 (/ 4)
2. **firmware (isp_hw.c):** programmable stagger: slot 시작 page = s의 배수 (질의 시작과 무관한 고정 함수 → R2), page k의 답은 시작이 k − L 이하인 가장 최근 slot에서. warm-up L … L+s−1, 읽기 q + L + s − 1
3. **folding 변형 (V5):** slot 하나의 EMA 갱신기를 시간으로 나눠 쓰는 설계 (page당 cycle × m, 면적 ↓). R5와 flash 속도의 trade-off를 Pareto에 넣기 위함
4. **SPEC 먼저:** `SPEC/02-algorithm.md` 3.6.2와 interface 문서에 no-load와 stagger를 정의 (tmp branch 예외로 공통 SPEC 수정 가능), 기존 regression (P03, E3 280/280, board 74/74) 유지
5. **측정:** V1 page-local, V2 keep bit, V3 m = 2 (s = L), V4 m = 3 (s = 1), V5 folding을 처음부터 합성, P&R seed 3개 → LUT · FF · Fmax · page당 cycle · 질의당 읽기, 면적 대 읽기 Pareto. 각 변형의 bit-exact (기준 model 대비)
- **X84 · X84b (검증):** programmable stagger (3.6.4)가 full-SoC RTL에서 bit-exact (24 / 24 run, (L, s) = (2, 2), (4, 2), T_s = 512–8,192), page마다 lookback L_j 요청과 같음 → 3 slot으로 L = 4가 가능. 기존 mode 불변 (X74 재실행 24 / 24). 남은 E1: folding 변형, m = 2 / 4 build, 5 변형 × seed 3 합성, 면적 대 읽기 Pareto
- **X85 (측정):** slot 수 m = 1–4 OOC: LUT 3,708 / 4,447 / 4,876 / 5,515, FF 3,382 / 3,511 / 3,649 / 3,787, 50 MHz 모두 충족. m = 2와 m = 3이 Pareto 앞면에 함께 (면적 대 읽기), keep bit는 한 page 질의 쪽 끝. P1 (LUT 선형)은 충족 못 함 (증분 429–739)
- **X86 (탐색, T-C):** 앞 page 마지막 W sample 시작의 miss 0.357 / 0.334 / 0.322 (W = 128 / 512 / 2,048), page j 처음 W sample 시작 0.374 / 0.560 / 0.775. W = 512에서 차 +0.227 (+0.107 … +0.346), 6 / 6 unit. → **SM1의 손실은 분산이 아니라 page 앞부분 call의 오염 (내생성).** 분산의 효과는 작다 (0.357 → 0.322). 슬로건은 "외생적인 시작"이 핵심이고, '분산이 작은'은 보조 조건으로 낮춘다 (원고 abstract · 결론에서 'low variance'를 뺌; drift 조건은 설계 신호 근거로 남김)

## 14. 다음 session 계획 (12/1 18시 반 기준)

**V5 folding (E1 마지막 변형):** 지금 slot마다 R1 · R3 갱신기 (가변 shift 포함 조합 논리)가 펼쳐져 있다. folding은 갱신기 하나를 m cycle에 걸쳐 나눠 쓰고, page buffer replay에 stall (흐름 제어)을 넣어 detect pass를 m배 길게 한다. 예측: LUT는 m = 3에서 m = 1 수준 + 상태 레지스터 · mux, detect pass 1,024 → 3,072 cycle (page당 약 5,100 cycle, quad 104 MHz flash 6,450 cycle보다 짧아 R5 유지). 순서: SPEC (3.6.5 또는 build option) → RTL → 단위 regression → X84식 RTL bit-exact → X85식 OOC → Pareto에 추가

**E2 board QSPI flash:** Arty A7의 QSPI flash는 구성 pin (CS L13, DQ0–3 K17 · K18 · L14 · M14, SCK는 STARTUPE2의 CCLK)에 붙어 있고 지금 XDC에 없다. 할 일: (1) 부품명 확인 (board revision), (2) SPEC interface에 flash 경로 정의 (flash_emu와 같은 DMA 쪽 interface), (3) quad read controller + STARTUPE2 RTL, (4) bitstream 뒤 영역에 BirdVox page 기록 (Vivado `program_hw_cfgmem`, 실제 board 작업이라 정진님 확인 필요), (5) board bit-exact와 지연 · 처리량, 중단 후 재개 시연. NOR라 NAND timing은 datasheet로 남김

**N2 sky130 P&R:** OpenROAD가 설치되어 있지 않다 (큰 설치 → 정진님 확인 뒤). 대안: 지금 yosys 합성 면적 (X73) + Vivado 전력 추정으로 두고 "synthesis estimate, not P&R"로 명시

**원고:** 14쪽 → TCAS-I 분량 기준 확인 뒤 줄이기 (Natural events 문단의 세부를 supplement로), Related Work를 PDF로 확인한 인용 (Glacier, TIIR, TiLT, Rohling, Trnkoczy, Gurakan, PCEN, Summarizer, INSIDER)으로 다시 쓰기
- **X87 (검증 · 측정):** folding build (갱신기 하나를 slot이 나눠 씀)도 bit-exact (48 / 48), 기본 build 불변 (110 / 0). 3 slot이 3,838 LUT (1 slot 3,708보다 130 많음, 병렬 3 slot보다 1,038 적음), 대신 page당 +2,050 cycle (137 → 178 µs) → 빠른 flash (129 µs)에서는 R5 위반, 느린 읽기에서는 유지. **E1 Pareto 완성** (면적 × 읽기 × 시간)
- **X89 (측정, sky130 P&R):** 50 MHz 여유 (WNS +6.2 / +3.7 ns), 배선 DRC 0. 4 KB page buffer SRAM이 배치 면적의 47 % → 3 slot · folding의 차이는 전체 면적의 몇 % (논리 cell −4.7 %). 즉 **상태 slot의 비용은 replay 설계라면 어차피 필요한 page buffer에 비해 작다** (FPGA LUT 기준보다 더 강한 형태). 한계: macro 전원망 short (signoff 아님), 전력은 기본 활동률
- **X90 (측정, 활동 기반 전력):** 배선 뒤 netlist가 RTL과 매 clock 같은 출력 (유효성 관문). 76.0 mW (병렬) / 68.0 mW (folding), 79–85 %가 clock · flop · SRAM (clock gating 없음). page당 13.1 µJ → **에너지 주장의 약점:** 45 nm 추정 (0.25 µJ)은 낙관적이고, 130 nm post-layout으로는 page 읽기와 같은 크기. firmware (47–73 µJ)보다는 여전히 3.6–5.6배 작음. 다음 개선 후보: clock gating (idle과 미사용 slot), 이것은 구조 기여와 별개인 구현 최적화

## 15. J9 가상 리뷰 (12/1 22시, TCAS-I 축약본 기준) 뒤의 수정 계획

**판정:** 아키텍처 reject 60 / major 35 / minor 4 / accept 1 (상위 3개 해결 시 30 / 52 / 15 / 3). 방법론 desk 15 / reject 45 / major 35 / minor+ 5 (해결 시 5 / 20 / 55 / 20). 리뷰 원문 `tmp/me/paper/1201-rev-J9-{arch,meth}.md`.

**확인된 사실 오류 (먼저 고침):**
- E-1 (아키텍처 M1, 확인): 표 I · abstract · 서론 · 3절의 "8,601 cycle / 172 µs"는 PACT (`results/T2_bench_page.md`) 값. `host/exp2/x80.py`가 running-mean 대신 PACT의 시간 · 에너지를 넣음. running-mean board 값: 32-page 질의 page당 6,079 / 7,146 / 6,506 cycle, 1-page 질의 8,951 / 10,018 / 16,430. X90의 13.1 µJ도 172 µs를 곱한 값 → 다시 계산
- E-2 (양쪽 M2/M6): 표 I의 datapath 에너지는 45 nm 추정 + core인데 "(meas.)"로 표시. sky130 활동 기반 값으로 바꾸면 하룻밤 scan이 Cortex-M4 추정과 겹칠 수 있음 → 두 경우를 나란히, 결론은 다시 계산한 값에 맞춘다

**결론을 뒤집을 수 있는 위험 (실험으로 확인, 규칙 먼저):**
- R-1 (방법론 M2): 검출 수준이 무작위 event 수준 (chance)에 가까울 수 있음 (리뷰어 대략 추정: 무작위 recall 약 0.16, precision 약 0.017; 보고값 page-local 0.21–0.22, stateful 0.34–0.41, precision 0.03–0.06). → **X91: 같은 event 수 · 같은 일치 창의 무작위 event 기준선**을 X55 / X62의 같은 unit에서 계산. 판정 규칙: page-local과 stateful의 recall이 chance 기준선의 95 % 구간 위인지, 그리고 손실 (stateful − page-local)이 chance 차이보다 큰지
- R-2 (방법론 M1): 정확도 손실의 확증이 BirdVox 한 밤 6 unit뿐. 독립 확증 (12 unit 이상, 새 밤 · 장소)은 새 data가 필요 → 정진님 결정 (download 승인). 불가하면 **아키텍처 논문으로 재구성하고 정확도는 dataset 사례로** (방법론 리뷰어 대안)

**분석의 과장 (문장 수정, 수식 확인 뒤):**
- 명제 2: 대표 수렴률은 T_b < T_s에서만, L 조건은 충분조건, "events processed exactly"와 "consistent approximation" (고정소수점에서는 오차 floor) 고침
- 명제 3: 증명된 조건이 실험 범위 (T_s = 512, 2,048, k = 3)에서 성립하지 않음 → 관측된 ρ*(n_on)은 관측으로만, 명제는 증명된 범위만 주장
- 따름정리 C → "heuristic" (u, δ 독립 가정이 내생 경우에 깨짐); "수렴이 아니라"는 X81 자체 (앞 page 0.32, L = 1 0.29, L = 2 0.16 miss)와 모순 → "외생성이 필요하고, 남는 차이는 수렴이 줄인다"로; X86 (page 처음 128 sample 시작도 외생과 비슷)과 정의를 맞춘다; "R6 ≡ CFAR 원리" 문장은 기준 detector의 scale이 현재 sample을 포함하므로 틀림 → 삭제
- 통계: 6 cluster bootstrap p = 0.0000 → 정확 sign-flip p (최소 1/32)로; H-B "같다"는 동등성 시험 없이 말하지 않음

**아키텍처 보강 (시간 되면):** datapath 그림 · slot 제어 timing, block별 면적 · 전력, 비교 표 (MCU filter unit, event 검출 front-end), clock gating build (규칙 먼저)

**순서:** E-1 · E-2 정정 → X91 (규칙 → 실행) → 분석 문장 수정 → 판정에 따라 재구성 여부를 정진님과 결정

## 16. 일반화: 1차 재귀 상태를 갖는 검출기 class (12/2 0시, 사용자 "아키텍처 보강", 실험 전에 고정)

**16.1 class 𝒟 정의.** 상태 x = (x_1, …, x_r)의 각 성분이 x_i[n] = x_i[n−1] + (f_i(y[n], x[n−1]) − x_i[n−1]) / T_i 로 갱신되고, 결정이 g(y[n], x[n]) > 0인 검출기. 기호: y[n] = filter 출력, T_i = 성분 i의 시간 상수 (2의 거듭제곱), f_i = 성분 i의 입력 (앞 성분에 대해 1-Lipschitz, 예 |y − b|), g = 결정 함수, k = threshold knob.
- running mean (지금 datapath): x = (b, s), f_b = y, f_s = |y − b|, g = (y − b) − kC·s (C = √(π/2))
- recursive STA/LTA (지진학 표준; 원고 인용 전 PDF로 확인): x = (b, a, s), f_a = f_s = |y − b|, T_a (짧음) < T_s (김), g = a − k·s. b는 DC 제거
- PCEN 평활기 (오디오): M = EMA(energy), 출력에 나눗셈 · 거듭제곱이 필요 → 이번 하드웨어 범위 밖 (논증에는 포함)

**16.2 일반화된 명제 2 (lookback 수렴).** 성분 i의 오차는 e_i(n) ≤ (1−1/T_i)^n |e_i(0)| + (앞 성분 오차의 합성)이고, f_i가 1-Lipschitz이므로 T_b < T_i이면 식 (contract)와 같은 꼴: |e_i(n)| ≤ (1−1/T_i)^n (|e_i(0)| + T_b/(T_i − T_b)|e_b(0)|). 따라서 lookback의 수렴률은 **가장 긴 시간 상수** (STA/LTA에서는 LTA = T_s)가 정하고, STA 성분은 더 빨리 수렴한다. slot 수 · stagger 설계 규칙 (L, s)은 그대로 적용된다.

**16.3 일반화된 명제 3 (내생 시작의 자기 가림).** page 통계로 LTA를 시작하면 (s_0 = page의 |y − b| 평균) event가 page의 ρ를 차지할 때 s_0 ≥ ρκA − O(σ_w), s_n ≥ (1−1/T_s)^n s_0, a_n ≤ (1+β)A. 그러므로 a_n / s_n ≤ (1+β) / (ρκ(1−1/T_s)^n), 즉 k ρ κ (1−1/T_s)^{n_e} > 1 + β이면 A와 무관하게 놓친다. running mean과 같은 꼴에서 C만 빠진다 (관측 문턱 ρ*(n_on) = 1/(kκ(1−1/T_s)^{n_on})). 외생 시작 (lookback)의 s는 A와 무관.

**16.4 아키텍처 귀결.** slot = 상태 벡터 하나. 검출기를 더하는 것은 상태 lane (register + shift-add 갱신)과 비교 입력 mux를 더하는 것이고, slot 구조족 (m, stagger s, folding), page buffer, reversed replay, 질의 모양 무관 (R2) 정의는 바뀌지 않는다. 예측 비용: slot마다 32-bit register 1개 + 갱신 lane 1개 + 비교 mux.

**16.5 증거 계획 (규칙은 SPEC/experiments.md X92, X93; 실행 전에 commit).**
- X92 (검증 · 측정, RTL): STA/LTA mode (02 3.7)가 golden model과 bit-exact (단위 regression에 STA/LTA 시험 추가, 기존 110개 불변), OOC 면적 증분, 50 MHz
- X93 (확인, software): recursive STA/LTA로 X55와 같은 360 구간 · 같은 채점에서 page-local 손실과 L = 2의 회복, 그리고 합성 tone burst에서 ρ*(n_on) 예측 확인. 한계: 같은 dataset (검출기에 대한 일반화이지 data에 대한 일반화가 아님)

**16.6 X93 결과 (12/2 7시 반):** recursive STA/LTA에서도 page-local 손실 확인 (−0.347, 구간 0 밖), L = 2는 −0.12 (동등 안 보임). 합성 확인은 예측 실패 (0/12): 16.3의 관측 문턱 식 (κ 포함)은 STA/LTA에 맞지 않음 — 비교값이 순간값이 아니라 평균 (a ≈ κA)이라 κ가 상쇄되고, a가 오르는 동안 s도 오른다. **수정된 주장:** 자기 가림의 존재 (증명된 충분조건)는 class 𝒟 전체에 성립하지만, 손실이 시작되는 문턱은 검출기의 비교값에 따라 다르다 (running mean: 순간 잔차 → κ 포함, STA/LTA: 평균 → κ 없음 + T_a/T_s 보정). 이 수정은 사후이므로 원고에 탐색으로 표시

## 17. SLO: 서비스가 요구하는 속도와 가속이 필요한 이유 (12/2 8시, 사용자 질문; 계산 전에 고정)

**17.1 지금까지의 약점.** SYSTEM.md 5절의 S1–S3는 가정이다. S3 (한 page 질의 1 s)는 firmware로도 충족되므로 가속의 이유가 아니다. 에너지 이득은 sky130 기준 1.4–1.6배로 작다 (정정 E-2).

**17.2 가속이 필요한 이유는 R1에서 나온다.** 설정이 질의 시점에 정해지므로 (R1), 같은 밤을 설정을 바꿔 여러 번 scan한다 (threshold sweep, 다른 종의 filter, 다른 시간 상수). 각 질의는 하룻밤 전체를 다시 읽고 다시 처리한다. 그러므로 SLO는 scan 한 번의 지연이 아니라 **하루에 처리할 수 있는 재질의 수 N_q**이다.
- N_q,time = T_avail / T_scan. 기호: T_avail = 녹음하지 않는 하루 시간 (10 h 녹음이면 14 h), T_scan = 하룻밤 scan 시간 (pipeline: page당 max(flash, 처리) × 421,875 page)
- N_q,energy = (질의에 쓸 수 있는 하루 에너지) / E_scan. 기호: E_scan = scan 1회 에너지 (flash + 처리 + 검출 event 전송)
- 세션 SLO: host가 한 번 연결한 동안 (T_sess) scan이 끝나야 결과를 바로 받는다. T_sess는 근거가 없으므로 1, 5, 15, 30분의 민감도로만 본다
- R5 (처리 ≤ 읽기)는 T_scan이 flash 읽기라는 물리 하한에 붙는 조건이다

**17.3 기대하는 결론 (X95로 확인):** firmware는 N_q,time이 하루 수 회 (RV32 약 13회, Cortex-M4 약 38–49회)이고 세션 SLO는 30분 이상에서만 만족; 가속기는 flash가 한계 (하루 수백 회, 1–3분 세션). 에너지로 제한되는 N_q는 차이가 작다 (1.4–1.6배) → **가속의 이유는 지연 · 처리량이고, 에너지는 보조**라고 원고에 쓴다

**17.4 X95 결과와 수정된 SLO 논증 (12/2 8시):** 시간으로는 가속기가 하루 600–926회 재질의를 허용하지만, **에너지로는 모든 설계가 하루 약 1회** (예산 20 %; scan 1회의 flash 읽기만 4–7 J). 그러므로 가속의 이유는 처리량이 아니다. 남는 정당화는 (1) **세션 지연**: 같은 1회 scan이 Cortex-M4로 17–22분 (30분 세션에서만), 가속기로 0.9–2.6분 (1–5분 세션) — host가 연결을 유지하는 동안 답을 받는다; (2) R5: 처리를 flash 읽기 하한에 붙여, 이후 비용을 줄이는 수단이 읽기 수 (lookback 비용을 질의당 상수로 묶는 slot 구조)뿐이 되게 한다. 즉 **속도는 세션 SLO를, 구조 (slot)는 읽기 = 에너지를 책임진다**는 분업으로 원고를 쓴다. S1 세션 길이의 근거는 아직 없음 (민감도로만)

**16.7 X92 · X94 결과 (12/2 8시):** STA/LTA lane이 RTL에서 bit-exact (regression 122/0, folding 8/8), board (flash emulator) E3 284/284 bit-exact. 비용은 3 slot에 +857 LUT (+17.6 %) / +183 FF로 예측 (≤ 488)보다 큼 — 가변 shift (barrel) slot마다 2개. 원고에는 '구조는 그대로, 비용은 상태 lane과 가변 shift'로 쓴다. 다음 개선 후보: 시간 상수를 질의마다 바꾸지 않는다면 고정 shift로 비용을 줄일 수 있으나 R1과 충돌 → 하지 않음

## 18. 측정 중심 재구성 (12/2 10:50, 사용자 결정; J11 리뷰 뒤)

**18.1 주장.** query-time 검출에서 page 단위 정규화 (page 자신의 통계로 시작)는 page의 event가 시작 통계에 섞여 실패한다. 고치는 방법은 page의 event와 무관한 (외생적) 시작이고, 후보는 셋이다: (a) 쓰기 시점 17값 sketch (읽기 추가 없음, 쓰기 때 계산 · 저장), (b) 수렴 warm-up (stateful, W page 더 읽음; W ≤ 16 at T_s ≤ 2,048이면 whole-log와 같음), (c) lookback L (L page 더 읽음; 질의 모양 무관이 구성상 보장). 하드웨어 기여는 이 셋을 모두 처리 시간이 flash 읽기 이하로 지원하는 read-path datapath (RM_B0/S0 적재 = sketch, KEEP = warm-up, slot = lookback)이고, slot 구조는 읽기가 비쌀 때 · 구성상 결정성이 필요할 때의 선택이다.

**18.2 비용 (기존 값):** 한 page 질의 추가 비용 — sketch: page 쓰기마다 4.05 µJ (ASIC 쓰기 경로, X64b) 또는 332 µJ (MCU), lookback L = 2: 25.1 µJ / 질의, 수렴 warm-up: X64의 '수렴까지 읽기' (BLE 질의 649 대 249 µJ). 예산은 녹음 (page 쓰기 48.1 µJ → 20.3 J/밤)을 포함해 다시 쓴다.

**18.3 확인 시험 X98 (규칙 SPEC/experiments.md X98):** 새 구간에서 기준 하나 (D2p), byte 정확히 일치 (보간 held-out), page-local · sketch · lookback의 비교. 이것이 리뷰 공통 요구 (byte 일치, 고정 기준, sketch 대 lookback)를 한 번에 시험한다. 한 밤이라는 한계는 남는다 (원고에 그대로)

## 19. 문제부터 다시: on-device 아키텍처 논문 (12/2 16:50, 정진님 "방법이 아니라 문제부터", "1단 범용인데 신호 하나는 이상하다", "신호 저널보다 아키텍처 · on-device로"; 이 절이 18절보다 우선한다)

**19.1 진단.** 18절까지는 방법 (시작 방식, slot, sketch)을 먼저 잡고 쓸 곳을 찾았다. 그래서 언제 필요한지를 예측하지 못했다 (X70, X75 예측자, SM10/SM11 실패). Sensors J판은 증거를 BirdVox flight call로 좁혀 '1단 범용' 전제와 어긋났다. 실제로는 설계 신호 7종 (X48), ECG · spike (X49), 고래 20 unit (X77), BirdVox, NBM을 시험했다.

**19.2 문제 (사용자 → 제약).**
- battery node가 raw 신호를 flash에 쌓는다. raw는 radio로 보낼 수 없다 (하룻밤 raw 전송 296 J = 하루 예산 74 J의 4배, 표 I)
- 사용자는 녹음 **뒤에, 여러 번** 새 질의를 한다. 질의 = (구간, 검출기 설정 θ). θ와 신호 종류는 칩을 만들 때 모른다 (같은 칩이 ECG patch, 진동, 음향, 지진 node에 들어간다)
- 그래서 node에 필요한 것은 **질의 때 설정하는 on-device 1단 범용 검출 engine**이다: 대역 filter + 적응형 threshold로 후보만 골라 보낼 양을 약 1 %로 줄인다

**19.3 아키텍처 질문.** 이 engine이 (a) 어떤 θ와 신호에도, (b) 같은 page에 질의 모양과 무관하게 같은 답을, (c) stream으로 돌린 검출기와 같은 답을, (d) 질의당 읽기 q + c page로, (e) 처리 시간 ≤ flash 읽기로 내려면 무엇이 필요하고, 그 면적 · 에너지는 같은 공정의 범용 core 대비 얼마인가? 기호: q = 질의 구간의 page 수, c = 작은 상수.

**19.4 병목 사슬 (각 단계가 다음 구조를 강제).**
1. raw 전송 불가 → 답을 node에서 만든다 (on-device)
2. firmware는 계산에 묶인다 (RV32IM 측정 16–47배, M4 bound 2.6–11배의 flash 읽기 시간, X83) → 전용 datapath
3. datapath로 flash에 묶이면 남는 비용은 **읽기 수**와 **놀고 있는 clock** → 읽기를 질의당 상수로 묶는 구조 (slot)와 clock gating (X103)
4. 적응형 recursion은 시작 상태가 필요하다. page 자신의 통계로 시작하면 (computational storage의 요청마다 reset과 같음) 신호에 따라 0 ~ −0.2의 recall 손실이 나고, **어느 신호에서 날지 미리 알 수 없다** → 범용 engine은 신호와 무관하게 안전한 시작 (lookback L = 2)을 기본값으로 가져야 하고, 그것을 질의당 L page로 만드는 구조가 slot이다
5. 같은 datapath가 검출기 class 𝒟 (running mean, STA/LTA)와 시작 정책 넷 (page-local, sketch 적재, warm-up keep, slot lookback)을 질의 때 고른다 → 범용성은 '한 engine, 여러 신호 · 정책'으로 보인다

**19.5 평가 계획 (아키텍처 논문의 증거).**
- E-A 같은 공정 기준선 (X105, 새 측정): SoC의 RV32IM core를 sky130에서 P&R하고 firmware 검출기 실행 activity로 쪽당 에너지를 잰다 (명령 · data memory 접근 포함). M4 static bound를 주 기준에서 내리고 보조로 둔다
- E-B clock gating (X103, 진행 중)
- E-C 작업 묶음 (workload suite): 신호를 workload로 보고, 정책마다 질의당 읽기 · 에너지 · 지연과 stream 대비 정확도 차의 **신호 묶음 최악값**을 보인다 (기존 결과 정리 + 빈칸만 새로)
- E-D 설계 공간: slot 수 m, stagger s, folding의 면적 · 읽기 Pareto (X85)를 sky130 값으로
- E-E 기능: RTL · board bit-exact (기존)

**19.6 venue.** 신호 저널 (Sensors J)은 내린다. E-A · E-B 결과로 정한다: 같은 공정에서 쪽당 에너지가 core보다 확실히 작으면 IEEE TVLSI 또는 TCAS-I (구현 · 아키텍처), 아니면 IEEE IoT-J (on-device 시스템). 원고는 `main_tcas.tex`를 출발점으로 다시 쓴다 (12/2 저녁부터).

**19.7 저장 model (12/2 16:55, 정진님 "여러 신호를 어떻게 저장하나, 인접 page가 다른 신호면 history는 무의미하다"; 이 정의로 고정, 바꾸려면 이 절을 고친다).** 지금까지의 실험은 모두 "한 신호 = 연속 page"를 암묵적으로 가정했다. 여러 sensor를 가진 node에서는 이 가정이 성립하지 않으므로 다음과 같이 정한다.

- **stream:** sensor channel 하나 = 논리 stream 하나. 다른 sensor의 신호를 더하거나 한 page에 섞지 않는다. 한 channel 안에서 음원이 겹치는 것 (mic 하나에 새 소리 + 바람)은 물리 현상이고, 1단은 그 위에서 대역 에너지 event를 고르며, 무엇인지는 2단이 판정한다
- **쓰기:** stream마다 MCU RAM에 4 KB page buffer가 있고, 차면 flash의 다음 빈 page에 append한다 (log 구조). 그래서 **물리적으로 인접한 page는 서로 다른 stream일 수 있다.** 물리 page 순서는 data rate 비율로 섞인다 (24 kHz audio는 85 ms마다 한 page, 250 Hz ECG는 8.2 s마다 한 page)
- **page header (spare 영역):** SPI NAND는 2 KB page마다 64 B spare가 있다 (W25N01GV; 4 KB 논리 page = 128 B). 여기에 stream ID, stream 안 순번, 첫 sample 시각, sample rate · 형식, 같은 stream 앞 page의 물리 주소를 쓴다. data byte를 쓰지 않는다
- **history의 정의:** page j의 history는 물리적 앞 page가 아니라 **같은 stream의 논리적 앞 page**다. firmware가 header의 앞 page 주소 (또는 stream별 page 목록)로 찾는다. NAND는 page 단위 random read의 비용이 순차 읽기와 같으므로 (seek가 없음), stream이 섞여 저장돼도 lookback의 읽기 비용은 그대로 L page다. datapath는 이미 이것에 무관하다: 앞 page의 마지막 15 sample (FIR history)과 page 순서를 firmware가 넣는다
- **연속성이 끊길 때:** 순번이나 시각이 끊기면 (전원 차단, duty cycle, stream 재시작) lookback은 끊긴 곳을 넘지 않는다. 기준인 stream 검출기도 그 지점에서 cold start하므로, 끊긴 뒤 첫 page는 page 자신의 통계로 시작하는 것이 **기준과 같은 답**이다. 끊긴 지점에서 L page 안의 page는 답에 표시한다. 앞 page가 다른 stream인지 모르는 경우는 정의상 없다 (header가 필수). header 없이 다른 stream의 page를 history로 쓰면 시작 상태가 틀려 page-local보다 나쁠 수 있다 → 시험 후보 (X106: 잘못된 history, 끊김 fallback)
- **동기 다축 sensor** (3축 가속도, 다유도 ECG): 기본은 축마다 stream 하나 (engine은 단일 channel 그대로, page buffer는 축 수만큼). 한 page 안에 sample을 끼워 쓰는 방식 (interleave)은 datapath에 stride 읽기와 channel별 상태가 필요해 이번 범위 밖이다 (설계 공간의 한 축으로만 적는다)
- **질의:** (stream ID, 시각 구간, θ). firmware가 index로 page 목록과 앞 page를 찾아 engine에 넣는다. 여러 stream을 묻는 질의는 stream마다 차례로 처리한다

```
 sensors          MCU RAM (page buffer per stream)      flash (log, append order)
 mic  24 kHz ---> [ A buf 4 KB ] --full--+             | A0 | A1 | A2 | E0 | A3 | A4 | X0 | A5 | ...
 ECG 250 Hz ----> [ E buf 4 KB ] --full--+-- append -->  spare: (stream, seq, t0, rate, prev addr)
 acc x 100 Hz --> [ X buf 4 KB ] --full--+             history of A5 = A4 (prev addr), not X0
```

**19.8 19.7 수정: '따로 저장'은 필수가 아니다 — page layout을 engine의 parameter로 (12/2 16:58, 정진님 "같이 저장해도 가능한 디자인은 안 되나, 사례는?").** 19.7의 '따로 저장'은 단순하게 하려던 선택이었고, 필연이 아니다. 실제 기록 장치에는 두 방식이 모두 흔하다 (아래 사례는 형식 문서로 원문 확인 후 원고에 인용):
- **channel별 record를 한 log에 섞어 씀** (19.7 방식): 지진 datalogger의 miniSEED (record 하나 = channel 하나, header에 channel · 시작 시각, 여러 channel record가 시간 순으로 한 file에)
- **sample 단위 interleave:** MIT-BIH 형식 212 (두 신호의 12-bit sample을 번갈아 묶음), 다채널 WAV, SpikeGLX `.bin` (모든 channel의 int16을 sample마다), MEMS IMU FIFO (축 · 센서별 data를 frame으로)
- **block 단위 interleave:** EDF / EDF+ (data record 하나에 모든 신호의 block, 신호마다 sample 수가 달라 rate가 달라도 됨), Intan 기록 file (block마다 모든 channel)
- **신호를 더해서 (합성해서) 저장하는 사례는 없다:** 되돌릴 수 없기 때문이다. '같이 저장'은 interleave를 뜻한다

**interleave면 history 문제가 오히려 사라진다:** 모든 page에 모든 channel이 들어 있으므로 channel c의 history는 언제나 물리적 앞 page의 같은 channel 위치다. 필요한 것은 layout 서술자 (channel 수 C, sample 간격 stride, channel별 위치 · rate)뿐이다.

**아키텍처 결정: engine이 layout 서술자를 받는다.** page header (spare)에 서술자를 쓰고, engine은 (1) page buffer replay 주소를 stride · offset으로 만들고 (de-interleave, 추가 읽기 0), (2) channel별 FIR history와 상태를 갖는다 (channel × slot 상태 lane; folding unit (X87)처럼 filter 하나를 시간 공유). channel별 page (19.7)는 C = 1인 특수 경우다.

**trade-off (정량화할 것, X107 분석):**
- 읽기 공유: interleave page 한 번 읽기로 C channel을 검출 → 모든 channel을 묻는 질의는 읽기 에너지가 1/C. 한 channel만 묻는 질의는 읽은 byte의 (C−1)/C가 낭비
- page 안 channel당 시간: 2,048 / C sample → page-local 손실이 커진다 (X56: page 85 ms −0.19, 171 ms −0.09). lookback L page가 덮는 시간도 1/C → 같은 시간을 덮으려면 L × C page, 단 그 읽기는 모든 channel이 공유
- 면적: 상태 · FIR history가 C배 (folding으로 logic은 공유)
- 그러므로 어느 layout이 나은지는 **질의 선택도** (한 질의가 묻는 channel 비율)와 C가 정한다 → 범용 1단은 둘 다 지원하고, 서술자로 고른다

**19.9 따로 저장 대 같이 저장: 정보량과 저장 공간 (12/2 17:00, 정진님 질문).** 두 layout 모두 무손실이고 같은 sample을 같은 bit 수로 쓰므로 **정보량은 같다** (따로 저장이 data를 복제하지 않는다). 차이는 부가 비용뿐이다. 예시 node: mic 24 kHz + ECG 250 Hz + 3축 가속도 100 Hz, 16-bit → 48,000 + 500 + 600 = 49,100 B/s, 밤 10 h에 1.77 GB (두 layout 같음).

| 부가 비용 | 따로 (stream별 page) | 같이 (interleave) |
|---|---|---|
| header | page마다 약 16 B → NAND spare 영역 (data 공간 0; ECC를 켰을 때 쓸 수 있는 spare byte 수는 datasheet로 확인할 것) | page마다 서술자 → spare 영역 |
| index (시각 → page 주소) | stream별 page 목록: page당 4 B = 0.1 % | 고정 rate면 계산으로 (index 0) |
| 덜 찬 page | flush마다 stream당 최대 4 KB 낭비: 낭비율 ≤ S × 4,096 / (T_f × R). 기호: S = stream 수, T_f = flush 간격 [s], R = 전체 data rate [B/s]. 예: S = 5, T_f = 60 s → 0.7 %. 느린 stream (1 Hz 온도는 page 하나 채우는 데 34분)일수록 커진다. NAND의 부분 program (page당 횟수 제한)으로 줄일 수 있음 | 낭비 없음 |
| MCU RAM | stream마다 4 KB buffer (S × 4 KB) | buffer 하나 |
| rate가 다를 때 | 문제없음 | sample 단위 interleave는 느린 신호를 빠른 rate로 맞춰야 해 낭비가 크다 (ECG를 24 kHz로 쓰면 96배) → block 단위 (EDF식, 신호마다 block 안 sample 수가 다름)로 해야 낭비 0 |

결론: **저장 공간은 두 layout을 가르는 기준이 아니다** (둘 다 약 0.1–1 %). 가르는 것은 질의당 읽기 에너지 (질의 선택도)와 page 안 channel당 시간 (page-local 손실, lookback이 덮는 시간)이다 (19.8). rate가 다른 신호를 같이 저장하려면 block 단위 interleave여야 한다.

**19.10 목적 함수 (12/2 17:02, 정진님: "1단 범용, 여러 신호를 동시에 측정, 2단으로 보낼 때 miss를 최대한 없게, false alarm은 어느 정도 허용, 목적은 보내는 양을 줄이는 것").**

- **정의:** stream s마다 recall_s ≥ R* 를 지키면서 보내는 양 B = Σ_s N_s × (8 + 2 W2) 를 최소로 한다. 기호: recall_s = stream s의 event 중 1단이 후보로 낸 비율 (일치 창 안), R* = 목표 recall (주 0.95, 민감도 0.90 · 0.99), N_s = stream s에서 낸 후보 수 (맞은 것 + false alarm), W2 = 후보마다 2단에 같이 보내는 raw 창의 sample 수, 8 = 후보 하나의 위치 · 크기 기록 byte. false alarm은 B를 늘리는 비용으로만 들어간다 (따로 제한하지 않음)
- **제약은 stream마다:** 한 stream의 miss를 다른 stream의 recall로 메울 수 없다 (ECG의 놓친 박동은 새 소리를 더 잡아도 되살아나지 않음, A10). 그래서 stream마다 R*를 지키고 bytes는 합한다
- **지표:** 보낸 byte (raw 대비 %) at held-out recall R* (X41 방법). 시작 정책의 비용 = (정책의 byte) / (stream 기준의 byte). 범용성 = 신호 묶음에서 이 비의 **최악값**. 기존 X48 (설계 7종): page-local 1.20배 (기하평균, 최악 Noise+inj 1.85배), lookback L = 2 0.99배 (0.96–1.02) — 이 목적 함수의 언어 그대로다
- **실행 불가 신호:** 범용 1단이 적당한 byte로 R*에 닿지 못하는 신호 (BirdVox · NBM · 고래: 10배 예산에서 recall 0.2–0.7)는 'R*에 닿지 못함'으로 따로 보고하고, 보조 지표 (byte 예산 고정 시 recall)로만 비교한다. 지금까지 원고의 주 증거였던 flight call은 이 목적에서는 '어려운 신호' 칸이다
- **아키텍처와의 연결:** recall을 지키려면 page-local은 k를 낮춰야 하고 false alarm이 늘어 B가 커진다. 그 byte는 radio 에너지다. lookback L = 2의 비용은 질의당 L page 읽기다. 그러므로 node 에너지 = 읽기 (q + L page) + datapath + radio (B)의 합을 정책마다 비교한다

**19.11 신호 묶음의 구성: 동물 소리를 중심에 두지 않는다 (12/2 17:05, 정진님 "범용인데 동물 소리를 넣는 것은 좀 그렇지 않나").**
- **원칙:** 신호 묶음은 data를 구할 수 있는 순서가 아니라 **신호 종류 (modality) × event 모양** (event 길이 / page 길이, 밀도, SNR, 배경 변화 속도)으로 짠다. 범용성은 이 공간을 덮는 것으로 보인다
- **종류:** (1) 생체 전위 (ECG, EEG, 신경 spike), (2) 기계 진동 (가속도: 베어링 · 구조물 충격), (3) 지진 (field node), (4) 음향 (환경 소리 event). 동물 소리는 (4)의 한 칸 (야생 음향 감시는 battery 녹음기의 큰 응용이라 빼지는 않음)이고, 주 증거가 아니다
- **지금 실제 event (합성 주입이 아닌 것)의 증거 (정직하게):** ECG (조밀, page-local 손실 없음, X49), 지진 Ridgecrest (손실 −0.014, 작음, X43), 신경 spike (simulated 정답, 손실 없음, X49), 총성 (손실 없음, SM3). 손실이 크게 나는 실제 event는 지금까지 **동물 call뿐**이고, 나머지 손실 증거는 실제 배경 + 합성 주입 (X48 잡음+주입 1.85배)이다
- **그러므로 위험:** 동물 call을 빼면 'page-local은 안전하지 않다'의 실제 event 증거가 얇다. 동물이 아닌 실제 event data에서 원리가 손실을 예측하는 모양 (짧고 드물고 약한 event, 변하는 배경)을 최소 두 종류 찾아 시험해야 한다. 후보: 지진 소규모 event (연속 nodal data + 분석가 pick), EEG 간질파 (드물고 짧음, 전문가 annotation), 구조물 · 기계 충격 (가속도 + event label)
- **결과가 '대부분 안전'으로 나와도 주장은 선다:** 범용 칩은 어떤 신호가 올지 모르므로 최악값이 기준이다. 그때 주장은 'lookback L = 2는 질의당 2 page 읽기로 최악 손실을 막는 보험'이 되고, 보험료 (읽기 · 에너지)와 최악 이득을 정량으로 보인다. 그래도 정책 선택보다 on-device engine 자체 (flash에 묶인 처리, 같은 공정 core 대비 에너지; X103 · X105)가 논문의 중심이 된다

**19.12 read disturb (12/2 17:07, 정진님 "history 기반은 page를 더 읽으니 read disturb가 걱정").** 읽기는 같은 block의 다른 word line에 pass 전압을 걸어 조금씩 전하를 넣는다. block별 읽기 횟수가 한계 N_rd를 넘으면 bit 오류가 ECC 한계로 가고, controller는 block을 다시 쓴다 (read reclaim). N_rd 값은 문헌 · datasheet로 확인한 뒤에만 쓴다 (계획: W25N01GV datasheet, Cai et al. DSN 2015 등 PDF 원문).

정책별 flash 읽기 (4 KB 논리 page = chip page 2장; page buffer replay는 flash를 다시 읽지 않으므로 page-local의 3 pass도 읽기 1회):

| 정책 | 연속 질의 q page | 한 page 질의 | 비고 |
|---|---|---|---|
| page-local | q | 1 | |
| lookback, keep bit 경로 | q (L+1) | L + 1 | 모든 질의에서 (L+1)배 |
| lookback, slot (우리 구조) | q + L | L + 1 | 하룻밤 scan (q = 421,875)에서 추가 L / q ≈ 0 |
| 쓸 때 sketch | q | 1 | 추가 읽기 0, 대신 모든 쓰기에 비용 (X64b) |
| 마지막 질의 상태 저장 (후보) | q | 1 (이어지는 질의) | 같은 곳을 다시 묻는 질의에서 앞 page를 읽지 않음 |

- block 하나가 하루에 받는 읽기 = (하루 scan 수) × (block의 page 수) + (그 block을 맞힌 점 질의 수) × (질의당 읽기). 하루 scan은 에너지로 약 1회 (X95)라 scan 몫은 정책과 무관하다. 차이가 나는 곳은 **같은 구간을 반복해서 묻는 점 질의 (hot block)** 하나뿐이고, 거기서 slot · keep bit 모두 최대 (L+1)배 = 3배다
- 그러므로 read disturb는 (a) slot 구조가 keep bit보다 나은 또 하나의 이유 (연속 질의에서 (L+1)배 → +L), (b) 점 질의가 몰리는 경우 sketch · 상태 저장 정책을 고르는 이유가 된다. 범용 engine이 세 시작을 모두 지원하는 이유에 들어간다
- **할 일 (X108 분석, 계산 전에 규칙 고정):** 질의 혼합 (scan 1회 / 일 + 점 질의 N_p / 일, hot block 집중도)에서 block별 하루 읽기와 N_rd까지의 일수를 정책마다 계산

## 20. 정리: 펀치라인과 시스템 정의 (12/2 17:09, 19절 대화의 결론; 이 절이 원고의 기준이다)

**20.1 펀치라인**
- EN (원고): *Query the archive, not the stream: an on-device first-stage engine answers any later, reconfigured query over a multi-sensor flash log with the recall of a streaming detector, its processing hidden under the flash read and its reads bounded per query.*
- 한국어: 녹음 뒤에 설정을 바꿔 묻는 질의에, 여러 sensor가 함께 저장된 flash log 위에서, stream으로 돌린 검출기와 같은 recall로 답하는 on-device 1단 범용 engine. 처리는 flash 읽기 시간 아래에 숨고, 읽기는 질의당 상수다

**20.2 시스템 정의**

```
 sensors (S streams, mixed rates)
   |  write path: per-stream pages or block interleave; descriptor in NAND spare
   v
 SPI NAND log (append) ------------------------------+
   ^                                                 | page reads (q + L per query)
   | query (streams, interval, theta)                v
 host --BLE--> node MCU (index: time -> pages) --> read-path engine
   ^                                                 | page buffer -> stride replay -> FIR
   |                                                 | -> recursion lanes (channel x slot)
   |                                                 | -> compare -> candidate FIFO
   +---- candidates + raw windows W2 (bytes B) <-----+
 second stage (host): classify candidates
```

| 요소 | 정의 |
|---|---|
| node | battery, sensor S개 (rate가 다름), MCU, SPI NAND (4 KB 논리 page), BLE. raw는 radio로 보낼 수 없다 (하룻밤 raw 전송 = 하루 예산의 4배) |
| 쓰기 | stream별 page 또는 block 단위 interleave (19.8). 서술자 (stream / channel, stride, rate, 순번, 시각, 앞 page 주소)는 NAND spare 영역. 정보량은 두 layout이 같다 (19.9). 선택: 쓸 때 sketch |
| 질의 | (stream 집합, 시각 구간, θ). θ = (FIR 계수 h, 검출기 종류 (running mean · STA/LTA), 시간 상수 T_b · T_s, threshold k). 녹음 뒤에 여러 번, 칩 설계 때 신호와 θ를 모른다 |
| engine | page를 한 번 읽어 buffer에 담고, 서술자대로 stride replay (channel 분리), FIR, channel × slot 재귀 상태, 비교, 후보 FIFO. 시작 정책: page-local · sketch 적재 · warm-up 유지 · slot lookback (L) |
| 출력 | 후보 (8 B) + 후보마다 raw 창 W2 → BLE → host의 2단이 판정 |
| 목적 | stream마다 recall ≥ R* (0.95)을 지키며 보내는 byte B 최소 (19.10). false alarm은 byte 비용으로만 |
| 비용 | node 에너지 = 읽기 (q + L page) + datapath + radio (B). block별 읽기 수 (read disturb, 19.12) |

**20.3 요구 조건 (R1–R8)**
R1 질의 때 설정. R2 같은 page는 어떤 질의에서도 같은 답. R3 질의당 읽기 q + c. R4 적응형 재귀 검출기. R5 처리 ≤ flash 읽기. R6 stream 검출기와 같은 recall (연속 구간 안에서; 끊긴 곳에서는 기준도 다시 시작). **R7 신호 · layout 무관** (같은 칩이 어떤 sensor 조합에도). **R8 읽기 수 제한** (에너지 · read disturb: hot block에서도 질의당 상수).

**20.4 주장 (기여 셋)과 증거 상태**

| # | 주장 | 있는 증거 | 할 일 |
|---|---|---|---|
| C1 | 문제와 귀결: R1–R8에서 남는 설계 변수는 재귀의 시작이고, page 자신의 통계로 시작하면 신호에 따라 recall을 잃으며 어느 신호에서 잃을지 미리 알 수 없다 → 범용 engine은 외생적 시작을 기본으로 가져야 한다 | X48 (설계 7종, page-local byte 1.20배, 최악 1.85배), 동물 call (BirdVox, NBM, 고래 20 unit), X66 기전, 예측 실패 (X70, X75) | **동물이 아닌 실제 event 두 종류 이상** (19.11), 신호 묶음 최악값 표 (E-C) |
| C2 | 구조: layout을 아는 read-path engine. slot lookback으로 읽기 q + L (keep bit의 q(L+1) 대신), 처리는 flash 읽기 아래, 한 datapath가 검출기 종류 · 시작 정책 · layout을 질의 때 고름 | RTL · board bit-exact, slot 면적 (X85, X73), sky130 P&R (X89, X90), STA/LTA lane (X92–X96) | **X103 clock gating** (진행 중), **X105 같은 공정 RV32IM core 기준선**, interleave (stride replay, channel 상태) RTL |
| C3 | 평가: 같은 공정 core 대비 질의당 에너지 · 지연, 신호 묶음의 recall 제약 byte, 읽기 · read disturb, layout trade-off | X64 · X64b · X95 (추정 model) | X105, X107 (layout), X108 (read disturb), N_rd 출처 |

**20.5 하지 않을 주장:** 'page-local은 항상 실패' (신호 의존), 'lookback이 sketch보다 항상 낫다' (X100c), 손실이 나는 조건의 예측, 실제 NAND · silicon 측정 (없음, 추정으로 명시).

## 21. A1 리뷰 (펀치라인 · 시스템만, 12/2 17:14) 뒤의 보완 (`tmp/me/paper/1202-rev-A1-punchline.md`)

**판정:** TVLSI / TCAS-I reject 40 / major 40 / minor 15 / accept 5; IoT-J 25 / 45 / 25 / 5. 가장 약한 가정: "현장 사용자가 data를 회수하지 않고 느린 radio로 설정을 바꿔 여러 번 다시 묻는다".

**바로 고치는 것 (정의 수준, 이 절이 20절을 고친다):**
1. **목적 하나로:** 주 목적 = stream마다 recall ≥ R*에서 **node 에너지** 최소 (읽기 + datapath + radio). byte B는 radio 항으로 보고한다 (20.2의 '목적'과 '비용'을 합침)
2. **운영 손잡이는 label 없이:** 질의 때는 label이 없어 recall을 모르므로, 사용자는 **stream별 byte 예산** (또는 k)을 준다. recall ≥ R*는 평가 지표다 (held-out 보정 X41은 평가 도구)
3. **R6에 허용 오차:** 'stream 검출기와 같은 recall'을 '같은 recall 제약에서 byte 비 1 ± δ' (δ는 미리 정함, 예 0.05)와 '결정 일치율'로. 연속 구간 안에서만
4. **R2는 engine 설정 (m, s)마다:** m < L + 1이면 warm-up이 L … L + s − 1로 바뀐다 → (m, s)를 θ에 넣는다. slot schedule이 모든 (L, m, s)에서 R2를 지킨다는 증명과 읽기 · 면적 · warm-up의 닫힌 식을 원고에 넣는다
5. **R8은 요구에서 내린다:** read disturb는 질의당 읽기가 아니라 block별 누적 읽기 (질의 빈도 · hot spot)의 문제다. X108 분석 (출처 있는 N_rd)에서 실제로 묶이면 그때 쓴다
6. **R7은 '검출기 class 안에서 신호 · stream 무관'으로 좁힌다:** class = 1차 재귀 상태 검출기 (16절). R*에 닿지 못하는 신호는 주 표에 '실행 불가'로 같이 싣는다
7. **multi-sensor는 지금 되는 범위로:** stream별 page + 공용 log + spare 서술자 (19.7)는 지금 engine으로 된다 (firmware가 논리적 앞 page를 넣음). interleave (stride replay, channel × slot 상태)는 만들고 평가하기 전까지 주장하지 않는다
8. **R4 (재귀 검출기)를 결과로 정당화하고 유한 창 검출기를 기준선으로:** L page 길이의 boxcar 장기 평균 (running sum)은 R2 · R3 · R6를 구성상 정확히 지킨다. 비교 축: 같은 recall 제약의 byte, 읽기 (둘 다 q + L), 상태 기억 (재귀: register 하나 / boxcar: 창 sample 전부 = L page의 SRAM과 빠져나가는 sample 읽기). 현장 표준 (재귀 STA/LTA, EMA)이 재귀라는 점도 근거
9. **빠진 요구를 적는다:** 질의 중 녹음 계속 (NAND busy, buffer 압력), 앞 page 사슬의 전원 차단 · bad block 일관성, ECC를 켰을 때 spare 사용자 byte, 질의당 지연 목표, W2를 θ에, 여러 stream 질의에서 R3가 stream별인지

**새 측정 · 분석 (우선순위):**
- P1 **시나리오와 Amdahl:** 배치 class를 숫자로 (link 종류 · 속도, 방문 간격, archive 크기, 하루 질의 수, 누가 어떻게 손잡이를 정하나) + 하루 node 에너지 분해 (센싱, ADC, 쓰기, 읽기, 계산, radio, sleep)를 firmware 대 engine으로, battery 수명이 의미 있게 바뀌는 질의 빈도
- P2 **기준선:** 같은 공정 core (X105), DSP MCU (M4F CMSIS-DSP bound), keep-bit · page-local hardware (우리 engine mode), **유한 창 검출기** (software 정확도 + hardware 비용 추정)
- P3 동물이 아닌 실제 event 두 종류 이상 (agent 탐색 중)
- P4 X103 clock gating, 실제 query trace activity의 sky130 전력
- P5 측정 에너지: board + 실제 SPI NAND + 전류 측정은 장비 (NAND, 전류계)가 필요 → 정진님 결정

**펀치라인 v2 (A1 대안 1을 바탕으로):** *Re-running an adaptive first-stage detector over a sensor flash log with query-time parameters loses recall unpredictably unless its recursion is warmed up on earlier pages; a staggered-slot read-path engine supplies that warm-up for L extra page reads per query instead of L per page, keeps per-page processing under the flash read, and returns query-shape-invariant, bit-exact answers.* (같은 공정 기준선 대비 측정 배수가 나오면 끝에 붙인다)

**venue:** 리뷰는 시스템 framing이 IoT-J에 더 맞는다고 봤다 (reject 25 대 40). 아키텍처 (TVLSI)로 가려면 P2의 강한 기준선과 slot schedule의 형식적 성질이 필요하다. 시나리오 (P1)가 두 venue 모두에서 1순위다.

**21.1 기준 배치 결정 (12/2 17:16, 정진님 선택): 원격 field node.** LoRa 또는 위성 link만 닿고 회수 비용이 큰 node (화산 · 빙하 · 구조물 · 야생 감시)로, 지진 · 진동 · 음향을 여러 sensor로 함께 기록한다. 근거로 쓸 숫자 (출처 확인 뒤 원고에): LoRa SF7 약 5.5 kbit/s에 EU 1 % duty cycle이면 평균 약 55 bit/s → 4 KB page 하나에 11.3분 이상 (X64 출처). 그러면 24 kHz audio (384 kbit/s)는 물론 3축 100 Hz 가속도 (4.8 kbit/s)도 raw로 못 보낸다 → A1의 "ECG · 가속도는 raw로 싸게 보낸다"는 BLE에서만 맞고 이 배치에서는 틀린다. 선행 배치 (PDF 원문으로 확인할 것): 화산 감시 sensor network (Werner-Allen et al., OSDI 2006: 지진 · 음향 raw를 node flash에 저장하고 event 구간을 base station이 가져옴), Lance (SenSys 2008: node가 flash의 raw 요약을 보내고 base station이 가져올 구간을 정함). P1 작업: 배치 class 표 (link 속도 · duty cycle, 방문 간격, archive 크기, 하루 질의 수, 손잡이를 정하는 방법) + 하루 node 에너지 분해.

## 22. 실행 가능성 점검: 이 문제 정의는 서는가 (12/2 17:30, 정진님 "가능성 있는 문제 정의인가?")

**문제 자체는 선다.** 화산 감시 (OSDI 2006)가 직접 증거다: 배치 전에 고정한 EWMA 설정으로 검출이 약 1–5 %였고 "현장에서 바꿔 보지 못했다". raw를 flash에 두고 설정을 질의 때 정하면 이것을 고칠 수 있고, 그때 시작 상태 · 질의 일관성 · 읽기 수 문제가 생긴다.

**그러나 '전용 hardware가 필요하다'는 기준 배치에서 약하다 (추정, 표 I 값; 하루 예산 74 J, 하루 scan 1회).**

| stream | page / 일 | flash 읽기 | RV32IM firmware | Cortex-M4 bound | datapath sky130 (CG 없음) |
|---|---|---|---|---|---|
| 지진 3성분 100 Hz | 12,656 | 0.2–0.3 % | 1.2 % | 0.2–0.3 % | 0.2 % |
| 진동 3축 1 kHz | 126,562 | 1.7–2.8 % | 12.4 % | 1.6–2.5 % | 1.7–2.0 % |
| 음향 24 kHz, 밤 10 h | 421,875 | 5.5–9.3 % | 41.4 % | 5.4–8.4 % | 5.8–6.7 % |

- 최적화 MCU 대비 hardware가 아낄 수 있는 것은 scan 1회당 하루 예산의 최대 약 5–8 % (음향)이고, 지진 · 진동에서는 1–2 % 이하다
- **LoRa link 한계:** EU 1 % duty cycle이면 하루 약 577 KB, 그 에너지 (17.5 µJ/bit)는 83 J로 하루 예산보다 크다. 예산 20 %면 하루 약 103 KB. 그러므로 후보마다 raw 창 W2를 보내는 출력 (recall 0.95에서 raw의 5–45 %, X48)은 이 배치에 맞지 않는다 → 출력은 **event 목록 (8 B/개)**, raw 창은 host가 고른 소수만 따로 가져온다 (화산 감시의 Fetch와 같음)
- 이 배치에서 node 에너지를 정하는 것은 radio이고, 1단의 일은 **후보 수 (false alarm)를 줄이는 것** (= recall 제약 byte)이다. 계산 에너지는 부차적이다

**귀결 (선택지):**
1. **문제 · 방법 중심으로 (IoT-J / 시스템):** 기여 = 질의 때 설정한 적응형 1단을 page log 위에서 질의 모양과 무관하게, 제한된 읽기로, stream 수준 recall로 돌리는 방법 (시작 정책, slot schedule, layout). firmware · hardware 어느 쪽으로도 구현되고, hardware는 flash에 묶인 구현의 한 예와 그 비용으로 보인다
2. **hardware가 필요한 영역을 찾아 좁힌다 (TVLSI / 아키텍처):** 고속 stream (kHz 이상) × 큰 archive × 하루 여러 번 재질의 × 지연 요구 (세션)가 겹치는 경우. 이 영역이 실제 배치에 있는지가 근거가 된다
3. **둘을 합쳐:** 주장은 1, hardware는 2의 영역에서 측정 (X103, X105)으로 보완

**22.1 결정 (12/2 17:35, 정진님 "추천대로"): 선택지 3.** 주장은 문제 · 방법 (질의 때 설정한 적응형 1단을 page log 위에서: 시작 정책, slot schedule, layout, 질의 모양 무관, 읽기 제한, stream 수준 recall)이고 firmware · hardware 어느 쪽으로도 구현된다. hardware (X103 clock gating, X105 같은 공정 core)는 고속 stream × 큰 archive × 재질의 × 지연 요구 영역에서의 보완 측정으로 보인다. venue 1순위 IoT-J.
- **출력 정의 수정 (19.10 · 20.2를 고침):** 1단 출력 = event 목록 (후보당 8 B). raw 창은 host가 고른 소수만 따로 가져온다 (Fetch). 목적 = stream마다 recall ≥ R*에서 **후보 수 (= 목록 byte)** 최소, node 에너지는 radio (목록 + 가져온 창) + 읽기 + 계산
- **할 일 순서:** (1) 신호 묶음 평가를 이 목적으로 (동물 외 실제 event 포함; 후보 수 at recall 0.95, 최악값), (2) 유한 창 검출기 기준선, (3) slot schedule의 R2 증명과 닫힌 식, (4) 배치 class 표 · 하루 에너지 분해 (radio 포함), (5) X103 · X105 (영역 분석에 넣음)

## 23. slot schedule의 성질: 질의 모양 무관 (R2) 증명과 닫힌 식 (12/2 17:40, A1 리뷰 우려 2 · 정의 4; 정의는 SPEC 02 3.6.4)

**기호.** P = page당 sample 수 (2,048). L = lookback page 수 (L ≥ 1). m = state slot 수 (m ≥ 2). s = 시작 간격 = max(1, ⌈L / (m − 1)⌉). page 번호 k는 stream 안의 논리 번호 (19.7). c(k) = max(0, s ⌊(k − L) / s⌋) = page k의 답을 내는 run의 시작 page. W(k) = k − c(k) = warm-up page 수. slot(c) = (c / s) mod m = 시작 page c의 run이 쓰는 slot. 요청 = 연속 page a, a + 1, …, a + q − 1 (q ≥ 1).

**명제 S1 (질의 모양 무관).** 고정한 (L, m, s)에서 page k의 답 (event 목록)은 page c(k) … k의 sample과 page c(k) 앞 15 sample에만 의존하고, k를 포함하는 모든 요청에서 bit 단위로 같다.

증명.
1. c(k)는 k만의 함수다 (요청 시작 a와 무관). log 처음에서 잘리는 경우 (c(k) = 0)도 같다
2. 요청은 page c(a)부터 읽는다. c는 단조 비감소이므로 요청 안의 모든 k에서 c(a) ≤ c(k) ≤ k이고, run의 시작 page c(k)는 요청이 읽는 범위 안에 있다
3. filter: 16-tap FIR 출력은 현재와 앞 15 sample에만 의존한다. 그러므로 page c(a) 앞 15 sample (history)부터 이어 간 filter 출력은, page c(k) 앞 15 sample부터 시작한 filter 출력과 page c(k) 이후에서 같다
4. 재귀 상태: slot(c(k))는 page c(k)를 처리할 때 page c(k) 자신의 통계로 실리고, 그 뒤 page c(k) … k의 filter 출력으로만 갱신된다. 정수 (Q.16) 연산이므로 같은 입력에 같은 상태다
5. slot이 page k 전에 덮어쓰이지 않음: slot(c)를 다시 쓰는 다음 시작 page는 c + ms이고, run c가 답을 내는 마지막 page는 c + L + s − 1이다. c + L + s − 1 < c + ms ⇔ L − 1 < (m − 1) s. s ≥ L / (m − 1) > (L − 1) / (m − 1)이므로 성립한다
6. 그러므로 page k의 답은 (3)–(5)에 의해 page c(k) … k와 history로 정해지고, (1)에 의해 요청과 무관하다. ∎

**따름 (설정마다).** W(k)가 (m, s)에 따라 다르므로 다른 (m, s)의 답은 같지 않다. 그래서 (L, m, s)는 질의 설정 θ의 일부다 (A1 정의 4).

**닫힌 식 (요청 q page, 시작 a).**

| 양 | 식 | 기호 · 비고 |
|---|---|---|
| warm-up | W(k) ∈ [L, L + s − 1] | s = 1이면 정확히 L |
| flash 읽기 | q + W(a) + 1 ≤ q + L + s | +1은 page c(a) 앞 15 sample (history)을 위한 앞 page 읽기 |
| keep bit 경로 (비교) | q (L + 1) + q | page마다 L page를 다시 읽음 (+ page마다 history) |
| pass 수 | (q + W(a)) + 2 N_start | N_start = 읽은 page 중 s의 배수인 page 수 ≈ ⌈(q + W(a)) / s⌉; 시작 page만 통계 pass 2회 |
| 살아 있는 run 수 | ⌈(L + s) / s⌉ ≤ m | 단계 5와 같은 조건 |
| 상태 기억 | m × (재귀 상태 register) | running mean: (B, S) 2 × 32 bit; STA/LTA는 + 짧은 평균 |
| 시작 오차 수축 (명제 2) | ≤ (1 − 1/T_s)^{W P} | T_s = 가장 긴 시간 상수 [sample] |

**설계 공간.** m = L + 1 (s = 1)은 읽기 최소 (q + L + 1), m = 2 (s = L)는 slot 최소 (warm-up L … 2L − 1, 읽기 최대 q + 2L). 중간은 (m, s)로 고른다. 위 식은 firmware 구현에도 그대로 적용된다 (slot = 상태 변수 m벌).

## 24. 범용의 범위: domain 안의 범용 (12/2 17:50, 정진님 "느린 radio로 보낼 만한 범용 신호여야 한다, EEG는 다른 종류, 리뷰어 지적 기반으로, 모든 신호가 아니라 domain specific하게 묶인 범용 신호")

- **정의:** '1단 범용'은 모든 신호가 아니라 **기준 배치 (원격 field node, LoRa · 위성) 한 domain 안의 여러 sensor 신호에 대한 범용**이다. A1 리뷰의 R7 지적 ("검출기 class 안에서, 그리고 증거가 있는 범위에서만")과 같은 방향이다
- **domain = 원격 지구물리 · 구조 · 환경 감시 node** (화산 · 지진 · 구조물 · 야생 감시). 신호 종류: (1) 지진 (geophone, 50–200 Hz; 국지 지진, 화산 LP · VT event), (2) 저주파 음향 · infrasound (화산 폭발), (3) 구조 · 지반 진동 (가속도, 수백 Hz–kHz), (4) 환경 음향 (mic, kHz; 야생 call, 총성 등). 화산 감시 OSDI 2006이 (1) + (2)를 한 node에 기록한 실례다
- **빠지는 것:** 생체 신호 (ECG, EEG, EMG)와 그 data (설계 7종의 ECG · EEG 계열, X49 ECG · spike)는 이 domain 밖이다. 원고에서는 주 증거에서 빼고, 필요하면 '다른 domain에서의 참고'로만 둔다. SM12 (EEG) 철회
- **동물 call의 위치:** 야생 음향 감시는 이 domain의 정식 응용이므로 (4)의 한 칸으로 남는다. 다만 (1)–(3)에서 실제 event 증거가 함께 있어야 범용이라고 말할 수 있다
- **지금 domain 안의 실제 event 증거:** 지진 Ridgecrest (손실 −0.014, 작음, X43), 음향 BirdVox · NBM (손실 −0.19 · −0.08), 고래 (해양 음향, −0.05 pooled), 총성 (손실 없음). 빈칸: **화산 지진 · infrasound, 구조 진동의 실제 event**
- **다음:** 화산 지진 (분석가 pick이 있는 연속 data: 예 AVO · PNSN 화산 관측망, FDSN 공개)과 구조 진동 실제 event data를 찾는다

## 25. 문제 정의 (SLO)와 시스템 정의 — **확정 (12/2 18:15, 정진님 확인; 25.7)** (초안 12/2 18:05; CLAUDE.md '논문 작업 규칙' 1단계; 확인 전에는 펀치라인을 고치지 않는다)

**25.1 사용자와 배치 class (원격 field node domain, 24절).** 공통: battery (+ 태양광) node, 여러 sensor, SPI NAND (1 Gbit, 4 KB 논리 page), 느린 link (LoRa 또는 위성 IoT). 기호: R_raw = 원시 data rate, B_link = link가 하루에 나를 수 있는 양.

| class | 예 | sensor · rate | R_raw | archive (1 Gbit) | 사용자 |
|---|---|---|---|---|---|
| C1 지구물리 | 화산 · 산사태 · 유발지진 임시 관측망 | 3성분 geophone 100 Hz + infrasound 100 Hz, 16 bit | 800 B/s = 69 MB/일 | 약 2일 | 관측소 분석가 |
| C2 구조 | 교량 · 사면 감시 | 3축 가속도 1 kHz | 6 KB/s = 518 MB/일 | 약 6시간 | 시설 운영자 |
| C3 환경 음향 | 야생 · 불법 벌목 · 총성 감시 | mic 24 kHz (밤 10 h) | 48 KB/s = 1.73 GB/밤 | 약 45분 (밤 하나에 2 GB 이상의 part 필요) | 생태 연구자 |

- **B_link:** LoRa SF7 (약 5.5 kbit/s)에 EU868 1 % duty cycle이면 하루 약 577 KB이고, 그 전송 에너지는 약 83 J로 하루 예산 74 J보다 크다. 예산의 20 %를 쓰면 하루 약 103 KB다 (22절). C1조차 하루 raw (69 MB)가 duty cycle 한도 (577 KB)의 약 120배, 에너지 20 % 한도 (103 KB)의 약 670배다 → **raw는 어떤 class에서도 보낼 수 없다**
- **(근거) 같은 구조의 실례:** 화산 감시 sensor network (OSDI 2006)는 지진 + infrasound를 100 Hz로 node flash에 쓰고, event가 나면 base station이 해당 구간을 가져갔다 (p.3). 하루 최대 "5 global event triggers an hour, each initiating a Fetch download cycle" (p.6), 가져오는 데 중앙값 186 s (p.8). 그리고 배치 전에 고정한 EWMA 설정 때문에 검출이 약 1–5 %였다 (p.7)

**25.2 질의.** 질의 = (stream 집합, 시각 구간, θ). θ = (FIR 계수, 검출기 종류, 시간 상수 T_b · T_s, threshold 또는 byte 예산, 시작 정책과 (L, m, s)). 질의는 두 종류다.
- Q-a **event 구간 질의:** 다른 node · 외부 정보 (지진 목록, 다른 station의 trigger)가 알려 준 시각의 짧은 구간 (분 단위)을 지금의 θ로 묻는다. 빈도: 하루 수 회 ~ 수십 회 (화산 감시: 시간당 최대 5회)
- Q-b **재질의:** 설정을 바꿔 (새 대역, 새 threshold, 다른 종 · event 종류) 지난 archive 전체 (하루 ~ 이틀)를 다시 scan한다. 빈도: 하루 1회 이하 (에너지로 묶임, X95)

**25.3 SLO (서비스가 지켜야 할 것).** 기호: R* = 목표 recall (0.95), δ = 허용 오차.
- S1 **정확도:** stream마다, 같은 θ로 stream 검출기를 돌렸을 때와 비교해, recall ≥ R*에서 보내는 후보 수가 (1 + δ)배 이하 (δ = 0.05). 연속 구간 안에서; 끊긴 곳에서는 기준도 다시 시작
- S2 **radio:** 출력 (event 목록 8 B/개 + 선택적으로 가져오는 raw 창)이 하루 B_link의 일부 (예: 20 %의 에너지 = 약 103 KB) 안
- S3 **에너지:** 질의 처리 (읽기 + 계산)가 하루 예산의 정해진 몫 안. Q-b 1회 + Q-a N_a회가 예산 10 % 이하 (N_a는 민감도 1–120)
- S4 **지연:** Q-a는 수 분 안 (화산 감시 Fetch 중앙값 186 s와 같은 급), Q-b는 다음 link 접속 전 (시간 단위). 지연은 field node에서 묶이는 조건이 아닐 수 있다 → 원고에 그대로 쓴다
- S5 **일관성:** 같은 page는 어떤 질의에서도 같은 답 (R2), host가 같은 θ로 재현 가능 (bit-exact)
- S6 **읽기:** 질의 하나의 읽기 ≤ q + c page (에너지 S3; block별 누적 읽기는 X108에서 확인)

**25.4 시스템 정의 (20절을 고침).**
- 쓰기: stream별 page (지금 engine으로 됨; interleave는 만들기 전까지 주장 안 함), spare 영역 서술자 (stream, 순번, 시각, rate, 앞 page 주소)
- engine: page를 한 번 읽어 buffer, FIR, 재귀 상태 slot m개, 비교, 후보 목록. 시작 정책: page-local, 쓸 때 sketch, warm-up 유지, slot lookback. 구현은 firmware 또는 hardware (22.1)
- 출력: event 목록 (후보당 8 B). raw 창은 host가 고른 후보만 따로 가져옴
- 범용 범위: 이 domain (C1–C3)의 신호, 1차 재귀 검출기 class (running mean, recursive STA/LTA)

**25.5 근거 상태.**

| 항목 | 상태 |
|---|---|
| raw 전송 불가 (C1–C3) | 계산 (LoRa duty cycle, X64 출처) |
| 고정 설정의 실패 · event 구간 가져오기 · 시간당 최대 5회 · 분 단위 지연 | 화산 감시 원문 (p.3, p.6, p.7, p.8) |
| 재질의 (Q-b) 빈도 | **가정** (실례 문헌 없음) → 하루 1회 이하로 두고 민감도 |
| δ = 0.05, R* = 0.95, 예산 몫 (20 %, 10 %) | **정의 (우리가 정함)** |

**25.6 정진님께 확인할 것.** (1) class: C1 (지구물리)을 주 배치로 하고 C2 · C3를 보조로 할지, 셋을 같은 무게로 할지. (2) SLO 값: R* = 0.95, δ = 0.05, 질의 처리 예산 10 %, 출력 예산 20 %. (3) 재질의 빈도는 문헌 근거가 없으므로 가정 + 민감도로 둘지.

**25.7 확정 (12/2 18:15, 정진님 답).** (1) **C1 (지구물리: 화산 · 산사태 geophone + infrasound 100 Hz)이 주 배치**, C2 (구조 진동) · C3 (환경 음향)는 보조. (2) SLO 값은 초안대로: R* = 0.95 (0.90 · 0.99는 민감도), δ = 0.05, 질의 처리 예산 10 %, 출력 radio 예산 20 %. (3) 재질의 (Q-b) 빈도는 **가정 (하루 1회 이하) + 민감도**로 두고, 가정임을 원고에 밝힌다. 이 절이 문제 · 시스템의 기준이며, 다음 단계는 펀치라인 (CLAUDE.md 규칙 2단계)이다.

## 26. 펀치라인과 논증 (12/2 18:20; 25절 확정 위에서, CLAUDE.md 규칙 2–3단계; 실험 전에 고정)

**26.1 펀치라인 (v3).**
- EN: *Re-run the trigger, not the deployment: a remote field node that keeps its raw log can answer later, re-parameterised trigger queries with the recall of a streaming trigger, provided each page's recursive state is warmed up on earlier pages; a staggered schedule does this for L extra page reads per query and gives every query that covers a page the same answer.*
- 한국어: 배치를 다시 하지 말고 trigger를 다시 돌려라. raw log를 가진 원격 field node는 나중에 설정을 바꾼 trigger 질의에 stream trigger와 같은 recall로 답할 수 있다. 단, 각 page의 재귀 상태를 앞 page에서 데워야 한다. 엇갈린 schedule은 이것을 질의당 L page 추가 읽기로 하고, 한 page를 포함하는 모든 질의에 같은 답을 준다

**26.2 논증 (요구 → 필연 → 명제 → 예측).**
1. (문제, 25.1–25.2) 고정 설정 trigger는 현장에서 실패한다 (화산 감시 1–5 %). raw는 link로 못 보낸다 (C1에서도 120–670배). 그러므로 설정은 질의 때 정하고 (R1), 답은 node에서 만든다
2. (SLO → 요구) S1 → R6 (stream trigger와 같은 recall, 허용 δ), S5 → R2 (질의 모양 무관), S3 · S6 → R3 (읽기 q + c), S2 → 출력 = event 목록
3. (필연 1) R2 + R3 → 답은 page 창 (page c(k) … k)의 함수 (3.1). 현장 표준 trigger는 재귀 (recursive STA/LTA, 두 EWMA의 비; 화산 감시도 그랬다)이므로 R1에서 그 상태를 쓸 때 저장할 수 없다 → **남는 설계 변수는 재귀의 시작이다**
4. (명제 A: 시작) page 자신의 통계로 시작하면 그 page의 event가 시작 통계에 들어가 threshold를 올린다 → recall 손실, 크기는 event 모양 (짧고 · 드물고 · 약하고 · 배경이 변함)에 달렸고 미리 정할 수 없다. 앞 page에서 시작하면 (lookback L) 오차가 (1 − 1/T_s)^{WP}로 줄어 stream trigger에 다가간다 (명제 2)
5. (명제 B: 유한 창 대안) 창이 L page 안인 유한 창 trigger는 구성상 정확하지만 창이 짧아 (≤ L P / 2) 같은 recall에 더 많은 후보를 낸다. 재귀는 짧은 warm-up과 O(1) 상태로 긴 기억을 갖는다
6. (명제 C: schedule) slot m개, 시작 간격 s의 엇갈린 schedule은 고정 (L, m, s)에서 R2를 지키고 (23절 S1 증명), 읽기 q + W + 1 (keep bit의 q(L + 2) 대신)이다
7. (구현) firmware와 hardware 모두로 된다. hardware는 처리를 flash 읽기 아래로 내리며, 그 에너지 · 지연 이득은 C3 같은 고속 영역에서만 의미가 있다 (22절) → 보완 측정

**26.3 예측과 확인 실험 (실험은 확인 · 증거 생산만).**

| 명제 | 예측 | 확인 | 상태 |
|---|---|---|---|
| A (C1 주 배치) | AVO 화산 VT (M < 0이 92 %, 짧고 드물고 약하고 배경이 4–12배 변함)에서 page-local − stream < 0 (구간 상한 < 0), lookback L = 2 − stream이 δ 안 | smoke → 확인 (AVO Iliamna → 다른 화산), 규칙 먼저 | 계획 |
| A (보조) | C3 음향에서 손실 (BirdVox, NBM: 이미 있음), C1 Ridgecrest (작음: −0.014, 이미 있음) | 기존 | 있음 |
| B | C1에서도 유한 창이 후보를 더 낸다 | AVO에 FW 추가 | 계획 (설계 신호에서는 X109: 1.67배) |
| C | bit-exact, 읽기 식 | RTL · board (기존), 23절 증명 | 있음 |
| 구현 | 같은 공정 core 대비 page당 에너지 (보완) | X103, X105 | 진행 중 |

**26.4 예측과 다르게 나오면 (규칙 5단계):** 예를 들어 AVO에서 손실이 없으면, 주장을 줄이지 말고 왜 없는지 (event가 강함, 배경이 page보다 느리게 변함 등)를 원리로 일반화해 '어떤 event 모양에서 시작이 중요한가'를 다시 세운다.

## 27. A2 리뷰 (SLO · 시스템 · 펀치라인 · 논증만, 12/2 18:35) — 인용 정정과 남은 문제 (`tmp/me/paper/1202-rev-A2-slo.md`)

**판정:** IoT-J reject 25 / major 50 / minor 20 / accept 5 (위험 1 · 3을 고치면 reject 약 15 %); TVLSI 60 / 30 / 8 / 2 → TVLSI는 접고 IoT-J.

**화산 감시 인용 정정 (원문 대조로 확인함; 21.1, 22, 25.1, 26.2와 `1202-deployment-evidence.md`의 해당 문장을 이 절이 고친다):**
- '1–5 %'는 network 전체 값이다 (30 % node quorum, 정지 시간, Fetch 중 sampling 중단 포함). **같은 설정으로 broadband data에 다시 돌린 값은 589개 중 101개 (약 17 %)** (p.7). 검출기 설정의 몫은 이 17 %로 인용한다
- "We did not experiment with modifying them in the field"는 '바꿔 보지 않았다'이지 '못 했다'가 아니다. 그들은 command로 "set various software parameters"와 Deluge 무선 재programming을 할 수 있었다 (p.3) → '설정을 바꿀 수 없었다'는 쓰지 않는다. 남는 사실: 설정은 배치 전에 정했고, 지난 data에 새 설정을 적용할 방법 (20분 circular buffer)이 없었다
- 시간당 trigger: '하루 최대 5회'가 아니라 **"up to 5 global event triggers an hour"** (p.6)
- 장비 차이: link는 FreeWave modem과 802.15.4 multi-hop (약 100 kbit/s 이하)로 LoRa가 아니고, 전원은 D-cell 2개로 약 1주 (p.3), flash는 1 MB (약 20분, p.4). 즉 화산 감시는 'trigger 후 가져오기' 구조의 근거이지 C1 (LoRa, 며칠 archive, 74 J/일)의 근거가 아니다

**남은 문제 (정의 수준; 규칙상 확인 실험 전에 풀어야 한다):**
1. **C1 배치의 실재성:** 임시 지구물리 관측은 보통 (a) 독립 기록 후 회수 (수십 GB) 또는 (b) 위험 감시면 연속 telemetry다. LoRa · 위성 IoT는 시제품과 상태 message용이 대부분이라는 지적. 리뷰어가 인정한 경우: **telemetry가 없는 위험 지역에서 방문 전 지난 며칠의 소규모 event 빈도를 알아야 할 때**. → 실제 LoRa · 저속 link 지구물리 배치 문헌으로 근거를 찾거나, 문제를 그 경우로 좁혀야 한다
2. **빠진 기준선: 연속 warm-up** (상태 하나를 질의 시작 L page 앞에서 시작해 질의 끝까지): 읽기 q + L + 1로 S1 · S3를 만족하고 R2만 어긴다. 그러면 slot schedule의 가치는 R2 하나다 → R2를 어기면 사용자가 무엇을 잃는지 (질의 경계에 따라 결정이 바뀌는 비율과 그 결과)를 보여야 한다. page-local 시작은 지진학에서는 허수아비에 가깝다 (LTA를 먼저 데우는 것이 표준)
3. SLO가 해를 품고 있다: S6은 R3의 반복, S3는 C1에서 묶이지 않음 (22절: scan당 0.2–1.2 %), S4의 186 s는 100 kbit/s 원시 download 시간이라 LoRa 지연의 근거가 아님. 25.2의 'Q-b 빈도는 에너지로 묶임'은 C1에서 틀림
4. θ의 'byte 예산' 손잡이는 질의 단위 top-K가 되면 page 답이 다른 page에 의존해 R2를 깬다 → page 단위 예산이나 k로 정의해야 한다
5. 펀치라인: 'not the deployment'는 과장 (설정은 원격으로 바꿀 수 있었음), '같은 recall'은 δ 안, 'L extra reads'는 s = 1에서만 (일반 ≤ L + s), 필요한 L은 시간 상수에 따라 커짐 (T_s ln(1/ε) sample)

## 28. 연속 warm-up 기준선과 R2의 사용자 가치 (12/2 18:45, A2 위험 3, 정진님 "둘 다 진행"; 논증을 실험 전에 고정)

**28.1 기준선을 바로 세운다.**
- CW_L (연속 warm-up, 지진학의 표준 관행): 질의 [a, a + q)에 상태 하나를 page a − L에서 시작해 질의 끝까지 이어 간다. 읽기 q + L + 1, 상태 1벌. page k의 warm-up은 W_CW(k) = k − a + L이라 **질의 시작 a에 따라 달라진다**
- SS_{L,m,s} (엇갈린 schedule, 우리): W(k) ∈ [L, L + s − 1]이 k만의 함수 (23절). 읽기 q + W(a) + 1 ≤ q + L + s, 상태 m벌
- page-local (요청마다 reset; computational storage의 관행)은 '시작을 데우지 않으면 무엇을 잃는가'를 보이는 참고선으로만 둔다 (지진학에서는 허수아비라는 지적을 받아들임)
- 정확도에서 CW_L은 SS보다 나쁘지 않다 (W_CW ≥ L). 그러므로 **SS가 CW_L보다 더 주는 것은 R2 하나이고, 그 값은 상태 m − 1벌과 읽기 최대 s − 1 page다.** 논문은 이것을 그대로 쓴다

**28.2 L은 시간 상수에서 정한다 (A2 지적).** 명제 2에서 시작 오차가 (1 − 1/T_s)^{WP} ≈ e^{−WP/T_s}로 줄므로, 허용 상대 오차 ε에 필요한 warm-up은 W ≥ (T_s / P) ln(1/ε) page다. 기호: T_s = 가장 긴 시간 상수 [sample], P = page당 sample (2,048), ε = 남는 시작 오차의 비. 예: C1 100 Hz에서 T_s = 30 s (3,000 sample), ε = 0.05이면 W ≥ 4.4 page → L = 5. 그러므로 L은 θ에서 정해지는 값이고 (L = ⌈(T_s / P) ln(1/ε)⌉), 'L = 2'는 짧은 시간 상수에서만 맞다. (m, s)는 L에서 정한다 (23절)

**28.3 R2를 어기면 사용자가 무엇을 잃는가 (논증).**
1. **network 일치 판정:** 화산 감시의 global trigger는 여러 node의 event가 10 s 안에 정해진 비율 이상 겹칠 때 낸다 (p.3). 느린 link에서는 node마다 질의 시각 · 구간이 다르다. CW에서는 같은 event가 어떤 node에서는 질의 구간 앞쪽 (W 작음)이라 빠지고 다른 질의에서는 잡혀, **같은 data에서 network trigger의 수가 질의 계획에 따라 바뀐다**
2. **cache와 증분 질의:** R2가 있으면 host는 page 답을 한 번 받아 고정값으로 저장하고, 다음 질의는 새 page만 묻는다 (읽기 · radio 절약). R2가 없으면 겹치는 구간을 다시 물을 때 event가 생겼다 사라지고, 일관된 목록을 원하면 구간 전체를 다시 읽어야 한다
3. **감사 · 재현:** host가 node 출력을 page 단위로 다시 계산해 검증할 때 (bit-exact) 질의 이력 없이 page와 θ만으로 된다
- CW의 불일치는 W가 커지면 줄어든다 (X6b: D2 T_s = 512에서 w = 2이면 100 %, D3 lta = 4,096에서 97.8 % 일치). 그러므로 **R2의 값은 '근사 일치를 정확한 일치로 바꾸는 것'**이고, 그 크기는 T_s / (L P)에 따라 다르다. 정확한 일치는 cache 무효화와 감사에서는 '드물게 틀림'과 질적으로 다르다

**28.4 예측과 확인 (실험 전 고정, 규칙은 SPEC에 따로 등록).**
- E1 (불일치율): CW_L에서 같은 page의 event 결정이 질의 시작에 따라 달라지는 page 비율 — T_s / (L P)가 클수록 커지고, SS는 0 (구성상). 설계 신호와 C1 (AVO)에서
- E2 (network trigger): AVO 여러 station의 event 목록을 node마다 무작위 질의 구간으로 얻어 coincidence trigger를 세면, CW에서는 질의 계획에 따라 global trigger 수가 달라지고 SS에서는 같다
- E3 (정확도): S1 (후보 수 1 + δ 안) — SS와 CW_L 모두, L = ⌈(T_s / P) ln(1/ε)⌉에서

**28.5 펀치라인 v4 (A2 제안을 바탕으로, 28.1–28.3에 맞춤).** *Re-trigger the archive before retrieval: a telemetry-poor seismic node can answer re-parameterised STA/LTA queries over its flash log with a candidate list within δ of a streaming trigger at equal recall, provided each page's recursive state is warmed up over about T_s ln(1/ε) preceding samples; a staggered m-slot schedule does this for at most L + s extra page reads per query and, unlike a continuous warm-up, makes every page's answer independent of how the query is cut.* (29.1에 따라 'a telemetry-poor geophysical node'로 확정: 해양 float · 해저 · 극지 station, Iridium · 음향 modem; 'STA/LTA queries'는 'recursive trigger queries'로 — running mean과 recursive STA/LTA를 모두 덮음)

## 29. C1 배치의 근거 (12/2 19:00, A2 위험 1에 대한 문헌 탐색 결과, `tmp/me/paper/1202-telemetry-poor-evidence.md`; 핵심 인용 3개는 원문으로 다시 확인함)

**찾은 것: 'raw는 node에 다 두고, 느린 link로는 trigger된 것 · 요약만 보내고, 회수는 드물거나 없음'인 지구물리 배치는 실재한다.** 다만 link는 LoRa가 아니라 Iridium · 수중 음향 modem이다.
- **MERMAID (해양 지진 float, 40 Hz):** 1년 buffer에 연속 기록, Iridium으로 trigger된 240 s 구간만 보냄. 회수된 float의 buffer에서 찾은 지진 213개 중 **"Only 10 of those had already been transmitted"** (Pipatprathanporn & Simons 2022, GJI). 원격으로 trigger 문턱을 바꾸고 buffer의 지난 구간을 요청할 수 있음: "the ability exists to request data from the buffer for up to 1 yr prior (which we have done with success)" (Simon et al. 2022, GJI)
- **NOAA DART II (해저 압력, 쓰나미):** 15 s raw를 flash에, 15분 평균만 600 baud 음향 modem + Iridium으로. 명령 "Download one hour of high frequency data", "Change tsunami detection threshold (30 to 90 mm range)" (Meinig et al. 2005). 해저 장치 회수는 4년 이상 간격
- **극지 지진 (PASSCAL, GLISN):** Iridium으로는 상태 정보 · 1 sps만, 전체 data는 12–14개월마다 방문 때 회수
- **빈칸 (우리 기여의 자리):** 어느 시스템도 **저장된 지난 raw에 새 설정으로 검출을 다시 돌리지 않는다.** 바꾼 설정은 이후 data에만 적용되고, 지난 data는 raw 구간으로 가져온다 (Iridium 비용: MERMAID float당 월 약 75달러)

**정의 수정 제안 (정진님 확인 필요; 25.1을 고친다):** C1 = **telemetry가 빈약한 지구물리 관측 node** (해양 지진 float, 해저 관측, 극지 · 빙상 지진). link = Iridium SBD/RUDICS (상태 약 360 B/일, 연속 최대 약 20 MB/일) 또는 수중 음향 modem. LoRa는 근거가 없으므로 '같은 구조의 육상 저가 node'라는 가정으로만 둔다. 문제의 동기: on-node trigger가 놓친 event (MERMAID 95 %)를 회수 전에, raw를 보내지 않고, 새 설정으로 찾는다.

**29.1 확정 (12/2 19:05, 정진님 "수정"): C1 = telemetry가 빈약한 지구물리 관측 node** (해양 지진 float · 해저 관측 · 극지 · 빙상 지진; Iridium SBD/RUDICS 또는 수중 음향 modem). LoRa는 '같은 구조의 육상 저가 node' 가정으로만. 25절의 숫자를 이 배치로 바꾼다:

| 항목 | 값 (근거) |
|---|---|
| sensor · rate | 수중 청음기 · 지진계 20–100 Hz (MERMAID 40 Hz 기록, 20 Hz로 처리) |
| archive | 1년 buffer (MERMAID), 극지 station 12–14개월 media |
| link | Iridium: 상태 정보 약 360 B/일 (SBD), 연속 최대 약 20 MB/일 (RUDICS, 비쌈); 수중 음향 modem 600 baud (DART) |
| 접속 간격 | float는 수면 상승 때 (주 단위), DART 6시간 |
| 지금의 관행 | on-node trigger 구간만 전송 (MERMAID: buffer 지진 213개 중 10개 전송), 원격으로 문턱 변경 · 지난 구간 raw 요청 |

- Q-a (event 구간 질의) = 지금 관행의 'buffer 구간 요청'을 raw 대신 event 목록으로. Q-b (재질의) = 바꾼 문턱 · 대역으로 지난 buffer를 다시 검출 (지금은 할 수 없음)
- S4 (지연)는 접속 간격 (주 단위)에 묶이므로 처리 지연은 묶이지 않는다. S2 (radio)는 Iridium 비용 · 용량이 묶는다 → 출력은 event 목록
- **펀치라인 v4의 배치 표현 확정:** "a telemetry-poor geophysical node" (해양 float · 해저 · 극지 station)
- **확인 실험 data 후보 (규칙 전):** MERMAID buffer data (공개 여부 확인 필요; 회수 float의 1년 buffer와 catalog 대조 213개가 있으면 C1 실제 event 시험에 가장 맞음), 없으면 AVO 화산 VT (육상, 태양광 + battery station)

## 30. 예측 실패의 해석: E1b (X111 첫 실행, 12/2 19:10; CLAUDE.md 규칙 5단계 — 주장을 결과에 맞추지 않고 원리를 고친다)

**사실:** L = L* = ⌈(T_s / P) ln(1/ε)⌉ (ε = 0.05)까지 데워도, Ridgecrest에서 page event 집합이 질의 시작에 따라 달라지는 page가 T_s = 8,192에서 36–41 %였다 (예측 ≤ 2 %). L = 2에서는 77–84 %.

**근본 원인 (28.2의 틀린 가정):** 28.2는 '상태 오차가 ε 이하이면 결정도 거의 같다'고 가정했다. 그러나 결정의 일치는 상태 오차가 아니라 **결정 여유 (margin)의 분포**에 달렸다. 기호: m = z − k (검출 통계 z와 threshold k의 차), f_m(0) = m이 0 근처에 있을 확률 밀도, Δz = 시작 차이로 생긴 z의 변화 (scale의 상대 오차 ε_s일 때 |Δz| ≈ |z| ε_s ≈ k ε_s). 그러면
- event 하나의 결정이 뒤집힐 확률 ≈ f_m(0) × k × ε_s (여유가 Δz보다 작은 event만 뒤집힌다)
- event의 시작 · 끝 sample은 threshold를 지나는 시각이라 Δz가 0이 아니면 거의 언제나 움직인다 → '집합이 조금이라도 다름' (E1 지표)은 ε_s > 0이면 page에 event가 있는 한 높게 나온다
- ε_s는 W에 대해 지수로만 줄어들 (e^{−WP/T_s}) 뿐 0이 되지 않는다

**일반화한 원리:** *재귀 검출기의 page 답은 유한한 warm-up으로 근사할 수는 있어도 같게 만들 수는 없다. 근사의 질은 결정 여유 분포와 남은 상태 오차의 곱으로 정해지고, threshold 근처 event가 많고 (낮은 k, 조밀한 여진) 시간 상수가 길수록 나쁘다. 정확히 같은 답 (R2)은 warm-up 양이 아니라 시작 위치를 page의 고정 함수로 정하는 것으로만 얻는다.* (이것이 23절 schedule의 존재 이유를 오히려 강하게 한다; 다만 실패한 것은 우리 예측식이므로 원고에는 E1b 실패를 그대로 쓴다)

**새 예측 (E1c, 계산 전에 적음):** E1의 불일치 대부분은 event 경계 sample의 흔들림이고, 한쪽에만 있는 event (±1 s) 비율은 E1보다 훨씬 작다 (L = L*에서 < 10 %). E1c가 크면 (≥ 10 %) 여유 분포가 실제로 넓게 0 근처에 몰려 있다는 뜻이므로, 그때는 '근사 일치'조차 사용자 수준에서 성립하지 않는다고 쓴다.

## 31. SLO 정리 (12/2 19:55, A2 지적 3 · 4; 25.3을 고친다)

- **S6 삭제:** '질의당 읽기 q + c'는 요구 R3의 반복이다. 읽기 수는 SLO가 아니라 비용 (에너지)의 한 항으로 보고한다
- **S3 (에너지)는 C1에서 묶이지 않는다고 그대로 쓴다:** 100 Hz 이하 stream은 하루 archive scan이 하루 예산의 0.2–1.2 % (22절). C1에서 묶이는 자원은 **radio (Iridium 비용 · 용량, S2)** 와 **정확도 · 일관성 (S1, S5)** 이다. S3는 C3 (고속 음향) 같은 보조 배치에서만 묶인다
- **S4 (지연)도 C1에서 묶이지 않는다:** 접속 간격 (주 단위)이 지배한다. 186 s (화산 감시 Fetch)는 C1 지연의 근거로 쓰지 않는다
- **θ의 '예산' 손잡이 정의:** 질의 단위 top-K처럼 page 답이 다른 page에 의존하는 방식은 R2를 깨므로 쓰지 않는다. θ의 threshold는 **page와 무관한 k**이고, 사용자가 byte 예산을 주면 host가 앞서 받은 답 (또는 보정 구간)으로 k를 정해 보낸다
- **Q-b (재질의) 빈도:** 에너지가 아니라 radio 예산과 사용자 판단이 정한다 (25.2의 '에너지로 묶임'을 고친다). 빈도는 가정 (하루 1회 이하) + 민감도 (25.7)

## 32. SM13 (AVO) 실행 불가의 해석 (12/2 20:45, 규칙 5단계)

- **사실:** AVO Iliamna VT에서 단일 station의 진폭 1단은 stream 기준조차 recall 0.08 (10× 예산)이었다. 시각 정렬은 맞았다 (큰 지진은 뚜렷이 보임)
- **근본 원인:** (1) catalog 정답은 network (여러 station)로 만든 것이라 단일 channel에서 잡음 아래에 있는 event를 포함한다 (M < 0이 92 %, station peak SNR 중앙값 약 3.9). (2) 정수화 이득이 큰 순간 신호에 맞춰져 noise가 약 4 count였다
- **일반화한 원리:** *1단의 일은 그 channel에서 검출 가능한 event를 놓치지 않는 것이다. 그러므로 recall은 channel별 검출 가능 event (data만으로 정한 SNR 기준 이상)에 대해 정의한다. network 수준의 event 목록은 1단 출력을 여러 node에서 맞춰 보는 2단 (coincidence)의 몫이다 — 바로 X111 E2의 network trigger가 그 2단이고, 거기서 R2가 필요하다.* 또한 1단 앞의 정수화는 noise가 충분한 bit를 갖도록 이득을 맞춰야 한다 (C1 node의 24-bit ADC를 16-bit로 저장할 때의 설계 조건)
- **수정:** SM13b (정답 = station SNR ≥ 5인 event, X29a 이득). 결과가 다시 실행 불가면 확인 data를 SNR이 높은 Mount St. Helens로 바꾼다

## 33. SM13c (AVO, 일치 창 보정 뒤): 실행 가능, S1 만족, page-local 손실 없음 → NO-GO (12/2 21:05)

- **결과 (smoke, 탐색):** recall 0.95에 닿는다 (byte가 매우 큼: 7일에 11.6만–213만 byte). G_{L*} / stream = 0.933 (S1 만족), G2 0.936, **page-local 0.979 (손실 없음)**, 유한 창 1.029. 10× 예산 recall은 모두 0.13 근처
- **예측 (손실) 실패의 해석 (규칙 5단계):** AVO VT는 station에서 약하고 (SNR 5–100, 다수가 5–10) 바람 · 빙하 배경이 page 통계를 지배한다. event가 page 통계에 차지하는 몫이 작아 자기 가림이 작다. recall 0.95를 지키는 운영점은 threshold가 낮아 byte를 false alarm이 정하므로, 시작 통계의 작은 부풀림은 차이를 내지 못한다. → 원리 정교화: *page-local 손실은 'event가 page 통계에서 차지하는 몫 × 운영점의 threshold 민감도'에 비례한다. 배경이 지배하는 약한 event에서는 작고, 배경 위로 뚜렷한 짧은 event (flight call, 고래 call, 합성 주입)에서 크다*
- **논문에 주는 의미 (정직하게):** C1 지진 data (AVO, Ridgecrest −0.014)에서는 page-local도 S1을 거의 만족하고, page-local은 R2도 만족한다 (질의와 무관). 그러면 C1 지진만 보면 page-local이 읽기 0으로 충분하다. 우리 주장이 서는 근거는 둘이다: (1) **같은 node가 다른 event도 기록한다** — MERMAID 같은 해양 청음기는 지진 P와 함께 고래 call을 기록하고, 고래 call에서는 page-local이 손실을 냈다 (20 unit pooled −0.054, X77). 칩 설계 때 어떤 event를 물을지 모르므로 page-local을 안전하게 고를 수 없다. (2) C1에서는 읽기와 에너지가 묶이지 않으므로 (S3) warm-up L*의 추가 읽기는 사실상 공짜인 보험이다. 그리고 warm-up을 한다면 연속 warm-up이 아니라 고정 시작 (schedule)이어야 network trigger가 질의 계획과 무관하다 (X111 E2)
- **다음:** 확인 실험은 '손실 재현'이 아니라 위 (1)을 같은 배치 class에서 보이는 쪽으로 다시 세운다 — 같은 해양 청음기 data에서 지진 (손실 없음 예측)과 고래 call (손실 예측)을 함께 (MERMAID 공개 trigger 구간은 짧아 불가 → NOAA 해저 청음기 data에서 지진 · 고래 동시; 규칙 먼저)

## 34. 주장 수정: page-local 기본 + 조건부 고정 시작 warm-up (12/2 21:15, 정진님 "그러자"; 26 · 28절의 펀치라인과 논증을 이 절이 고친다)

**34.1 펀치라인 v5.**
- EN: *A telemetry-poor geophysical node can re-run recursive triggers over its flash log with new parameters before the data are ever retrieved. Restarting the recursion on every page from that page's own statistics costs no extra reads and gives every query the same answer, and it keeps the streaming trigger's recall when the queried events do not dominate their page; when they do, as for short loud calls on the same hydrophone, it loses recall, and a fixed-start warm-up restores it while keeping answers independent of the query cut, which a continuous warm-up does not.*
- 한국어: telemetry가 빈약한 지구물리 node는 회수 전에 flash log에 재귀 trigger를 새 설정으로 다시 돌릴 수 있다. page마다 그 page 통계로 다시 시작하면 (page-local) 추가 읽기가 없고 모든 질의에 같은 답을 주며, 묻는 event가 page 통계를 지배하지 않으면 stream trigger의 recall을 지킨다. 지배하면 (같은 청음기의 짧고 큰 call) recall을 잃고, 고정 시작 warm-up이 질의 경계와 무관한 답을 지키면서 recall을 되찾는다. 연속 warm-up은 그렇지 못하다

**34.2 논증 (요구 → 설계 → 명제 → 예측).**
1. 문제 · SLO · 배치는 25, 29.1, 31절 그대로 (C1 = telemetry 빈약 지구물리 node; S1 정확도, S2 radio, S5 일관성이 묶임)
2. R2 (S5) + R3 → 답은 page 창의 함수이고 남는 설계 변수는 재귀의 시작 (3.1–3.3)
3. **명제 P (page-local로 충분한 조건):** page-local 시작의 오차는 page 통계에 들어간 event의 몫에서만 온다. event 에너지가 page 통계에서 차지하는 몫 ρ_E가 작고 (배경 지배), 운영점의 threshold 민감도가 낮으면 손실은 0에 가깝다. 기호: ρ_E = (page 안 event 구간의 |y − b| 합) / (page 전체 |y − b| 합). (증거: AVO VT 0.98배, Ridgecrest −0.014; 반례: flight call, 고래 call, 합성 주입)
4. **명제 A' (조건부 warm-up):** ρ_E가 큰 event (짧고 크고 드문 call)에서는 page-local이 recall을 잃고, warm-up W ≥ (T_s / P) ln(1/ε)가 되찾는다 (명제 2)
5. **명제 C (고정 시작):** warm-up을 한다면 시작을 page 번호의 고정 함수로 (23절 schedule) 정해야 R2가 정확히 지켜진다. 연속 warm-up은 page 답과 network trigger가 질의 계획에 따라 바뀐다 (X111: page 36–84 %, network trigger 약 5 %)
6. **설계:** engine은 page-local과 고정 시작 warm-up을 모두 지원하고, 선택 (L, m, s; L = 0이면 page-local)은 θ의 일부다. 칩 설계 때는 어떤 event가 물어질지 모르므로 둘 다 필요하다. C1에서 warm-up의 추가 읽기는 예산에 묶이지 않는다 (S3)

**34.3 예측과 확인.**

| 명제 | 예측 | 확인 | 상태 |
|---|---|---|---|
| P | C1 지진에서 page-local ≈ stream | AVO (SM13c 0.98배, 탐색), Ridgecrest (X43 −0.014) | 있음 (탐색) |
| A' + P (같은 node) | **같은 해양 청음기 녹음에서 지진은 page-local ≈ stream, 고래 call은 page-local 손실 · warm-up 회복** | X112 (규칙 먼저) | 계획 |
| C | 연속 warm-up은 질의 계획에 의존, 고정 시작은 0 | X111 E2 지지 | 있음 |
| 비용 | page-local 추가 읽기 0, warm-up q + L + s | 23절 식, RTL | 있음 |

**34.4 '지진과 고래를 한 장비로 함께'는 실제 상황인가 (12/2 21:25, 정진님 질문; 원문 확인)**
- **예, 같은 자율 청음기가 둘을 함께 기록하고 둘 다 분석 대상이다.** NOAA/OSU 자율 수중 청음기 (AUH): "The AUH is portable and battery-powered … allowing accurate localization of acoustic events such as T-waves (tertiary waves) and whale calls", 같은 data에서 "magmatic activity at the Lucky Strike segment of the Mid-Atlantic Ridge in 2001 [1] and the discovery of endangered right whales on the Scotian Shelf … in 2005 [2]"; 그리고 "it is not real-time and requires routine cruises for servicing. As a result, opportunities are missed for observing seafloor eruptions or whale migration as they occur" (Matsumoto et al. 2006, IEEE OCEANS, p.1)
- MERMAID 지금 세대는 20 Hz 위를 걸러 "effectively avoids whale vocalizations—future versions … may well be designed to specifically capture those" (Pipatprathanporn & Simons 2022, p.2), 다음 sensor로 "high-frequency biological sounds (marine mammal vocalizations)" (Sukhovich et al. 2015, p.4) → 주 사례는 AUH로 하고 MERMAID는 같은 방향의 근거로만
- **그래서 이야기는 '지진을 하다가 고래로 바꿈'이 아니라 '한 번 배치한 청음기 archive를 두 사용자 (지진 · 생물음향)가 각자 다른 θ로 다시 묻는 것'이다.** 이것이 R1 (질의 때 설정)의 가장 직접적인 동기가 되고, 같은 node에서 page-local이 한 사용자에게는 충분하고 다른 사용자에게는 손실을 내는 상황이다 (명제 P와 A'를 한 node에서 동시에)

## 35. X112 결과의 해석 (12/3 01:40, CLAUDE.md 규칙 5단계)

**사실.** 같은 HARP 청음기의 새 file 8개에서: (E) 지진은 page-local이 stream과 같은 byte (0.984배)로 예측대로. (W) 고래 쪽은 포함 unit이 1개뿐이라 판정 안 함; 그 unit은 page-local −0.127, warm-up L = 2 −0.030 (회복 기준 −0.02를 조금 넘김). X75 (같은 deployment의 다른 file)와 합치면 HARP 고래 unit 3개 모두 page-local 손실 (−0.198, −0.112, −0.127), warm-up은 −0.019, −0.007, −0.030 (설명용, 판정 아님).

**근본 원인 1 (지진 쪽 판별력).** 청음기에서 catalog 지진은 SNR ≥ 5여도 대역 안 순간 잡음 (배 소음, 참고래 20 Hz call의 낮은 성분, 기계음)보다 약하다. recall 0.95는 raw의 5–47 %를 보내야 닿고, 10× 예산에서는 어떤 시작으로도 거의 못 잡는다 (0.006). 이 운영점은 threshold가 낮아 byte를 false alarm이 정하므로, 시작이 무엇이든 답이 거의 같다 (명제 P의 '운영점의 threshold 민감도가 낮음' 조건). 그러므로 E의 지지는 명제 P와 맞지만, '청음기 지진 사용자가 page-local로 잘 된다'는 강한 증거가 아니다. **원리:** 1단 검출의 시작 선택이 의미 있으려면 먼저 그 사용자의 event가 그 channel에서 예산 안에 검출 가능해야 한다 (32절 원리의 연장). 청음기 지진은 이 예산 (S2)에서 검출 가능하지 않다.

**근본 원인 2 (고래 쪽 실행 불가).** X75의 'unit 안 시간 절반 선택' 설계는 call이 시간에 몰리면 (CINMS-B_18n 148 / 11, DCPP-C_01n 60 / 4) 한 절반의 정답이 모자라 실행 불가가 된다. '예산 안 설정 없음'은 HARP blue D call이 10× 예산에서 어느 설정으로도 recall이 정의되지 않는 경우다 (X75에서도 HARP 2015 unit 5개 중 3개). **원리:** 시간에 몰린 event에는 시간 절반이 아니라 file (또는 날짜) 단위 held-out이 맞다.

**논문에 주는 의미 (주장은 바꾸지 않는다).**
- 명제 P의 증거는 지진계 (Ridgecrest, Iliamna)에서 온다. 청음기 지진은 'P와 모순 없음, 그러나 예산 안 검출 불가'로 정직하게 쓴다
- '같은 node 두 사용자'는 원문 (AUH)으로 동기를 세우고, data로는 '같은 HARP deployment에서 고래 call 3 unit 모두 page-local 손실, warm-up 0.03 안 회복' (설명) + '지진은 시작과 무관' (판별력 낮음)으로 쓴다. 확인 실험으로서의 W는 실행 불가였다고 쓴다
- 다음 확인을 한다면: 고래 쪽을 file 단위 held-out으로 다시 정의한 규칙 (새 규칙, 결과 전에 고정)과, 지진이 예산 안에 검출 가능한 해저 data (해저 지진계 OBS 또는 지진이 촘촘한 해저 화산 청음기)

**35.1 X112b (탐색, 12/3 02:15).** file 단위 held-out으로도 D2p ≥ 0.3인 file이 1개라 판정 안 함. 그러나 방향은 6 file 모두 같다: page-local < stream (−0.006 … −0.135), warm-up ≥ stream − 0.001. 크기는 그 file에서 call이 예산 안에 검출 가능한 정도 (D2p recall)와 함께 커진다 (D2p 0.54 → −0.067, 0.22 → −0.135, 0.02–0.12 → −0.03 이하). 이것은 명제 P의 원리 ('event 몫 × threshold 민감도')와, 검출 가능성이 먼저라는 35절 원리와 맞다. 원고에는 '확인 실험은 실행 불가, 방향은 일관 (탐색)'으로 쓴다.

## 36. A3 리뷰 (원고 전체, IoT-J, 12/3 03:30; `tmp/me/paper/1203-rev-A3-iotj.md`)

- **판정 (가상 리뷰어):** reject 50 / major 42 / minor 7 / accept 1. 숫자 지적은 결과 파일과 대조해 모두 맞았다 (L*에서 불일치 25 % RM · 36–41 % SL; SM15 기하평균 0.934 등)
- **바로 고친 것 (원고 50b3928):** write-time sketch를 세 번째 시작으로 되살림 ('시작이 유일한 자유도'는 틀림 — 16절과 같은 결론), 모든 비를 기하평균으로, 고래 행의 상태 표시 (X75 판정 안 함, X112 실행 불가, −0.030 기재), 묶음 검정은 탐색 표시, C1 지진에서 유한 창은 0.85–1.02배 (X109 결론은 설계 신호에 한정), epoch 정렬 창 (panes) 인용 — 고정 시작 schedule은 결합 연산이 없는 재귀에 대한 그 원리의 적용
- **실험으로 답할 것:** 지적 2 (E2가 L = 2라 허수아비, schedule 답의 정확도 비용 없음) → X111b (규칙 고정, 실행 대기). 지적 4 (배치 전 고정 θ 대 질의 때 θ의 이득을 보인 적 없음) → 다음 후보: 같은 data에서 '배치 전 설정 (다른 기간에서 고른 θ)' 대 '질의 때 고른 θ'의 recall 차이 (규칙 먼저)
- **새로움에 대한 판단:** 명제 P = CFAR masking의 적용, A = 기하 감쇠, C = epoch 정렬이라는 지적은 맞다. 기여는 개별 기법이 아니라 '회수 전 재검출'이라는 문제 정의와 그 설계 공간 (sketch · page-local · 고정 시작 warm-up의 조건과 비용) + 사용자 수준 증거로 세운다 (service/design-space framing)

## 37. X111b 해석 (12/3 03:45)

- **사실:** L*에서 연속 warm-up의 질의 계획 의존은 network trigger 0.9 % (L = 2의 5.2 %에서 줄었으나 0 아님). 고정 시작 schedule은 deep 대비 network recall이 같거나 약간 높고 (+0.006), trigger는 약 2.3 % 많다
- **해석 (규칙 5단계, E3 일부 실패):** schedule의 warm-up은 정확히 L* page로 deep보다 짧아 scale이 아직 조금 크거나 작게 남는다 (명제 2의 ε = 0.05). 그 결과 threshold 근처 event가 조금 더 trigger된다 (recall 약간 ↑, trigger 수 약간 ↑). 이것은 '정확한 일치의 대가'가 정확도 손실이 아니라 **운영점의 작은 이동** (같은 k에서 trigger 약 2 % 많음)이라는 뜻이고, host가 k를 page와 무관하게 조금 올리면 (31절: host가 예산으로 k를 정함) 상쇄된다. 예측 기준 2 %는 ε = 0.05에서 너무 빡빡했다. 원리: *고정 warm-up W의 운영점 이동은 ε(W) = e^{−WP/T_s}에 비례하고, 같은 byte 예산에서 비교하면 사라진다* → 다음 확인은 같은 trigger 수 (같은 예산)에서 recall 비교
- **사용자 수준 결론:** L*에서도 연속 warm-up은 같은 data에서 약 1 %의 network trigger가 질의 계획에 따라 생기거나 사라지고, schedule은 0이며 recall 손실이 없다

## 38. X113 해석 (12/3 04:45)

- **사실:** 배치 전 지진용 θ로는 고래 call을 절반도 못 잡고 (0.06 대 0.14) recall 0.95에 닿지도 못한다 (Q1). 그러나 고래용 θ로 지진을 물어도 byte는 1.2배뿐이다 (Q2 실패)
- **근본 원인 (Q2):** 35절과 같다. 청음기 지진은 어느 θ에서도 recall 0.95가 raw의 5–50 %를 요구하는 false alarm 지배 운영점에서만 닿는다. 그 운영점에서는 대역 선택조차 byte를 크게 바꾸지 못한다. 즉 청음기에서 지진 사용자는 '1단 + 예산'으로 잘 섬길 수 없는 사용자이고, 그래서 θ의 차이도 드러나지 않는다
- **원리 (32 · 35절의 일반화):** *질의 때 θ (R1)와 시작 정책의 차이가 드러나려면 그 사용자의 event가 그 channel에서 예산 안에 검출 가능해야 한다. 검출 가능한 사용자 (청음기의 고래, 지진계의 지진)에서는 θ와 시작이 결과를 바꾸고, 검출 불가능한 사용자에서는 아무 설정도 결과를 바꾸지 못한다*
- **논문에 주는 의미:** R1의 근거로 '배치 전 지진 trigger는 같은 청음기의 고래 call을 놓친다 (Q1)'를 쓴다. '반대 방향'은 주장하지 않는다

## 39. X103 해석 (12/3 09:57)

- **사실:** clock gating으로 flop · macro 전력은 절반이 됐으나 전체는 0.84배. page당 9.0–10.4 µJ로 최적화 Cortex-M4 bound (9.5 µJ 이상)와 겹친다
- **근본 원인:** 이 datapath는 page를 처리하는 동안 거의 모든 flop이 매 cycle 바뀌는 구조 (3 slot이 동시에 sample마다 갱신)라 enable로 꺼질 flop이 적고, 꺼지는 것은 macro port와 일부 묶음뿐이다. 그 대가로 CTS가 gate를 복제해 clock network이 커졌다. 즉 *busy 중 gating의 이득은 busy 중 쉬는 state의 비율에 묶이고, 이 설계에서 그 비율은 작다.* 남은 큰 이득은 busy가 아닐 때 block 전체를 끄는 것 (X80 가정)이다
- **논문에 주는 의미 (34절 framing과 일치):** 가속기의 에너지 이득은 주장하지 않는다. page당 에너지는 범용 core bound와 같은 수준이고, C1에서 scan 에너지는 일일 예산의 1 % 남짓이라 결정 요인이 아니다 (비용 절). datapath의 의미는 지연 (scan 시간)과 bit-exact 동작이다

## 40. A4 리뷰와 X114 (12/3 10:08; `tmp/me/paper/1203-rev-A4-iotj.md`, `results/X114_link_share.md`)

- **A4:** reject 40 / major 50 / minor 9 / accept 1 (A3에서 reject 10 %p 내려감). 숫자 · 표기 오류 14건을 결과 파일과 대조해 고침 (원고 커밋). 가장 큰 이유는 'C1에서 서비스가 돌아가는 모습 (S2)을 보이지 않음'
- **X114 사실:** recall 0.95 (S1 운영점)에서 하루 후보는 Iliamna 66–1,185, HARP 지진 1,500–17,000, 고래 26,000–109,000개. list로 0.5–870 KB/일이라 dial-up 몫에는 들지만 SBD 몫 (9개/일)의 수십–만 배다
- **해석:** S1의 recall 0.95는 false alarm이 지배하는 운영점이다 (Iliamna 정답 event는 하루 0.4–4.7개). 그러므로 (1) 이 서비스는 dial-up 급 link (또는 surfacing마다 MB 급 전송)를 전제한다. SBD만 있는 node에서는 recall 0.95가 아니라 '하루 n개' 예산 운영점이 서비스 수준이다. (2) SBD 운영점의 정확도는 우리 k 범위 밖이라 측정하지 않았다 — 다음에 필요한 측정은 k를 넓힌 곡선 (높은 threshold)이다
- **원리:** *S2는 link 급마다 다른 운영점을 정하고, 시작 정책의 비교 (S1)는 그 운영점에서 해야 한다.* 지금의 S1 (recall 0.95)은 dial-up 급 node의 서비스 수준으로 한정해 적는다

## 41. X115 해석 (12/3 10:17)

- **사실:** 한 station (ILW)은 threshold를 30까지 올려도 하루 36개 아래로 내려가지 않는다. 내려가는 station에서 SBD 몫 (9개/일)의 recall은 0.21–0.33 (in-sample)
- **근본 원인:** SBD 몫은 하루 진짜 event 수 (0.4–4.7)와 같은 크기다. 그 예산에서는 VT보다 큰 비지진 transient (바람 · 얼음 · 장비)가 상위 몇 개를 차지하고, 1단 에너지 trigger는 그것을 VT와 구별하지 못한다
- **원리:** *link 몫이 진짜 event 수와 같은 크기가 되면, 1단 trigger의 서비스 수준은 시작 정책이 아니라 판별력이 정한다.* 이 논문의 범위 (1단 trigger의 재실행)는 dial-up 급 link까지이고, SBD 급 node는 2단 (분류 · 다중 station 일치)이 필요하다 — Discussion에 범위로 적는다. 시작 정책의 차이는 이 예산에서도 보이지 않았다 (page-local 0.24 대 stream 0.21, in-sample)

## 42. SM16 · X116 · X116b: C1 해저 지진계에서 확인 (12/3 11:40)

- **사실:** 자율 OBS (Cascadia Initiative, battery, 회수형)에서 지진은 예산 안에 검출된다 (recall 0.95에 raw의 0.04 % 안팎, 하루 후보 1–40개). page-local은 stream과 같거나 적은 byte (0.75배)로 같은 운영점에 닿고 recall 차이는 −0.024, warm-up은 1.00배. 등록 확인 (X116b) 종합 지지
- **청음기와의 차이 (35 · 38절 원리의 확인):** 같은 해저 · 같은 지진 사용자인데 청음기 (HARP)는 recall 0.95에 raw 5–47 %, 지진계는 0.04 %. 판별력은 sensor가 event 대역에 맞는지가 정하고, 시작 정책의 비교는 예산 안에서 검출 가능한 data에서만 의미가 있다 — 그 data에서 명제 P가 등록 실험으로 지지됐다
- **S2:** 해저 지진계의 recall 0.95 운영점은 하루 1–40개로 SBD 몫 (9개)과 같은 자릿수다. 40절의 'S1은 dial-up 급 서비스'는 청음기 · Iliamna에서의 결론이고, sensor가 맞는 C1 node에서는 SBD 급에 가깝다
- **논문에 주는 의미:** C1 지진의 주 증거를 탐색 (Iliamna, Ridgecrest)에서 등록 확인 (X116b)으로 바꾼다. 과정 (SM16 reader 버그 → 재실행, X116 판정 불가 → 21일 X116b)을 그대로 적는다

## 43. 재질의가 배치 때 고정한 trigger보다 무엇을 더 주는가 (12/3 11:55, A5 M1; 실험 X117 전에 적음)

- **질문:** 지금까지의 정확도 실험은 모두 θ를 고정하고 시작 정책만 비교했다. 재질의 자체의 이득 (배치 전에 고정한 onboard trigger 대비)은 C1 data에서 잰 적이 없다. X113 (두 사용자)은 종합 불지지
- **요구에서 나오는 답:** 재질의만 할 수 있는 일은 배치 뒤에 생긴 정보를 쓰는 것이다. 정보는 두 가지다. (i) 새 사용자의 band (X113이 잼). (ii) 육상 network가 이미 잡은 사건의 시각. 해저 지진계 사용자의 기본 작업은 육상 catalog 사건의 해저 도착 시각을 pick해서 위치를 개선하는 것이고, 이 정보는 배치 때 없다
- **SBD node에서의 귀결:** daily list는 하루 몫 (9개)을 그날 가장 강한 transient에 쓴다. 강한 transient의 출처는 지진뿐이 아니다. 목표 재질의 (catalog 사건 도착 시각 ±60 s의 page만 다시 trigger)는 사건 하나에 entry 하나 (8 B)를 쓰므로, recall은 그 창 안의 검출 가능성에만 묶인다. 같은 일을 waveform으로 하면 사건마다 약 18 KB (120 s × 50 Hz × 24 bit)로 SBD 몫 (72 B/일)의 250배다
- **시작 정책과의 연결:** 목표 질의는 2–4 page의 짧은 질의다. 연속 시작 (stream)은 log 전체를 처음부터 읽어야 한다. page-local은 질의 page만 읽고, 고정 시작 warm-up은 q + L + s page를 읽는다. 둘 다 답이 질의 경계와 무관하다 (명제 C). 명제 P는 지진에서 page-local로 충분하다고 예측한다
- **예측 (X117):** 목표 재질의 (page-local)의 recall ≥ 0.90. 배치 전에 고정한 daily list (다른 배치 SM16에서 9개/일로 고른 stream trigger)보다 +0.10 이상. page-local과 stream의 차이 ≥ −0.05

## 44. X117 해석: 답의 종류가 시작 정책을 정한다 (12/3 13:35, CLAUDE.md 규칙 5단계; X117b 전에 적음)

- **사실:** SBD 몫 안에서 catalog 목표 재질의는 배치 전 고정 daily list보다 지진을 훨씬 많이 pick한다 (T1b 지지: 사건 가중 0.36 → stream · warm-up 0.93, page-local 0.84). 하루 entry는 1–3개로 몫 안이다. 그러나 page-local은 stream보다 낮았고 (T2 불지지), 고정 시작 warm-up (L*)은 질의된 모든 사건에서 stream과 같은 답을 냈다
- **근본 원인:** 명제 P를 확인한 모든 실험은 답이 '집합' (byte 예산 안에서 사건 창에 trigger가 하나라도 있는가)이었다. 목표 재질의의 답은 '창 안 첫 trigger'라는 시각 하나 (pick)이다. pick은 사건 앞 잡음 trigger 하나로 틀린다. page-local은 page마다 scale을 한 page의 표본으로 새로 추정하므로, page 사이의 threshold가 stream보다 흔들리고 잡음 trigger의 위치가 달라진다. 집합 recall은 이 흔들림에 둔감하지만 첫 trigger는 민감하다. 같은 이유로 X116b의 집합 recall 차이는 −0.024로 작았다
- **일반화된 원리:** 시작 정책의 선택은 event의 성질 (ρ_E, 명제 P)뿐 아니라 **답의 종류**에도 달려 있다. 집합 답 (list, 개수, 집합 recall)은 page-local로 충분하다. 위치 답 (창 안 첫 trigger, onset pick)은 stream의 시작 상태가 필요하고, 고정 시작 warm-up이 그것을 질의와 무관하게, 질의 page + L* page만 읽고 되살린다 (명제 A'의 적용 범위를 넓힘)
- **설계 규칙 수정:** θ의 시작 선택 = page-local (집합 답, 넓은 scan) / 고정 시작 warm-up (pick 답, 사건 중심 짧은 질의 · 사건이 page를 지배하는 call)
- **새 예측 (X117b, 겹치지 않는 data):** SM16 주 (2014–15 배치, 4 station, X116b와 다른 station · 해)에서 같은 목표 재질의: (U1) 목표 GLs − 목표 D2p ≥ −0.02, (U2) 목표 R2w − 목표 D2p ≤ −0.03 (page-local이 pick에서 잃음), (U3) 목표 GLs recall (사건 가중) ≥ 0.90

## 45. X117b 해석: pick에서 시작 정책의 차이는 작고 흔들리며, 재질의 이득은 두 data 모두에서 크다 (12/3 13:40)

- **사실:** 겹치지 않는 SM16 주 (83 정답)에서 세 시작의 pick recall은 0.83–0.87 (사건 가중)로 서로 0.04 안. warm-up이 stream과 같다는 예측 (U1)도, page-local이 잃는다는 예측 (U2)도 지지되지 않았다. X117의 −0.27은 FS20B (정답 3개)와 G10B 2건이 만든 값이었다
- **근본 원인:** station당 정답이 3–30개인 data에서, 시작마다 따로 고르는 held-out (구조, k)의 차이가 시작 정책 자체의 차이보다 크다. pick의 오류는 대부분 사건 앞 잡음 trigger이고, 이것은 시작보다 k (threshold)가 정한다. 44절의 원리는 한 data의 소수 사건에서 나온 과잉 일반화였다
- **원리 (수정):** 짧은 목표 질의에서 시작 정책은 2차 변수다 (차이 ≤ 0.04, 방향 일정하지 않음). 1차 변수는 재질의 자체 — 배치 뒤에 생긴 정보 (catalog 시각)를 쓰는 것이다. 설계 규칙은 34절 그대로 (page-local 기본, event가 page를 지배하면 고정 시작 warm-up) 두고, pick에 대한 시작 규칙은 주장하지 않는다
- **재질의 이득 (두 data):** SBD 몫 안에서 목표 재질의 0.83–0.93 대 고정 daily list 0.34–0.36. X116b에서는 θ0가 다른 배치에서 골라진 등록 비교 (T1b 지지, +0.33 station 평균), SM16에서는 θ0가 그 station에서 골라져 θ0에 유리한데도 차이가 +0.5 안팎이다
- **논문에 주는 의미:** 펀치라인에 'telemetry가 빈약한 node에서 재질의는 고정 trigger가 놓친 사건을 link 몫 안에서 되찾는다'를 증거와 함께 올린다. 시작 정책은 '질의와 무관한 답을 추가 읽기 0 (page-local) 또는 q + L + s (warm-up)로 준다'는 구조적 성질과 집합 recall (P) 결과로 남긴다

## 46. A6: X117의 이득은 기록에서 오고, 질의 때 θ에서 오지 않는다 (12/3 14:00)

- **사실 (A6 지적, 결과 파일로 확인):** 2014–15 station에서 고른 낮은 threshold stream trigger (D2p Tb = 128, Ts = 2048, k = 6.5)를 배치 때 기록해 두면 X117 station의 catalog 조회에 41/45 pick (탐색, 사후 계산). 목표 재질의 (38–42/45)와 같다. θ0 사건 가중은 13/45 (0.29), 25/83 (0.30)
- **근본 원인:** X117이 잰 것은 '배치 뒤 지식 + 저장된 기록'의 가치다. 조회 대상 (catalog 사건)의 trigger는 배치 전에도 고를 수 있었으므로 질의 때 θ가 필요 없다. 43절이 재질의의 이득과 질의 때 θ의 이득을 섞었다
- **원리:** 질의 때 θ가 필요한 조건 = 필요한 trigger가 배치 때 고정할 수 있었던 어느 trigger와도 다를 때 (다른 사용자의 band · event 종류: X113 Q1 지지). 논문의 사슬: (a) 저장된 기록에 대한 조회는 송신 trigger가 못 하는 일을 한다 (X117, write-time 후보 log로도 가능), (b) 다른 사용자에게는 θ를 질의 때 골라야 한다 (X113), (c) θ를 질의 때 고르면 재귀 시작이 문제가 되고 S5 · 고정 시작 schedule이 답이다 (본 기여). novelty는 (c)와 link 몫 안 평가 (VoxNet이 재실행 자체는 이미 함)
- **남은 약점 (실험 계획, 이번 자동화 범위 밖):** SBD 몫 안에서 θ를 바꿔야 하는 사용자 (같은 archive의 두 번째 사용자)의 비교. 원고 한계 절에 적음

## 47. θ를 바꿔야 하는 사용자를 SBD 몫 안에서 (12/3 14:05, A6 M1; X118 전에 적음)

- **요구:** 46절의 (b): 필요한 trigger가 배치 때 고정한 어느 trigger와도 다를 때만 질의 때 θ가 필요하다. 지진용으로 배치한 청음기 (θs: 50 Hz, 3–20 Hz; MERMAID는 20 Hz 위를 걸러 "effectively avoids whale vocalizations")의 archive를 고래 연구자가 묻는 경우가 그 예다
- **SBD 몫 안의 답:** Baumgartner buoy · glider가 운영하는 답 형태 = 15분 tally period마다 call 존재 여부. 하루 96 bit = 12 B로 SBD 몫 (72 B) 안
- **가장 강한 write-time 대안:** θs의 낮은 threshold 후보를 배치 때 모두 기록하고, period마다 후보 수로 존재를 정한다 (A6가 X117에 대해 제시한 기준선의 이 경우판). θs band에는 고래 D call 에너지 (약 25–90 Hz)가 거의 없으므로 이 기록으로는 존재를 가릴 수 없다는 것이 예측이다. 질의 때 θw (500 Hz, 20–100 Hz)로 다시 돌리면 가릴 수 있다
- **예측 (X118):** held-out Youden J (TPR − FPR, period 단위)가 θw에서 θs보다 0.20 이상 크고, θw에서 0.30 이상

## 48. X118 해석: 질의 때 θ는 필요조건이지 충분조건이 아니다 (12/3 14:30)

- **사실:** 지진 band로 배치 때 기록한 후보는 15분 고래 존재를 전혀 가리지 못했다 (J −0.02, 예측대로). 그러나 질의 때 고래 band로 다시 돌린 한 단계 에너지 trigger도 거의 가리지 못했다 (J 0.05). 세 시작 모두 같다
- **근본 원인:** 38 · 41절과 같은 원리. 예산 (여기서는 period당 1 bit) 안에서의 답은 검출기의 판별력이 정한다. HARP 청음기에서 고래 D call은 band 안 잡음 (선박, 다른 생물음)과 에너지로 구별되지 않는다 (X113 θw 10× recall 0.14). band를 바꾸는 것은 필요조건 (θs로는 J ≤ 0)이지만, 한 단계 에너지 trigger로는 충분하지 않다
- **일반화된 원리:** 질의 때 θ의 가치 = (배치 때 θ로는 불가능) × (질의 때 θ의 검출기가 예산 안에서 판별 가능). 둘째 조건은 sensor · 검출기 · 사건의 성질이고, 시작 정책이나 저장 구조로 바꿀 수 없다. 우리 data에서 둘 다 성립한 경우는 dial-up 급 예산의 집합 recall (X113 Q1)뿐이다
- **논문에 주는 의미:** 'SBD 몫 안에서 두 번째 사용자에게 질의 때 θ가 필요함'은 보이지 못했다고 적는다. 그런 node에는 두 번째 단계 (분류기, station 간 일치)가 필요하고 (41절과 같음), 본 논문의 engine은 그 앞 단계다. 펀치라인의 중심은 S5 (질의와 무관한 답)와 그것을 지키는 시작 정책 · 고정 시작 schedule이고, 재질의의 가치 주장은 dial-up 급 예산과 저장 기록 조회로 한정한다

## 49. 펀치라인 v6: 질의와 무관한 답 (S5)이 중심 (12/3 14:33, 정진님 "major revision을 지금 다 수정하자"; 46 · 48절의 귀결)

**49.1 문제 · 서비스 수준 (25, 29.1, 31절 그대로).** telemetry가 빈약한 지구물리 node (해저 지진계, float, 극지 station)는 원기록을 flash에 두고 몇 달–몇 년 뒤 회수된다. 사용자는 저장된 기록에 trigger 질의를 보내고 event list를 받는다. 서비스 수준: S1 (stream trigger만큼 정확), S2 (link 몫 안), S5 (page의 답이 그 page를 덮는 모든 질의에서 같음 — 여러 node · 여러 시점의 답을 합치고, cache하고, 감사하기 위해).

**49.2 펀치라인 v6.**
- EN: *When a telemetry-poor node answers trigger queries over its stored record, a recursive trigger's answer for a page depends on where the query starts reading, so answers from different queries, nodes and times cannot be combined or audited. Starting every page from its own statistics makes each page's answer the same in every query at no extra read, and keeps the streaming trigger's accuracy when the queried events do not dominate their page, as for earthquakes on ocean-bottom seismometers; when they do, a warm-up started at a fixed function of the page number keeps the answers query-independent at q + L + s reads and restores the recall, which the warm-up used on continuous data does not.*
- 한국어: telemetry가 빈약한 node가 저장된 기록에 대한 trigger 질의에 답할 때, 재귀 trigger의 page 답은 질의가 어디서 읽기 시작하느냐에 따라 달라져서 다른 질의 · node · 시점의 답을 합치거나 감사할 수 없다. page마다 그 page 통계로 시작하면 추가 읽기 없이 모든 질의에서 같은 답을 주고, 묻는 event가 page를 지배하지 않으면 (해저 지진계의 지진) stream trigger의 정확도를 지킨다. 지배하면 page 번호의 고정 함수에서 시작하는 warm-up이 q + L + s 읽기로 답을 질의와 무관하게 지키며 recall을 되찾는다. 연속 data에서 쓰는 warm-up은 그러지 못한다

**49.3 v5와의 차이.** v5는 '새 설정으로 다시 돌릴 수 있다'를 앞에 두었다. 46 · 48절에서 그 가치는 저장 기록 조회 (write-time log로도 가능)와 dial-up 급 집합 recall (X113 Q1)로 한정됐다. v6는 재질의를 전제 (동기)로 두고, 기여를 S5와 시작 정책 (명제 P, A', C)으로 둔다. 재실행 자체는 VoxNet이 이미 함

**49.4 논증 (요구 → 구조 → 명제 → 예측).**
1. S5 + 재귀 trigger → page 답은 page 창과 시작 상태의 함수 → 시작 상태가 유일한 설계 변수 (3.1–3.3)
2. 시작 상태는 질의 경계와 무관해야 한다 → page 번호만의 함수 (page-local, 고정 시작 warm-up), 연속 warm-up은 탈락 (명제 C, X111)
3. page-local의 오차는 page 통계에 들어간 event 몫 ρ_E에서만 온다 (명제 P, 정량: 시작 scale 배율 1/(1 − ρ_E))
4. **예측 X119:** unit별 ρ_E (event page의 중앙값)가 page-local 손실의 순위를 예측한다
5. **예측 X120:** 다른 지역 해저 지진계에서 ρ_E 작은 지진 → page-local ≈ stream (X116b 재현)

## 50. X120 해석: '지진이면 page-local'이 아니라 'ρ_E가 작으면 page-local' (12/3 14:52, 규칙 5단계; X119b 전에 적음)

- **사실:** 알래스카 해저 지진계에서 page-local은 stream보다 byte가 많이 들었고 (기하평균 2.76배, 한 station은 0.95에 못 닿음), 고정 시작 warm-up은 stream 이하 (0.80배)였다. 정답 지진은 규모 중앙값 3.7–5.5, SNR 중앙값 14–27로 Cascadia (SNR 5 근처의 약한 지진)보다 크다
- **근본 원인 (명제 P 그대로):** 큰 지진의 coda는 수십 초–수 분으로 41 s page의 편차를 지배한다 → ρ_E 큼 → page-local 시작 scale이 1/(1 − ρ_E)배로 커져 그 page의 사건 threshold가 오른다. 34절의 '지진에서는 page-local로 충분'은 event 종류로 일반화한 것이어서 틀렸다. 조건은 ρ_E다
- **설계 규칙 (수정):** 시작 선택은 event 종류가 아니라 ρ_E로 한다. ρ_E는 질의 전에 host가 earlier 답이나 예상 규모 · 거리로 가늠할 수 있다. 모를 때는 고정 시작 warm-up (q + L + s 읽기, C1에서 예산에 묶이지 않음)이 안전한 기본값이다 — 명제 C로 S5도 지킨다
- **새 예측 (X119b, ρ_E 계산 전):** (Q1) X120 station의 ρ_E 중앙값 > Cascadia 8 station (X116b · SM16)의 ρ_E 중앙값. (Q2) X120 안에서 page-local이 가장 많이 잃은 두 station (LA32, LT13)의 ρ_E > 잃지 않은 LA33의 ρ_E

## 51. X119 해석: ρ_E는 '창의 몫'이 아니라 '초과 편차의 몫'이다 (12/3 14:56, 규칙 5단계; X119c 전에 적음)

- **사실:** 창 안 sample의 편차 몫으로 잰 ρ_E는 손실을 예측하지 못했고 (Spearman 0.32), 지진이 거의 안 보이는 HARP file에서도 0.40–0.60이었다
- **근본 원인:** 정답 창은 scoring 창이지 사건의 범위가 아니다 (지진 [tp − 3 s, ts + 10 s] ≈ 31 s, page 41 s). 창 안의 배경 sample도 편차 s_B를 가지므로, 창이 넓을수록 ρ_E가 커진다. 명제 P의 증명이 실제로 쓰는 것은 event의 **초과** 편차다: Σ_n d_n = P s_B + Σ_{n∈E}(d_n − s_B)
- **원리 (명제 P 수정):** ρ_E := Σ_{n∈E}(d_n − s_B) / Σ_n d_n 로 정의하면 s_0 = s_B / (1 − ρ_E)가 근사 없이 성립하고, 창 너비와 무관하다 (창 안 배경 sample의 초과분은 평균 0). 원고의 명제 P를 이 정의로 바꾼다
- **새 예측 (X119c):** 같은 unit 18개 (독립 data가 아님을 밝힘)에서 초과 편차 ρ_E가 손실을 예측한다 (R1 · R2 같은 기준), 그리고 X119b의 Q1 · Q2를 초과 편차 ρ_E로 다시 본다

## 52. X119c 해석: 시작 scale 배율 (ρ_E)만으로는 손실 크기를 예측할 수 없다 (12/3 15:00)

- **사실:** 초과 편차 ρ_E는 손실과 무관했다 (Spearman 0.02). 고래 call은 ρ_E가 작은데 (≤ 0.05) 손실이 크고 (≤ 0.135), OBS 지진은 ρ_E가 큰데 (0.3–0.6) 손실이 작다. 알래스카 station도 ρ_E가 Cascadia보다 작았다
- **근본 원인:** 명제 P는 시작 scale의 배율을 정확히 준다 (식은 맞음). 그러나 recall 손실 = (threshold가 오르는 정도) × (운영점에서 threshold 근처에 있는 사건의 밀도) × (page 시작에서 사건까지 거리에 따른 감쇠). 둘째 항이 unit마다 크게 다르다: 낮은 SNR의 고래 call은 threshold가 몇 % 올라도 많이 잃고, SNR ≥ 5 지진은 여유가 크다. 알래스카의 손실은 byte (S1 운영점) 쪽에서 났고, 이것은 큰 지진의 긴 coda가 page를 넘어 여러 page의 threshold를 올리는 효과일 수 있으나 확인하지 않았다
- **원리:** page-local의 손실은 data의 사건 · 잡음 분포에 달려 있어 질의 전에 예측할 수 없다 (우리가 시험한 세 지표 — X75 대리 변수, 창 몫 ρ_E, 초과 편차 ρ_E — 모두 실패). 따라서 설계 규칙은 '예측해서 고른다'가 아니라 '기본은 고정 시작 warm-up, page-local은 같은 종류 data에서 손실이 작다고 확인된 질의에만'이다. warm-up은 모든 data에서 stream 이하 또는 근처였다 (Cascadia 1.00배, 알래스카 0.80배, 고래 call −0.03 이내)
- **논문에 주는 의미:** 펀치라인 v6의 중심 (S5와 그것을 지키는 시작)은 그대로. 실용 메시지를 '고정 시작 warm-up이 S5와 정확도를 함께 주는 기본값'으로 바꾸고, page-local은 추가 읽기가 0인 선택지로 내린다. 명제 P는 '배율은 정확하지만 손실 크기는 예측하지 못한다'고 적는다

## 53. 고정 시작 schedule의 최적성 (12/3 15:16, A7 '기여가 얇다 — epoch/pane 정렬과 가깝다'에 대한 답)

- **pane과의 차이:** pane/epoch 정렬은 결합 법칙이 있는 집계 (sum, max)를 부분 집계로 나눠 공유한다. 정규화가 data에 따라 바뀌는 재귀에는 결합 연산이 없어 부분 상태를 합칠 수 없다 → 재귀를 복제해 돌려야 하고, 그때의 비용 (읽기 · 동시 run 수)의 하한이 질문이 된다
- **명제 (하한):** S5를 지키고, 저장된 상태 없이 raw에서 다시 계산하며, 모든 page가 L page 이상 warm-up을 받고, 동시에 살아 있는 run이 m개 이하인 어떤 방식도, 최악의 q-page 질의에서 q + L + ⌈L/(m−1)⌉ page 이상 읽는다. 증명: 시작 집합 C의 가장 큰 간격 g를 c_i, c_{i+1}에서 얻는다. page j = c_{i+1}+L−1은 시작 ≤ c_i의 run으로 답해야 하므로 j에서 시작하는 질의는 c_i부터 읽는다 (FIR history page 포함, q + g + L). 그때 살아 있어야 하는 run은 답하는 run, c_{i+1}, (c_{i+1}, j]의 시작 (간격 ≤ g라 ⌊(L−1)/g⌋개 이상)이므로 m ≥ 1 + ⌈L/g⌉, 즉 g ≥ ⌈L/(m−1)⌉
- **의미:** 명제 C의 schedule (s = ⌈L/(m−1)⌉)이 이 하한에 정확히 닿는다 → 이 구조는 S5 + 유한 상태 + 최소 warm-up에서 필연적이다. 실험이 필요 없는 정리이고, 원고의 기여 '고정 시작 schedule'을 '최적 schedule'로 바꾼다

## 54. X122 해석: 몫은 날짜 순이 아니라 목록의 순위로 나눠야 한다; 연속 warm-up의 질의 의존은 OBS 운영점에서 드물다 (12/3 15:40, X122b 전에 적음)

- **사실 1:** 알래스카에서 S는 k = 3 (다른 station에서 고름)으로 후보가 하루 300–485개였고, 날짜 순 backlog가 몫 (4 MB = 창 333개)을 넘어 1일 안 도착이 0까지 떨어졌다. F는 우연히 높은 k (Cascadia에서 고름)라 몫 안에 들었다
- **근본 원인 1:** 실패는 시작 정책이 아니라 요청 정책에서 났다. 목록은 싸고 (485 × 8 B = 3.9 KB) 창은 비싸다 (12 KB). 날짜 순 backlog는 낮은 k의 비용을 창 몫에 떠넘긴다
- **원리 1:** 목록이 있으면 host는 그 날 목록을 peak 순으로 잘라 몫만큼만 창을 요청해야 한다 (나머지는 버림). 그러면 k가 낮아도 비용은 목록 byte뿐이고, 몫 안 창은 그 날 가장 강한 후보에 간다. 목록이 없는 F는 이렇게 할 수 없다 → 예측: 순위 요청 S'는 1일 안 도착에서 F 이상
- **사실 2 (G5):** 같은 날을 다른 시작으로 두 번 물어도 연속 warm-up의 page 답은 한 번도 다르지 않았다 (303,752 page-질의). 선택된 θ는 T_s ≤ 2,048, k = 3–6
- **해석 2:** 명제 A대로 L* page 뒤 상태 차이는 ε 이하이고, 그것이 결정을 뒤집으려면 threshold에서 kε 안에 사건이 있어야 한다. 이 OBS 운영점에서는 없었다. 질의 의존은 Ridgecrest coincidence trigger (0.9 %)처럼 낮은 threshold · 많은 사건에서 드러난다
- **논문에 주는 의미:** S5 위반이 흔하다고 주장하지 않는다. S5는 '보장' (감사 · cache · 합치기에서 증명 가능한 동일성)이고, 그 값은 최대 s − 1 page 추가 읽기 (명제 opt). OBS 운영점에서 실제 위반은 0이었다고 그대로 적는다

## 55. 방향 전환 (X124 규칙대로): S5는 문제가 아니라 보장이다 (12/3 16:11)

- **판정:** 운영점에서 질의 의존은 드물다 — OBS 조회 542개 중 1개 (0.18 %), 정답 검출 변화 0 (X124); 일일 대 이틀 질의 30만 page-질의 중 0 (X122); Ridgecrest coincidence 0.9 % (낮은 threshold, 많은 사건). 따라서 'S5가 막는 피해'는 이 domain의 운영점에서 입증되지 않는다. v6 (ARGUMENT 49)의 중심을 내린다
- **남는 것 (모두 등록 확인 · 증명):**
  1. 고정 시작 warm-up은 stream과 같은 정확도: OBS 세 배치 (Cascadia 1.00배, 알래스카 0.80배, Gorda 0.999배; X116b · X120 · X123), 고래 call recall 차 ≤ 0.03
  2. page-local (11/18 원래 아이디어)은 신뢰할 수 없다: 알래스카 2.76배 · 한 station 0.95 못 닿음, Gorda 1.66배, 고래 call −0.11 – −0.20; 손실은 ρ_E (정확식 명제 P)로도 대리 변수로도 예측되지 않음 (X119 · X119c · X75)
  3. 복제 run의 읽기 하한 q + L + ⌈L/(m−1)⌉, 고정 시작 schedule이 닿음 (명제 opt). 질의와 무관한 답은 그 부수 성질
  4. 시스템 결과 (end-to-end): 저장 기록 + 목록 + 그 날 목록의 순위로 창을 요청하면 dial-up 몫 안에서 보이는 지진 raw가 하루 안에 온다 (X122b, Z5 새 data 중앙값 1.00; 고정 trigger는 잡음 station에서 0.00 – 0.57). 날짜 순 요청은 실패했다 (X122)
- **새 펀치라인 후보 (정진님 확인 필요):** '플래시에 원기록을 둔 telemetry 빈약 노드에서 재귀 trigger를 질의로 돌릴 때, 페이지 자기 통계로 시작하는 것은 데이터에 따라 예측할 수 없이 실패하고, 고정 시작 warm-up이 최소 읽기로 스트림 정확도를 준다; 목록을 먼저 받고 그 순위로 raw를 가져오면 위성 몫 안에서 지진 raw가 하루 안에 온다'
- **venue:** 짧은 논문 (letter급) — 정진님 결정

## 56. 문제 재정의 절차 (12/3 16:37, 정진님 "문제를 다시 고민하자", "진행")

- **진단:** 49절까지의 사슬은 형식 (문제 → SLO → 요구 → 구조 → 예측)을 갖췄으나 출발점 둘이 근거 없이 놓였다. (1) S5는 사용자 요구가 아니라 방법이 필요하게 만드는 요구였다 (X124: 운영점 위반 0.18 %). (2) 사슬 안에 연역이 아닌 경험적 일반화 ('지진이면 page-local', 'ρ_E가 손실 예측')가 섞였다 (X120, X119, X119c 실패). 예측 실패 때 사슬 중간만 고쳤고 출발점을 늦게 의심했다
- **새 절차:** 요구마다 실재 근거를 붙인다 — (a) 누가 필요로 하나 (문헌 · 운영 사례, 쪽 인용), (b) 어기면 무엇을 잃나 (측정 가능한 결과), (c) 지금 관행과 그 실패. 근거 없는 요구는 '가설'로 표시하고 방법 실험보다 먼저 판정 시험으로 확인한다. 그 뒤에 펀치라인 → 논증 → 예측
- **1단계:** 현장 관행 조사 (PDF 원문, tmp/me/paper/refs/practice/): telemetry 빈약 해양 · 극지 · 원격 육상 node가 무엇을 보내고, 사용자는 어떤 지연 · 완전성을 요구하며, 어디서 실패하는가

## 57. 현장 근거 (1단계 결과)와 문제 후보 (12/3 16:52; 출처: tmp/me/paper/1203-practice-ocean.md, 1203-practice-land.md; 아래 인용은 PDF 원문 대조함)

**57.1 근거 있는 사용자 요구 (지연 ≤ 1주)**
- 북대서양 참고래 관리 (Transport Canada, DFO, NOAA, USCG): 실시간 검출 뒤 "within 24 hours" 10 kn 감속을 15일 (TP15581 p5); 정보 주기 "hourly to daily" (Indeck 2025 p2)
- 해저 지진 관측 사용자 설문 (55명): 몇 초 8.9 %, 수십 초–며칠 21.4 %, 몇 주 이상 괜찮음 69.6 % (Kohler 2020 supplement p7)
- 화산: 항공 통보 5분 (Ewert 2005), AVO 대응 지연 지역 network 없으면 6일 (Cameron 2018); "the seismologists were eager to see the collected signals" during the deployment (Werner-Allen 2006)

**57.2 지금 관행이 실패한 곳 (수치, 원문 대조)**
- DMON/LFDCS 참고래 buoy: 하루 단위 miss 12–42 %; "the most common reason (67% of missed detections) was because upcalls occurred after the 8-kilobyte per hour limit was reached" (Baumgartner 2019 p7) — **기록은 됐는데 link 상한 때문에 못 보냄**, 회수 뒤 archive로 확인
- MERMAID: buffer에 지진 213개, 보낸 것 10개 (Pipatprathanporn 2022); buffer 요청은 가능 "(which we have done with success)" (Simon 2022 p6)
- 화산 onboard trigger: 전문가 589 event 중 약 1 % (Werner-Allen 2006 p7), 설정은 현장에서 바꾸지 않음; 작은 분출을 보내다 큰 폭발 기록을 잃음 (Lopes Pereira 2014 p2)
- 위성 음향 장비 onboard 처리: 회수 뒤 처리 clip의 약 40 % (Lesmeister 2026 p5)

**57.3 이미 있는 것과 빈칸**
- 있음: 저장 data 요청 (GLISN "pulled on-demand to capture events of interest", DART '1시간 고속 data 내려받기' 명령, MERMAID buffer 요청, Wave Glider OBS 하루 1시간 요청 계획), 원격 설정 변경 (MERMAID filter, DART threshold)
- 빈칸: (i) **무엇을 요청할지 고르는 방법**과 그 성과는 어느 문헌에도 없다. (ii) 저장 raw에 검출을 다시 돌린 사례 없음

**57.4 문제 후보 (근거 표시; 가설은 [H])**
- **문제 A (근거 강함):** 기록은 node에 있는데 link 상한 아래에서 무엇을 보낼지를 배치 전 고정 검출기가 정해서, 상한이 묶이거나 검출기가 놓치면 사용자는 회수 때까지 모른다 (DMON 67 %, MERMAID 213/10, 화산 1 %). 운영자는 저장 data를 요청할 수 있지만 고를 근거가 없다. → 해법 공간: write-time 색인 (싼 목록) + 배치 뒤 지식 (catalog, 다른 node, 순위)으로 회수를 고름. 우리 증거: X122b (순위 회수, Z5 1.00 대 0.00–0.57), X117 (catalog 조회 38–42/45 대 13)
- **문제 B [H]:** 회수를 고르려면 node에서 다른 설정으로 다시 검출해야 하는 경우가 있다 (두 번째 사용자, threshold 불일치). 근거 약함 (X117: write-time 낮은 threshold 목록으로 41/45; X118: 두 번째 사용자 실패)
- **SLO 후보 (문제 A):** 참고래: link 상한 (8 kB/h) 안에서 하루 단위 presence miss ≤ X %, 24시간 안. 지진: dial-up 몫 안에서 보이는 지진 raw의 ≥ 90 %가 1일 안
- **이 시점의 판단:** 문제 A가 현장 근거 · 사용자 · 측정 가능한 실패를 모두 가진다. 재귀 시작 · S5는 문제 A의 해법 안에서 부차적 (회수 색인을 만드는 검출기의 구현 세부)

## 58. 문제 · SLO · 시스템 정의 (문제 A; 12/3 19:01, 정진님 "추천대로 진행하자"; 요구마다 근거 표시, 근거 없는 것은 [H])

**58.1 문제 (한 문단).** 원격 field node (참고래 감시 buoy · glider, 해저 지진계, MERMAID)는 원기록을 전부 flash에 남기지만, 뭍으로는 위성 link 상한 (DMON 8 kB/h, MERMAID 하루 약 6 kB) 안의 일부만 보낸다. 무엇을 보낼지는 배치 전에 정한 onboard 검출기와 '시간 순으로 상한까지'라는 규칙이 정한다. 그래서 상한이 차면 그 뒤의 기록은 기록돼 있는데도 보내지지 않고, 사용자는 회수 뒤 archive와 비교할 때에야 놓친 것을 안다.
- 근거: right whale miss의 67 %가 "after the 8-kilobyte per hour limit was reached" (Baumgartner 2019 p7); pitch track 16–20 %만 전송 (2019 p7, 2020 p6); MERMAID buffer 지진 213개 중 10개 전송 (Pipatprathanporn 2022); archive는 회수 뒤에만 씀 (2019 p3, Davies 2021 p15)

**58.2 사용자와 SLO.**
- **참고래 (주 SLO):** 관리 기관 (Transport Canada, DFO, NOAA, USCG). 요구 = 시간 단위 presence를 24시간 안에 (근거: 감속 조치 "within 24 hours" TP15581 p5; 정보 주기 "hourly to daily" Indeck 2025 p2; DMON은 15분 tally와 하루 단위 miss를 보고 Baumgartner 2019 p7). 어기면 잃는 것 = 감속 구역이 걸리지 않는 시간 (US Slow Zone 154개 중 33 %가 glider로 걸림, Indeck p5)
  - SLO-W: link ≤ 8 kB/h (현장 값) 안에서, 그 시간 원기록에 검출 가능한 upcall이 있는 시간 중 24시간 안에 presence가 확인되는 비율 (cap-attributable recall) ≥ 0.95
  - 단위 선택 이유: 이 data (DCLDE 2013 1주)는 7일 모두 presence라 하루 단위는 퇴화한다 (168시간 중 140시간 presence). 시간 단위는 근거 (Indeck "hourly")가 있고 퇴화하지 않는다
- **지진 (부 SLO, 이미 측정):** 해저 지진 사용자 69.6 %가 몇 주, 21.4 %가 수십 초–며칠 (Kohler 2020 suppl. p7). SLO-E: dial-up 몫 안에서 보이는 지진 raw의 ≥ 90 %가 1일 안 (X122b가 확인: Z5 중앙값 1.00)
- **[H] analyst 검토 주기:** DMON analyst는 하루 1회 검토 (Baumgartner 2019 p2). 검토 결과를 node에 되돌리는 (uplink) 운영 사례는 문헌에 없다. 그래서 '검토 결과로 다음 요청을 고른다'는 가설 요소이고, 검토 주기 2시간 (DMON 통신 주기)과 24시간 (현행 analyst) 두 경우를 모두 잰다

**58.3 시스템 정의.**
- **node:** 원기록 전부를 flash에 쓴다 (DMON도 archive를 flash에 씀, 2019 p3). 쓰는 동안 싼 후보 검출기가 후보마다 (시각, 점수)를 남긴다 (write-time 색인). 후보의 증거 item (DMON의 pitch track에 해당, 고정 크기)은 저장 raw에서 다시 만들 수 있다 — 이때 재귀 검출기를 저장 raw 위에서 다시 돌리며, 고정 시작 warm-up (명제 opt)이 stream과 같은 item을 준다 (X116b · X120 · X123)
- **link:** 2시간마다 session (DMON 2019 p2), 하향 상한 8 kB/h = session당 16 kB. item 크기를 정하지 않고 'session당 item 수 N'으로 적는다. N은 현장 조건에 맞춘다: 시간 순 규칙이 후보의 20 %를 보내도록 (Baumgartner 2019 p7의 20 %). 상향은 확인된 시간 bitmap (몇 byte; Iridium 양방향, MERMAID · DART가 원격 명령을 받음)
- **shore:** analyst (또는 분류기)가 받은 item을 검토하고, 참인 item이 하나라도 있으면 그 시간을 presence로 확인한다
- **정책 (비교 대상):**
  - F (현행): 그 session 구간의 후보를 시간 순으로 N개, 나머지는 버림
  - R1 (onboard 순위, 저장 없음): 그 구간 후보를 점수 순으로 N개 — 리뷰어가 낼 가장 싼 대안. DMON의 67 %는 이것만으로도 줄 수 있다
  - D (저장 + 시간 순): 남은 후보를 queue에 두고 다음 session에 이어 보냄, 24시간 지나면 버림
  - S0 (저장 + 순위 + 고루): 지난 24시간의 각 시간마다 '아직 안 보낸 가장 높은 후보'를 깊이 순 (모든 시간의 1위 → 모든 시간의 2위 …)으로 보냄
  - S (저장 + 순위 + 검토 되먹임): S0과 같되 이미 확인된 시간은 건너뜀
- **출력:** 시간별 presence (확인 / 미확인)와 확인 시각

## 59. 펀치라인 후보와 논증 (12/3 19:01, 실험 전)

**59.1 펀치라인 후보 (정진님 확인 필요):** '사용자의 요구 주기 (시간 · 하루)가 link 주기보다 길고 원기록이 node에 있으면, link 상한은 버리는 규칙이 아니라 고르는 문제다: 저장된 후보를 순위와 검토 결과로 골라 보내면 같은 상한에서 현행 시간 순 전송이 놓친 presence를 되찾는다'

**59.2 논증 (연역; 경험적 일반화는 [E]로 표시).**
1. 시간 단위 presence는 그 시간에서 참 item 하나만 받으면 확인된다 (정의). 그래서 한 시간에 두 번째 참 item을 보내는 것은 SLO에 값이 없다
2. 상한 N 아래에서 확인 시간 수를 최대로 하는 것은 '시간마다 참일 확률이 가장 높은 item'을 먼저 보내고, 확인된 시간에는 더 쓰지 않는 것이다 (coverage 목적은 시간별로 분리되므로 greedy가 최적; 확률을 점수로 대신하는 것은 [E])
3. 시간 순 F는 (a) 점수를 쓰지 않고, (b) 한 session 구간 밖으로 예산을 옮기지 못하고, (c) 이미 확인된 시간에도 계속 쓴다. 혼선 소리 (혹등 · 긴수염고래)가 많은 시간에 앞쪽 후보가 모두 거짓이면 그 시간은 놓친다 — 이것이 DMON 67 %의 기제다
4. 정책마다 고치는 것: R1 = (a), D = (b), S0 = (a)+(b), S = (a)+(b)+(c). (b)와 (c)는 저장 기록과 24시간 지연 여유 (요구 주기 ≫ link 주기)가 있어야만 가능하다 — 이것이 '기록은 node에 있다'가 필요한 이유
5. 예측: F의 놓침 중 상한 탓인 부분은 S에서 크게 준다. R1이 대부분을 고친다면 저장의 몫은 작다 ([E]: 혼선이 점수로 분리되는 정도에 달림). 그래서 R1과 S0, S의 차이가 저장 · 되먹임의 몫을 잰다
- **이 논증에서 나오지 않는 것:** 거짓 presence (analyst가 검토하므로 0으로 둔다 [H, 완벽한 검토]); 에너지; analyst 시간 (item 수가 같으므로 같다)

**59.3 판정할 것 (X125에 고정):** 관문 = 현장 실패가 우리 data에서 재현되는가 (F의 상한 탓 놓침 ≥ 5 %). 주 예측 = S의 상한 탓 놓침 ≤ F의 절반. 부 예측 = S ≥ R1 (차이 보고), 검토 주기 24시간에서도 S ≥ F

## 60. X125 결과 해석 (12/3 19:12; results/X125_narw_retrieval.md)

- **판정 (확인 data NEFSC 6일, N = 24 item/session):** G 지지 (F 상한 탓 놓침 0.176 — 현장 DMON 실패가 우리 설정에서 재현). P1 지지 (S 놓침 0.000 ≤ 0.088). P2 지지 (S 1.000 대 R1 0.912). P3 지지 (검토 하루 1회여도 S 1.000 대 F 0.824)
- **어느 요소가 몫을 내나 (논증 59.2 4번의 분해):**
  - 혼선이 많은 개발 data (DCLDE, 하루 후보 약 1,100개): 저장 + 시간 순 D는 0.714로 F 0.677과 비슷하고, 순위 R1이 0.985 — 순위가 주역. N/2에서는 S0 0.910 → S 1.000으로 되먹임도 몫을 냄
  - 후보가 적은 확인 data (하루 48–361개): D만으로 1.000 — 저장 (24시간 지연 여유로 예산을 옮김)이 주역, R1은 0.912
  - 즉 두 요소 중 어느 것이 필요한지는 data의 혼선 정도에 달린다 ([E]). S는 둘 다 가지므로 두 조건 모두에서 1.000 (N, N/2, 2N 모두)
- **한계 (원고에 그대로 적을 것):** 확인 data의 상한 탓 놓침 시간은 34시간 중 6시간뿐 (작은 n); 완벽한 검토 가정; 후보 검출기는 LFDCS가 아님; N은 현장 20 %에 맞춘 것이지 byte 재현이 아님; label 기준 recall은 S도 0.919 (후보 검출기 한계가 남음 — 상한이 아니라 검출기 몫)
- **문제 A에 대한 결론:** '기록은 node에 있고 요구 주기가 link 주기보다 길다'가 성립하면, 같은 8 kB/h에서 저장 후보를 순위 · 되먹임으로 고르는 것이 현행 시간 순 전송의 상한 탓 놓침을 없앤다 (참고래 확인 data, 지진 X122b와 같은 방향). 다음: 펀치라인 (59.1) 확정은 정진님 확인 뒤; 원고 구조 재편과 venue는 그 다음

## 61. 문제 A 선행연구 (12/3 20:51; 출처: tmp/me/paper/1203-probA-prior-systems.md, 1203-probA-prior-downlink.md; 아래 핵심 인용은 PDF 원문 대조함)

**61.1 정정:** 57.3의 '무엇을 요청할지 고르는 방법과 그 성과는 어느 문헌에도 없다'는 현장 관행 조사 범위에서 나온 과장이었다. 연구 문헌에 있다:
- **Lance (SenSys 2008):** node가 data 단위마다 몇 byte 요약을 보내고 ("a concise summary si of the contents of the ADU", p.172), base station이 policy module로 가치를 매겨 가치/비용 순으로 저장 raw를 당겨온다. 화산 현장에서 data의 약 11 %를 내려받아 최적의 99.5 % / 93.3 %. 가치는 더하기 (knapsack), 마감 개념과 '받은 것의 확인' 되먹임은 없음
- **CarTel / ICEDB (SenSys 2006):** 연결마다 요약을 보내고 뭍이 우선순위 순서 (예: 덜 받은 구역 먼저)를 돌려줌 (ICEDB 원 논문 PDF는 미확보)
- **Europa Clipper onboard 설계 (Wagstaff KDD 2019, p7):** 관측을 priority bin에 저장, 여러 downlink pass에 걸쳐 보냄, "This table can be updated at any time by commands sent from Earth"
- **RAPID (SIGCOMM 2007):** DTN에서 contact마다 utility 순서로 보내고 packet마다 deadline, ack로 전달된 packet 삭제
- **DMON/LFDCS:** 우리 baseline F 그대로 (시간당 8 kB까지 실시간 전송, 순위 · 이월 · archive 요청 없음; 읽은 두 문헌 범위)

**61.2 우리 결과를 선행연구에 비추면:**
- 지진 X122b ('목록 먼저, 순위로 raw 요청')는 Lance와 같은 구조 → 기여로 주장 못 함 (Lance를 해양 node에 적용한 확인)
- 참고래 F → R1 (0.824 → 0.912)은 점수 순위 효과 (Lance · RAPID 계열), D (이월)는 저장 + 지연 여유 (Europa 다중 pass, RAPID 계열)
- 검토한 문헌 (34편)에서 찾지 못한 것: 하나의 확인으로 그 group (시간대)의 나머지 item 가치가 0이 되는 **group 단위 확인 목표**와, **사람 검토 결과**를 node로 되돌려 확인된 group을 건너뛰는 것; '마감 > link 주기'로 정의한 SLO. 그런데 우리 data에서 이 부분 (S0 → S)의 몫은 작았다: X125 개발 data N에서 0, N/2에서 0.910 → 1.000; 확인 data에서는 0
- **결론 (검토한 범위 안):** 문제 A에서 효과가 큰 요소 (순위, 이월)는 선행연구에 있고, 새로울 수 있는 요소 (group 확인 되먹임)는 효과가 작다. 문제 A 단독으로는 기여가 얇다

**61.3 추천 (자동화 기간 규칙대로 진행하되, 방향 결정은 정진님 확인 사항으로 남김):**
1. X126을 끝까지 돌려 S0 → S (되먹임)의 몫을 큰 표본에서 잰다. 몫이 크면 group 확인 목표를 기여 후보로 유지, 작으면 버린다
2. 원고의 중심은 증명된 부분 (고정 시작 schedule의 S5 · 읽기 하한, warm-up = streaming 정확도, page-local의 예측 불가 손실)으로 두고, 문제 A의 현장 근거 (DMON 67 %)와 X125 · X126은 '저장 기록이 왜 필요한가'를 보이는 응용 절로 넣는 안을 1순위로 추천한다. Lance · CarTel · RAPID · Europa는 Related Work에 넣는다
3. ICEDB 원 논문 (또는 MIT thesis), Baumgartner 2013 JASA, LFDCS Reference Guide를 확보해 DMON 전송 순서와 ICEDB 되먹임을 확인한다 (미확보)

## 62. X126 결과 해석 (12/3 21:39; results/X126_ccb_retrieval.md)

- **판정 (Cape Cod Bay 2019, 75 node-day, 상한 없이 확인되는 시간 1,143, X125 설정 그대로):** 실행 가능 (F 놓침 240시간), G · P1 · P2 · P3 · P4 모두 지지. F 0.790, R1 0.979, D 0.900, S0 1.000, S 1.000, S (하루 1회 검토) 1.000; S가 F보다 나쁜 node-day 0 %
- **요소별 몫 (61절 질문):**
  - 순위 (F → R1): +0.189 — 가장 큼 (Lance · RAPID 계열, 선행연구)
  - 저장 + 이월 (F → D): +0.110 (Europa 다중 pass · RAPID 계열)
  - 순위 + 이월 (S0): 1.000 — 둘을 합치면 N에서 이미 다 찾음
  - 검토 되먹임 (S0 → S, 선행연구에서 찾지 못한 부분): N에서 0, N/2에서 0.970 → 1.000 (34시간), 2N에서 0. 예산이 빠듯할 때만 몫이 있음
- **해석:** X125와 같은 방향을 큰 표본 (놓침 240시간)에서 확인했다. '기록을 저장해 두고 순위로 골라 지연 여유 안에서 보내면, 같은 8 kB/h에서 현행 시간 순 전송의 상한 탓 놓침 (21 %)이 없어진다.' 다만 효과의 대부분은 선행연구에 있는 요소 (순위, 이월)에서 오고, 새로울 수 있는 되먹임은 빠듯한 예산에서만 기여한다 → 61.3의 추천 (문제 A는 원고의 응용 절, 'Lance 계열을 해양 현장 실패 조건에서 확인')을 유지
- **한계:** 검토자 = 공개 CNN (사람 아님, 같은 검토자 기준 상대 지표); 5대는 같은 만 안; 후보 검출기 · τ · N은 DCLDE 2013에서 정해 그대로 씀

## 63. 원고 v7: 주장의 축을 바꾼 문제 · SLO · 펀치라인 · 논증 (12/3 21:45, 정진님 "진행하자"; 원고 수정 전)

**63.0 X124 규칙과의 관계:** X124 규칙의 결정 'S5를 중심에서 내린다'는 그대로 따른다. 같은 규칙의 '짧은 논문으로 줄인다'는 내가 상의 없이 넣은 부분이라 (정진님 지적, 12/3 16시대) 따르지 않고, venue는 정진님 결정으로 둔다 (지금 결정: IoT-J로 진행).

**63.1 문제 (근거: 57절, 61절):** 원격 지구물리 node는 원기록을 flash에 다 갖지만, link 상한 안의 일부만 보내고 무엇을 보낼지는 배치 전 고정 trigger와 '시간 순으로 상한까지'가 정한다. 그래서 기록된 것을 잃는다 (MERMAID 213개 중 10개, DMON 놓침의 67 %, 화산 589개 중 101개). 저장 기록을 쓰려면 node가 두 가지를 해야 한다: (i) 배치 뒤에 정한 설정으로 현장 검출기 (재귀 running mean, recursive STA/LTA)를 저장 page 위에서 다시 돌려 후보 · 답을 만든다; (ii) 상한 안에서 무엇을 보낼지 고른다.

**63.2 SLO (요구마다 근거):**
- S1 정확도: 다시 돌린 답이 같은 θ의 streaming trigger만큼 정확 (recall 0.95의 byte ≤ 1.05×). 근거: 사용자는 현장 검출기를 신뢰하고 그 설정으로 묻는다; 다시 돌리며 recall을 잃으면 저장 기록의 값이 사라진다 (page-local이 Alaska · 고래 call에서 실제로 잃음)
- S2 link: 답이 link 몫에 맞음; 참고래 SLO-W (8 kB/h, 시간 단위 presence 24시간 안), 지진 SLO-E (dial-up 몫, 보이는 지진 raw 1일 안)
- 재현성 (구 S5)은 요구가 아니라 부수 성질: 고정 시작이면 host가 어떤 답이든 bit 단위로 다시 계산 (감사 · cache). 운영점에서 continuous warm-up의 질의 의존은 드물다 (X124 0.18 %, coincidence trigger 0.9 %)는 것을 원고에 그대로 적는다

**63.3 펀치라인 (v7):** '원기록을 flash에 둔 telemetry 빈약 node에서, 현장의 재귀 trigger를 page 번호로 고정한 시점에서 warm-up해 다시 돌리면 어떤 재계산보다 적은 읽기로 streaming 정확도를 얻고, 저장된 후보를 사용자 마감 안에서 순위로 골라 보내면 현행 buoy의 시간 순 전송이 상한 때문에 잃는 것을 되찾는다.'

**63.4 논증:**
1. θ는 배치 뒤에 정해지므로 상태를 저장할 수 없다 → page의 답은 읽은 page에서 계산되고, 남는 설계 변수는 재귀의 시작점 (구 논증 유지)
2. 시작점 선택지: page-local (읽기 0, 정확도 data 의존 — 명제 P), continuous warm-up (질의에 의존), 고정 시작 (명제 C) — 읽기 하한 (명제 opt)
3. 예측 · 확인: 고정 시작 warm-up = streaming (OBS 세 배치 1.00× / 0.80× / 0.999×, call 0.03 이내); page-local은 예측할 수 없이 잃음 (Alaska 2.76×, call −0.11 – −0.20, ρ_E 상관 0.02) → 기본값 warm-up
4. 저장 기록의 값 (Lance 계열, 선행연구 명시): catalog 조회 38–42 / 45 대 13 (SBD); 순위 요청이 Z5 raw를 하루 안에 (1.00, 고정 trigger 0.00–0.57); 참고래 8 kB/h에서 시간 순 0.79–0.82 → 저장 순위 1.00 (X125, X126). 순위 · 이월이 효과의 대부분, 검토 되먹임은 빠듯한 예산에서만
5. 구현: read-path datapath, bit-exact, sky130 (구 원고 유지)
- **정직하게 적을 것:** X122b seen data G10B에서 S 0.73 < F 0.93; 참고래 검토자 가정 (X125 완벽, X126 CNN); 고정 시작의 정확도 이득은 Alaska 한 station에서 나옴

**63.5 원고 변경 목록:** 제목 · abstract · 서론 (S5 동기 → 저장 기록 활용), System (S5 → 재현성 성질, SLO-W 추가), Related Work (+Lance, CarTel/ICEDB, Europa, RAPID; DMON), 평가 (+Gorda X123, +'What the stored record recovers' 절: X122b · X125 · X126, 그림 1개; 일관성 절에 X124), 한계 · 결론. 그 뒤 가상 리뷰 (새 data 반영이므로 해당)

## 64. X127 결과 (2026-12-03 22:13): 같은 θ에서 고정 시작은 streaming과 event 단위로 같다

- P1 지지: event Jaccard 합산 0.9915, 최저 0.979 (FS01B). P2 지지: 정답 지진 검출 12 station 모두 같음 (90 / 99, 세 방법 동일)
- 하루 재시작 (자정 page 통계, warm-up 없음)이 더 가깝다 (0.9998). 해석: 하루 재시작은 stride 하루짜리 고정 시작 schedule이다. 질의 독립이지만 짧은 조회는 그날 시작부터 읽어야 한다. 정확도는 C1에서 구속 조건이 아니고, 차이는 읽기에 있다 → A8 E4 (read가 구속인 영역에서 명제 opt의 의미)를 원고에서 정면으로 다루는 근거
- 원고: 'Event agreement at the same configuration' 문단 추가 (sec:eval:eq)

## 65. X128 결과 (2026-12-03 23:36): 몫을 다 쓰는 고정 trigger와 비교하면 조회 이득은 사라진다

- P1 불지지: 정답 가중 B1 0.697, 조회 0.717 (+0.020 < +0.10). P2 불지지: Gorda만 조회 우위 (0.79 vs 0.52), Cascadia · Alaska는 B1 우위
- 고정 결정대로 abstract · 결론에서 '3배' 삭제, 본문에 X128 결과 추가
- 근본 원인 해석: (1) θ0가 몫을 적게 써서 생긴 차이였다. 조용한 배치에서는 보이는 지진이 그날 가장 센 transient라서 '진폭 순 9개'가 이미 잡는다. (2) 조회의 θ는 일일 목록용 운영점 (X124 θ, 큰 k)이었고 조회 답 형식 (창 안 첫 trigger)에 맞춰 고르지 않았다. B1은 자기 지표로 구조를 골랐으니 비대칭이다. 원리: 질의 시점 설정은 질의 형식에 맞춰 골라야 한다 (이 논문의 전제 자체). 다만 이것은 결과를 본 뒤의 해석이므로 새 data (X129 Blanco)에서 새 규칙으로만 확인한다

## 66. X129b · X132 결과 (2026-12-04 04:33): 큰 표본은 W1에서 확인, 형식에 맞춘 조회는 새 배치에서 앞선다

- X129b W1 (AACSE 새 8 station, 정답 44) 종합 지지: 고정 시작 = streaming (byte 1.000, recall 차 0). W2는 정답 12로 가능성 미달 (보고: 0.997). Blanco 두 창은 정답 16 · 8로 미달 (보고: 1.001). OBS 지지 배치는 이제 네 개 (X116b, X120, X123, X129b W1)
- X132 지지: 새 16 unit에서 B1 0.500 → 조회 0.929. B1이 무너진 곳은 하루 후보가 많은 잡음 station (WD52 0/8, LA30 W2 0/2): 진폭 순 9개가 잡음 transient로 채워진다. 조회는 catalog가 시각을 주므로 잡음 수와 무관하다
- 정직하게 적을 것: 개발 12 station에서는 같은 방법으로 동률 (0.756). 조회 이득은 배치의 잡음 정도에 달려 있다 (X128의 Gorda, X132의 AACSE 새 station). 원리: 몫을 다 쓰는 고정 trigger는 그날 가장 센 transient가 지진일 때만 지진을 보낸다. 조회는 그 가정이 깨지는 배치에서 이득이 난다
- 원고 (X132 고정 결정): '질의 형식에 맞춘 설정이면 조회가 앞선다 (새 배치에서 확인)'를 X128 문단 뒤에, 개발 동률과 함께 적는다

## 67. X130 결과 (2026-12-04 06:05): 압축 원본은 dial-up 단일 channel에는 실린다

- 수직 channel 하루 무손실 2.9–5.9 MB (dial-up 몫 4 MB 안 8/12), 다성분 10–21 MB (0/7), SBD 몫은 압축 하루의 0.0025 % 이하. 세 예측 모두 지지
- 원고 범위 정리 (고정 결정): 선택 (목록 · 조회 · 순위 요청)이 필요한 경우를 다성분 node, SBD link, float로 한정해 적는다. 잡음 많은 station (Gorda 3곳, FS20B)은 단일 channel도 넘는다

## 68. X131 결과 (2026-12-04 06:33): 네 class 중 셋은 그대로, 육상 지진은 빽빽한 운영점에서 어긋난다

- 공중음파 (Yasur 5), 구조물 (MIK, MIKB), 환경음향 (Powdermill 14 unit): 설정별 J 중앙값 0.991–0.994, 모든 설정 J ≥ 0.95. 음향 검출률 차 0.0003
- 육상 (Kīlauea 6): J 중앙값 0.991이지만 설정 85 %만 J ≥ 0.95 (P2 불지지). 어긋남은 T_b = 32 (0.32 s) 설정과 SBL (하루 사건 약 12,000)에 몰려 있고, 고정 시작이 streaming 사건의 일부를 빠뜨린다 (n_fix < n_str, m_fix ≈ n_fix)
- page-local은 같은 설정에서 J 0.43–0.77 (보고): 고정 시작과 page 단독 시작의 차이가 다섯 class 모두에서 크다
- 원인 해석과 원리: L*는 처음 상태 차를 ε배로 줄인다. 필요한 ε는 운영점의 사건 수 탄력도에 달려 있다 (빽빽할수록 작은 ε). 명제 A는 이미 ε를 매개변수로 둔다; 빠진 것은 ε를 운영점에 맞춰 고르는 규칙이다. X133에서 새 기간으로 확인

## 69. X133 결과 (2026-12-04 07:44): ε를 줄이면 육상 지진도 같다; 원인은 사건 밀도가 아니다

- 지지: ε = 0.005에서 X131 land 모든 설정 J ≥ 0.95 (0.9998), 새 기간 0.9999, 검출 차 0
- 불지지 (M1): 사건 밀도는 어긋남을 예측하지 못함 (−0.23). 68절의 '탄력도' 해석은 철회
- 탐색 (결과 뒤): 어긋남은 T_s와 함께 커지고 (+0.31) T_b가 짧을수록, 간헐적 station (SBL)에서 크다. 해석: 잔차 = ε × 처음 차이이고, 처음 차이 (page 통계 대 장기 상태)는 시정수가 page보다 길수록, 신호가 간헐적일수록 크다. 새 기간은 ε = 0.05로도 통과 → 처음 차이는 기간 (활동 상태)에 달려 있다. 원리: ε는 최악의 처음 차이에 맞춰 보수적으로 고르고, 비용은 읽기 ln(1/ε)배
- 원고: '다섯 신호 class에서 streaming과 같은 event; 보수적 ε는 warm-up 1.77배' (충분함만, 필요함은 아님)
- 남은 것: OBS X129b W1 F4 (0.989)에 ε = 0.005를 시험하지 않음 (원고에 적음)

## 70. X134 결과와 A9 리뷰 (2026-12-04 07:50)

- X134 지지 (같은 data): OBS 일치도 부족 (0.989)도 ε = 0.005로 0.9995. ε 원리가 육상과 OBS 모두에서 같은 방향. 새 data 확인은 아님
- A9 남은 큰 항목 (새 실험 또는 구조 결정 필요): E1 읽기 하한이 C1에서 구속 조건이 아님 (자정 재시작이 정확도 같음) → 읽기가 비싼 배치 (1 kHz 진동, 고속 음향)에서 하한의 값을 직접 보이거나 하한을 보조 결과로 내림; E3 station별 표 (정답 수, R* 0.8/0.9 민감도); E4 θ0 기준선의 공정성 (X128/X132로 일부 답함); E8 실제 MCU · NAND · SBD 시스템 증거 없음. 명제 2 하한의 가정 (단일 pass, 재읽기 없음)을 명제 문장에 넣을 것

## 71. 기준 배치 C2 추가 (2026-12-04 08:57, 사용자 '추천대로', 펀치라인 유지)

- **펀치라인 (유지):** 현장 재귀 trigger를 저장 기록 위에서 다시 돌릴 때, page 번호로 정한 출발점에서 예열하면 streaming과 같은 답을 가장 적게 읽고 얻는다
- **문제 (A9 E1):** C1 (link가 구속인 OBS)에서는 읽기가 하루 예산의 약 2 %라 읽기 하한이 구속 조건이 아니다. 자정 재시작도 정확도가 같다
- **C2 (읽기가 구속인 node):** 고속 음향 · 진동 node (AudioMoth 32–44.1 kHz). 하루 1.35–1.86백만 page. 조회 하나에 재시작 방식은 재시작 이후 전부를 읽는다 (파일 단위 3시간이면 하루 예산의 수 %, 자정이면 수십 %). 정해진 출발점은 q + L + s page
- **논증:** C1에서 이 방법의 값 = 정확도 · 같은 답 보장 (X127, X131); C2에서 값 = 읽기 하한 (명제 opt). 둘 다 같은 schedule에서 나온다
- **예측 (X136, FPGA 측정):** 조회마다 board 답 = 기준 model (bit 단위), 겹치는 조회의 공유 page 답이 같다, streaming과 J ≥ 0.99, 읽기 ≤ q + L + s, 조회 에너지는 재시작 방식의 1/100 이하
- **flash · link는 emulate한다 (사용자 12/4: FPGA 한정, emulation 연구 허용):** flash emulator의 tR (2,500 clock)과 page 읽기 에너지 (9.7–31 µJ, datasheet)를 명시한다

## 72. X136 결과와 실패 해석 (2026-12-04 10:09)

- **지지:** board 답 = 기준 model (720 요청, 3.6.4 stagger 포함), 겹치는 두 요청의 공유 page 답 일치 (360/360), streaming과 J ≥ 0.99 (k 3.0; 짝 정의는 X137로 재확인 중), 답은 2.4 kbit/s에서 중앙값 11.5 s · dial-up 몫의 0.09 % (raw 창은 437 s)
- **불지지 P4 (t_dev 선형 model):** 원인 = 장치 시간에 시험 통로 (UART event 송신)가 섞임. **원리:** 측정 시간은 계산과 통로로 나눠야 하며, 읽기 하한이 예측하는 것은 계산 · 읽기뿐이다. 개선: t_tx를 빼고 재확인 (X136b P4')
- **불지지 P5 (파일 단위 재시작 ≥ 1 %):** 원인 = 재시작 비용은 재시작 이후 경과 × 쓰기 속도, 3시간 이하 파일이면 하루 예산의 1 % 미만. **원리:** 읽기 하한의 이득은 비 R = (Δt·r/P + q)/(q + L + s)로 정해지며, 하루 예산 비율은 이 비와 page 에너지의 곱. 펀치라인 ('가장 적게 읽고')은 비로 진술하고, 절대 비율은 재시작 간격 (자정: 6.6–21 %, 3시간 파일: 0.7–2.3 %)과 함께만 쓴다 (X136b P5')
- **새로 발견한 측정 결함:** J의 짝이 1:1이 아니었다 (X136 한 방향, 이전 시험은 min 상한). 원리: 일치도는 짝을 1:1로 셀 때만 합집합과 맞는다. 모든 J를 1:1로 재채점 (X137)

## 73. X136c · X137 · X138 결과와 설계 규칙 (2026-12-04 13:27)

- **X136c (지지):** 촘촘한 음향 event에서 ε = 0.005가 1:1 J를 0.977–0.991에서 0.998–1.000으로 올렸다 (board bit 단위 유지). §72의 원리 (잔차 ε × 초기 불일치가 촘촘한 event의 경계를 옮긴다)를 새 예측으로 확인
- **X137 (Q2 불지지 1건):** 1:1 재채점은 지진형 J를 거의 바꾸지 않았고 (event가 드묾), 음향 X131만 0.99 아래로 내려갔다. 원리: 예전 짝 세기 (두 방향 중 작은 값)는 한 event가 여러 event와 짝지어져 촘촘한 신호에서만 J를 부풀린다. 따라서 J가 부풀려진 곳 = event가 촘촘한 곳 = ε가 커서 경계가 움직이는 곳, 같은 원인
- **X138 (지지):** 같은 data에서 ε = 0.005가 음향 J를 0.9995로 회복
- **설계 규칙 (원고 반영):** 일치도 목표 0.99에서는 event가 촘촘한 신호 (land, 음향)에 ε = 0.005 (warm-up 1.77배)를 쓴다. 드문 지진 (OBS)에서는 ε = 0.05로 충분하다 (X127, X134는 0.005에서도 성립). 펀치라인은 바뀌지 않는다
- **C2 결과의 위치:** 읽기가 구속인 음향 node에서 schedule의 값은 읽기 하한이다: 조회당 0.35–1.12 mJ, 자정 재시작은 4.9–15.7 J (6.6–21 %). 절대 비율은 재시작 간격에 달려 있어 비 R로 진술한다 (§72)

## 74. A10 E1 · E3 대응 (사용자 승인 '진행하자', 2026-12-04 14:20)

- **E1 (조회 시점 θ의 이득):** 펀치라인 (읽기 하한 + streaming과 같은 답, 재현 가능)은 그대로. 동기 문장만 좁힘: '나중 설정으로 되찾는다' → '나중에 보내지 않은 것을 요청한다'. 회수 이득은 주로 기록을 보관한 데서 나오고 (write-time 낮은 문턱 log 41/45, 몫 전체 고정 trigger 0.70 vs 0.72), 조회 시점 설정의 이득은 잡음 많은 새 station (X132, 0.93 vs 0.50)에서만 보였다고 초록 · 서론에 명시. 결과에 맞춘 주장 변경이 아니라 기존 결과 (X117, X118, X128, X132)에 맞게 과장을 걷어냄
- **E3:** 측정 · emulate · model · 추정 상태 표 (Table, tab:measured) 추가

## 75. X139 · X140 결과와 원리 (2026-12-04 17:06)

- **X139:** truth SNR 10에서 20/20 지지, SNR 3에서 13/20 불지지 (이탈은 X129b W1에만)
- **X140 (불지지, 7/8):** ε = 0.005가 6/7을 회복 (촘촘한 운영점 원리와 맞음). 남은 WS74는 원인이 다르다: 같은 문턱에서 event 1개 (21개 중) 차이가 recall 0.95 운영점을 문턱 격자 한 단계 옮긴다 (탐색)
- **원리:** 'recall 고정점의 byte' 지표는 station당 truth가 작고 (≈20), truth가 잡음 근처 event를 포함할 때 event 1개 차이를 문턱 격자 간격만큼 증폭한다. 이 지표의 해상도 = 1/n_truth와 문턱 격자의 곱. 따라서 (a) byte 주장은 SNR ≥ 5 범위로 한정, (b) 기준 독립 비교는 event 일치도 J (X127, X134)가 맡는다
- **새 예측 (필요 시):** 문턱 격자를 2배 촘촘히 하거나 운영점을 recall 0.9로 두면 SNR 3에서도 WS74가 5 % 안으로 들어온다 — 이번 마감 전에는 돌리지 않음

## 76. X142 결과 (C2, A11 E1) (2026-12-04 17:24)

- 연속 warm-up (조회 시작 L page 앞 한 run)은 정확도에서 schedule보다 약간 낫다 (첫 page 이후 warm-up이 L보다 길다) — schedule의 값은 정확도가 아니다
- 대신 겹치는 조회에 다른 답을 준다: ε 0.05, k 3에서 최대 37 % 조회, ε 0.005에서도 3 %. schedule은 이를 최대 s − 1 page (중앙값 0–3)로 막는다
- 정리: schedule = '재현성 보장의 최소 읽기 가격' (명제 opt). C1 · C2 모두 이 진술로 일관. 정확도 주장 (streaming과 같은 답)은 ε 선택이 맡는다

## 77. X141 결과와 원리 (2026-12-04 17:55)

- 불지지: 배치 뒤 고른 설정의 조회 = 배치 전 설정의 낮은 문턱 log (0.929). 원인: catalog 조회는 '예측 도달 근처에 trigger가 있는가'를 묻고, 보이는 지진 (SNR ≥ 5)은 낮은 문턱이면 어떤 설정으로도 잡힌다
- 원리: 조회 시점 설정의 회수 가치는 log에 없는 특징 (다른 대역 · 검출기)을 묻는 질의에서만 생긴다. 그런 질의 (X118 고래 존재)는 1단 trigger로 부족했다. 따라서 이 논문의 재실행 가치 = 재현성 (X142: 연속 warm-up은 겹치는 조회 37 %까지 다른 답) + 읽기 하한 (C2: 재시작 대비 10⁴배)
- 펀치라인 (읽기 하한 + streaming과 같은 답, 재현 가능)과 일치. '나중 설정으로 회수'는 주장에서 뺀다 (A10 E1, A11 E2 해소)

## 78. X143 (checkpoint 격자, A12 E2) (2026-12-04 18:00)

- 격자 안 θ: C1에서는 write-time checkpoint (48 B/page, 하한 0.15 %/day)가 schedule보다 싸고 정확하다 (하루 조회 약 100회 미만이면). 정직하게 인정
- schedule이 필요한 곳: (a) 격자 밖 θ (다른 대역 · 검출기 · 시간 상수 — 배치 전에 모르는 사용자), (b) 읽기 구속 node (C2: checkpoint 하한 16 %/day)
- 펀치라인 범위는 '배치 전에 정하지 않은 θ에 대한 재현 가능한 재실행의 최소 읽기'로 유지

## 79. X144 결과 (2026-12-04 19:27)

- ε = 0.005 설계 규칙이 겹치지 않는 새 data (OBS 세 창)에서 확인됨 (J 0.9998). A12 E3의 '같은 data에서만 확인' 지적 해소. ε = 0.05는 0.990–0.995로 기준 근처 — 규칙 '촘촘하면 0.005, 보수적 기본값 0.005'와 일치

## 80. X145 결과 (2026-12-04 22:04)

- ε 0.05의 '≥ 0.99' 값은 station 표본 불확실성 안에서 0.99와 구별되지 않는다; ε 0.005는 0.999 이상으로 확실히 분리된다. 설계 규칙 (보수적 기본값 0.005)의 근거가 점추정에서 구간으로 강해짐. 등록 판정은 점추정 기준 그대로 (다시 판정하지 않음)

## 81. X146 결과 (2026-12-04 22:24)

- C2 근거가 site 둘 (Powdermill AudioMoth, Ithaca BirdVox 6대)로 넓어짐. 원리 재확인: 연속 warm-up은 정확도는 비슷하거나 약간 높지만 겹치는 요청의 답이 갈림 (상태 오차가 0이 아니면 event 경계가 움직임) — schedule은 s − 1 page 이하의 추가 읽기로 이를 없앤다. ε 0.005는 두 site 모두에서 schedule J ≥ 0.998

## 82. 평가 범위: 해양 domain만 (2026-12-04 22:27, 사용자 결정 '해양만'; 24 · 71절의 범위를 좁힘, 펀치라인 유지)

- **이유 (사용자):** 정의한 문제 (MERMAID 같은 telemetry가 빈약한 해양 지구물리 node) 안에서의 범용성을 주장하므로, 근거도 그 domain 신호여야 한다. MERMAID 연속 buffer는 공개되지 않으므로 OBS · hydrophone 기록이 대리
- **C1:** OBS 20 station, hydrophone 지진, 해양 고래 call (그대로)
- **C2 (읽기가 구속):** 육상 새 녹음기 (AudioMoth, BirdVox) 대신 해양 kHz hydrophone (SoundTrap 48 kHz, NOAA SanctSound)로 다시 확인 (X147, 규칙 먼저). FPGA board 측정 (X136)은 data 종류와 무관한 bit-exact · 읽기 하한 증거로 남기되, 정확도 · 일관성 주장은 해양 data로
- **본문에서 뺄 것:** Kīlauea 육상, 구조 진동, infrasound, 새 call, AudioMoth C2 정확도 → supplement의 'domain 밖 참고'. ε 0.005 규칙의 근거는 해양 (X129b W1, X144 세 창, X147)으로

## 83. 문제 정의로 돌아감: MERMAID float 조건 (2026-12-04 22:29, 사용자 '그 신호가 MERMAID float에서 측정되는 게 아닌데 왜 PACT에서 고려되어야 하나')

- 82절의 '해양 kHz C2' (X147)는 철회. MERMAID는 hydrophone 약 40 Hz만 잰다 → kHz 녹음기 (C2)는 문제 밖
- 1단 범용 = MERMAID가 재는 신호들 안의 범용 (지진 도달 (P · T-phase), 대역 안 고래 call, 다른 해역 · 잡음 조건), sensor 종류 사이의 범용이 아님
- **결정 (2026-12-04 22:30, 사용자 'MERMAID 신호만'):** 주 증거 = MERMAID 대역의 hydrophone · 압력 신호. OBS 주 시험을 압력 channel (BDH)로 다시 (규칙 먼저), hydrophone 지진, 대역 안 고래 call. C2 · 육상 · 구조 · infrasound · 새는 supplement로. 읽기 하한은 명제 + board 측정 (data 종류 무관)으로 남김. OBS 수직 지진계 결과도 본문 주 증거에서 내림 (BDH 결과로 대체)

## 84. MERMAID에서 일관성의 값 (2026-12-04 22:45, 사용자 '이득이라는 것이 일관성 아니었나?')

- 지금까지는 답이 갈리는 빈도 (0.18 %, 6.2 %)만 쟀고, 리뷰어는 '드물다'로 읽었다. MERMAID에서 R은 정합성 조건이다: (i) 도달 시각 산출물의 재현, (ii) 여러 접촉에 나뉜 답을 잃은 page만 다시 물어 합치는 프로토콜의 성립
- 고정 시작은 이 조건을 가장 적게 읽고 만족한다 (명제). 확인: X149 (pick 시각 · 조각 합치기)
- 결과 동결: 12/6 (사용자 '이번 주에 결과를 다 끝낸다')

## 85. X148 결과와 원인 해석 (2026-12-05 00:24)

- **결과:** P2 지지 (고정 시작은 streaming이 recall 0.95에 닿는 곳마다 닿음, 11/11), P1 불지지 (byte 비 5 % 안 9/11). 압력 channel의 visible 지진은 28개 (수직 약 200), station당 1–3개가 대부분
- **근본 원인:** 시험의 event 정의가 문제의 node와 맞지 않았다. truth는 200 km 안 국지 지진의 3–20 Hz 도달인데, 압력 센서에서 이 대역은 잡음 (선박 · 생물 · 해양)이 커서 거의 안 보인다. MERMAID가 노리는 것은 원거리 (teleseismic) 지진의 P파 (tomography용)이고 대역도 더 낮다. 수직 지진계에서 국지 지진이 많이 보였던 것은 sensor가 달랐기 때문이다
- **일반 원리:** 시험이 문제를 재현하려면 신호 (sensor)뿐 아니라 event 정의 (대상 · 대역)도 기준 node의 목적과 맞아야 한다. 그리고 event 수가 적은 정확도 지표 (byte-at-recall)는 truth와 무관한 지표 (같은 θ의 event 일치 J)로 보완해야 한다 (X145 결정: J가 주 지표)
- **개선 · 새 예측:** X151 — (a) truth와 무관한 J: 20 압력 channel 모두에서 고정 시작 vs streaming의 같은 θ event 일치 (ε 0.005 J 중앙값 ≥ 0.99); (b) MERMAID 대상: 같은 압력 data에서 원거리 지진 (M ≥ 5.5, 30–95°) P파 조회
- **주장은 바꾸지 않는다:** P1 불지지는 원고에 그대로 보고

## 86. X149 결과 (2026-12-05 01:10)

- 예측대로: 강한 도달의 pick은 연속 warm-up에서도 거의 안 움직임 (0/27) — '드물다'는 기존 관찰과 같음. 그러나 조각난 답을 합치면 연속 warm-up은 7.9 %의 station-day에서 목록이 달라짐 (고정 시작 0). MERMAID의 접촉 · 재요청 프로토콜에서 R은 정합성 조건으로 작동한다는 84절 논증이 확인됨
- 원고: 일관성 절을 Ridgecrest (육상) 대신 이 결과로 교체

## 87. X151 결과 (2026-12-05)

- **결과 (규칙: SPEC/experiments.md X151, 계산 전 고정):** A1 · A2 · B1 · B2 모두 지지. (a) 압력 channel 20개, deployment 창 4개, 설정 27개: ε 0.005에서 창마다 J 중앙값 0.9992–1.0000 (최저 설정 0.9954), 모든 설정 J ≥ 0.95. ε 0.05에서는 중앙값 0.983–0.995, 최저 0.905 (J ≥ 0.95 비율 0.89–1.00). (b) 원거리 지진 P (ComCat M ≥ 5.0, 30–95°, 1–10 Hz, SNR 3): visible 382개, 조회 10,314개 (382 × 27); ε 0.005에서 streaming pick 1,191개 중 같은 sample 0.998, 검출 여부 일치 0.9998 (ε 0.05: 0.966, 0.9975)
- **85절의 원인 해석이 확인됨:** truth와 무관한 J와 MERMAID 대상 (원거리 P)으로 바꾸자, 압력 channel에서도 고정 시작이 streaming의 event를 재현했다. ε 0.005 선택 (명제 a의 warm-up 길이)이 이 data에서도 맞다
- **표기 정정:** 85절의 '(M ≥ 5.5)'는 잘못 적은 것이다. 등록된 규칙 (experiments.md X151 (b))과 실행은 M ≥ 5.0이다
- **원고 (결과 전 고정한 대로):** A 지지 → 압력 channel의 J를 정확도 결과에 넣음 (Section eval:eq 'Pressure channels' 문단, 서론 기여 목록). B 지지 → 원거리 P pick 재현 문장. 발표 S11에 같은 숫자

## 88. 프레이밍: R은 목표가 아니라 수단 (2026-12-05, 사용자 제공 외부 리뷰 두 건)

- **문제:** 'bit 단위로 같은 답'을 목표로 내세우면 '잡음 많은 data에서 1 LSB나 경계 event 몇 개가 대수인가, 단일 조회 pick도 안 바뀌었다 (0.18 %)'는 반문을 받는다
- **논증 순서 (원고 abstract · 서론 · System R 문단 · 결론에 반영):**
  1. 묶는 것은 에너지가 아니라 link: 간헐적이고 message를 잃는다
  2. 그런 link에서는 답이 node 상태 없이 복구되고 검증될 수 있어야 한다 → 각 page의 답이 query와 무관해야 한다 (R)
  3. R을 주는 가장 단순한 방법 (자정 재시작)은 읽기가 많다 (보드 조회 중앙값 124배). 고정 시작 schedule은 R을 증명된 최소 읽기 q + L + ⌈L/(m−1)⌉로 준다
  4. 정확도는 유지된다 (S1, J)
- **R의 값 (원고 문장):** 신호의 bit가 아니라 protocol. R이 없으면 합친 목록이 한 번에 받은 목록과 다를 수 있고 (7.9 %, 합의 catalog 8/84), cache된 entry가 재질의와 다를 수 있으며, 다시 계산한 host는 query 효과와 고장을 구별하지 못한다
- **범위 (정직하게 둠):** 단일 조회는 R이 거의 필요 없다 (0.18 %). R은 답을 나누고 합치고 검증할 때 필요하다
- 새 실험 없음. 숫자는 모두 기존 결과 (X149, X152, X150, X124)
