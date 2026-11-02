# Proposal (HJJ 후보): SSD 안에서 Signal Detection 하기

> **상태:** 팀 주제는 아직 정하지 않았다. 각자 조사한 아이디어를 가져와 비교하기로 했고, 이 폴더는 그중 **HJJ 후보**다.

> **한 줄 요약:** SSD 안에 작은 detection accelerator를 넣어서, 센서 데이터 전체가 아니라 찾은 event만 host로 보낸다.
>
> **Punchline:** "계산을 빠르게 한 것이 아니라, 데이터를 덜 옮겨서 이겼다."
>
> **우리 contribution:** detection threshold τ 하나가 accuracy와 speedup을 함께 정한다. 이 trade-off를 수식으로 미리 예측하고, FPGA 위의 작은 SSD로 측정해 확인한다.

선정될 경우의 계획(scope, 일정, 역할)은 [../plan/plan.md](../plan/plan.md), 배울 점은 [../plan/learning.md](../plan/learning.md)에 있다.

---

## 1. 아이디어를 쉽게

창고(SSD)에 CCTV 녹화 파일이 가득 있고, 사무실(host PC)에서 "사람이 지나간 순간"만 찾고 싶다고 하자.

- **지금 방식:** 녹화 파일 전체를 좁은 길(link)로 트럭에 실어 사무실로 가져온 다음, 사무실의 빠른 직원이 찾는다. 찾는 건 금방인데 **옮기는 데 하루가 걸린다.**
- **우리 방식:** 창고에 느리지만 꼼꼼한 직원(SSD 안의 accelerator)을 둔다. 창고에서 바로 찾고, "몇 시 몇 분" 목록만 사무실로 보낸다. **옮길 것이 거의 없으니 훨씬 빨리 끝난다.**
- **대가:** 창고 직원에게 "확실한 것만 보고해"라고 하면 목록은 짧아져 더 빨리 끝나지만, 애매한 순간을 놓친다. 이 기준이 **threshold τ**이고, 기준을 바꾸면 **속도와 정확도가 함께 바뀐다.** 우리는 이 관계를 미리 계산하고 실제로 재본다.

---

## 2. Problem

**센서 log는 storage에 쌓이는데, 정작 필요한 것은 그 안의 event 몇 개뿐이다.**

- 진동, 심전도, radar 같은 센서는 waveform을 계속 기록한다. 대부분은 noise이고 의미 있는 event(pulse, 충격, 박동)는 아주 일부다.
- 그런데 지금은 event를 찾기 위해 **waveform 전체를 storage에서 host로 옮긴 다음** host에서 detection을 한다.
- storage와 host를 잇는 link는 storage 내부보다 좁다. 그래서 전체 시간의 대부분이 계산이 아니라 **data movement**에 쓰인다.

**질문:** detection을 데이터가 있는 곳(storage 안)에서 하면 얼마나 빨라지는가? 그 대가는 무엇인가?

---

## 3. Punchline까지의 논증

| 단계 | 주장 | 근거 |
|---|---|---|
| ① | 기존 방식의 시간은 link가 정한다. host가 아무리 빨라도 데이터를 다 받기 전에는 시작할 수 없다. | 256 KB를 UART(11.5 KB/s)로 옮기면 약 23초. host 계산은 1 ms 수준 |
| ② | 그러면 옮기기 전에 storage 안에서 먼저 걸러, 결과만 보내면 된다. 이것이 **In-Storage Processing (ISP)** 다. | 결과는 event 목록(수십–수백 byte)뿐 |
| ③ | storage 안의 계산이 host보다 느려도, link보다 빠르기만 하면 이긴다. | 7절의 win condition. speedup 상한 ≈ (storage 안 throughput) ÷ (link bandwidth) |
| ④ | 얼마나 이기는지는 output ratio α(결과 크기 ÷ 원래 크기)가 정한다. detection에서 α를 정하는 것은 **threshold τ**다. | τ↑ → false alarm↓ → 결과↓ → α↓ → speedup↑ |
| ⑤ | 하지만 τ를 올리면 진짜 event도 놓친다. **속도는 공짜가 아니라 accuracy와 맞바꾼 것**이고, 이 교환은 수식으로 미리 계산할 수 있다. | τ = 4σ에서 detection probability 0.84, speedup 약 500배 |
| ⑥ | link가 빨라지면 storage 안의 throughput이 bottleneck이 된다. software로는 지고, **HW accelerator여야 이긴다.** SoC에 accelerator를 넣는 이유다. | link 1.15 MB/s에서 SW ISP 0.87배(짐), HW ISP 17배(이김) |
| ⑦ | 이 예측을 FPGA 위의 작은 SSD로 측정해 이론 곡선 위에 점을 찍는다. | Figure 1 (accuracy–speedup), Figure 2 (link bandwidth–speedup) |

