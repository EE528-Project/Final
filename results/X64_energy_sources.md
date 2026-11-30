# 1201 — node 수준 energy model 출처 (radio protocol overhead, MCU software 검출기, SPI NAND, 수명, ASIC 연산)

- 작성: 2026-11-30 밤 (S6 node 수준 평가 준비, J2 시스템 리뷰 대응)
- 목적: 리뷰 요구 세 가지에 쓸 인용 가능한 숫자를 모은다. (1) radio를 PHY bit rate가 아니라 protocol overhead를 넣어 가격 매기기, (2) 검출 datapath가 없는 node (raw 전송 또는 MCU software 검출기), (3) duty cycle과 수명 분석. 추가로 (5) ASIC 추정용 연산당 energy
- 표기 규칙
  - 쪽 번호는 문서에 **인쇄된** 쪽. HTML 문서 (Bluetooth Core spec, Nordic online 문서)는 쪽이 없어서 section·table 번호로 적는다
  - **(계산)** = 출처 값으로 내가 계산한 값. 식과 변수는 바로 아래에 적었다. 계산 script는 scratchpad의 `energy_calc.py` (재현용, repo 밖)
  - **(그래프 판독)** = 그림에서 눈으로 읽은 값 (약 ±5 %)
  - **(추정)** = primary 출처가 없어 명령 cycle 표 등으로 어림한 값
  - **(snippet)** = 검색 결과 요약에서만 본 값. 원문을 열지 못했다
  - 전압은 datasheet 측정 조건을 그대로 적고, 현재 model (3.0 V)과 다르면 둘 다 적었다
- 출처 key [R1]–[R19]의 전체 서지와 URL은 맨 아래 7절에 있다. 각 절 표 바로 아래에도 그 절에서 쓴 출처의 URL을 적었다

---

## 0. 한눈에: 현재 값과 출처 기반 값

| 항목 | 현재 논문 값 | PHY만 (출처 기반) | protocol overhead 포함 (계산) | 한 줄 해석 |
|---|---|---|---|---|
| BLE 1M PHY, nRF52840, 0 dBm, 3 V | 14–19 nJ/bit | 14.4 (radio만 4.8 mA) / 19.2 (system 6.40 mA) nJ/bit | DLE (LL 251 B): **18.3–24.5 nJ/bit**, event 고정비를 넣으면 최대 25.9. DLE 없음 (LL 27 B): **62–84 nJ/bit**, event 고정비를 넣으면 최대 118 | DLE가 있으면 PHY의 약 1.3배, 없으면 4–6배. 리뷰어 어림 (DLE 약 20, 27 B 60–80 nJ/bit)과 맞다 |
| IEEE 802.15.4, CC2420, 0 dBm | 209 nJ/bit | 209 (3.0 V) / 230 (3.3 V, datasheet 조건) nJ/bit | **293–398 nJ/bit** (3.0 V), 323–438 (3.3 V). 측정 참고값 (CC2530): 417 nJ/bit | PHY의 1.4–1.9배 |
| (대안) 802.15.4, nRF52840 radio | 없음 | 76.8 nJ/bit | 106–143 nJ/bit | 같은 MAC에서 CC2420보다 약 2.8배 싸다 |
| LoRa SF7 / 125 kHz, SX1276, +13 dBm | 15.9 µJ/bit | 15.9 (29 mA, 3.0 V) / 16.9 (28 mA, 3.3 V) µJ/bit | 최대 payload 255 B: **17.0–18.1 µJ/bit**. LoRaWAN DR5 (N = 222 B): 18.1–19.2. 작은 payload (N = 51 B): 25–27 | 최대 payload면 PHY의 1.07–1.14배. 대신 EU868 1 % duty cycle 때문에 4 KB page 1장에 최소 **11.3분** |
| MCU energy / cycle | 156 pJ (출처 없음) | **154.7 pJ** (3.3 mA × 3 V / 64 MHz). datasheet의 "52 µA/MHz" × 3 V = 156 pJ | 해당 없음 | 156 pJ는 nRF52840 datasheet의 52 µA/MHz × 3 V로 인용하면 된다 |
| NAND read, 4 KB (2 KB page 2장) | 11.35 µJ | W25N01GV 값만 쓰면 9.7–16.4 µJ (quad SPI 104 MHz) | host가 nRF52840 (QSPI 최대 32 MHz)이면 **23–31 µJ** | 11.35는 quad 104 MHz 범위 안이지만 nRF52840급 host에서는 2–3배 낙관 |
| sleep, RAM 유지 | 없음 | nRF52840 **3.16 µA** (System ON, 256 kB RAM 전부 유지, RTC wake) | 해당 없음 | 3 V에서 0.82 J/day |
| NAND standby | 없음 | W25N01GV **10 µA** typ (deep power-down 명령 없음) | 해당 없음 | 3 V에서 2.6 J/day. MCU sleep의 3배 → load switch로 전원을 끊어야 한다 |
| battery | 없음 | 2× AA, **2,500 mAh, 3 V** (B-MAC 수명 model 기본값) = 27 kJ (계산) | 해당 없음 | E91 datasheet 25 mA 방전 곡선 약 2,600–2,950 mAh (그래프 판독)와 맞다 |

---

## 1. Radio: 전달된 payload bit당 energy (protocol overhead 포함)

### 1.1 BLE 1M PHY, nRF52840, 0 dBm, notification

식 (peripheral이 notification을 보내고 central이 빈 packet으로 응답):

```
e_bit = (N * E_pkt + E_ev) / (N * 8 * L_app)
E_pkt = V * ( I_TX * t_TX + I_RX * t_RX + I_IFS * 2 * T_IFS )
t_TX  = 8 us * (1 + 4 + 2 + L_LL + L_MIC + 3)
t_RX  = 8 us * (1 + 4 + 2 + 0 + 3) = 80 us
```

- e_bit: 전달된 application payload bit 하나의 energy [J/bit]
- N: connection event 하나에 보내는 notification packet 수
- E_pkt: notification packet 하나와 central의 빈 packet 하나를 주고받는 radio energy [J]
- E_ev: connection event 하나의 고정 비용 (wake-up, HFXO 시작, CPU·stack 처리) [J]
- L_app: packet 하나의 application payload [byte] = ATT_MTU − 3 (ATT_MTU 23 → 20 B, 247 → 244 B)
- L_LL: link layer (LL) payload [byte] (DLE 없음 27, DLE 251)
- L_MIC: MIC 길이 [byte] (암호화 link이고 payload가 있으면 4, 아니면 0)
- I_TX, I_RX, I_IFS: TX 중, RX 중, inter frame space 중 전원 전류 [A]. I_IFS = I_RX로 둠 (가정)
- V: 전원 전압 [V]
- T_IFS: inter frame space [s] (150 µs)
- 8 µs: LE 1M에서 byte 하나의 전송 시간. 괄호 안 숫자는 preamble 1, access address 4, header 2, payload, MIC, CRC 3 [byte]

**입력 값**

