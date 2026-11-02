# The CASE of FEMU: Cheap, Accurate, Scalable and Extensible Flash Emulator

> **한 줄 요약:** RAM storage에 queue 기반 latency model만 얹어도 실제 SSD latency를 꽤 정확히 흉내 낼 수 있다.
>
> **우리에게:** "SSD 없이 FPGA로 SSD를 만든다"는 방법이 타당하다는 근거, 그리고 flash emulator의 latency parameter. HW 담당 추천.

- H. Li, M. Hao, M. H. Tong, S. Sundararaman, M. Bjørling, H. S. Gunawi, USENIX FAST 2018, p. 83부터
- PDF: `2018_FAST_FEMU.pdf` (9쪽)

## 핵심 근거

- p.6 Fig. 4–5: 실제 OpenChannel SSD와의 오차 0.5–38% (평균 11.6%).
- 실제 latency 값 (p.6): page read 48/64 µs, write 900/2400 µs (lower/upper page).

## 읽을 곳 (약 30분)

| 순서 | 위치 | 시간 | 얻을 것 |
|---|---|---|---|
| 1 | p.5 §3.2.1–3.2.2, Fig. 3 | 15분 | **latency model:** channel·plane마다 "다음에 비는 시각"을 두고 T_read, T_write, T_transfer만큼 앞당긴다 |
| 2 | p.6 §3.2.3, Fig. 4 | 10분 | 실제 latency parameter, channel 수에 따른 latency |
| 3 | p.4 Fig. 2 | 5분 | emulator 자체 overhead가 측정을 왜곡하는 문제. 우리 UART 측정에도 해당 |

- **건너뛸 곳:** p.2–3 문헌 분류, p.4 QEMU 구현 세부

## 우리 flash emulator에 적용

- channel마다 "busy-until" counter를 하나 둔다.
- read 요청이 오면 counter가 끝날 때까지 AHB `HREADY`를 내려 wait state를 넣는다.
- parameter: tR = 48 µs. T_transfer = page 크기 ÷ channel bandwidth (Cosmos+ 기준 약 173–200 MB/s).
- 우리 page는 작으니 비례해서 줄인다.

## 수업 연결

- AHB `HREADY` wait state로 latency 구현 (D03, D04, D07)
- latency model 자체가 memory system 설계
- doorbell과 command/status register (L04)
