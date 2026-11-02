# Papers: 이 아이디어와 각 논문의 관계

> **이 아이디어의 목표:** FPGA 위에 "작은 SSD"를 만들고, SSD 안의 detection accelerator가 event만 골라 보내서 host 방식을 이긴다는 것을 보인다. 그리고 **threshold τ 하나가 accuracy와 speedup을 함께 정한다**는 trade-off를 수식으로 예측하고 측정한다.
>
> **결론:** 10편이 이 아이디어의 각 부분(punchline 근거, performance model, SSD 구조, flash emulator, accelerator, firmware)을 받쳐준다. 하지만 **τ로 accuracy와 speedup을 함께 예측한 논문은 없다.** 그 빈자리가 우리 contribution이다.

---

## 1. 한눈에 보기: 이 아이디어의 어느 부분과 관련되나

● = 직접 가져다 쓴다, ○ = 참고한다

| 논문 | Punchline 근거 (덜 옮기면 이긴다) | Performance model | 실제 SSD 구조 | Flash emulator | HW accelerator | Firmware / command | Signal detection | 우선순위 |
|---|---|---|---|---|---|---|---|---|
| [Active Storage (1998)](Active%20Storage%20for%20Large-Scale%20Data%20Mining%20and%20Multimedia/summary.md) | ● | ● | | | | | ○ | **필수** |
| [INSIDER (2019)](INSIDER%20-%20Designing%20In-Storage%20Computing%20System%20for%20Emerging%20High-Performance%20Drive/summary.md) | ● | ● | | ● | ● | | | **필수** |
| [Smart SSD (2013)](Query%20Processing%20on%20Smart%20SSDs%20-%20Opportunities%20and%20Challenges/summary.md) | ● | ○ | ● | | | ○ | | **필수** |
| [Active Flash (2012)](Active%20Flash%20-%20Out-of-core%20Data%20Analytics%20on%20Flash%20Storage/summary.md) | ● | ○ | ○ | | | | ● | Theory |
| [Summarizer (2017)](Summarizer%20-%20Trading%20Communication%20with%20Computing%20Near%20Storage/summary.md) | ○ | ● | | | | ○ | | Theory |
| [Biscuit (2016)](Biscuit%20-%20A%20Framework%20for%20Near-Data%20Processing%20of%20Big%20Data%20Workloads/summary.md) | ● | | ○ | | ● | ○ | | HW |
| [FEMU (2018)](The%20CASE%20of%20FEMU%20-%20Cheap,%20Accurate,%20Scalable%20and%20Extensible%20Flash%20Emulator/summary.md) | | | ○ | ● | | | | HW |
| [Cosmos+ OpenSSD (2020)](Cosmos+%20OpenSSD%20-%20Rapid%20Prototype%20for%20Flash%20Storage%20Systems/summary.md) | | | ● | ○ | ○ | ● | | SW |
| [Active Flash (2013)](Active%20Flash%20-%20Towards%20Energy-Efficient,%20In-Situ%20Data%20Analytics%20on%20Extreme-Scale%20Machines/summary.md) | ○ | ○ | | | | ● | | SW |
| [Survey (2021)](Past,%20Present%20and%20Future%20of%20Computational%20Storage%20-%20A%20Survey/summary.md) | ○ | | ○ | | | | | 선택 |

---

## 2. 논문별: 무엇이 관련되고, 무엇이 다른가