| 값 | 단위 | 조건 | 출처 (쪽·표) |
|---|---|---|---|
| I_TX = 6.40 | mA | 0 dBm, 1 Mbps BLE, HFXO, DC/DC, 3 V. 칩 전체 전류 (CPU WFI, clock, regulator 포함) | [R1] p.58, IRADIO_TX1 |
| I_RX = 6.26 | mA | 1 Mbps BLE 수신, HFXO, DC/DC, 3 V | [R1] p.58, IRADIO_RX0 |
| I_TX = 4.8 | mA | "TX only run current", DC/DC, 3 V, 0 dBm (radio만) | [R1] p.354, ITX,0dBM,DCDC |
| I_RX = 4.6 | mA | "RX only run current", DC/DC, 3 V, 1 Mbps (radio만) | [R1] p.354, IRX,1M,DCDC |
| I_TX = 10.80, I_RX = 10.10 | mA | 같은 조건, regulator = LDO (DC/DC를 안 쓰면) | [R1] p.58, IRADIO_TX3, IRADIO_RX1 |
| 공통 조건: VDD 3 V, 25 °C | | current consumption scenario 공통 조건 | [R1] p.56, Table 13 |
| radio ramp-up 140 (default) / 40 (fast) | µs | tTXEN, tRXEN, BLE 1M | [R1] p.358 |
| HFXO 시작 평균 전류 328–833 | µA | 처음 1 ms, 수정 종류별 (ISTART_X32M) | [R1] pp.96–97 |
| preamble 8 bit (LE 1M), access address 32 bit, CRC 24 bit | bit | LE uncoded PHY packet format | [R2] Vol 6 Part B §2.1, §2.1.1, §2.1.2, §2.1.4 |
| data PDU header 16 bit, payload ≤ 251 B, MIC 4 B | | MIC는 암호화 link에서 payload가 있을 때만 | [R2] Vol 6 Part B §2.4 |
| LL payload 27–251 B, packet 시간 328–2,120 µs | | data length 관리 범위 (LE 1M / 2M, CTE 없음) | [R2] Vol 6 Part B §4.5.10, Table 4.6 |
| T_IFS = 150 | µs | | [R2] Vol 6 Part B §4.1.1 |
| connInterval = 1.25 ms의 배수, 7.5 ms – 4.0 s | | | [R2] Vol 6 Part B §4.5.1 |
| L2CAP basic header 4 B (PDU length 2 + channel ID 2) | byte | | [R2] Vol 3 Part A §3.1 |
| ATT notification header 3 B (opcode 1 + handle 2), value ≤ ATT_MTU − 3 | byte | | [R2] Vol 3 Part F §3.4.7.1, Table 3.38 |
| goodput 192.0 | kbit/s | GATT server notification, ATT_MTU 23 (LL 27 B), event length 7.5 ms, LE 1M. 간섭 없는 환경 측정, 암호화 link | [R3] page의 첫째 표 (single connection, ATT_MTU 23) |
| goodput 702.8 | kbit/s | ATT_MTU 247, LL 251 B, connection interval = event length = 50 ms, LE 1M | [R3] page의 둘째 표 (ATT_MTU 247) |
| goodput 771.1 | kbit/s | 같은 조건, connection interval 400 ms | [R3] page의 둘째 표 |
| raw LL 803 | kbit/s | ATT 없이 LL data만, 400 ms | [R3] page의 둘째 표 |

**계산 결과 (계산)**

event당 packet 수는 측정 goodput에서 거꾸로 구했다: 192.0 kbit/s × 7.5 ms = 1,440 bit = 9 × 160 bit, 702.8 kbit/s × 50 ms ≈ 18 × 1,952 bit, 771.1 kbit/s × 400 ms ≈ 158 × 1,952 bit (모두 정수로 떨어진다).

| 경우 | N (packet/event) | packet 쌍 주기 | E_pkt (system 전류 / radio만) | e_bit, E_ev 제외 (system / radio만) | E_ev = 48.6 µJ를 넣으면 (system 전류) | PHY만 대비 |
|---|---|---|---|---|---|---|
| DLE 없음, ATT_MTU 23, 7.5 ms | 9 | 708 µs (event의 85 %) | 13.4 / 9.97 µJ | **84.0 / 62.3 nJ/bit** | 84.0 + 33.8 = 118 nJ/bit | 4.3–6.1배 |
| DLE, ATT_MTU 247, 50 ms | 18 | 2,500 µs | 47.8 / 35.8 µJ | **24.5 / 18.3 nJ/bit** | 24.5 + 1.4 = 25.9 nJ/bit | 1.27–1.35배 |
| DLE, ATT_MTU 247, 400 ms | 158 | 2,500 µs | 47.8 / 35.8 µJ | 24.5 / 18.3 nJ/bit | 24.5 + 0.16 = 24.7 nJ/bit | 1.27배 |
| PHY만 (현재 논문) | | | | 19.2 (6.40 mA) / 14.4 (4.8 mA) nJ/bit | | 1 |

- E_ev = 48.6 µJ는 nRF52840 값이 아니다. Siekkinen 등이 CC2540 (BLE112)에서 잰 wake-up·pre-processing 15 mW × 1 ms와 post-processing 24 mW × 1.4 ms의 합이다 ([R4] p.234 Table II). nRF52840의 event당 고정비는 primary 출처를 못 찾았다 (6절). 8051 기반 칩의 값이므로 상한 쪽 참고값으로만 쓴다
- HFXO 시작 비용은 ISTART_X32M 328–833 µA × 1 ms × 3 V = 1.0–2.5 µJ/event (계산)로 작다
- 암호화하지 않으면 MIC 4 B가 빠져 t_TX가 32 µs 줄어든다. DLE 없음 경우 e_bit가 약 6 % 작아진다 (계산)

**다른 칩의 측정 참고 (BLE 4.0, CC2540)**

| 값 | 단위 | 조건 | 출처 |
|---|---|---|---|
| wake-up & pre-processing 15 mW, 1 ms; RX 66 mW, 8 µs/B; IFS 45 mW, 150 µs; TX 84 mW, 8 µs/B; post-processing 24 mW, 1.4 ms | | BlueGiga BLE112 (TI CC2540), VDD = 3 V, Monsoon power monitor로 측정한 connection event 단계 | [R4] p.234, Table II |
| event당 최대 4 frame (TI stack 제한), 최대 throughput 약 10 KB/s | | 같은 장치 | [R4] p.235 |

출처 URL: [R1] https://cdn-learn.adafruit.com/assets/assets/000/092/427/original/nRF52840_PS_v1.1.pdf (v1.1 PDF 사본, 쪽 번호용) · 현재 판 HTML https://docs.nordicsemi.com/bundle/ps_nrf52840/ ; [R2] https://www.bluetooth.com/wp-content/uploads/Files/Specification/HTML/Core-54/out/en/low-energy-controller/link-layer-specification.html (host 쪽: 같은 경로의 `host/logical-link-control-and-adaptation-protocol-specification.html`, `host/attribute-protocol--att-.html`) ; [R3] https://docs.nordicsemi.com/bundle/sds_s140/page/SDS/s1xx/ble_data_throughput/ble_data_throughput.html ; [R4] https://users.aalto.fi/~siekkine/pub/siekkinen12ble.pdf

### 1.2 IEEE 802.15.4, 250 kbit/s, nonbeacon (unslotted) CSMA-CA, ACK 있음

식 (경합 없음, 재전송 없음, channel이 비어 있어 backoff 한 번):

```
T_cyc   = t_BO + t_CCA + t_TA + t_frame + t_TA + t_ACK + t_LIFS
E_frame = V * ( I_BO*t_BO + I_RX*t_CCA + I_TX*(t_TA + t_frame) + I_RX*(t_TA + t_ACK) + I_LIFS*t_LIFS )
e_bit   = E_frame / (8 * L_MAC)
t_BO    = (2^macMinBE - 1)/2 * aUnitBackoffPeriod = 3.5 * 320 us = 1,120 us   (mean)
```