- ①–③: 왜 데이터를 옮기지 않는 쪽이 이기는가
- ④–⑤: 얼마나 이기는가, 그리고 그 대가
- ⑥–⑦: 왜 SoC로 만들어야 하고, 어떻게 확인하는가

---

## 4. Punchline

> **"계산을 빠르게 한 것이 아니라, 데이터를 덜 옮겨서 이겼다."**

- 청중이 기억할 문장은 이것 하나다.
- demo가 이 문장을 그대로 보여준다. host 방식은 약 23초 동안 progress bar가 차고, HW ISP는 1초 안에 끝난다. SSD 안의 CPU는 PC보다 훨씬 느린데도 그렇다.
- "얼마나 덜 옮길지를 threshold가 정하고, 그 대가가 accuracy"라는 것이 우리 contribution이다(9절). punchline은 청중용, contribution은 prior work와 비교할 때 쓴다.

---

## 5. System: SSD 없이 FPGA로 SSD 만들기

### 5.1 왜 진짜 SSD를 쓰지 않는가

- 상용 SSD는 firmware와 내부 HW가 닫혀 있어서 detection 코드를 넣을 수 없다.
- computational storage 제품(Samsung SmartSSD)이나 연구용 보드(Cosmos+ OpenSSD)는 비싸고, 수업 SoC와 연결되지 않는다.
- Arty-A7 100T에는 SSD나 NAND flash가 없다(16 MB QSPI flash 하나뿐).

그래서 **SSD 구조를 FPGA 안에 축소해서 다시 만든다.** prior work도 같은 방법을 쓴다. FEMU는 RAM에 latency model을 얹어 SSD를 emulation했고, INSIDER는 DRAM으로 flash를 대신했다.

### 5.2 꼭 지켜야 할 것과 버려도 되는 것

punchline이 성립하려면 실제 SSD의 성질 두 가지만 있으면 된다.

1. **데이터가 device 안에 이미 있다.** 처리하려면 먼저 밖으로 옮겨야 한다.
2. **device 안에서 데이터에 접근하는 속도가 host link보다 빠르다.**

이 둘은 그대로 재현하고, garbage collection, wear-leveling 같은 나머지 SSD 기능은 결론에 영향이 없으므로 뺀다.

### 5.3 Architecture

```
+------------------- Arty-A7 100T = "tiny SSD" -------------------+
|                                                                 |
|  +------------------+        +-------------------------------+  |
|  | Flash emulator   |  DMA   | Detection accelerator         |  |
|  | BRAM 256 KB      |------->| (1) matched filter, 16-tap FIR|  |
|  | + read latency   |        | (2) threshold compare (tau)   |  |
|  +------------------+        | (3) event merge -> out FIFO   |  |
|                              +---------------+---------------+  |
|                                              |                  |
|                                              | event list       |
|                                              | (tens of bytes)  |
|  +------------------+                        |                  |
|  | RISC-V           |<-----------------------+                  |
|  | + firmware       |                                           |
|  | (command, FTL)   |----> set tau, filter coefficients         |
|  +--------+---------+      (memory-mapped register)             |
|           |                                                     |
+-----------|-----------------------------------------------------+
            |
            | UART (intentionally narrow host link)
            v
     Host PC (Python)
```

그림 읽는 법:

