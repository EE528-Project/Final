# Proposal: Memory-aware 1D-CNN Accelerator SoC

**제안자:** 이지환 (LJH)
**과제:** P4 Final Project: Design an application-specific SoC for your signal processing algorithm

---

## 1. 동기 (Motivation)

엣지 디바이스에서 신경망 추론을 할 때 성능과 전력을 좌우하는 것은 MAC 연산 자체보다 **외부 메모리에서 가중치와 activation을 가져오는 데이터 이동**인 경우가 많다. 특히 HyperRAM, PSRAM처럼 핀 수가 적은 저가형 외부 메모리를 쓰는 MCU급 SoC에서는 초기 접근 지연(latency)이 크고 대역폭이 좁아서, 가속기를 붙여도 연산 유닛이 데이터를 기다리며 놀게 된다.

이 프로젝트는 **작은 1D-CNN 가속기를 RISC-V SoC에 통합**하고, **외부 메모리의 지연과 대역폭을 파라미터로 바꿔가며** 다음 질문에 답하는 것을 목표로 한다.

> 가속기의 연산 능력을 늘리는 것과 데이터 이동을 줄이는 것 중, 어느 쪽이 실제 성능을 더 많이 개선하는가?

## 2. 응용 (Signal Processing Algorithm)

시계열 신호를 입력받아 클래스를 판별하는 **1D-CNN 분류기**.

| 후보 | 입력 | 장점 | 비고 |
|---|---|---|---|
| **A. 키워드 스포팅 (KWS)** | 오디오 → MFCC 특징 | 범용적, 공개 데이터셋 풍부 (Google Speech Commands) | 특징 추출(MFCC)은 PC에서 전처리 후 UART로 전송 |
| **B. ECG 부정맥 분류** | 단일 리드 ECG 샘플 | 원신호 그대로 입력 가능, 모델이 작음 (MIT-BIH) | 웨어러블 센서 옆 처리라는 서사 |

- 모델 크기 목표: 가중치 수 KB~수십 KB, int8 양자화
- 레이어 구성 예: Conv1D(3~4층) + ReLU + MaxPool → FC → argmax
- 학습과 양자화는 PC(PyTorch)에서 수행하고, 가중치를 `.mem`/`.coe` 파일로 export

## 3. 시스템 구조 (Architecture)

```
          ┌──────────────────────────── AHB-Lite Bus ────────────────────────────┐
          │                │                 │                  │                 │
     ┌────┴────┐      ┌────┴────┐      ┌─────┴─────┐     ┌──────┴──────┐    ┌─────┴─────┐
     │ RISC-V  │      │  UART   │      │    DMA    │     │ CNN Accel.  │    │ Ext. Mem  │
     │  CPU    │      │ (P1/P2) │      │   (P3)    │     │ (new)       │    │ Ctrl+Model│
     │ (P2)    │      └─────────┘      └───────────┘     │ - CSR       │    │ (new)     │
     └─────────┘                                         │ - MAC array │    │ latency / │
                                                         │ - Scratchpad│    │ bandwidth │
                                                         │   (ping-pong)│   │ 조절 가능  │
                                                         └─────────────┘    └───────────┘
```

### 3.1 재사용 블록
- **RISC-V CPU + AHB 인터커넥트** (P2): 제어, 레이어 순서 관리, 결과 후처리
- **UART** (P1/P2): PC에서 입력 신호 수신, 분류 결과 및 사이클 수 출력
- **DMA** (P3): 외부 메모리 → 가속기 scratchpad로 가중치/activation 전송

### 3.2 새로 설계하는 블록
1. **CNN 가속기 (AHB slave + 내부 데이터패스)**
   - Control/Status Register: 레이어 크기, 커널 크기, 채널 수, 시작/완료 플래그
   - **int8 MAC array**: 8~16 lane, 32bit accumulator, ReLU + requantization (shift)
   - **On-chip scratchpad**: BRAM 기반 weight buffer / activation buffer
   - **Ping-pong buffer**: DMA가 다음 타일을 채우는 동안 MAC array가 현재 타일을 계산