- T_cyc: frame 하나를 보내는 데 걸리는 전체 시간 [s]
- t_BO: 첫 random backoff의 평균 [s]
- t_CCA: clear channel assessment 시간 [s] (8 symbol = 128 µs)
- t_TA: RX↔TX 전환 시간 aTurnaroundTime [s] (12 symbol = 192 µs)
- t_frame: data frame 전송 시간 [s] = (PHY header 6 B + MPDU 127 B) × 32 µs = 4,256 µs
- t_ACK: ACK frame 전송 시간 [s] = (6 + 5) B × 32 µs = 352 µs
- t_LIFS: long interframe spacing [s] (40 symbol = 640 µs). LIFS와 다음 frame의 backoff를 겹치지 않는다고 둠 (보수적)
- E_frame: frame 하나의 radio energy [J]
- I_BO, I_LIFS: backoff, LIFS 동안 전류 [A] (RX를 켜 두면 I_RX, radio를 idle로 두면 I_idle)
- I_TX, I_RX: TX, RX 전류 [A]
- V: 전원 전압 [V]
- L_MAC: MAC payload [byte] = 127 − 11 = 116 B (short address, PAN ID compression, 보안 없음)
- macMinBE: 최소 backoff exponent (기본 3), aUnitBackoffPeriod: backoff 단위 (20 symbol = 320 µs)
- symbol 16 µs, byte 32 µs (2 symbol)

**입력 값**

| 값 | 단위 | 조건 | 출처 (쪽·표) |
|---|---|---|---|
| 250 kbit/s, 62.5 ksymbol/s (symbol 16 µs) | | 2450 MHz O-QPSK PHY | [R6] Table 1 p.28; §6.5.3.2 p.49 |
| PHY header 6 B: preamble 4 B (8 symbol, 128 µs) + SFD 1 B + PHR 1 B | byte | PPDU format | [R6] Fig. 16 p.43; Table 19, Table 20 p.44 |
| aMaxPHYPacketSize = 127 | byte | 최대 PSDU | [R6] Table 22 p.45 |
| aTurnaroundTime = 12 | symbol | RX→TX, TX→RX 최대 전환 시간 | [R6] Table 22 p.45 |
| aUnitBackoffPeriod = 20 | symbol | CSMA-CA 기본 시간 단위 | [R6] Table 85 p.159 |
| macMinBE = 3, macMaxBE = 5, macMaxCSMABackoffs = 4 | | 기본값 | [R6] Table 86 pp.163–164 |
| CCA = 8 | symbol | CCA detection time | [R6] §6.9.9 p.66 |
| macMinLIFSPeriod = 40, macMinSIFSPeriod = 12 | symbol | 2400–2483.5 MHz O-QPSK | [R6] Table 3 p.30 |
| aMaxSIFSFrameSize = 18 | byte | 이보다 긴 frame 뒤에는 LIFS | [R6] Table 85 p.159; §7.5.1.3, Fig. 68 pp.169–170 |
| ACK frame MPDU 5 B (frame control 2 + sequence 1 + FCS 2) | byte | | [R6] Fig. 53 p.147 |
| ACK는 frame 마지막 symbol 뒤 aTurnaroundTime에 전송 | | | [R6] §7.5.6.4.2 p.189 |
| MAC overhead 11 B (FC 2 + seq 1 + dest PAN 2 + dest addr 2 + src addr 2 + FCS 2) → MAC payload 116 B (계산) | byte | short address, PAN ID compression | [R6] Fig. 41 p.138; §7.2.1.1.5 p.139 |
| CC2420 TX = 17.4 | mA | 0 dBm | [R5] p.14, §6.10 |
| CC2420 RX = 18.8 | mA | receive mode | [R5] p.13, §6.10 |
| CC2420 IDLE = 426 µA, power down = 20 µA (regulator 켬), regulator 끔 = 0.02 µA | | 전류는 VREG_IN에서 잼 | [R5] p.13, §6.10 |
| 측정 조건: VREG_IN = DVDD3.3 = 3.3 V, 25 °C, 내부 regulator 사용 | | 전기 특성 전체의 조건 | [R5] p.8, §6 |
| regulator 입력 2.1 – 3.0 (typ) – 3.6 V | V | | [R5] p.13, §6.8 |
| RSSI (CCA) 평균 128 µs (8 symbol), PLL lock 192 µs, crystal start-up 1.0 ms | | | [R5] p.11, p.12 |
| nRF52840 802.15.4 TX = 6.40 mA (0 dBm), RX = 6.53 mA | mA | HFXO, DC/DC, 3 V | [R1] p.58, IRADIO_TX5, IRADIO_RX2 |
| nRF52840 802.15.4 ramp-up 130 (default) / 40 (fast) µs | µs | | [R1] p.359 |

**계산 결과 (계산)**

| 경우 | T_cyc | MAC goodput | E_frame | e_bit (3.0 V) | e_bit (3.3 V) | PHY만 대비 |
|---|---|---|---|---|---|---|
| CC2420, backoff·LIFS 동안 RX 켬 | 6,880 µs | 134.9 kbit/s | 369 µJ (3.0 V) | **398 nJ/bit** | 438 nJ/bit | 1.9배 |
| CC2420, backoff·LIFS 동안 IDLE (426 µA), CCA만 RX | 6,880 µs | 134.9 kbit/s | 272 µJ (3.0 V) | **293 nJ/bit** | 323 nJ/bit | 1.4배 |
| ACK 없음 (참고) | 6,336 µs | 146.5 kbit/s | | | | |
| nRF52840 radio, backoff·LIFS 동안 RX 켬 | 6,880 µs | 134.9 kbit/s | 133 µJ | 143 nJ/bit | | 1.9배 |
| nRF52840 radio, backoff·LIFS 동안 radio 끔 | 6,880 µs | 134.9 kbit/s | 98.6 µJ | 106 nJ/bit | | 1.4배 |
| PHY만: CC2420 17.4 mA / 250 kbit/s (현재 논문) | | 250 kbit/s | | 208.8 nJ/bit | 229.7 nJ/bit | 1 |
| PHY만: nRF52840 6.40 mA / 250 kbit/s | | | | 76.8 nJ/bit | | 1 |

**측정 참고값**

| 값 | 단위 | 조건 | 출처 |
|---|---|---|---|
| 측정 최대 140.32 (이론 상한 140.91) | kbit/s | MICAz (CC2420), **ACK 끔**, payload 93 B (MAC 21 B + network 9 B overhead), wait 1.152 ms (CCA, turnaround, IFS 최소값) | [R7] p.2 (ACK 끔), p.4 식 (4), p.5 (측정) |
| energy utility 상한 300 KB/J → 417 nJ/bit (계산) | | TI CC2530 802.15.4 end device, raw frame, VDD 3 V. wake-up 20 mW 0.5 ms, pre-processing 24 mW 1 ms, CSMA/CA 72 mW 0.6–2 ms, RX-TX switch 54 mW 0.4 ms, TX 90 mW 32 µs/B 포함. frame 사이 CSMA 없음 가정. 같은 조건에서 BLE가 2.5배 좋음 | [R4] p.236, Table III와 본문 |

- [R7]은 ACK를 끈 측정이라 ACK 있는 goodput의 상한이다. ACK를 켠 CC2420 MAC goodput 측정은 못 찾았다 (6절)
- 계산값 (293–398)과 CC2530 측정 상한 (417, MCU 처리 포함)은 크기가 맞다
- nRF52840 radio로 802.15.4를 하면 CC2420보다 PHY만 기준 2.7배 싸다. 논문에서 CC2420을 쓰는 이유를 적거나 nRF52840 값을 같이 두는 편이 리뷰에 안전하다

출처 URL: [R5] https://www.ti.com/lit/ds/symlink/cc2420.pdf ; [R6] IEEE Std 802.15.4-2006, https://doi.org/10.1109/IEEESTD.2006.232110 (값과 쪽은 2006년판 원문 PDF로 확인) ; [R7] https://e2e.ti.com/cfs-file/__key/telligent-evolution-components-attachments/00-667-01-00-00-07-07-20/06_5F00_WCNC_5F00_802.15.4.pdf ; [R4] 1.1절