| 그림 속 표기 | 뜻 |
|---|---|
| tiny SSD | Arty-A7 100T 위에 만든 작은 SSD 전체 |
| Flash emulator | BRAM 256 KB로 만든 가짜 NAND flash. read latency를 counter로 흉내 낸다 |
| DMA | CPU를 거치지 않고 flash emulator → accelerator로 데이터를 흘리는 통로 |
| (1) matched filter | 찾을 event 모양과 비슷한 구간에서 크게 반응하는 16-tap FIR |
| (2) threshold compare (tau) | filter 출력이 threshold τ를 넘으면 event 후보 |
| (3) event merge -> out FIFO | 한 event에서 가장 큰 값 하나만 남겨 output FIFO에 넣는다 |
| event list (tens of bytes) | host로 가는 것은 event 목록(위치, peak 값) 수십 byte뿐 |
| set tau, filter coefficients | firmware가 memory-mapped register로 τ와 filter 계수를 설정 |
| UART | 일부러 좁게 둔 host link. 기존 방식의 bottleneck |

| 실제 SSD | FPGA에서 만드는 것 | 어떻게 | 재현하는 성질 | 버리는 것 |
|---|---|---|---|---|
| NAND flash | **Flash emulator**: BRAM 256 KB를 AHB slave로 감싼 것 | page를 읽을 때 counter로 read latency(tR, 약 50 µs)를 기다린 뒤 `HREADY`를 올린다 | 데이터가 device 안에 있음, flash read latency | non-volatility, program/erase latency, multi-channel |
| SSD controller + FTL | **RISC-V + C firmware** | command loop로 host command를 받고, logical page → physical page mapping table(FTL-lite)을 둔다 | command 처리, address translation | garbage collection, wear-leveling, bad block 관리 |
| SSD 내부 data path | **DMA** | flash emulator → accelerator로 CPU 없이 데이터를 흘린다 | 넓은 internal bandwidth | channel parallelism |
| ISP engine | **Detection accelerator** (AHB slave) | matched filter, threshold, event merge. τ와 coefficient는 register로 설정 | 데이터 옆에서 계산 | |
| Host interface (NVMe/PCIe) | **UART** (USB-UART) | 115200 baud에서 시작해 baud rate를 바꿔가며 측정 | 좁은 link | command queue, protocol |
| Host | **Host PC (Python)** | command 전송, 결과 수신, 시간 측정. host 방식의 detection도 여기서 | 빠른 host CPU | file system |

### 5.4 실제로 돌리는 순서

1. **데이터 준비 (시간 측정 안 함):** host가 synthetic sensor log를 만든다. noise에 event pulse를 정해진 위치에 넣으므로 ground truth를 안다. `WRITE` command로 flash emulator에 저장한다. "데이터가 이미 SSD에 쌓여 있다"는 상황을 만드는 단계다.
2. **Host 방식:** `READ`로 256 KB 전체를 UART로 받고, Python으로 detection한다. 처음부터 끝까지가 T_host다.
3. **ISP 방식:** `ISP_DETECT τ`를 보낸다. firmware가 DMA로 데이터를 accelerator에 흘리고, event 목록(위치, peak 값)만 돌려준다. 처음부터 끝까지가 T_ISP다. SW ISP는 같은 일을 RISC-V 코드로 한다.
4. **Accuracy:** 돌아온 event 목록을 ground truth와 비교해 detection probability와 false alarm probability를 구한다.
5. **반복:** τ와 UART baud rate를 바꿔가며 2–4를 반복한다.

---

## 6. Signal processing algorithm: matched filter detection

1. **Matched filter (FIR):** y[n] = Σ h[k]·x[n−k]. h는 찾을 event 모양(template)을 뒤집은 것이다. white Gaussian noise에서 output SNR을 최대로 만드는 linear filter다.
2. **Threshold:** y[n] > τ이면 event 후보다.
3. **Event merge:** 한 event에서 여러 sample이 τ를 넘으므로, 가장 큰 값 하나만 (위치, peak 값)으로 낸다.