| 논문 | 한 줄 요약 | 우리와 관련된 점 | 우리와 다른 점 |
|---|---|---|---|
| **Active Storage** (VLDB 1998) | disk 안의 느린 processor라도 filter로 data movement를 줄이면 server를 이긴다 | performance model의 출발점. 변수를 우리 S, α, B_L, R_D, R_H로 그대로 옮길 수 있다. 예측 vs 측정 비교 방법 | threshold가 output을 정한 사례가 있지만 threshold를 바꿔보지 않았고 accuracy도 재지 않았다 |
| **INSIDER** (ATC 2019) | FPGA accelerator를 drive data path에 끼우면 interconnect bottleneck을 넘는다 | FPGA ISP의 직접 선례. FIFO interface, DRAM으로 flash emulation, pipelined model | 대형 FPGA·PCIe 환경, 일반 workload. detection accuracy는 다루지 않는다 |
| **Smart SSD** (SIGMOD 2013) | 결과가 적은 query는 약한 SSD CPU에서 처리하는 편이 빠르다 | 실제 SSD 구조도. output 크기에 따라 이기고 지는 역전을 실제 SSD로 보였다 | database query. output 비율은 query가 정하고, accuracy 개념이 없다 |
| **Active Flash** (MSST 2012) | SSD controller는 느리지만 signal detection은 output이 90% 이상 줄어 SSD 안에서 돌릴 만하다 | **가장 가까움.** SSD 안에서 threshold 기반 signal detection(heartbeat, peak, edge)을 돌렸다 | threshold 고정, accuracy 측정 없음, ARM software만 사용 |
| **Summarizer** (MICRO 2017) | 약한 SSD core에 전부 넘기면 느리고, 넘길 비율을 동적으로 정해야 한다 | communication vs computation이라는 같은 축. link bandwidth sweep 실험 형식 | closed-form win condition 없이 heuristic. threshold를 accuracy knob으로 쓰지 않는다 |
| **Biscuit** (ISCA 2016) | 약한 SSD CPU로는 부족하고, flash 옆 HW filter가 있어야 이득이 크다 | "왜 HW accelerator인가"의 근거. accelerator 위치 template | 실제 Samsung SSD의 pattern matcher. 성능 model과 accuracy는 없다 |
| **FEMU** (FAST 2018) | RAM에 latency model만 얹어도 실제 SSD를 꽤 정확히 흉내 낸다 | flash emulator 설계(busy-until counter)와 latency parameter. "SSD 없이 SSD를 만든다"의 타당성 근거 | software emulator(QEMU). ISP는 다루지 않는다 |
| **Cosmos+ OpenSSD** (TOS 2020) | FPGA 하나에 SSD controller HW와 FTL firmware를 모두 공개한 연구용 SSD | 실제 SSD block 구조와 FTL. 우리 "작은 SSD"의 full-size 버전 | ISP 연구가 아니라 SSD platform 자체 |
| **Active Flash** (FAST 2013) | simulation output을 SSD에서 바로 분석하면 싸고 energy도 적게 든다 | 실제 SSD firmware에 ISP command를 넣은 방법(command format, event loop) | output 비율 α를 **상수**로 둔다. 우리는 α를 τ에서 유도한다 |
| **Survey** (2021) | 오래된 아이디어지만 ecosystem 문제로 아직 널리 보급되지 못했다 | 용어(CSD 등), "왜 Active Disk가 실패했나" 질문 대비 | 개별 시스템이 아닌 분야 정리 |

---

## 3. 우리 contribution이 들어가는 자리

| 질문 | 이미 답한 논문 | 아직 아무도 안 한 것 |
|---|---|---|
| 데이터를 덜 옮기면 이기는가? | Active Storage, Smart SSD, Biscuit, INSIDER | |
| 얼마나 이기는가 (bandwidth 비율, output 크기)? | Smart SSD, Summarizer, INSIDER | |
| SSD 안에서 signal detection을 할 수 있는가? | Active Flash (2012) | |
| output 크기 α는 무엇이 정하는가? | (상수로 둠: Active Flash 2013) | **α를 detection threshold τ에서 유도** |
| 빨라지는 대가는 무엇인가? | | **τ에 따른 accuracy(P_D, P_FA)와 speedup의 trade-off curve를 예측하고 측정** |

---

## 4. 읽는 순서

1. **아이디어 판단용 (약 2시간):** Active Storage → INSIDER → Smart SSD
2. **선정되면 역할별 (각 1시간):**
   - Theory / measurement: Active Flash (2012), Summarizer
   - HW: FEMU, Biscuit, INSIDER p.12 (FPGA resource)
   - SW / firmware: Cosmos+ OpenSSD, Active Flash (2013), Smart SSD p.3 (command protocol)
3. **선택:** Survey

볼 page와 시간은 각 폴더의 `summary.md`에 있다.