### 1.3 LoRa SF7, 125 kHz, SX1276

식 (Semtech time-on-air, [R8] p.31 §4.1.1.7):

```
T_sym      = 2^SF / BW
T_preamble = (n_preamble + 4.25) * T_sym
n_payload  = 8 + max( ceil( (8*PL - 4*SF + 28 + 16*CRC - 20*IH) / (4*(SF - 2*DE)) ) * (CR + 4), 0 )
T_packet   = T_preamble + n_payload * T_sym
E          = I_TX * V * T_packet
e_bit      = E / (8 * L_app)
```

- T_sym: symbol 길이 [s], SF: spreading factor (7), BW: bandwidth [Hz] (125 kHz)
- T_preamble: preamble 시간 [s], n_preamble: 설정한 preamble 길이 [symbol] (LoRaWAN 8)
- n_payload: payload 부분 symbol 수, PL: LoRa payload [byte] (1–255)
- CRC: payload CRC 켜면 1 (LoRaWAN uplink 1), IH: implicit header면 1, explicit면 0 (LoRaWAN 0)
- DE: LowDataRateOptimize 켜면 1 (SF7 / 125 kHz는 0), CR: coding rate 번호 (1 = 4/5)
- T_packet: 전체 전송 시간 (time on air) [s]
- E: frame 하나의 TX energy [J], I_TX: TX 전류 [A], V: 전원 전압 [V]
- e_bit: application payload bit당 energy [J/bit], L_app: application payload [byte] (raw LoRa이면 PL, LoRaWAN이면 FRMPayload N)
- LoRaWAN에서 PL = N + 13 (MHDR 1 + FHDR 7 (FOpts 없음) + FPort 1 + MIC 4)

**입력 값**

| 값 | 단위 | 조건 | 출처 (쪽·표) |
|---|---|---|---|
| preamble 8 symbol, explicit header, CRC 켬 (uplink), CR 4/5 | | LoRaWAN의 LoRa 설정 | [R9] §4.1.2 p.86 |
| PL 1–255 B | byte | | [R8] p.31 |
| R_s = BW / 2^SF | | symbol rate | [R8] §4.1.1.5 p.28 |
| DR5 = SF7 / 125 kHz, indicative 5,470 bit/s | | EU863-870 | [R9] Table 8 p.26 |
| DR5 최대 payload M = 230, N = 222 (repeater compatible) | byte | M: MACPayload, N: FRMPayload | [R9] Table 12 p.28 |
| DR5 최대 payload M = 250, N = 242 (repeater 안 씀) | byte | | [R9] Table 13 pp.28–29 |
| PHYPayload = MHDR 1 + MACPayload + MIC 4; FHDR = DevAddr 4 + FCtrl 1 + FCnt 2 + FOpts 0–15; MACPayload = FHDR 7–22 + FPort 0–1 + FRMPayload | byte | | [R10] §4.1 p.15, §4.3.1 p.17, p.20 |
| uplink는 explicit header + payload CRC | | | [R10] p.12 |
| duty cycle < 1 % | | EU868 기본 channel 868.1 / 868.3 / 868.5 MHz | [R9] Table 6 p.25 |
| RECEIVE_DELAY1 = 1 s, RECEIVE_DELAY2 = 2 s | | Class A 수신 창 | [R9] §2.3 p.23 |
| IDDT_L = 28 mA (+13 dBm), 20 mA (+7 dBm) | mA | LoRa mode, VDD 3.3 V, 25 °C | [R8] Table 10 p.19 (조건 §2.5.5 p.19) |
| IDDT_H_L = 90 mA (+17 dBm, PA_BOOST) | mA | LoRa mode, VDD 3.3 V | [R8] Table 10 p.19 |
| IDDT = 120 mA (+20 dBm PA_BOOST), 87 mA (+17 dBm PA_BOOST), 29 mA (+13 dBm RFO), 20 mA (+7 dBm RFO) | mA | VDD 3.3 V, FSK 조건 표 | [R8] Table 6 p.14 (조건 §2.5 p.14) |
| IDDR_L = 10.3 mA | mA | Band 1, BW 125 kHz, LnaBoost off | [R8] Table 10 p.19 |
| sleep 0.2 µA, standby 1.6 mA | | | [R8] Table 6 p.14 |

**계산 결과 (계산)** (T_sym = 1.024 ms, T_preamble = 12.544 ms)

| 경우 | PL | n_payload | T_packet | 실효 rate | e_bit, 28 mA × 3.3 V (+13 dBm, datasheet 조건) | e_bit, 29 mA × 3.0 V (현재 model) | e_bit, 120 mA × 3.3 V (+20 dBm) |
|---|---|---|---|---|---|---|---|
| raw LoRa 최대 payload | 255 | 378 | 399.6 ms | 5,105 bit/s | **18.10 µJ/bit** | 17.04 µJ/bit | 77.6 µJ/bit |
| LoRaWAN DR5, N = 222 | 235 | 348 | 368.9 ms | 4,814 bit/s | **19.19 µJ/bit** | 18.07 µJ/bit | 82.3 µJ/bit |
| LoRaWAN DR5, N = 242 | 255 | 378 | 399.6 ms | 4,845 bit/s | 19.07 µJ/bit | 17.96 µJ/bit | 81.7 µJ/bit |
| LoRaWAN N = 51 (참고) | 64 | 103 | 118.0 ms | 3,457 bit/s | 26.73 µJ/bit | 25.17 µJ/bit | 114.5 µJ/bit |
| PHY만 (nominal 5,468.75 bit/s) | | | | | 16.90 µJ/bit | **15.91 µJ/bit** (현재 값) | |

- 확인: [R11] Table 6도 DR5, FRMPayload 242 B에서 T_tx max = 399.6 ms로 같다
- **duty cycle (계산):** 4 KB page = 242 B frame 17개 → time on air 6.79 s → 1 % duty cycle에서 page 1장에 최소 679 s (11.3분). 리뷰어 지적 (LoRaWAN class A, duty cycle, 51–222 B payload 한계)의 정량 근거
- TX 전류만 센 값이다. Class A 수신 창 (RX1 1 s, RX2 2 s 뒤)의 비용은 아래 측정값 참고

**platform 수준 측정 참고 (LoRaWAN Class A, Multitech mDot, SX1272, 11 dBm)**

| 상태 | 시간 [ms] | 전류 [mA] | 출처 |
|---|---|---|---|
| wake up | 168.2 | 22.1 | [R11] Table 5 |
| radio preparation | 83.8 | 13.3 | [R11] Table 5 |
| transmission | DR5, 242 B: 399.6 | 83.0 | [R11] Table 5, Table 6 |
| wait 1st window | 983.3 | 27.0 | [R11] Table 5 |
| 1st receive window | DR5: 12.29 | 38.1 | [R11] Table 5, Table 6 |
| wait 2nd window | 1,000 − 12.29 (식 4) | 27.1 | [R11] Table 5 |
| 2nd receive window | 33.0 | 35.0 | [R11] Table 5 |
| radio off / post-processing / turn off | 147.4 / 268.0 / 38.6 | 13.2 / 21.0 / 13.3 | [R11] Table 5 |
| sleep | | 0.045 | [R11] Table 5 |

- uplink 1회 (DR5, 242 B) 전하 101 mC (계산). 3.3 V로 두면 333 mJ, 172 µJ/bit (계산, 전압 가정). TX 상태는 전하의 33 %뿐이고 나머지는 수신 창을 기다리는 동안 MCU가 깨어 있는 비용 (27 mA × 약 2 s)
- 측정 전압은 원문에 분명하지 않다 (mDot은 3.3–5 V, 3.3 V로 낮추면 TX 전류만 약 3 % 줄어든다고 적음). 잘 만든 node는 수신 창 사이에 잠들 수 있으므로 platform 의존 값이다

