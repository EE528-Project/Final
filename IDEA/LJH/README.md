# [LJH] Memory-aware 1D-CNN Accelerator SoC

> P4 Final Project 아이디어 제안: 신호처리용 Application-specific SoC 설계

## 한 줄 요약
**RISC-V + AHB + DMA + UART 기반 SoC에 int8 1D-CNN 가속기를 붙이고, 느린 외부 메모리(HyperRAM 스타일)를 모델링해서 "연산"이 아닌 "데이터 이동"이 성능을 결정하는 지점을 실험으로 보이는 프로젝트**

## 핵심 아이디어
- 응용: 시계열 신호 분류. 후보는 **키워드 스포팅(오디오)** 또는 **ECG 부정맥 분류**
- P2(RISC-V + AHB), P3(DMA + UART)에서 만든 블록을 그대로 재사용
- 새로 만드는 부분: **int8 MAC array 가속기 + on-chip scratchpad + ping-pong buffer + 외부 메모리 지연 모델**
- 측정 항목: CPU-only 대비 speedup, 메모리 지연/대역폭에 따른 성능 변화(roofline), double buffering 효과

## 폴더 구조
```
LJH/
├── README.md            ← 지금 이 파일 (요약)
├── proposal/
│   └── proposal.md      ← 제안서 본문 (동기, 구조, 실험, 범위)
├── plan/
│   ├── plan.md          ← 주차별 일정, 역할 분담안, 리스크
│   └── learning.md      ← 구현 전에 공부할 것들
└── papers/
    └── README.md        ← 참고 논문 / 자료 목록
```

## 왜 이 아이디어인가
1. **수업 요구사항에 맞음**: 신호처리 알고리즘(1D-CNN 분류)을 위한 전용 SoC
2. **이전 과제 재사용**: P2/P3 결과물이 그대로 SoC의 뼈대가 됨
3. **측정 가능한 결과**: 사이클 카운터로 speedup, 메모리 병목을 정량적으로 비교 가능
4. **범위 조절이 쉬움**: MVP(wait-state 메모리 + MAC array)부터 Stretch(HyperBus 스타일 컨트롤러, roofline)까지 단계적으로 확장 가능