- HW: 16-tap, sample 16-bit, coefficient Q1.15 fixed-point, DSP48 16개, 1 sample/cycle streaming.
- 데이터: synthetic data. ground truth를 알아서 accuracy를 정확히 잴 수 있다.

---

## 7. 수식

### 7.1 기호

| 기호 | 의미 | 예시 값 |
|---|---|---|
| S | 저장된 sensor data 크기 | 256 KB |
| B_L | host link(UART) bandwidth | 11.5 KB/s (115200 baud) |
| R_H | host의 detection throughput | 약 200 MB/s (가정) |
| R_D | device 안의 throughput. flash read, DMA, 계산 중 가장 느린 것 | SW 약 1 MB/s, HW 약 20 MB/s (가정, 측정으로 교체) |
| α | output ratio = 결과 크기 ÷ 원래 크기. 작을수록 덜 옮긴다 | 0.001–0.1 |
| T_host, T_ISP | 각 방식의 전체 시간 | |
| speedup | T_host ÷ T_ISP. 1보다 크면 ISP가 이긴 것 | |
| τ | detection threshold | σ의 2–5배 |
| σ | noise의 standard deviation | 기준 단위 |
| A | event의 세기 (filter output에서 event 위치의 값) | 5σ |
| P_D | detection probability. 진짜 event를 찾을 확률 (높을수록 좋음) | |
| P_FA | false alarm probability. noise sample 하나를 event로 잘못 판정할 확률 (낮을수록 좋음) | |
| Q(x) | standard normal distribution에서 x보다 클 확률. Q(0) = 0.5, Q(2) ≈ 0.023 | |

### 7.2 Performance model

```
T_host = S/B_L + S/R_H      (move all, compute on host)
T_ISP  = S/R_D + α·S/B_L    (compute in device, move result only)

ISP win condition:   (1 - α)/B_L  >  1/R_D - 1/R_H

speedup upper bound (α -> 0):  ≈ R_D / B_L
```

- win condition의 왼쪽 (1 − α)/B_L: 덜 옮겨서 아낀 시간 (byte당)
- 오른쪽 1/R_D − 1/R_H: 느린 device에서 계산해서 잃은 시간 (byte당)
- 왼쪽이 크면 ISP가 이긴다.

- 위는 단계를 차례로 하는 sequential model이다.
- DMA로 계산과 전송을 겹치면 합(+) 대신 max를 쓰는 pipelined model이 된다: T_ISP = max(S/R_D, α·S/B_L).
- 두 model을 모두 예측하고, firmware 구조에 따라 어느 쪽이 측정과 맞는지 보인다.

### 7.3 Detection theory와 τ → α 연결

```
P_FA(τ) = Q(τ/σ)
P_D(τ)  = Q((τ − A)/σ)

M_out(τ) ≈ N_ev · P_D + N · P_FA
α(τ)     = M_out · e / S
```

- M_out: 결과(event) 개수, N_ev: 진짜 event 수, N: 전체 sample 수, e: event 하나의 크기(8 byte)

τ가 P_D, P_FA를 정하고 → α를 정하고 → speedup을 정한다. **τ 하나로 accuracy와 speed를 둘 다 예측한다.**

### 7.4 예측값

조건: S = 256 KB, event 50개, A = 5σ, T_host ≈ 22.8 s

| τ/σ | P_FA | P_D | α | SW ISP speedup | HW ISP speedup |
|---|---|---|---|---|---|
| 2 | 2.3e-2 | 0.999 | 0.093 | 10× | 11× |
| 3 | 1.3e-3 | 0.977 | 0.0069 | 54× | 134× |
| 4 | 3.2e-5 | 0.841 | 0.0014 | 77× | 503× |
| 5 | 2.9e-7 | 0.500 | 0.0008 | 81× | 746× |

τ = 4σ로 두고 link bandwidth만 바꾸면:

| B_L | SW ISP | HW ISP |
|---|---|---|
| 11.5 KB/s (UART 115200) | 77× | 503× |
| 115 KB/s | 8.6× | 140× |
| 1.15 MB/s | **0.87× (짐)** | **17× (이김)** |
| 10 MB/s | 0.1× | 2.1× |
| 100 MB/s (실제 SSD에 가까운 비율) | 0.01× | 0.3× (짐) |