출처 URL: [R8] https://cdn.sparkfun.com/assets/7/7/3/2/2/SX1276_Datasheet.pdf (Semtech DS_SX1276-7-8-9_W_APP_V7, Rev. 7, May 2020의 사본; 공식 페이지 https://www.semtech.com/products/wireless-rf/lora-connect/sx1276) ; [R9] https://lora-alliance.org/wp-content/uploads/2021/05/RP002-1.0.3-FINAL-1.pdf ; [R10] https://lora-alliance.org/wp-content/uploads/2020/11/lorawan1.0.3.pdf ; [R11] https://www.mdpi.com/1424-8220/17/10/2364 (PMC5677147)

### 1.4 datapath 없는 node: raw 4 KB page를 그대로 보낼 때 (계산)

| radio | e_bit (1.1–1.3절) | 4 KB page (32,768 bit) |
|---|---|---|
| BLE, DLE | 24.5–25.9 nJ/bit | 0.80–0.85 mJ |
| BLE, DLE 없음 | 84–118 nJ/bit | 2.75–3.86 mJ |
| 802.15.4, CC2420 (3.0 V) | 293–398 nJ/bit | 9.6–13.0 mJ |
| LoRa / LoRaWAN SF7 | 18.1–19.1 µJ/bit | 0.59–0.62 J (EU868에서는 1 % duty cycle로 page당 11.3분 이상) |

- 비교: model의 NAND 4 KB 읽기 11.35 µJ. raw 전송은 BLE (DLE)에서도 읽기의 약 70배, LoRa에서는 약 5만 배

---

## 2. MCU software 검출기 energy (nRF52840, Cortex-M4F)

식:

```
E_cyc    = I_CPU * V / f_clk
E_sample = n_cyc * E_cyc
E_page   = N_s * E_sample
```

- E_cyc: CPU cycle 하나의 energy [J], I_CPU: CPU 실행 중 전원 전류 [A], V: 전원 전압 [V], f_clk: CPU clock [Hz]
- E_sample: sample 하나 처리 energy [J], n_cyc: sample당 cycle 수
- E_page: page 하나 처리 energy [J], N_s: page당 sample 수 (4 KB, q15 → 2,048)

**입력 값**

| 값 | 단위 | 조건 | 출처 (쪽·표) |
|---|---|---|---|
| ICPU0 = 3.3 | mA | CoreMark @ 64 MHz, flash 실행, HFXO, DC/DC (cache 켬, 3 V) | [R1] p.58; 조건 p.56 Table 13 |
| ICPU2 = 2.8 | mA | RAM 실행, HFXO, DC/DC | [R1] p.58 |
| ICPU1 = 6.3 | mA | flash 실행, HFXO, LDO | [R1] p.58 |
| ICPU4 = 3.1 | mA | flash 실행, HFINT, DC/DC | [R1] p.58 |
| 52 | µA/MHz | "running CoreMark from flash memory" (feature list) | [R1] p.12 |
| E_cyc = **154.7 pJ** (3.3 mA × 3 V / 64 MHz); RAM 실행 131.2 pJ; LDO 295.3 pJ; 52 µA/MHz × 3 V = 156.0 pJ | pJ/cycle | (계산) | 위 값으로 계산 |
| arm_fir_q15: **30,457 cycle / 320 sample = 95.2 cycle/sample** | cycle | 29-tap (order 28) low-pass, Fs 48 kHz, q15, STM32F429 (Cortex-M4F) @ 180 MHz, MDK-ARM C compiler V5.05 -O3 | [R13] p.20 Fig. 12 (cycle 수), p.16 (320 sample), p.17 Table 4 (order 28) |
| 같은 filter: Q31 26,225 / F32 23,483 cycle | cycle | 같은 조건 | [R13] p.20 Fig. 12 |
| 3.28 cycle/tap/sample → **16-tap이면 약 52.5 cycle/sample** | cycle | (계산, 추정): tap 수에 비례한다고 봄. block loop overhead와 STM32F4 flash wait state가 섞여 있다 | [R13] 값으로 계산 |
| SMLAD, SMLALD (16-bit × 2 MAC) = 1 cycle → 16-tap MAC만의 하한 8 cycle/sample | cycle | (추정, 하한): load와 loop를 뺀 값 | [R14] Table 3-2 p.3-9 |
| CMSIS-DSP 문서와 Arm DSP white paper에 FIR cycle 수 없음 | | white paper의 FIR 절은 정의만 있고 결과가 없다 | [R15] pp.13–14 |
| ADD, SUB, shift, CMP, MUL, MLA, SMLAL = 1; LDR / LDRH = 2 (이웃한 load·store는 1로 겹침, note b); 조건 branch = 1 (안 감) 또는 1 + P (감, P = 1–3); IT = 1 (앞 16-bit 명령에 접히면 0) | cycle | Cortex-M4 명령 timing | [R14] Table 3-1 pp.3-4 – 3-8 |
| running mean / EMA threshold 검출기의 cycle/sample | | **primary 출처 못 찾음** | 6절 |

**EMA threshold 검출기 cycle 어림 (추정, [R14] Table 3-1 기준)**

```
loop:  LDRSH  x, [p], #2        ; 1-2  load sample (q15)
       SUBS   d, x, mu          ; 1    d = x - mu
       ADD    mu, mu, d, ASR #k ; 1    mu += d >> k        (EMA mean)
       ABS of d (IT + RSB)      ; 1-2
       SUB    e, d, sg          ; 1    e = |d| - sigma
       ADD    sg, sg, e, ASR #k ; 1    sigma += e >> k     (EMA deviation)
       MLA    th, sg, c, mu     ; 1    th = mu + c * sigma
       CMP    d, th ; IT ; flag ; 2-3  threshold compare, mark event
       SUBS   n, n, #1          ; 1    loop counter
       BNE    loop              ; 2-4  taken branch (1 + P)
total: about 12-20 cycles per sample
```

**계산 결과 (계산, E_cyc = 154.7 pJ)**

| 처리 | cycle/sample | E_sample | E_page (2,048 sample) |
|---|---|---|---|
| FIR 16-tap q15 (AN4841 비례 추정) | 52.5 | 8.1 nJ | 16.6 µJ |
| EMA threshold (추정) | 12–20 | 1.9–3.1 nJ | 3.8–6.3 µJ |
| FIR + EMA | 64.5–72.5 | 10.0–11.2 nJ | **20.4–23.0 µJ** |

- 논문 Table II의 Cortex-M4 firmware 값 (처리 page당 24–31 µJ)과 크기가 맞다
- CoreMark 전류를 DSP loop에 그대로 쓴 것이다. 실제 전류는 명령 조합에 따라 다르다

**sleep 전류 (duty cycle model)**

| 값 | 단위 | 조건 | 출처 |
|---|---|---|---|
| ION_RAMON_RTC = **3.16** | µA | System ON, 256 kB RAM 전부 유지, RTC wake (LFRC) | [R1] p.56 |
| ION_RAMON_EVENT = 2.35 | µA | System ON, RAM 전부 유지, any event wake | [R1] p.56 |
| ION_RAMOFF_RTC = 1.50 | µA | System ON, RAM 유지 없음, RTC wake | [R1] p.56 |
| IOFF_RAMON_RESET = 1.86 | µA | System OFF, RAM 전부 유지, reset wake | [R1] p.56 |
| 3.16 µA × 3 V = 9.5 µW → 0.82 J/day | | (계산) | |

