# Plan: 무엇을, 언제, 누가 만드는가

> **상태:** 팀 주제는 아직 정하지 않았다. 아래는 이 아이디어가 **선정될 경우**의 계획이다. 다른 후보와 비교할 때 "4주 안에 되는가"를 판단하는 자료로 쓴다.

> **한 줄 요약:** P3 SoC(Sorter + DMA + UART)를 뼈대로, flash emulator와 detection accelerator를 붙여 "작은 SSD"를 만든다. 최소 목표만 해도 punchline과 demo가 성립하도록 3단계로 나눴다.
>
> - 일정: 11/18 proposal → 12/16 final (약 4주)
> - 최소 목표: 11/25–12/01 주에 완료
> - 핵심 결과물: Figure 1 (accuracy–speedup curve), Figure 2 (link bandwidth–speedup), demo

아이디어와 근거는 [../proposal/proposal.md](../proposal/proposal.md)에 있다.

---

## 1. Scope: 3단계 목표

| 단계 | 내용 | 이것만 해도 보여줄 수 있는 것 |
|---|---|---|
| **최소 (반드시)** | flash emulator(BRAM), `WRITE`/`READ` command, `ISP_TOPK` (P3 sorter 재사용) | punchline과 demo. "SSD 안에서 top-K만 골라 보내면 빠르다" |
| **표준 (목표)** | `ISP_DETECT` (matched filter accelerator), flash read latency model, FTL-lite, Figure 1·2 | contribution 전체. τ에 따른 accuracy–speedup curve |
| **확장 (여유 시)** | QSPI flash를 실제 storage로 사용, multi-channel emulation | 실제 non-volatile flash 위에서의 동작 |

### 할 것 / 하지 않을 것

| 할 것 | 하지 않을 것 |
|---|---|
| BRAM flash emulator (latency는 counter로) | 실제 NAND, garbage collection, wear-leveling |
| UART command: `WRITE`, `READ`, `ISP_DETECT`, `ISP_TOPK` | NVMe 흉내, 복잡한 protocol |
| matched filter 16-tap, threshold, event merge, output FIFO | energy detector, adaptive filter |
| synthetic data (ground truth를 앎) | 실제 dataset 정제 |
| performance model + detection probability 수식 | multi-channel, 전력 측정 |

---

## 2. 만들 block

| Block | 내용 | 기반 |
|---|---|---|
| Flash emulator | BRAM 256 KB + AHB slave. page read마다 busy-until counter로 tR(약 50 µs) 동안 `HREADY`를 내린다 | D03, D04, D07 custom slave |
| Detection accelerator | 16-tap FIR (DSP48), threshold 비교, event merge, output FIFO. τ와 coefficient는 memory-mapped register | D08 accelerator slave |
| DMA 연결 | flash emulator → accelerator streaming | D09, P3 |
| Firmware | command loop, FTL-lite (logical → physical page table), SW ISP 버전 | L04 |
| Host script (Python) | synthetic data 생성, command 전송, 시간 측정, host 방식 detection, accuracy 계산, 그래프 | |

### UART command

| Command | 동작 | 응답 |
|---|---|---|
| `WRITE addr len` + data | host → flash emulator에 데이터 저장 (데이터 준비용, 시간 측정 안 함) | ack |
| `READ addr len` | flash emulator의 데이터를 그대로 host로 보냄 (host 방식) | raw data |
| `ISP_DETECT τ [hw\|sw]` | device 안에서 detection 후 event 목록만 보냄 | (위치, peak 값) 목록 |
| `ISP_TOPK k` | sorter로 가장 큰 k개만 보냄 (최소 목표) | k개 값 |

---

## 3. Evaluation

### 3.1 비교하는 세 방식

| 방식 | 계산 위치 | link로 옮기는 양 | 보여주는 것 |
|---|---|---|---|
| Host | Host PC (Python) | 256 KB 전부 | baseline |
| SW ISP | RISC-V software (device 안) | event 목록만 | 계산 위치를 옮긴 효과 |
| HW ISP | detection accelerator (device 안) | event 목록만 | HW accelerator가 필요한 이유 |

### 3.2 측정 항목