---

## 8. 수업 개념을 어디에 어떻게 쓰는가

| 수업 내용 | 우리 system의 block | 실제 SSD에서는 | 하는 일 | 없으면 |
|---|---|---|---|---|
| RISC-V SoC, memory-mapped register (L04) | RISC-V + firmware | SSD controller, FTL | host command(`READ`, `ISP_DETECT`) 처리, address translation, accelerator에 τ와 coefficient 설정 | device가 command를 이해 못 하는 그냥 memory가 된다 |
| AHB bus wrapper, custom slave (D03, D04, D07) | Flash emulator | NAND flash channel | sensor log 저장. `HREADY` wait state로 flash read latency를 흉내 | "storage 안"이라는 전제가 성립하지 않는다 |
| HW accelerator slave (D08 HW sorter) | Detection accelerator | ISP engine | storage 안에서 event만 골라 α를 작게 만든다. sorter는 최소 목표(`ISP_TOPK`)에 재사용 | 논증 ⑥: link가 빨라지면 SW ISP가 진다 |
| DMA (D09) | flash → accelerator data path | SSD 내부 data path | CPU 없이 데이터를 흘려 R_D를 높인다. 계산과 전송을 겹치면 sequential model이 pipelined model로 바뀐다 | CPU가 word 단위로 옮겨 R_D가 떨어진다 |
| UART (P3) | Host link | NVMe/PCIe | 일부러 좁은 link. 논증 ①의 bottleneck. baud rate로 link bandwidth 실험 | 비교 대상(host 방식)이 없다 |
| FPGA 검증 (L08, D10, D11) | Arty-A7 100T 구현, cycle counter | prototype board | 예측을 측정으로 확인 (논증 ⑦) | simulation 숫자만 남는다 |
| 과목 목표 "signal processing efficiency" | matched filter + threshold detection | application kernel | 이 SoC가 무엇을 위한 application-specific SoC인지 정한다 | 주제 요건을 못 채운다 |

**P3 (Sorter + DMA + UART on FPGA)가 사실상 뼈대다.** 새로 만드는 것은 flash emulator, detection accelerator, firmware command 처리, host Python script다.

---

## 9. Prior work와 다른 점

### 9.1 이미 알려진 것 (새롭다고 말하면 안 됨)

| 주장 | 이미 보인 연구 |
|---|---|
| 데이터를 덜 옮기면 느린 device가 빠른 host를 이긴다 | Active Storage (1998), Smart SSD (2013), Biscuit (2016), INSIDER (2019) |
| speedup은 internal/external bandwidth 비율과 output 크기에 따라 달라진다 | Smart SSD, Summarizer (2017), INSIDER |
| performance model로 예측하고 측정과 비교한다 | Active Storage (오차 15% 이내) |
| SSD 안에서 threshold 기반 signal detection을 돌린다 | Active Flash (MSST 2012): 심박, peak, edge detection |
| 약한 CPU로는 부족하고 HW accelerator가 있어야 이득이 크다 | Biscuit, INSIDER |

### 9.2 우리가 다른 점

| | Prior work | 우리 |
|---|---|---|
| output ratio α | 주어진 상수로 둔다 (Active Flash FAST 2013), 또는 query마다 잰 값 | **threshold τ에서 수식으로 유도한다** |
| threshold | 하나로 고정하고 속도만 잰다 (Active Flash MSST 2012) | **τ를 바꿔가며 accuracy와 speed를 함께 잰다** |
| accuracy | 다루지 않는다 | **P_D, P_FA를 ground truth와 비교해 측정한다** |
| 결과물 | speedup 숫자, 또는 bandwidth 비율별 speedup | **accuracy–speedup trade-off curve**: 이론 곡선 + FPGA 측정 점 |
| detection 실행 | ARM controller에서 software (Active Flash) | 수업 RISC-V SoC 위 HW matched filter accelerator. software 버전과 함께 비교 |

