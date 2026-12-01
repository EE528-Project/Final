# 시스템과 workload 고정 (2026-12-01, ARGUMENT.md의 전제)

목적: 논문이 다루는 상황을 한 곳에 고정한다. 이후 모든 주장, 실험, 숫자는 이 시스템 위에서만 한다. 다른 data (참고래, ABZ, ECG, 지진)는 "다른 workload에서도 같은가"를 보는 보조로만 쓴다.

## 1. 상황 (한 문단)

철새 이동 감시용 무인 녹음기가 밤새 24 kHz audio를 flash에 쓴다. 연구자 (host)는 아침에 BLE로 붙어서 "어젯밤 flight call 후보"를 받고, 필요하면 특정 시각 주변을 다시 묻는다. 어떤 종과 대역을 볼지, threshold를 얼마로 할지는 **녹음 뒤에** 정한다. node는 raw 전체를 보낼 수 없으므로 (BLE로 하룻밤 5.5 h), flash를 읽으면서 **1단 범용 검출기**로 후보 구간만 골라 보내고, 종 분류 같은 2단은 host가 한다.

## 2. 시스템

| 구성 | 고정값 | 근거 / 출처 |
|---|---|---|
| node | RV32IM 50 MHz SoC + 읽기 경로 datapath (Artix-7 prototype; ASIC 추정은 sky130) | `hw/`, X73 |
| 저장 | SPI NAND, 4 KB 논리 page (2 KB page 2장), quad SPI 104 MHz (또는 MCU 한계 32 MHz) | W25N01GV datasheet, X64 sources. 하룻밤 1.73 GB라 1 Gbit보다 큰 part 가정 (page당 비용 같음) |
| radio | BLE 1M, DLE, 21.4 nJ/bit, 703 kbit/s | X64 sources |
| 전원 | 27 kJ (1년이면 하루 74 J) | x64_params |
| host | phone · laptop, 2단 분류기 (예: CNN)를 돌림 | 가정 |

## 3. workload

| 항목 | 고정값 |
|---|---|
| 신호 | 24 kHz mono audio, 밤 10 h = 421,875 page |
| event | 야간 flight call (수십 ms, 20 dB 핵심은 중앙값 5 ms), 2–9 kHz, 배경 (바람, 곤충, 비) 변화 |
| data | BirdVox-full-night (녹음기 6대, 하룻밤, call 약 35,000개, 사람 label). **신호의 출처와 대상 시스템을 분리한다 (12/1 사용자와 정리):** 녹음기 ROBIN은 Raspberry Pi Model B + WiFi의 networked ARU이고 전원은 명시되지 않았다 ("a battery" 한 단어; `tmp/me/paper/1201-birdvox-power.md`). 원래 data 규칙 (11/26: low-power node가 실제로 기록하는 **신호**)에는 맞는다 — 야외 24 kHz 새소리는 AudioMoth · Song Meter 같은 low-power 녹음기가 기록하는 신호 종류다. 논문에서는 BirdVox를 '신호'로만 쓰고, 에너지 · 지연 · 병목 주장은 대상 시스템 (2절의 energy-constrained node)에 대한 것으로 한정한다. 쓰지 않을 말: 'data를 battery node에서 얻었다', 'ROBIN의 전력을 아낀다'. 한계: 마이크 차이에 따른 SNR (ROBIN은 Knowles MEMS, AudioMoth도 MEMS — 같은 계열로 보이나 추정) |
| 질의 Q1 | 아침 전체 scan: 구간 = 밤 전체, 설정 θ = (FIR band, T_b, T_s, k)는 host가 정함 |
| 질의 Q2 | 점 질의: 한 page (85 ms) ~ 1분 (703 page) |
| 답 | event마다 8 B 기록 + 2단용 raw 창 128 sample (256 B) |

## 4. 1단 범용 검출기 (무엇을, 왜)

- **역할:** 2단 분류기에게 넘길 후보를 고르는 1단. 목표는 정밀도가 아니라 **정해진 전송 byte 안에서 call을 최대한 많이 남기는 것** (recall at byte budget). 정밀도는 2단이 맡는다
- **왜 범용인가:** 2단과 종은 녹음 뒤에 바뀐다. 1단은 신호 종류에 특화하지 않고 대역 (FIR)과 시간 상수, threshold만 host가 정한다
- **검출기:** 16-tap FIR (Q1.15, host가 정함) → running mean (baseline b, scale s, 시간 상수 T_b, T_s) → y − b > k C s이면 event. T_b ∈ {32, 128, 512}, T_s ∈ {512, 2,048, 8,192} sample (21 ms – 341 ms at 24 kHz), k ∈ [1, 6]
- **왜 적응형인가:** 밤새 배경이 바뀐다. 고정 threshold는 배경이 바뀌면 깨진다
- **지표:** 예산 = 참 event byte의 10배일 때 recall (예산 2–20배 곡선을 함께). 비교 기준은 처음부터 끝까지 읽은 stateful 검출기