출처 URL: [R1] 1.1절 ; [R13] https://www.st.com/resource/en/application_note/an4841-digital-signal-processing-for-stm32-microcontrollers-using-cmsis-stmicroelectronics.pdf ; [R14] https://www.keil.com/dd/docs/datashts/arm/cortex_m4/r0p1/ddi0439c_cortex_m4_r0p1_trm.pdf ; [R15] https://community.nxp.com/pwmxy87654/attachments/pwmxy87654/MCX/334/2/7563.ARM%20white%20paper%20-%20DSP%20capabilities%20of%20Cortex-M4%20and%20Cortex-M7.pdf

---

## 3. Serial NAND (W25N01GV): 11.35 µJ / 4 KB 확인

식:

```
E_tR   = I_CC2 * V * t_RD
E_xfer = I_CC2 * V * (8 * B_page) / (n_lines * f_SCK)
E_4KB  = 2 * (E_tR + E_xfer)
```

- E_tR: array → data buffer 읽기 1번의 energy [J], I_CC2: read current [A], V: 전원 전압 [V], t_RD: page data read 시간 [s]
- E_xfer: data buffer에서 2 KB를 SPI로 내보내는 energy [J], B_page: page 크기 [byte] (2,048), n_lines: SPI data 선 수 (single 1, quad 4), f_SCK: SPI clock [Hz]
- E_4KB: 4 KB logical page (2 KB page 2장)의 읽기 energy [J]
- 가정: Winbond는 array 읽기 전류를 따로 주지 않으므로 t_RD 동안에도 I_CC2를 쓴다. command·address·dummy cycle (수 µs 이하)은 뺐다

**입력 값**

| 값 | 단위 | 조건 | 출처 (쪽·표) |
|---|---|---|---|
| page 2,048 B (+ spare 64 B), 65,536 page | | | [R12] p.6 |
| VCC 2.7–3.6 V | V | | [R12] p.56 (p.6) |
| ICC2 (read current) = 25 typ / 35 max | mA | C = 0.1 VCC / 0.9 VCC, DO open. clock 조건은 적혀 있지 않음. typ는 25 °C, VCC 3.0 V | [R12] p.58 §9.4 |
| ICC1 (standby) = 10 typ | µA | /CS = VCC; max 50 µA (85 °C), 100 µA (105 °C) | [R12] p.58 §9.4 |
| tRD1 = 25 max (ECC 끔), tRD2 = 60 max (ECC 켬) | µs | typ 값 없음 (max만) | [R12] p.61 §9.6 |
| ECC는 power-on 기본으로 켜짐 (ECC-E = 1) | | | [R12] p.18 |
| SPI clock 최대 104 MHz (모든 명령), quad output 지원 | | | [R12] p.60 §9.6; p.6 |
| Page Data Read (13h) 뒤 data buffer를 여러 번 읽을 수 있음 | | | [R12] p.40 |
| deep power-down 명령 없음 | | 명령표·목차에 power-up / power-down timing만 있음 | [R12] 목차, §9.3 p.57 |
| nRF52840 QSPI SCK 최대 32 MHz | MHz | | [R1] p.307 §6.19.11 |
| nRF52840 SPIM bit rate 최대 32 Mbps | Mbit/s | 높은 rate는 GPIO high drive 필요할 수 있음 | [R1] p.421 §6.25.7 |

**계산 결과 (계산)**

| SPI bus | 2 KB 전송 시간 | E_xfer, 2 KB (3.0 V / 3.3 V) | E_4KB, ECC 끔 t_RD 25 µs (3.0 / 3.3 V) | E_4KB, ECC 켬 t_RD 60 µs (3.0 / 3.3 V) |
|---|---|---|---|---|
| quad 104 MHz (52 MB/s) | 39.4 µs | 2.95 / 3.25 µJ (1.44 / 1.59 nJ/B) | 9.66 / 10.62 µJ | 14.91 / 16.40 µJ |
| quad 32 MHz (nRF52840 QSPI, 16 MB/s) | 128 µs | 9.60 / 10.56 µJ | 22.95 / 25.25 µJ | **28.20 / 31.02 µJ** |
| single 32 MHz (4 MB/s) | 512 µs | 38.4 / 42.2 µJ | 80.6 / 88.6 µJ | 85.8 / 94.4 µJ |
| single 8 MHz (1 MB/s) | 2,048 µs | 153.6 / 169.0 µJ | 311 / 342 µJ | 316 / 348 µJ |

- E_tR만: 1.875 µJ (3.0 V, 25 µs) – 4.95 µJ (3.3 V, 60 µs)
- **현재 model 11.35 µJ = 2 × 3.7 + 4,096 × 0.95 nJ + 3.7 / 64** (X0a 기본값 D1: E_tR = 25 mA × 3.3 V × 45 µs, e_o = 15 mA × 3.3 V / 52 MB/s). W25N01GV 값만 쓰면 같은 quad 104 MHz에서 9.7–16.4 µJ라서 11.35는 이 범위 안이다. 차이는 (a) t_RD 45 µs가 다른 회사의 ECC-on typ값이고 Winbond는 max 60 µs만 준다는 점, (b) 출력 전류 15 mA가 Macronix 값이고 Winbond는 25 mA라는 점이다
- **host가 nRF52840이면** QSPI가 32 MHz까지라 전송이 3.25배 길어져 4 KB에 23–31 µJ다. 11.35는 2–3배 낙관. ICC2의 clock 조건이 없어서 32 MHz에서 25 mA를 쓴 것은 상한 쪽일 수 있다
- 전송 중 CPU를 깨워 두면 3.3 mA × 3 V × 128 µs = 1.27 µJ / 2 KB (계산)가 더해진다. EasyDMA로 CPU를 재울 때의 QSPI 전류는 datasheet에 없다
- **standby:** 10 µA × 3.0 V = 30 µW → 2.59 J/day (계산). MCU sleep (0.82 J/day)의 3배이고, deep power-down이 없으니 수명 분석에서는 load switch로 NAND 전원을 끊는다고 두는 것이 맞다

출처 URL: [R12] https://www.winbond.com/resource-files/W25N01GV%20Rev%20R%20070323.pdf ; [R1] 1.1절

---

## 4. Duty cycle과 수명 model 참고

B-MAC 수명 model ([R17] §4.1):

```
E      = E_rx + E_tx + E_listen + E_d + E_sleep          (Eq. 1)
E_sleep = t_sleep * c_sleep * V                           (Eq. 6)
t_l    = (C_batt * V / E) * 60 * 60                       (Eq. 7)
```

- E: 평균 전력 [mW] (= mJ/s, 원문 정의), E_rx / E_tx / E_listen / E_d / E_sleep: 수신, 송신, channel 듣기, sensor sampling, sleep의 평균 전력 [mW]
- t_sleep: 1초 중 sleep 시간 비율 [s/s], c_sleep: sleep 전류 [mA], V: battery 전압 [V]
- t_l: 수명 [s], C_batt: battery 용량 [mAh]

우리 model에 옮길 때 (계산 틀, 숫자는 위 절에서):

```
E_day   = P_sleep * 86400 + N_q * E_q + E_sense_day
life_d  = (C_batt * V * 3600) / E_day
```

- E_day: 하루 energy [J], P_sleep: sleep 평균 전력 [W] (MCU 3.16 µA, NAND는 전원 차단 또는 10 µA, × 3 V)
- N_q: 하루 query 수, E_q: query 하나의 energy [J] (NAND 읽기 + 처리 + radio, 1–3절)
- E_sense_day: 하루 sensing·flash 쓰기 energy [J]
- life_d: 수명 [day], C_batt: 용량 [Ah], V: 전압 [V] (2,500 mAh, 3 V → 27 kJ)

