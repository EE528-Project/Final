# Learning

구현 전에 정리해 둘 개념들. 각 항목은 "어디에 쓰이는지"를 같이 적어 둠.

## 1. 1D-CNN과 양자화
- [ ] Conv1D 연산 정의: 입력 `[C_in, L]`, 커널 `[C_out, C_in, K]`, stride/padding → 출력 길이 계산
- [ ] int8 대칭 양자화, scale을 2의 거듭제곱으로 제한해서 **shift로 requantization** 하는 방법
- [ ] PyTorch에서 양자화된 가중치를 정수로 뽑아 RTL과 bit-exact로 맞추는 방법 (반올림, saturation 규칙 통일)
- 쓰이는 곳: 모델 export, 가속기 데이터패스, 검증

## 2. 가속기 데이터패스
- [ ] MAC array 구조: lane 병렬화 축을 어디로 둘지 (출력 채널 vs 입력 채널 vs 시간축)
- [ ] Dataflow 종류: weight-stationary / output-stationary / row-stationary (Eyeriss)
- [ ] Accumulator 비트폭 결정 (int8 × int8 누적 시 overflow 방지)
- 쓰이는 곳: 가속기 설계, 실험 E3/E5

## 3. 메모리 계층과 데이터 이동
- [ ] Tiling: scratchpad 크기에 맞춰 레이어를 나누는 방법
- [ ] Double buffering (ping-pong): 전송과 연산을 겹치는 조건
- [ ] Roofline model: arithmetic intensity (ops/byte), compute roof, memory roof
- 쓰이는 곳: 실험 E2/E4, 결과 해석

## 4. 외부 메모리 인터페이스
- [ ] HyperBus 프로토콜: CS#, CK, RWDS, DQ[7:0], Command-Address phase, initial latency, DDR 전송
- [ ] Fixed / variable latency, burst 길이
- [ ] AHB-Lite에서 wait state (`HREADY`) 삽입 방식
- 쓰이는 곳: 외부 메모리 모델/컨트롤러

## 5. SoC 통합
- [ ] AHB-Lite 슬레이브 CSR 설계 (P2 복습)
- [ ] DMA descriptor, 완료 인터럽트 vs polling
- [ ] 버스 마스터가 여러 개일 때 (CPU + DMA) 중재
- 쓰이는 곳: SoC 통합, 펌웨어

## 6. FPGA 구현
- [ ] BRAM 초기화 (`$readmemh`, `.coe`)
- [ ] DSP slice로 MAC 매핑 확인
- [ ] Vivado power report 읽는 법 (stretch)