| 항목 | 방법 | 비교 대상 |
|---|---|---|
| R_D (SW, HW) | cycle counter로 256 KB 처리 시간 | 가정값 1 MB/s, 20 MB/s |
| B_L | 1 KB 전송 시간 | 115200 baud 이론값 |
| P_D, P_FA | ground truth와 비교 | detection theory 수식 |
| false alarm clustering | noise만 있는 데이터에서 결과 개수 | 수식의 보정 계수 c |
| speedup(τ) | τ를 바꿔가며 세 방식 전체 시간 | 예측표 |
| speedup(B_L) | baud rate 변경, 안 되면 측정한 R_D로 model 외삽 | 예측표 |
| sequential vs pipelined | DMA overlap 유무에 따른 T_ISP | 두 performance model |

### 3.3 결과물

1. **Figure 1: accuracy–speedup curve.** x축 P_D, y축 speedup. τ를 바꾼 이론 곡선 위에 측정 점.
2. **Figure 2: link bandwidth–speedup.** SW ISP와 HW ISP 비교. SW ISP가 지는 지점과 HW ISP가 버티는 구간.
3. (보조) 세 방식의 전체 시간 bar chart.
4. **Demo:** host 방식과 HW ISP를 PC 화면에 나란히 실행. host 방식은 약 23초 동안 progress bar가 차고, HW ISP는 1초 안에 끝나며 찾은 event 위치를 waveform 위에 표시한다.

---

## 4. 일정

| 기간 | 할 일 |
|---|---|
| ~11/17 | 수식 확정, 필수 논문 읽기, proposal slide |
| **11/18** | **Proposal 발표** |
| 11/18–11/24 | flash emulator slave, UART command protocol, host script 뼈대 (11/23 P3 checking과 겹쳐서 가볍게) |
| 11/25–12/01 | `WRITE`/`READ` 경로 완성 (host 방식), `ISP_TOPK` → **최소 목표 완료** |
| 12/02–12/08 | matched filter accelerator, DMA 연결, SW ISP 버전 |
| 12/09–12/15 | 측정 (τ, baud rate), 예측과 비교, demo 준비, 발표 자료 |
| **12/16** | **Final 발표** |

---

## 5. 역할 분담 (선정 시 안)

| 역할 | 맡는 block | 먼저 읽을 논문 |
|---|---|---|
| HW | flash emulator, detection accelerator, DMA 연결 | FEMU, Biscuit, INSIDER |
| SW / firmware | firmware command loop, FTL-lite, SW ISP, host script | Cosmos+ OpenSSD, Smart SSD, Active Flash (FAST 2013) |
| Theory / measurement | 수식, synthetic data, 측정 자동화, Figure 1·2 | Active Storage, Summarizer, Active Flash (MSST 2012) |

모두 공통으로: Active Storage, INSIDER, Smart SSD (약 2시간). 자세한 위치는 각 논문 폴더의 `summary.md`.

---

## 6. Risk와 대응

| Risk | 대응 |
|---|---|
| matched filter accelerator가 늦어짐 | 최소 목표(`ISP_TOPK`, sorter 재사용)만으로도 punchline과 demo 유지 |
| BRAM 부족 | 데이터셋을 128 KB로 줄인다. speedup은 S와 무관해서 결론은 같다 |
| UART baud rate를 바꿀 수 없음 | Figure 2는 측정한 R_D로 model을 외삽해서 그린다 |
| R_D가 AHB/DMA 때문에 예상보다 낮음 | 그대로 결과로 보고한다. bottleneck 분석 자체가 발표 내용이 된다 |
| UART가 실제 SSD보다 너무 느려 speedup이 과장됨 | Figure 2에서 실제 SSD 비율까지 외삽해 HW ISP도 지는 구간을 함께 보인다 |
| "signal processing 주제로 인정되는가" | proposal 전에 TA에게 확인 |

---

## 7. Proposal 전에 확인할 것

- [ ] 팀 주제 선정 (각자 조사한 후보 비교)
- [ ] TA에게: SSD ISP 틀이 "signal processing algorithm SoC" 주제로 인정되는지
- [ ] 팀 역할 확정
- [ ] 수업 UART module의 baud rate 설정 범위, Arty USB-UART chip의 최대 baud rate
- [ ] P3 SoC의 BRAM 사용량 (데이터셋에 쓸 수 있는 남은 용량)
- [ ] 필수 논문 3편 읽기
- [x] Prior work 확인 (10편, Active Flash 포함)

## 8. 아직 정하지 않은 것

- event merge window 길이: filter 길이(16)로 할지, 더 길게 할지
- false alarm clustering 보정 계수 c: 이론(Rice upcrossing formula)으로 구할지, 측정으로만 볼지
- DMA로 계산과 UART 전송을 겹칠지 (sequential model vs pipelined model 중 무엇을 기본으로 할지)