## 5. 서비스 요구 (가정, 근거와 함께)

| 요구 | 값 | 근거 |
|---|---|---|
| S1 scan 시간 | BLE 연결 한 번 (몇 분) 안 | 현장 방문 · phone 연결 시간 (가정; 문헌 근거 보강 필요) |
| S2 scan 에너지 | 하루 예산의 소수 몫 (예: < 20 %) | 녹음 자체와 sleep이 대부분을 써야 함 |
| S3 점 질의 지연 | 1 s 이내 | 대화형 확인 |
| S4 일관성 | 같은 page는 어떤 질의에서도 같은 답 (R2) | host가 질의를 합치고 cache함 |

## 6. "history와 시간 상수" 상식과의 차이

**상식:** recursive filter는 시작 transient가 있다. 시간 상수의 몇 배만큼 과거를 먼저 돌리면 (warm-up) 된다. stream 처리에서는 처음 한 번만 하면 된다.

**이 시스템에서 상식이 깨지는 곳**
1. **warm-up이 질의마다, 실은 page마다 필요하다:** 질의는 아무 page에서나 시작하고 (Q2), R2 때문에 page의 답이 질의 시작점에 따라 달라지면 안 된다. stream처럼 "처음 한 번"이 없다
2. **시간 상수를 질의 때 고르고 길다:** T_s = 8,192 sample은 page (2,048)의 4배다. 수렴까지 평균 17.8 page를 읽어야 한다 (선택된 설정 기준). 질의마다 18 page를 더 읽으면 R3과 S3을 어긴다
3. **흔한 지름길 (국소 통계로 초기화, backcasting, robust 초기화)은 비인과적이다:** page 자신의 통계로 시작하면 그 page의 call이 시작 scale에 들어가 자기 threshold를 올린다. BirdVox에서 call의 절반을 잃는다 (등록 시험 두 번). trimmed, median 초기화, 거꾸로 pass도 회복하지 못한다

**우리 결론 (상식과 다른 점):** 필요한 것은 **수렴이 아니라 인과성**이다. 수렴에는 약 18 page가 필요하지만, 인과적으로 2 page만 거슬러 시작하면 stateful과 같은 recall이 나온다 (BirdVox 0.45 대 0.41, 독립 녹음기 7개 등록 동등). 남는 오차가 threshold 근처 표본에서만 문제가 되고, 시작 오차를 call이 없는 앞 page에서 재기 때문이다 (X78). 과거의 **양**보다 **방향**이 중요하다.

## 7. proposal과의 관계

| proposal (11월 초) | 지금 |
|---|---|
| SSD 안에서 검출, host link가 병목 | node flash 읽기 경로에서 검출, BLE가 병목 (같은 논리, 장치만 다름) |
| 고정 threshold τ의 정확도-속도 trade-off를 수식으로 | 적응형 검출기 (실제 data에서 고정 threshold가 깨짐) |
| SW ISP는 지고 HW라야 이김 | firmware는 flash의 12–72배, datapath가 flash에 묶이게 (X80) |
| (없음) | 적응형 검출기를 page 단위로 읽을 때의 시작 문제 → 인과적 lookback, 3 slot |

## 8. 이 고정에서 바로 나오는 다음 일

1. ~~BirdVox 녹음기의 전원 확인~~ → 신호 규칙은 충족, 장치는 low-power가 아님 → 신호와 시스템을 분리해 씀 (위 3절). battery 녹음기 data로 같은 신호를 확인하고 싶으면: 대안 1순위 PolandNFC (SM2, D-cell, 야간 flight call, 56.5 h, 12.3 GB) — 단 로컬 일부 (PB/PB24)에서 진폭 검출기 recall 0.15 < 0.3
2. 서비스 요구 S1–S3의 문헌 근거 (현장 회수 없이 BLE로 확인하는 ARU 사용 사례)
3. 이 시스템에서 비어 있는 측정: 실제 NAND의 page 읽기 시간 · 에너지, Cortex-M4 firmware cycle 실측
4. 원고 Workload 절과 Evaluation을 이 문서의 표와 같게 맞춤 (지표, 질의, 답 형식)
