# 이 아이디어로 배우는 것

> **상태:** 팀 주제 미정. 다른 후보와 비교할 때 "무엇을 배울 수 있는가"를 판단하는 자료다.

> **한 줄 요약:** SSD가 안에서 어떻게 돌아가는지, 그리고 accelerator 하나를 SoC에 넣을지 말지를 **숫자로 판단하는 법**을 배운다. 수업에서 따로 배운 bus, DMA, accelerator, firmware를 하나의 제품(SSD) 구조로 묶어보는 경험이다.

---

## 1. 한눈에 보기

| 분야 | 배우는 것 | 어디서 쓰이나 |
|---|---|---|
| Storage system | SSD 내부 구조: controller, FTL, NAND flash latency, internal vs external bandwidth | SSD/memory 회사, storage 연구 |
| SoC integration | custom AHB slave, wait state, memory-mapped register, DMA, accelerator를 한 system으로 연결 | 모든 SoC 설계 |
| HW accelerator | fixed-point FIR, DSP48, 1 sample/cycle streaming, FIFO | DSP·통신·AI accelerator |
| Firmware | command loop, protocol 설계, address translation | embedded, SSD firmware |
| Signal processing | matched filter, detection theory, ROC (accuracy trade-off) | radar, 통신, biomedical |
| Performance modeling | bottleneck 분석, 예측 → 측정 → 비교 | architecture 연구, system 설계 |
| 연구 방법 | prior work로 novelty 좁히기, contribution을 한 문장으로 말하기 | 논문, 졸업 연구 |

---

## 2. 자세히

### 2.1 SSD는 안에서 어떻게 돌아가는가

- SSD는 "빠른 USB 메모리"가 아니라 **CPU, DRAM, firmware, 여러 flash channel이 들어 있는 작은 computer**다.
- 직접 만들면서 배우는 것:
  - **FTL (Flash Translation Layer):** host가 보는 주소(logical page)와 실제 flash 위치(physical page)가 왜 다르고, 누가 바꿔주는가
  - **NAND latency:** read는 수십 µs, write는 수백 µs–수 ms. 이 차이가 SSD 설계를 어떻게 바꾸는가
  - **internal vs external bandwidth:** SSD 안은 넓고 host link는 좁다. ISP 연구가 존재하는 이유
- 참고 논문: Smart SSD(구조도), Cosmos+ OpenSSD(FTL과 controller HW), FEMU(latency model)

### 2.2 수업 내용을 하나의 제품 구조로 묶기

수업에서는 bus, DMA, accelerator를 각각 lab으로 배웠다. 여기서는 그것들이 **실제 제품(SSD)에서 각각 무슨 역할인지** 대응시켜 본다.

| 수업에서 배운 것 | SSD에서의 역할 | 배우는 점 |
|---|---|---|
| AHB custom slave (D03, D04, D07) | NAND flash channel | `HREADY` wait state로 "느린 memory"를 흉내 내는 법 |
| Memory-mapped register (L04) | controller가 accelerator를 설정하는 통로 | SW와 HW의 경계를 어디에 둘지 |
| HW accelerator slave (D08) | ISP engine | accelerator를 data path 위에 둘지, 옆에 둘지 |
| DMA (D09) | flash → DRAM → host data path | CPU가 데이터를 옮기면 왜 느린지, overlap이 시간을 어떻게 바꾸는지 |
| FPGA 검증 (L08, D10, D11) | prototype | simulation과 실제 board 측정의 차이 |

### 2.3 Accelerator 설계

- **Fixed-point:** sample 16-bit, coefficient Q1.15, accumulator bit width를 overflow 없이 정하는 법
- **DSP48:** multiply-accumulate를 FPGA 전용 block에 mapping하는 법
- **Streaming:** 1 sample/cycle을 유지하는 pipeline, back-pressure, FIFO
- **SW vs HW 비교:** 같은 algorithm을 RISC-V software와 HW로 둘 다 만들고 throughput을 직접 비교한다. "왜 accelerator가 필요한가"를 숫자로 답할 수 있게 된다.

### 2.4 Signal processing: detection theory

- **Matched filter:** noise 속에서 정해진 모양의 신호를 찾을 때 가장 좋은 linear filter인 이유
- **Detection probability와 false alarm:** threshold를 올리면 false alarm은 줄지만 놓치는 event가 늘어난다. 이 trade-off를 그린 것이 ROC curve다.
- **새로운 연결:** 보통 detection은 accuracy만 본다. 여기서는 threshold가 **system 속도까지** 바꾼다. 신호처리 parameter가 SoC 성능을 정하는 경험이다.

### 2.5 Performance modeling: 만들기 전에 계산하기

- **Bottleneck 찾기:** 전체 시간이 link, flash read, 계산 중 어디서 정해지는지
- **Win condition과 상한:** "언제 이기는가"와 "최대 몇 배까지 가능한가"를 식으로 구한다
- **Sequential vs pipelined:** 단계를 차례로 하면 시간이 더해지고, 겹치면 가장 느린 단계가 정한다. DMA overlap이 이 차이를 만든다.
- **예측 → 측정 → 비교:** 가정값으로 예측하고, cycle counter로 재고, 차이가 나면 왜 나는지 설명한다. architecture 연구의 기본 흐름이다.

### 2.6 연구 방법

- **Prior work로 novelty 좁히기:** 처음 생각한 차별점("signal detection을 ISP로")이 이미 있었다(Active Flash). 그래서 남는 것("threshold가 accuracy와 speedup을 함께 정한다")으로 좁혔다. 이 과정 자체가 연구에서 자주 하는 일이다.
- **Punchline과 contribution 구분:** 청중이 기억할 한 문장과, 전문가에게 "무엇이 새로운가"를 답하는 문장은 다르다.
- **선행 논문 빠르게 읽기:** 10편을 모두 읽지 않고, 논문마다 볼 page만 골라 읽는다(각 `summary.md`).

---

## 3. 역할별로 특히 얻는 것

| 역할 | 얻는 것 |
|---|---|
| HW | AHB slave 설계, wait state, DSP48 FIR, streaming accelerator, DMA 연결, FPGA timing closure |
| SW / firmware | command protocol 설계, firmware event loop, FTL 개념, HW register 제어, host 자동화 script |
| Theory / measurement | detection theory, performance model, 측정 설계와 오차 분석, 결과를 한 장의 그림으로 만드는 법 |