> ISP가 data movement를 줄여 이긴다는 것도, SSD 안에서 signal detection을 돌린 것도 이미 알려져 있다. 우리는 detection threshold가 accuracy와 output ratio를 **함께** 정한다는 점을 이용해, accuracy–speedup trade-off를 이론으로 예측하고 FPGA SoC에서 확인한다.

각 논문 요약: [../README.md](../README.md)의 논문 목록

---

## 10. 상용화 현황: 왜 SSD 안 계산은 아직 드문가

> **요약:** "storage 쪽에서 걸러 보내기"는 storage server 수준에서는 성공했지만, SSD 안에서는 거의 자리 잡지 못했다. 살아남은 것은 compression 같은 fixed-function이다. 그리고 산업은 오히려 link를 넓히는 방향(HBF)으로 가고 있다. 우리 model은 이 흐름을 그대로 설명한다.

### 10.1 어디까지 상용화됐나

| 위치 | 사례 | 상태 |
|---|---|---|
| Storage server | Oracle Exadata Smart Scan: storage server가 query의 filter를 처리하고 필요한 행만 DB server로 보냄 | 2008년부터 사용, Exadata의 핵심 기능 |
| Storage server | AWS S3 Select: S3 쪽에서 select, projection, 간단한 aggregation 처리 (join, top-K는 불가) | cloud service로 제공됨 |
| SSD 안 (FPGA) | Samsung SmartSSD (AMD Xilinx FPGA 내장, 2020) | Samsung 제품군에서 사실상 사라짐 |
| SSD 안 (fixed-function) | ScaleFlux 등: SSD 안 transparent compression | 판매 중. query가 아니라 compression이 주력 |
| 연구 전체 | Computational Storage Survey (2021) | flash 기반 연구 23건 중 실제 배포 2건 |

### 10.2 SSD 안에서는 왜 잘 안 됐나

| 이유 | 설명 | 우리 model과의 관계 |
|---|---|---|
| link가 빨라짐 | PCIe Gen4/5로 internal과 external bandwidth 차이가 줄었다 | speedup 상한 R_D/B_L이 작아진다. Figure 2의 오른쪽 구간 |
| 데이터가 여러 SSD에 나뉨 | RAID, striping, erasure coding 때문에 SSD 하나가 record 전체를 보지 못한다 | model 밖의 문제. storage server 수준에서 성공한 이유 |
| 암호화, 압축 | host에서 이미 암호화·압축된 데이터라 SSD가 내용을 읽을 수 없다 | model 밖의 문제 |
| programming model, 보안 | 여러 사용자가 SSD 안에서 임의의 code를 돌리기 어렵다 | fixed-function이 살아남은 이유 |

**우리 아이디어와의 관계:** 살아남은 조건은 "bandwidth 차이가 크고, 기능이 고정된 것"이다. 우리 detection accelerator는 fixed-function이고 τ와 filter coefficient만 바꾼다. 상용화된 형태와 같은 쪽이다.

### 10.3 HBF (High Bandwidth Flash): link를 넓히는 반대 방향

- **무엇인가:** NAND를 HBM처럼 쌓아 GPU 바로 옆에 붙이는 memory 계층. SanDisk와 SK hynix가 2025년 발표했고, 첫 spec은 최대 512 GB, bandwidth 약 0.4–3.0 TB/s다. 첫 sample은 2026년 하반기, 탑재 장치는 2027년 초가 목표다 (아직 출시 전).
- **접근 방향:**
  - ISP: 계산을 데이터 쪽으로 옮긴다 (link가 좁을 때 유리)
  - HBF: 데이터를 계산 쪽으로 붙인다 (link 자체를 넓힌다)
