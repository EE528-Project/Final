# Plan

> 실제 마감 일정에 맞춰 주차는 조정 필요. P3(Sorter+DMA+UART) 진행과 겹치는 기간을 고려함.

## 주차별 계획 (안)

| 주차 | 목표 | 산출물 |
|---|---|---|
| W1 | 응용 확정 (KWS vs ECG), PyTorch 모델 학습 + int8 양자화, 가중치 export | 학습 스크립트, `.mem` 파일, golden 출력 벡터 |
| W1 | 가속기 CSR 맵 / 메모리 맵 정의 | `docs/memory_map.md` |
| W2 | MAC array + scratchpad RTL, 단위 테스트벤치 (golden 벡터와 bit-exact 비교) | `rtl/accel/`, `tb/` |
| W2 | 외부 메모리 wait-state 모델 (`pending_cycle` 기반) | `rtl/extmem/` |
| W3 | SoC 통합 (CPU + AHB + DMA + UART + 가속기), 펌웨어로 레이어 순회 | 통합 시뮬레이션 통과 |
| W3 | CPU-only 소프트웨어 버전 작성 (비교 기준) | `sw/cnn_ref.c` |
| W4 | FPGA 포팅, UART 데모, 실험 E1/E2 측정 | **MVP 완성** |
| W5 | Stretch: ping-pong buffer, HyperBus 스타일 컨트롤러, roofline, 전력 리포트 | 그래프, 표 |
| W6 | 보고서 및 발표 자료 정리 | 최종 보고서, 발표 슬라이드 |

## 역할 분담 (2인 기준 예시)

| 담당 | 내용 |
|---|---|
| A | 모델 학습/양자화, 가속기 데이터패스 (MAC array, scratchpad), bit-exact 검증 |
| B | 외부 메모리 모델/컨트롤러, DMA 연동, SoC 통합, 펌웨어 |
| 공통 | FPGA 데모, 실험 측정, 보고서 |

## 저장소 구조 (안)
```
P4/
├── model/      # PyTorch 학습, 양자화, export
├── rtl/
│   ├── accel/  # CNN 가속기
│   ├── extmem/ # 외부 메모리 모델 / 컨트롤러
│   └── soc/    # top, 인터커넥트 연결
├── tb/         # 테스트벤치, golden 벡터
├── sw/         # RISC-V 펌웨어
├── scripts/    # UART 송수신, 결과 파싱, 그래프
└── docs/
```

## 마일스톤 체크리스트
- [ ] 모델 정확도 (float / int8) 확인
- [ ] 가속기 단위 테스트 bit-exact 통과
- [ ] SoC 통합 시뮬레이션에서 분류 결과 일치
- [ ] FPGA에서 UART로 분류 결과 출력
- [ ] CPU-only 대비 speedup 측정
- [ ] 메모리 지연 sweep 그래프
- [ ] (stretch) ping-pong / HyperBus 컨트롤러 / roofline / 전력

## P3와의 연결
P3에서 DMA를 만들 때 **source/destination 주소, 길이, burst 크기를 레지스터로 설정**할 수 있게 범용적으로 설계하면, P4에서 외부 메모리 → 가속기 scratchpad 전송에 그대로 쓸 수 있다.