| 값 | 단위 | 조건 | 출처 (쪽·표) |
|---|---|---|---|
| C_batt = 2,500, V = 3, c_sleep = 0.030 | mAh, V, mA | Mica2 mote 기본값 (Table 3 caption: 앞 세 parameter는 Mica2 고유). "2× AA"라는 말은 이 표에 없음 | [R17] Table 3, PDF p.5 |
| Eq. 1, 6, 7 (위 식) | | 주기적 sensing node의 수명 model | [R17] §4.1, PDF pp.5–6 |
| 2,400 mAh battery → 5분에 1 message면 약 1년, 드문 전송이면 점근적으로 약 6년 | | LoRaWAN Class A, 측정 기반 상태 model (11 상태, Table 5) | [R11] abstract, Table 5 |
| E91 AA: 1.5 V nominal; 25 mA 연속 방전, 0.8 V까지, 21 °C에서 약 **2,950 mAh** | mAh | Form No. EBC-1102Q (2016) "Milliamp-Hours Capacity" 막대 그래프 (그래프 판독) | [R18] p.1 |
| 같은 그래프의 옛 판 (EBC-1102P, 2015): 25 mA에서 약 2,600 mAh, 100 mA 약 2,250, 250 mA 약 1,700, 500 mA 약 1,350 | mAh | (그래프 판독) | [R18b] p.1 |
| shelf life 10 years at 21 °C | | E91 | [R18] p.1 |
| 2× AA 직렬 = 3.0 V nominal, 2,500 mAh → 27 kJ | | (계산) | |

**예 (계산):** sleep만 두면 MCU 3.16 µA + NAND standby 10 µA = 13.16 µA → 2,500 mAh / 13.16 µA = 약 21.7년 (shelf life 10년이 먼저 막는다). NAND 전원을 끊으면 MCU만 약 90년. 수명을 정하는 것은 sleep이 아니라 query당 radio energy다. 예: LoRa raw page (0.6 J)를 하루 100번 보내면 60 J/day → 27 kJ / 60 J = 450일

- 수명 model 참고로는 B-MAC (well-cited, 일반 WSN)과 Casals (LoRaWAN, 측정 기반) 두 편을 권한다. BLE·802.15.4 상태별 측정은 Siekkinen [R4]

출처 URL: [R17] https://people.eecs.berkeley.edu/~culler/papers/sensys04-bmac.pdf (DOI 10.1145/1031495.1031508) ; [R11] 1.3절 ; [R18] https://courses.egr.uh.edu/ECE/ECE2100/Archive/Spring%202024%20Honors/E91.pdf (Energizer E91 datasheet EBC-1102Q 사본) ; [R18b] https://www.farnell.com/datasheets/1968873.pdf (EBC-1102P, distributor 사본)

---

## 5. ASIC 추정용 연산당 energy (coordinator 추가 요청)

| 연산 | energy | 조건 | 출처 (쪽·그림) |
|---|---|---|---|
| integer add 8-bit | **0.03 pJ** | 45 nm, 0.9 V | [R16] Fig. 1.1.9, Digest p.14 |
| integer add 32-bit | **0.1 pJ** | 45 nm, 0.9 V | [R16] Fig. 1.1.9 |
| integer mult 8-bit | **0.2 pJ** | 45 nm, 0.9 V | [R16] Fig. 1.1.9 |
| integer mult 32-bit | **3.1 pJ** | 45 nm, 0.9 V | [R16] Fig. 1.1.9 |
| FP add 16-bit / 32-bit | 0.4 / 0.9 pJ | 45 nm, 0.9 V | [R16] Fig. 1.1.9 |
| FP mult 16-bit / 32-bit | 1.1 / 3.7 pJ | 45 nm, 0.9 V | [R16] Fig. 1.1.9 |
| cache read 64-bit, **8 KB** | **10 pJ** | 45 nm, 0.9 V | [R16] Fig. 1.1.9 |
| cache read 64-bit, **32 KB** | **20 pJ** | 45 nm, 0.9 V | [R16] Fig. 1.1.9 |
| cache read 64-bit, 1 MB | 100 pJ | 45 nm, 0.9 V | [R16] Fig. 1.1.9 |
| DRAM 64-bit | 1.3–2.6 nJ | 45 nm, 0.9 V | [R16] Fig. 1.1.9 |
| in-order processor 명령 하나 약 70 pJ (I-cache 25 pJ, register file 6 pJ, 나머지 control) | | 45 nm, 0.9 V | [R16] Fig. 1.1.9; 본문 p.11 ("70pJ/instruction vs. a few pJ for an operation", "a cache fetch is 20pJ") |

- "cache" 값이라 tag·제어 overhead가 들어 있을 수 있다. 단순 SRAM buffer에는 보수적 (큰 쪽) 값 (X0a 노트와 같은 해석)
- 다른 node·전압으로 옮기는 scaling 식은 출처가 없어서 이 노트에 넣지 않았다
- 비교: nRF52840 실측 154.7 pJ/cycle은 3 V battery 쪽에서 잰 값이라 (regulator 포함) 45 nm 0.9 V의 70 pJ/명령과 직접 비교하면 안 된다

**standard-cell leakage (28–65 nm)**

| 값 | 조건 | 출처 |
|---|---|---|
| **gate당 또는 mm²당 leakage를 준 28–65 nm primary 출처는 못 찾았다** | | 6절 |
| "the minimum power draw per logic gate remains in the 1–30pW range" | 저전력 system 일반론 (서론 문장). 이 논문 chip 자체는 180 nm라서 28–65 nm 값이 아님 | [R19] p.1 |
| (snippet) 65 nm 4 kb SRAM memory compiler, data retention voltage에서 저장 bit당 500 fW leakage | KU Leuven postprint. 원문 링크가 404라 확인 못 함. 쓰려면 원문 확인 필요 | 검색 결과 요약만 (lirias.kuleuven.be/bitstream/123456789/638224) |

출처 URL: [R16] https://doi.org/10.1109/ISSCC.2014.6757323 (읽은 사본: https://gwern.net/doc/cs/hardware/2014-horowitz-2.pdf) ; [R19] https://blaauw.engin.umich.edu/wp-content/uploads/sites/342/2017/11/568.pdf

---

## 6. 미확인, 주의

1. **nRF52840 connection event당 고정비 (CPU·SoftDevice 처리)**: primary 출처 없음. 1.1절은 CC2540 측정값 (48.6 µJ)을 상한 참고로만 썼다. Nordic Online Power Profiler는 vendor 계산 도구라 인용용으로는 약하다. 확실히 하려면 board에서 PPK로 재야 한다
2. **BLE T_IFS 동안 전류**를 I_RX로 둔 것은 가정이다
3. **802.15.4 + ACK의 CC2420 MAC goodput 측정**: 못 찾음. [R7]은 ACK를 끈 측정. Latré 등 (J. Networks 2006, unslotted 802.15.4 최대 throughput 분석·측정)은 PDF를 못 구했다
4. **EMA / running-mean 검출기 cycle 수**: primary 출처 없음. 2절은 Cortex-M4 TRM 명령 표로 어림했다 (12–20 cycle/sample)
5. **16-tap q15 FIR cycle**: 직접 잰 값이 아니라 29-tap (AN4841, STM32F429)을 tap 수에 비례해 줄인 추정이다. CMSIS-DSP 공식 문서에는 cycle 수가 없다
6. **W25N01GV**: t_RD는 max만 있고 typ가 없다. ICC2의 clock 조건이 없다. array 읽기 중 전류를 ICC2로 둔 것은 가정
7. **SX1276 TX 전류**: Table 6 (FSK 조건, 29 mA)과 Table 10 (LoRa mode, 28 mA)이 조금 다르다. LoRa에는 Table 10을 권한다. 둘 다 VDD 3.3 V 조건
8. **CC2420 전류**는 VREG_IN 3.3 V 조건 측정이다. 내부 linear regulator라 전류는 전압에 거의 무관하다고 보고 3.0 V로 바꾼 값은 비례 계산이다
9. **Casals mDot 측정 전압**이 원문에 분명하지 않다 (172 µJ/bit는 3.3 V 가정)
10. **E91 용량**은 막대 그래프 판독값이고 판 (EBC-1102P와 1102Q)마다 다르다 (2,600 vs 2,950 mAh @ 25 mA)
11. **B-MAC의 2,500 mAh, 3 V**는 Mica2 고유 값이라고만 적혀 있고 "2× AA"라는 말은 없다
12. **leakage per GE (28–65 nm)**: primary 출처 못 찾음. SRAM retention 값은 snippet만
13. **nRF52840 PS 판**: Nordic 사이트가 PDF 직접 download를 막아 v1.1 (2019) PDF 사본으로 쪽 번호를 적었다. radio, CPU, sleep 표의 값은 현재 online PS (HTML)와 같음을 확인했다 (2026-11-30)
14. **S140 throughput 표**는 version이 page에 안 보인다. 값은 HTML 표에서 읽었고 event당 packet 수가 정수로 떨어져 서로 맞는다
15. **802.15.4-2006 쪽 번호**는 2006년판 원문으로 확인했다. 2011·2015·2020판은 표·쪽 번호가 다르다