- **우리 model로 보면:** B_L이 TB/s가 되면 speedup 상한 R_D/B_L이 1 근처로 떨어진다. device 안 계산이 TB/s를 넘지 않는 한 **시간 이득은 사라진다.** Figure 2를 외삽한 맨 오른쪽 끝이 HBF다.
- **그래도 남는 것 (추론, 확인 필요):**
  - **Energy:** link가 넓어도 bit를 옮길 때마다 energy가 든다. HBF stack의 logic die에서 미리 거르면 전력을 아낄 수 있다. HBM에서는 이미 Samsung HBM-PIM, SK hynix AiM이 같은 시도를 하고 있다.
  - **α가 작은 작업만:** LLM weight는 전부 읽어야 해서 α ≈ 1이라 이득이 없다. vector search(RAG의 top-K)나 KV cache의 중요 token 선택처럼 α가 작은 작업은 이득이 있을 수 있다. 우리 win condition이 그대로 적용된다.

### 10.4 발표에서 쓰는 법

Figure 2의 x축(link bandwidth)을 UART → PCIe → HBF까지 늘려 그린다. 왼쪽(좁은 link)에서는 ISP가 크게 이기고, 오른쪽으로 갈수록 이득이 줄어 HBF 지점에서는 사라진다. "우리 수식 하나가 ISP가 왜 연구되었고, 왜 SSD 안에서는 드물고, 왜 산업이 HBF로 가는지까지 설명한다"로 마무리한다.

출처: [Oracle Smart Scan](https://blogs.oracle.com/infrastructure/post/what-is-smart-scan), [PushdownDB (S3 Select)](https://www.cs.purdue.edu/homes/csjgwang/CloudNativeDB/PushdownDBICDE20.pdf), [TechRadar (SmartSSD)](https://www.techradar.com/pro/samsung-and-amd-made-a-revolutionary-ssd-together-then-it-was-left-to-wither-in-the-shadows-and-nobody-knows-exactly-why), [HotHardware (HBF)](https://hothardware.com/news/sk-hynix-sandisk-high-bandwidth-flash), [tbreak (HBF spec)](https://tbreak.com/sandisk-sk-hynix-high-bandwidth-flash-spec/), [SanDisk HBF blog](https://www.sandisk.com/en-ua/company/newsroom/blogs/2025/scaling-beyond-the-wall-inside-sandisks-high-bandwidth-flash-for-ai)

---

## 11. 예상 질문

- **"결과만 보내면 빠른 건 당연하지 않나?"** 맞다. 그래서 그것을 contribution으로 내세우지 않는다. 우리 contribution은 "얼마나 빨라지는지와 그 대가(accuracy)를 미리 계산할 수 있다"는 것이다.
- **"실제 SSD link는 훨씬 빠른데 UART 비교는 불공정하지 않나?"** Figure 2가 답이다. link가 빨라지면 SW ISP는 지고 HW ISP만 버틴다. 실제 SSD 비율에서는 HW ISP도 진다는 것까지 model로 보여준다.
- **"signal processing 주제인가?"** matched filter와 detection theory(P_D, P_FA)가 system performance를 정하는 구조다. signal processing algorithm이 SoC 설계 결정(HW accelerator가 필요한가)을 이끈다.
- **"BRAM 256 KB는 너무 작지 않나?"** 시간이 모두 S에 비례하므로 speedup은 S와 무관하다. 크기를 키워도 결론은 같다.
- **"ISP는 상용화에 실패한 것 아닌가?"** storage server 수준(Oracle Exadata Smart Scan)에서는 성공했고, SSD 안에서는 compression 같은 fixed-function만 살아남았다. 실패 이유 중 하나가 link가 빨라진 것인데, 이것은 우리 model의 R_D/B_L로 그대로 설명된다. 우리 accelerator도 fixed-function이라 살아남은 형태와 같은 쪽이다 (10절).
- **"데이터센터 query나 검색에 쓰면 더 효과적이지 않나?"** query는 ISP가 가장 잘 맞는 분야지만, Smart SSD와 Biscuit이 이미 했다. 그쪽으로 가면 novelty가 없고 signal processing 주제에서도 멀어진다.
- **"HBF처럼 link가 넓어지면 ISP는 의미가 없지 않나?"** 시간 면에서는 맞다. link가 TB/s가 되면 speedup 상한 R_D/B_L이 1 근처로 떨어진다. Figure 2의 맨 오른쪽 끝이 그 상황이다. 남는 것은 energy 절약과 α가 작은 작업(vector search 등)이다 (10.3절).