2. **외부 메모리 모델 + 컨트롤러**
   - **간단 버전**: AHB slave wrapper의 `pending_cycle`로 wait state 삽입 → 지연만 조절
   - **심화 버전**: HyperBus 스타일 컨트롤러 (8bit DDR, CA phase, 초기 latency, burst) + 동작 모델을 공개 스펙 기반으로 새로 작성 → 지연과 대역폭을 각각 조절

### 3.3 동작 흐름
1. PC → UART로 입력 신호(또는 특징) 전송 → CPU가 메모리에 저장
2. CPU가 레이어별로 가속기 CSR 설정 + DMA descriptor 설정
3. DMA가 외부 메모리의 가중치 타일을 scratchpad로 전송 (ping-pong)
4. 가속기가 Conv/FC 연산 후 결과를 activation buffer에 저장
5. 마지막 레이어 후 CPU가 argmax → UART로 클래스와 사이클 수 출력

## 4. 실험 계획 (Evaluation)

| # | 실험 | 측정 | 기대 결과 |
|---|---|---|---|
| E1 | CPU-only (소프트웨어 1D-CNN) vs 가속기 | 총 사이클 (P2 cycle counter) | 가속기 speedup 수치 |
| E2 | 외부 메모리 지연/대역폭 sweep | 사이클, MAC utilization | 어느 지점부터 memory-bound가 되는지 |
| E3 | MAC lane 수 sweep (4/8/16) | 사이클 | memory-bound 영역에서는 lane을 늘려도 효과 없음 |
| E4 | Double buffering on/off | 사이클 | 전송과 연산 overlap 효과 |
| E5 | Dataflow (weight reuse 방식) 비교 | 외부 메모리 접근 횟수 | 데이터 재사용으로 접근 횟수 감소 |
| E6 (stretch) | Vivado power report | 추정 전력/에너지 | 외부 메모리 접근이 에너지에 미치는 영향 |

E2와 E3 결과를 묶어 **roofline 그래프**(x: arithmetic intensity, y: 달성 성능)로 정리한다.

정확도 검증: PyTorch int8 모델 출력과 RTL 시뮬레이션 출력이 **bit-exact**로 일치하는지 테스트 벡터로 확인한다.

## 5. 범위 (Scope)

### MVP (반드시 완성)
- Conv1D 또는 FC 한 종류를 처리하는 MAC array 가속기
- DMA + wait-state 외부 메모리 모델
- 시뮬레이션 및 FPGA에서 분류 결과 + CPU 대비 사이클 비교 (E1, E2)

### Stretch (여유 있으면)
- Ping-pong buffer (E4), dataflow 비교 (E5)
- HyperBus 스타일 컨트롤러 (지연과 대역폭 분리 조절)
- Roofline 그래프, 전력 리포트 (E6)

## 6. 리스크와 대응

| 리스크 | 대응 |
|---|---|
| 모델이 BRAM에 다 안 들어감 | 채널 수/레이어 축소, 가중치는 외부 메모리 모델에 두고 타일 단위 전송 |
| int8 양자화로 정확도 하락 | 간단한 per-tensor shift 양자화, 목표 정확도는 데모 가능한 수준으로 설정 |
| HyperBus 컨트롤러 구현 시간 부족 | MVP는 wait-state 모델로 완성, 컨트롤러는 stretch로 분리 |
| 타이밍 미달 | MAC 파이프라인 단 추가, 동작 주파수 낮추기 |

## 7. 기대 결과물
- RTL (가속기, 메모리 모델/컨트롤러), 테스트벤치, 펌웨어(C)
- PyTorch 학습/양자화/export 스크립트
- 실험 결과 그래프 (speedup, 메모리 sweep, roofline)
- FPGA 데모: UART로 신호 입력 → 분류 결과 + 사이클 수 출력