---

## 7. 출처 목록

- [R1] Nordic Semiconductor, *nRF52840 Product Specification v1.1*, 4413_417 v1.1, 2019. 쪽 번호용 PDF 사본: https://cdn-learn.adafruit.com/assets/assets/000/092/427/original/nRF52840_PS_v1.1.pdf · 현재 판 (HTML, 값 대조): https://docs.nordicsemi.com/bundle/ps_nrf52840/ (radio, CPU, sleep parameter 표)
- [R2] Bluetooth SIG, *Bluetooth Core Specification v5.4* (HTML판, 쪽 번호 없음). Vol 6 Part B: https://www.bluetooth.com/wp-content/uploads/Files/Specification/HTML/Core-54/out/en/low-energy-controller/link-layer-specification.html ; Vol 3 Part A: …/Core-54/out/en/host/logical-link-control-and-adaptation-protocol-specification.html ; Vol 3 Part F: …/Core-54/out/en/host/attribute-protocol--att-.html
- [R3] Nordic Semiconductor, *S140 SoftDevice Specification*, "Bluetooth Low Energy data throughput". https://docs.nordicsemi.com/bundle/sds_s140/page/SDS/s1xx/ble_data_throughput/ble_data_throughput.html
- [R4] M. Siekkinen, M. Hiienkari, J. K. Nurminen, J. Nieminen, "How low energy is Bluetooth Low Energy? Comparative measurements with ZigBee/802.15.4," *Proc. IEEE WCNC Workshops*, 2012, pp. 232–237 (IEEE Xplore 6215496). https://users.aalto.fi/~siekkine/pub/siekkinen12ble.pdf
- [R5] Texas Instruments (Chipcon), *CC2420 2.4 GHz IEEE 802.15.4 / ZigBee-ready RF Transceiver*, SWRS041c. https://www.ti.com/lit/ds/symlink/cc2420.pdf
- [R6] *IEEE Std 802.15.4-2006*, IEEE, 2006. https://doi.org/10.1109/IEEESTD.2006.232110
- [R7] T. Sun, L.-J. Chen, C.-C. Han, G. Yang, M. Gerla, "Measuring effective capacity of IEEE 802.15.4 beaconless mode," *Proc. IEEE WCNC*, 2006 (쪽은 아래 사본의 PDF 쪽; 학회 쪽 범위는 미확인). https://e2e.ti.com/cfs-file/__key/telligent-evolution-components-attachments/00-667-01-00-00-07-07-20/06_5F00_WCNC_5F00_802.15.4.pdf
- [R8] Semtech, *SX1276/77/78/79 Datasheet*, Rev. 7, May 2020. 사본: https://cdn.sparkfun.com/assets/7/7/3/2/2/SX1276_Datasheet.pdf · 공식 페이지: https://www.semtech.com/products/wireless-rf/lora-connect/sx1276
- [R9] LoRa Alliance, *RP002-1.0.3 LoRaWAN Regional Parameters*, 2021. https://lora-alliance.org/wp-content/uploads/2021/05/RP002-1.0.3-FINAL-1.pdf
- [R10] LoRa Alliance, *LoRaWAN 1.0.3 Specification*, 2018. https://lora-alliance.org/wp-content/uploads/2020/11/lorawan1.0.3.pdf
- [R11] L. Casals, B. Mir, R. Vidal, C. Gomez, "Modeling the energy performance of LoRaWAN," *Sensors*, vol. 17, no. 10, 2364, 2017, DOI 10.3390/s17102364. https://www.mdpi.com/1424-8220/17/10/2364
- [R12] Winbond, *W25N01GVxxxG/T/R 3V 1G-bit Serial SLC NAND Flash Memory with Dual/Quad SPI*, Rev. R, 2023-07-03. https://www.winbond.com/resource-files/W25N01GV%20Rev%20R%20070323.pdf
- [R13] STMicroelectronics, *AN4841: Digital signal processing for STM32 microcontrollers using CMSIS*, Rev 2, Feb. 2018. https://www.st.com/resource/en/application_note/an4841-digital-signal-processing-for-stm32-microcontrollers-using-cmsis-stmicroelectronics.pdf
- [R14] Arm, *Cortex-M4 Technical Reference Manual r0p1*, ARM DDI 0439C, 2010. https://www.keil.com/dd/docs/datashts/arm/cortex_m4/r0p1/ddi0439c_cortex_m4_r0p1_trm.pdf
- [R15] Arm, white paper *DSP capabilities of Cortex-M4 and Cortex-M7*, Nov. 2016 (FIR 결과가 없음을 확인하는 용도). https://community.nxp.com/pwmxy87654/attachments/pwmxy87654/MCX/334/2/7563.ARM%20white%20paper%20-%20DSP%20capabilities%20of%20Cortex-M4%20and%20Cortex-M7.pdf
- [R16] M. Horowitz, "1.1 Computing's energy problem (and what we can do about it)," *ISSCC Dig. Tech. Papers*, 2014, pp. 10–14, DOI 10.1109/ISSCC.2014.6757323. https://doi.org/10.1109/ISSCC.2014.6757323
- [R17] J. Polastre, J. Hill, D. Culler, "Versatile low power media access for wireless sensor networks," *Proc. ACM SenSys*, 2004, pp. 95–107, DOI 10.1145/1031495.1031508. https://people.eecs.berkeley.edu/~culler/papers/sensys04-bmac.pdf (쪽은 이 author PDF의 쪽; 학회 쪽으로는 PDF p.5 → p.99로 추정)
- [R18] Energizer, *Energizer E91 Product Datasheet*, Form No. EBC-1102Q. 사본: https://courses.egr.uh.edu/ECE/ECE2100/Archive/Spring%202024%20Honors/E91.pdf ; [R18b] 같은 datasheet 옛 판 EBC-1102P: https://www.farnell.com/datasheets/1968873.pdf (Energizer 공식 URL data.energizer.com은 자동 download에서 404)
- [R19] W. Lim, I. Lee, D. Sylvester, D. Blaauw, "Batteryless sub-nW Cortex-M0+ processor with dynamic leakage-suppression logic," *ISSCC Dig. Tech. Papers*, 2015, paper 8.2. https://blaauw.engin.umich.edu/wp-content/uploads/sites/342/2017/11/568.pdf
